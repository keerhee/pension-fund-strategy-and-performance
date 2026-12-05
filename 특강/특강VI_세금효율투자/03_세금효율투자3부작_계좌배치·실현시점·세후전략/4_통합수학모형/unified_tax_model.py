"""세금효율 투자 통합 모형 — 검산 코드.

Unified_Tax_Model_KR.md의 식을 그대로 함수로 옮기고 다음을 확인한다.
  1) II 과정판(M2 세후계수, M3 배치 LP)의 숫자가 그대로 나온다.
  2) 3부작 1부(Huang 복제비용), 2부(과세이연 · 손익분기 · 손실 확정 가치),
     3부(연말 실현 LP와 두 문턱)의 숫자가 같은 함수에서 나온다.
  3) 문서 8절 두 사례의 숫자.
금액 단위는 만 원. 기호는 II 과정판 표준 기호표를 따른다.

실행: python unified_tax_model.py   (numpy, scipy 필요)
"""

import os
import sys

import numpy as np
from scipy.optimize import brentq, linprog, minimize

TAU, TAU_ISA, KAPPA = 0.154, 0.099, 0.132          # 규칙집 R2, R3, R4
ADD = 0.11 + 0.081348                              # R7: 2,000 초과분의 가산 소득세 + 보험료
ASSET = {"A": (0.05, 0.01, "dom"), "B": (0.02, 0.04, "dom"),
         "C": (0.04, 0.02, "div"), "D": (0.00, 0.03, "div")}   # 가격상승률 g, 분배율 d, 유형


def close(x, y, tol=5e-4):
    assert abs(x - y) < tol, (x, y)


# ───────────────────────── 부품 1. 세후계수 c (II M2) ─────────────────────────

def general_path(g, d, T, tau=TAU):
    """일반계좌 1원의 평가액 V와 취득원가 B. 분배금은 세금을 떼고 재투자한다."""
    V = B = 1.0
    for _ in range(T):
        net = d * V * (1 - tau)
        V, B = V * (1 + g) + net, B + net
    return V, B


def coef(asset, acc, T, tau_p=0.055, nonded=0.0):
    """세후계수 c[acc, asset]: 1원이 T년 뒤 세후 몇 원인가."""
    g, d, typ = ASSET[asset]
    if acc == "일반":
        V, B = general_path(g, d, T)
        return V - TAU * (V - B) if typ == "div" else V
    G = (1 + g + d) ** T
    if acc == "ISA":
        k = d * sum((1 + g + d) ** t for t in range(T)) if typ == "dom" else G - 1
        return G - TAU_ISA * k
    return G * (1 - tau_p) + tau_p * nonded


# ───────────────────────── 부품 2. 세금 엔진과 세 개의 가격 ─────────────────────────

def tax(Y, bar, rate_low, rate_high):
    """경계 bar 아래는 rate_low, 넘는 부분은 rate_high."""
    return rate_low * min(Y, bar) + rate_high * max(Y - bar, 0.0) if Y > 0 else 0.0


def theta(tau_future, growth, p=1.0):
    """평가이익 1원에 붙어 있는 미래 세금의 오늘 값 θ = p·τ/c."""
    return p * tau_future / growth


def realize_value(U, V, m, th, eps=0.0, other=0.0):
    """실현 판정식: Δ + (θ − m)·U − ε·V. 양수면 판다."""
    return other + (th - m) * U - eps * V


# ───────────────────────── 부품 3. 배치 LP (II M3와 그 일반형) ─────────────────────────

def location_lp(c, W, target, s=None, free=()):
    """max Σ c·x  s.t. 계좌 잔액, 자산 목표.  가격표 조건은 c ≤ λ_a + s_{a,i}·μ_i.

    c[a][i]: 세후계수.  W[a]: 계좌 잔액.  target[i]: 자산 목표(마지막 자산은 넣지 않는다).
    s[a][i]: 세후 지분. None이면 모두 1(표시 목표금액, II M3).  free: 차입·공매도를 허용하는 계좌.
    """
    accs, assets = list(c), list(next(iter(c.values())))
    idx = {(a, i): n for n, (a, i) in enumerate((a, i) for a in accs for i in assets)}
    cost = -np.array([c[a][i] for a in accs for i in assets])
    A, b = [], []
    for a in accs:
        A.append([1.0 if k[0] == a else 0.0 for k in idx]); b.append(W[a])
    for i in target:
        A.append([(1.0 if s is None else s[k[0]][i]) if k[1] == i else 0.0 for k in idx]); b.append(target[i])
    bounds = [(None, None) if k[0] in free else (0, None) for k in idx]
    res = linprog(cost, A_eq=A, b_eq=b, bounds=bounds, method="highs")
    assert res.status == 0, res.message
    x = {a: {i: float(res.x[idx[a, i]]) for i in assets} for a in accs}
    dual = -res.eqlin.marginals
    lam = dict(zip(accs, dual[:len(accs)]))
    mu = dict(zip(target, dual[len(accs):]))
    return dict(x=x, obj=-res.fun, lam=lam, mu=mu)


# ───────────────────────── 부품 4. 연말 실현 LP (3부) ─────────────────────────

def year_end_lp(V, B, Y0, bar, tau, th, eps):
    """min τ·z − θ·Σf·U + ε·Σf·V  s.t. z ≥ Y0 + Σf·U − bar, z ≥ 0, 0 ≤ f ≤ 1."""
    V, B = np.asarray(V, float), np.asarray(B, float)
    U = V - B
    K = len(V)
    res = linprog(np.r_[-th * U + eps * V, tau], A_ub=[np.r_[U, -1.0]], b_ub=[bar - Y0],
                  bounds=[(0, 1)] * K + [(0, None)], method="highs")
    f = res.x[:K]
    return f, tau * max(Y0 + f @ U - bar, 0.0)


def year_end_rule(V, B, Y0, bar, tau, th, eps):
    """같은 문제를 판정식으로 푼다. 비율이 큰 바구니부터, 경계에 닿으면 멈춘다."""
    V, B = np.asarray(V, float), np.asarray(B, float)
    U = V - B
    f = np.zeros(len(V))
    over = Y0 > bar
    m, sign, room = (tau, -1, Y0 - bar) if over else (0.0, 1, bar - Y0)
    for k in np.argsort(-sign * U / V):
        if sign * U[k] <= 0 or realize_value(U[k], V[k], m, th, eps) <= 0:
            continue
        f[k] = min(1.0, room / abs(U[k]))
        room -= f[k] * abs(U[k])
    return f, tau * max(Y0 + f @ U - bar, 0.0)



# ───────────────────────── 부품 5. 4계좌 배치 LP와 공동 QP (II M3.4, M4) ─────────────────────────

ACC4 = ("일반", "ISA", "연금저축", "IRP")
HOLD_W = {"일반": 5000, "ISA": 4000, "연금저축": 2000, "IRP": 4000}
HOLD_M = {"A": 3000, "C": 7500, "D": 4500}
VOL = {"A": 0.20, "C": 0.18, "D": 0.04}
CORR = {("A", "C"): 0.60, ("A", "D"): 0.10, ("C", "D"): 0.10}
RISK = ("A", "C")


def _hold_setup(T=10, tau_p=0.055):
    """ISA 칸은 세금을 떼기 전 계수를 쓰고, ISA 세금은 계좌 단위 변수 하나로 매긴다."""
    assets = list(HOLD_M)
    cmat = np.array([[(1 + ASSET[i][0] + ASSET[i][1]) ** T if a == "ISA" else coef(i, a, T, tau_p)
                      for i in assets] for a in ACC4])
    kvec = np.array([ASSET[i][1] * sum((1 + ASSET[i][0] + ASSET[i][1]) ** t for t in range(T))
                     if ASSET[i][2] == "dom" else (1 + ASSET[i][0] + ASSET[i][1]) ** T - 1 for i in assets])
    return assets, cmat, kvec


def hold_lp(irp_cap=0.70):
    """II M3.4: 계좌 잔액, 자산 목표금액, IRP 위험자산 한도, ISA 세금 변수."""
    assets, cmat, kvec = _hold_setup()
    nA, nI = len(ACC4), len(assets)
    n = nA * nI
    ix = lambda a, i: ACC4.index(a) * nI + assets.index(i)
    cost = np.r_[-cmat.ravel(), 1.0]
    Aeq, beq = [], []
    for a in ACC4:
        row = np.zeros(n + 1); row[[ix(a, i) for i in assets]] = 1; Aeq.append(row); beq.append(HOLD_W[a])
    for i in assets[:-1]:                                  # 채권 목표는 중복이라 뺀다 (μ_D = 0)
        row = np.zeros(n + 1); row[[ix(a, i) for a in ACC4]] = 1; Aeq.append(row); beq.append(HOLD_M[i])
    r1 = np.zeros(n + 1); r1[[ix("IRP", i) for i in RISK]] = 1
    r2 = np.zeros(n + 1); r2[[ix("ISA", i) for i in assets]] = TAU_ISA * kvec; r2[n] = -1
    res = linprog(cost, A_ub=[r1, r2], b_ub=[irp_cap * HOLD_W["IRP"], TAU_ISA * 200], A_eq=Aeq, b_eq=beq,
                  bounds=[(0, None)] * (n + 1), method="highs")
    assert res.status == 0
    dual = -res.eqlin.marginals
    lam = dict(zip(ACC4, dual[:nA])); mu = dict(zip(assets[:-1], dual[nA:])); mu[assets[-1]] = 0.0
    w = {i: HOLD_M[i] / sum(HOLD_M.values()) for i in assets}
    v = {a: lam[a] + sum(w[i] * mu[i] for i in assets) for a in ACC4}
    x = {a: {i: float(res.x[ix(a, i)]) for i in assets} for a in ACC4}
    return dict(obj=-res.fun, x=x, lam=lam, mu=mu, eta=-res.ineqlin.marginals[0], v=v,
                Z={a: v[a] / v["일반"] for a in ACC4}, t_isa=res.x[n])


def hold_qp(gamma, share=None, tau_p=0.055, irp_cap=0.70, stock_cap=0.70, T=10):
    """II M4.3: max (Σc·x − t_ISA)/W0 − γ/2·ω'Σ_T ω.  share[a][i]는 세후 지분(기본은 II와 같이 연금계좌만 1−τ_P)."""
    assets, cmat, kvec = _hold_setup(T, tau_p)
    nA, nI = len(ACC4), len(assets)
    W0 = sum(HOLD_W.values())
    Wv = np.array([HOLD_W[a] for a in ACC4]) / W0
    S = np.array([[(1 - tau_p if a in ("연금저축", "IRP") else 1.0) if share is None else share[a][i]
                   for i in assets] for a in ACC4])
    Sig = np.array([[T * (1.0 if i == j else CORR.get((i, j), CORR.get((j, i), 0.0))) * VOL[i] * VOL[j]
                     for j in assets] for i in assets])
    risk = np.array([1.0 if i in RISK else 0.0 for i in assets])
    isa, irp = ACC4.index("ISA"), ACC4.index("IRP")

    def split(z):
        return z[:-1].reshape(nA, nI), z[-1]

    def omega(X):
        return (S * X).sum(axis=0)

    def neg(z):
        X, t = split(z)
        om = omega(X)
        return -((cmat * X).sum() - t) + gamma / 2 * om @ Sig @ om

    cons = [dict(type="eq", fun=lambda z: split(z)[0].sum(axis=1) - Wv),
            dict(type="ineq", fun=lambda z: split(z)[1] - TAU_ISA * (kvec @ split(z)[0][isa] - 200 / W0)),
            dict(type="ineq", fun=lambda z: irp_cap * Wv[irp] - split(z)[0][irp] @ risk),
            dict(type="ineq", fun=lambda z: stock_cap - (split(z)[0] @ risk).sum())]
    best = None
    for seed in range(4):                                  # 볼록 문제지만 출발점을 바꿔 수렴을 확인한다
        rng = np.random.default_rng(seed)
        X0 = rng.dirichlet(np.ones(nI), nA) * Wv[:, None] if seed else np.outer(Wv, [0.2, 0.3, 0.5])
        res = minimize(neg, np.r_[X0.ravel(), 0.02], method="SLSQP", constraints=cons,
                       bounds=[(0, None)] * (nA * nI + 1), options=dict(ftol=1e-14, maxiter=2000))
        if res.success and (best is None or res.fun < best.fun):
            best = res
    X, t = split(best.x)
    om = omega(X)
    return dict(J=-best.fun, value=((cmat * X).sum() - t) * W0, pen=gamma / 2 * om @ Sig @ om * W0,
                disp=dict(zip(assets, X.sum(axis=0))), omega=dict(zip(assets, om)),
                x={a: {i: X[p, q] * W0 for q, i in enumerate(assets)} for p, a in enumerate(ACC4)})


def check_course_II_hold():
    """II M3.4 · M3.6 · M4.4의 숫자. 옆 폴더에 II 결과 파일이 있으면 그 값과 직접 대조한다."""
    lp = hold_lp()
    close(lp["obj"], 23858.5, 0.05); close(lp["t_isa"], 235.9, 0.05); close(lp["eta"], 0.0197, 5e-5)
    for a, val in {"일반": 1.2848, "ISA": 1.3099, "연금저축": 1.2897, "IRP": 1.2700}.items():
        close(lp["lam"][a], val, 5e-5)
    for a, val in {"ISA": 1.0158, "연금저축": 1.0031, "IRP": 0.9906}.items():
        close(lp["Z"][a], val, 5e-5)
    close(hold_lp(0.80)["obj"] - lp["obj"], 7.9, 0.05)
    qp = {g: hold_qp(g) for g in (1, 4, 10)}
    for g, (wA, wC, wD, val, pen, ce) in {1: (0.38, 0.32, 0.30, 24059.1, 1061.3, 22997.8),
                                         4: (0.19, 0.26, 0.55, 22292.6, 1846.5, 20446.1),
                                         10: (0.08, 0.12, 0.80, 20618.9, 1687.3, 18931.6)}.items():
        q = qp[g]
        close(q["disp"]["A"], wA, 6e-3); close(q["disp"]["C"], wC, 6e-3); close(q["disp"]["D"], wD, 6e-3)
        close(q["value"], val, 1.0); close(q["pen"], pen, 1.0); close(q["J"] * 15000, ce, 0.1)
    # QP 가격표: 담는 칸은 c − s·γ(Σ_T ω)가 계좌 안에서 같고(= λ_a), 비운 칸은 그보다 작다
    assets, cmat, kvec = _hold_setup()
    Sig = np.array([[10 * (1.0 if i == j else CORR.get((i, j), CORR.get((j, i), 0.0))) * VOL[i] * VOL[j]
                     for j in assets] for i in assets])
    for g in (4, 10):                                      # 주식형 상한에 걸리지 않는 두 경우
        mp = g * Sig @ np.array([qp[g]["omega"][i] for i in assets])
        for p_, a in enumerate(ACC4):
            sa = 0.945 if a in ("연금저축", "IRP") else 1.0
            tag = [cmat[p_, k] - (TAU_ISA * kvec[k] if a == "ISA" else 0.0) - sa * mp[k] for k in range(len(assets))]
            held = [tag[k] for k, i in enumerate(assets) if qp[g]["x"][a][i] > 1.0]
            assert max(held) - min(held) < 2e-4 and max(tag) - max(held) < 2e-4, (g, a, tag)
    direct = False
    here = os.path.dirname(os.path.abspath(__file__))
    f = os.path.normpath(os.path.join(here, "..", "..", "..", "특강VI_세금효율투자_II", "00_과정안내_강의노트", "results", "results.json"))
    if os.path.isfile(f):
        import json
        ref = json.load(open(f, encoding="utf-8"))
        close(lp["obj"], ref["lp"]["lp"]["obj"], 1e-6)
        for a in ACC4:
            close(lp["lam"][a], ref["lp"]["lp"]["lam"][a], 1e-8); close(lp["Z"][a], ref["lp"]["lp"]["Z"][a], 1e-8)
        for g in (1, 4, 10):
            close(qp[g]["J"], ref["qp"][f"{g}_0.7"]["J"], 2e-6)
            for i in "ACD":
                close(qp[g]["disp"][i], ref["qp"][f"{g}_0.7"]["disp"][i], 2e-3)
        direct = True
    return lp, qp, direct


# ───────────────────────── 보강 1. 공동 QP를 손으로 읽기 (3.4절) ─────────────────────────

def qp_sigma(T=10):
    assets = list(HOLD_M)
    return np.array([[T * (1.0 if i == j else CORR.get((i, j), CORR.get((j, i), 0.0))) * VOL[i] * VOL[j]
                      for j in assets] for i in assets])


def qp_price_table(gamma, qp=None):
    """QP 가격표의 세 항: 세후계수 c, 세후 지분 × 한계 위험 벌점, 그 차이(담는 칸에서는 계좌 자리값 λ_a)."""
    assets, cmat, kvec = _hold_setup()
    qp = qp or hold_qp(gamma)
    mp = gamma * qp_sigma() @ np.array([qp["omega"][i] for i in assets])
    rows = {}
    for p_, a in enumerate(ACC4):
        sa = 0.945 if a in ("연금저축", "IRP") else 1.0
        for k, i in enumerate(assets):
            c = cmat[p_, k] - (TAU_ISA * kvec[k] if a == "ISA" else 0.0)
            rows[a, i] = dict(c=c, pen=sa * mp[k], tag=c - sa * mp[k], x=qp["x"][a][i])
    return rows, dict(zip(assets, mp))


def qp_inner_lp(omega_target, irp_cap=0.70):
    """QP의 안쪽 문제: 세후 노출 ω를 고정하면 남는 것은 배치 LP다. (세후가치, λ, μ)를 돌려준다."""
    assets, cmat, kvec = _hold_setup()
    nA, nI = len(ACC4), len(assets)
    n, W0 = nA * nI, sum(HOLD_W.values())
    ix = lambda a, i: a * nI + i
    S = np.array([[0.945 if ACC4[a] in ("연금저축", "IRP") else 1.0] * nI for a in range(nA)])
    Aeq, beq = [], []
    for a in range(nA):
        row = np.zeros(n + 1); row[[ix(a, i) for i in range(nI)]] = 1; Aeq.append(row); beq.append(HOLD_W[ACC4[a]])
    for i in range(nI - 1):                                # 채권의 노출 목표는 중복이라 뺀다 (μ_D = 0)
        row = np.zeros(n + 1)
        for a in range(nA):
            row[ix(a, i)] = S[a, i]
        Aeq.append(row); beq.append(omega_target[assets[i]] * W0)
    r1 = np.zeros(n + 1); r1[[ix(ACC4.index("IRP"), assets.index(i)) for i in RISK]] = 1
    r2 = np.zeros(n + 1); r2[[ix(ACC4.index("ISA"), i) for i in range(nI)]] = TAU_ISA * kvec; r2[n] = -1
    res = linprog(np.r_[-cmat.ravel(), 1.0], A_ub=[r1, r2], b_ub=[irp_cap * HOLD_W["IRP"], TAU_ISA * 200],
                  A_eq=Aeq, b_eq=beq, bounds=[(0, None)] * (n + 1), method="highs")
    assert res.status == 0
    d = -res.eqlin.marginals
    return -res.fun, dict(zip(ACC4, d[:nA])), dict(zip(assets[:-1], d[nA:]))


def qp_by_hand(gamma, T=10, tau_p=0.055):
    """주식형 상한에 걸리지 않을 때의 손계산 해.

    자리가 정한 세후 초과수익 π_A = c[일반,A] − c[일반,D], π_C = (c[연금,C] − c[연금,D]) / (1−τ_P), π_D = 0 으로
    γ·(Σ_T ω)_i − γ·(Σ_T ω)_D = π_i 와 Σω = (세후 지분으로 잰 총자산)/W0 를 푼다.
    """
    W0 = sum(HOLD_W.values())
    pi = np.array([coef("A", "일반", T) - coef("D", "일반", T),
                   (coef("C", "연금저축", T, tau_p) - coef("D", "연금저축", T, tau_p)) / (1 - tau_p), 0.0])
    total = (HOLD_W["일반"] + HOLD_W["ISA"] + (1 - tau_p) * (HOLD_W["연금저축"] + HOLD_W["IRP"])) / W0
    Si = np.linalg.inv(qp_sigma(T))
    one = np.ones(3)
    kappa = (gamma * total - one @ Si @ pi) / (one @ Si @ one)
    return pi, Si @ (pi + kappa * one) / gamma, total


# ───────────────────────── 보강 2. 실현 시점의 동적 모형 (4.4절–4.5절) ─────────────────────────

def theta_rec(n, q, m_low, m_high, c1):
    """θ의 점화식. θ_1 = m_high/c1, θ_n = [q·min(m_low, θ_{n−1}) + (1−q)·θ_{n−1}] / c1.

    n: 남은 기간(년), q: 어느 해에 경계 아래에 자리가 날 확률, c1: 기준 자산의 한 해 세후 배수.
    """
    th = m_high / c1
    for _ in range(n - 1):
        th = (q * min(m_low, th) + (1 - q) * th) / c1
    return th


def theta_mc(n, q, m_low, m_high, c1, N=400_000, seed=0):
    """같은 값을 모의실험으로: 경계 아래 해가 오고 그 세율이 계속 보유의 θ보다 낮으면 그때 실현한다."""
    rng = np.random.default_rng(seed)
    pv, alive, disc = np.zeros(N), np.ones(N, bool), 1.0
    for k in range(n - 1, 0, -1):                          # 남은 기간이 k년인 결정 시점
        disc /= c1
        stop = alive & (rng.random(N) < q) & (m_low < theta_rec(k, q, m_low, m_high, c1))
        pv[stop] = m_low * disc
        alive &= ~stop
    pv[alive] = m_high * disc / c1
    return pv.mean()


def expected_loss(V0, mu, sig):
    """E[(V0 − V1)^+]: 한 해 뒤 평가손실의 기댓값(로그정규, 기대수익률 mu, 로그 변동성 sig)."""
    from scipy.stats import norm
    d2 = (np.log(1 + mu) - 0.5 * sig ** 2) / sig
    return V0 * (norm.cdf(-d2) - (1 + mu) * norm.cdf(-d2 - sig))


def sim_realization(V0, T=5, Y0=0.0, tau=0.22, bar=250.0, eps=0.003, mu=0.07, sig=0.18, r=0.05, ti=0.154,
                    N=200_000, seed=0):
    """일반계좌 해외주식 바구니 하나를 T년 들고 가면서 해마다 실현 판정식을 적용한다 [실제 제도].

    세금·환급·거래비용은 채권의 세후 수익으로 굴려 T시점 값으로 모은다. 손실은 그해 다른 이익(Y0)이 있을 때만 쓴다.
    실제로 낸 세율 = E[세금과 비용의 T시점 값] / E[(V_T − V0)^+].
    """
    a = 1 + r * (1 - ti)
    out = {}
    for manage in (False, True):
        rng = np.random.default_rng(seed)
        V = np.full(N, float(V0)); B = V.copy(); side = np.zeros(N)
        for t in range(1, T + 1):
            V *= np.exp(np.log(1 + mu) - 0.5 * sig ** 2 + sig * rng.standard_normal(N))
            side *= a
            U = V - B
            if t == T:
                side -= tau * np.maximum(Y0 + U - bar, 0) - tau * max(Y0 - bar, 0)
            elif manage:
                th = tau / a ** (T - t)
                if Y0 > bar:                               # 경계 위: 손실 확정
                    go = (U < 0) & ((th - tau) * U - eps * V > 0)
                    f = np.where(go, np.minimum(1.0, (Y0 - bar) / np.maximum(-U, 1e-9)), 0.0)
                    side += -tau * f * U - eps * f * V
                else:                                      # 경계 아래: 경계까지 이익 실현
                    go = (U > 0) & (th * U - eps * V > 0)
                    f = np.where(go, np.minimum(1.0, (bar - Y0) / np.maximum(U, 1e-9)), 0.0)
                    side += -eps * f * V
                B = B + f * U
        out["managed" if manage else "passive"] = (V + side).mean()
        out["rate_managed" if manage else "rate_passive"] = -side.mean() / np.maximum(V - V0, 0).mean()
    return out


def sell_order(lots, need, tau, th, eps):
    """통합 매도 순서. lots: (이름, 평가액, 취득원가 또는 None(절세계좌), 세후 지분).

    세후 노출 1원을 줄이는 비용 = [ε + (m − θ)·U/V] / s. 싼 것부터 판다. LP로도 같은 답인지 확인한다.
    """
    unit = [eps + (0.0 if B is None else (tau - th) * (V - B) / V) for _, V, B, _ in lots]
    per = [u / s for u, (_, _, _, s) in zip(unit, lots)]
    left, sells = need, [0.0] * len(lots)
    for k in np.argsort(per):
        sells[k] = min(lots[k][1], left / lots[k][3])
        left -= sells[k] * lots[k][3]
    res = linprog(unit, A_eq=[[l[3] for l in lots]], b_eq=[need], bounds=[(0, l[1]) for l in lots], method="highs")
    assert np.allclose(res.x, sells, atol=1e-6)
    return per, sells, float(np.dot(unit, sells))


def check_extensions():
    out = {}
    # (1) QP 가격표 γ=4
    qp = hold_qp(4)
    rows, mp = qp_price_table(4, qp)
    for key, val in {("일반", "A"): 1.2369, ("일반", "D"): 1.2369, ("ISA", "D"): 1.2619,
                     ("연금저축", "C"): 1.2247, ("IRP", "D"): 1.2247}.items():
        close(rows[key]["tag"], val, 2e-4)
    close(rows["일반", "C"]["tag"], 1.1645, 2e-4); close(rows["IRP", "A"]["tag"], 1.1933, 2e-4)
    out["γ=4 한계 위험 벌점 A·C·D"] = {i: round(v, 4) for i, v in mp.items()}
    # (2) 두 단계: ω를 고정한 배치 LP의 세후가치 = QP의 세후 기대가치, μ = 한계 위험 벌점의 차이
    for g in (4, 10):
        q = qp if g == 4 else hold_qp(g)
        obj, lam, mu = qp_inner_lp(q["omega"])
        close(obj, q["value"], 0.5)
        m = g * qp_sigma() @ np.array([q["omega"][i] for i in "ACD"])
        close(mu["A"], m[0] - m[2], 3e-4); close(mu["C"], m[1] - m[2], 3e-4)
        close(mu["A"], 0.4802, 1e-4); close(mu["C"], 0.4469, 1e-4)
        # (3) 손계산 해
        pi, om, total = qp_by_hand(g)
        for k, i in enumerate("ACD"):
            close(om[k], q["omega"][i], 2e-3)
    pi, om4, total = qp_by_hand(4)
    close(total, 0.978, 1e-9)
    out["자리가 정한 세후 초과수익 A·C"] = (round(pi[0], 4), round(pi[1], 4))
    out["γ=4 손계산 ω"] = om4.round(4)
    out["γ=10 손계산 ω"] = qp_by_hand(10)[1].round(4)
    # 같은 표시 비중(20·50·30%)을 계좌마다 똑같이 담았을 때
    assets, cmat, kvec = _hold_setup()
    Xn = np.outer([HOLD_W[a] for a in ACC4], np.array([HOLD_M[i] for i in assets]) / 15000)
    naive = (cmat * Xn).sum() - TAU_ISA * max(kvec @ Xn[1] - 200, 0)
    close(naive, 23673.8, 0.1)
    out["계좌마다 같은 비중"] = round(naive, 1)
    # (4) θ 점화식 [실제 제도] 5년
    c1 = 1 + 0.05 * (1 - 0.154)
    tab = {}
    for q_, val, p_ in ((0.0, 0.1788, 1.0), (0.2, 0.0733, 0.4096), (0.5, 0.0112, 0.0625)):
        th = theta_rec(5, q_, 0.0, 0.22, c1)
        close(th, val, 1e-4); close(th * c1 ** 5 / 0.22, p_, 1e-4)
        tab[q_] = (round(th, 4), round(0.003 / (0.22 - th), 4), round(0.003 / th, 4))
    close(theta_mc(5, 0.2, 0.0, 0.22, c1), theta_rec(5, 0.2, 0.0, 0.22, c1), 5e-4)
    close(theta_mc(9, 0.5, 0.154, 0.345, 1.05), theta_rec(9, 0.5, 0.154, 0.345, 1.05), 5e-4)
    out["θ 점화식 q: (θ, 손실률 문턱, 이익률 문턱)"] = tab
    # (5) 한 해 선택권 값(거래비용 전): 평가액 5,000
    rng = np.random.default_rng(1)
    V1 = 5000 * np.exp(np.log(1.07) - 0.5 * 0.18 ** 2 + 0.18 * rng.standard_normal(2_000_000))
    EL, EG = expected_loss(5000, 0.07, 0.18), np.minimum(np.maximum(V1 - 5000, 0), 250).mean()
    close(EL, np.maximum(5000 - V1, 0).mean(), 1.0); close(EL, 221.9, 0.1); close(EG, 140.0, 0.3)
    out["한 해 기대 손실, 공제 안 기대 이익"] = (round(EL, 1), round(EG, 1))
    out["선택권 값: 손실 쪽, 이익 쪽"] = (round((0.22 - 0.1788) * EL, 1), round(0.1788 * EG, 1))
    # (6) 실제로 낸 세율: 계좌 크기별
    rates = {}
    for V0, val in ((1000, 0.057), (2000, 0.104), (3000, 0.132), (5000, 0.162), (10000, 0.189), (20000, 0.204)):
        r_ = sim_realization(V0)
        close(r_["rate_managed"], val, 2e-3)
        rates[V0] = (round(r_["rate_passive"], 3), round(r_["rate_managed"], 3), round(r_["managed"] - r_["passive"], 1))
    out["실제로 낸 세율 (그냥 보유, 실현 관리, 늘어난 값) · 다른 이익 0"] = rates
    hi = sim_realization(5000, Y0=1000.0)
    close(hi["rate_managed"], 0.195, 2e-3)
    out["다른 이익 1,000일 때 5,000"] = (round(hi["rate_passive"], 3), round(hi["rate_managed"], 3))
    # (7) 통합 매도 순서: 세후 주식 노출 500 · 2,000 줄이기
    th = 0.22 / c1 ** 5
    lots = [("일반 ETF1", 2000.0, 2300.0, 0.78), ("연금 주식", 4000.0, None, 0.945), ("일반 ETF2", 3000.0, 2000.0, 0.78)]
    per, sells, cost = sell_order(lots, 500.0, 0.22, th, 0.003)
    close(per[0], -0.00407, 2e-5); close(per[1], 0.00317, 2e-5); close(per[2], 0.02144, 2e-5)
    close(sells[0], 641.0, 0.1); close(cost, -2.03, 0.01)
    per, sells2, cost2 = sell_order(lots, 2000.0, 0.22, th, 0.003)
    close(sells2[0], 2000.0, 0.1); close(sells2[1], 465.6, 0.1); close(cost2, -4.95, 0.01)
    out["매도 순서: 노출 1원당 비용"] = [round(v, 5) for v in per]
    out["노출 500 → 매도, 비용"] = ([round(v, 1) for v in sells], round(cost, 2))
    out["노출 2,000 → 매도, 비용"] = ([round(v, 1) for v in sells2], round(cost2, 2))
    return out


# ───────────────────────── 검산 1. II 과정판 ─────────────────────────

def check_course_II():
    T = 10
    c = {a: {i: coef(i, a, T) for i in "ACD"} for a in ("일반", "ISA", "연금")}
    for (a, i), val in {("일반", "A"): 1.7650, ("일반", "C"): 1.6595, ("일반", "D"): 1.2848,
                        ("ISA", "C"): 1.7126, ("ISA", "D"): 1.3099, ("연금", "C"): 1.6924,
                        ("연금", "D"): 1.2700}.items():
        close(c[a][i], val, 5e-5)
    # M3.2 손계산 예제: 일반 6,000, 연금저축 4,000, 목표 C 5,000 · D 5,000
    c2 = {a: {i: c[a][i] for i in "CD"} for a in ("일반", "연금")}
    r = location_lp(c2, {"일반": 6000, "연금": 4000}, {"C": 5000})
    close(r["obj"], 14853.1, 0.05)
    close(r["x"]["연금"]["C"], 4000); close(r["x"]["일반"]["C"], 1000)
    # 가격표: 담는 칸은 c = λ + μ
    close(r["lam"]["일반"], c2["일반"]["D"], 1e-9)
    close(r["lam"]["일반"] + r["mu"]["C"], c2["일반"]["C"], 1e-9)
    close(r["lam"]["연금"] + r["mu"]["C"], c2["연금"]["C"], 1e-9)
    v = {a: r["lam"][a] + 0.5 * r["mu"]["C"] for a in r["lam"]}
    # M2.5: 연금저축에 1,000을 새로 넣을 때(공제대상 600, 환급금은 일반계좌에서 9년)
    G = 1.06 ** 10
    no_refund = 1000 * G - 0.055 * (1000 * G - 400)
    with_refund = no_refund + 600 * KAPPA * coef("C", "일반", 9)
    close(no_refund, 1714.4, 0.05); close(with_refund, 1839.2, 0.05)
    # II 모형이 옆 폴더에 있으면 직접 대조한다
    here = os.path.dirname(os.path.abspath(__file__))
    ii = os.path.normpath(os.path.join(here, "..", "..", "..", "특강VI_세금효율투자_II", "00_과정안내_강의노트", "model"))
    direct = False
    if os.path.isdir(ii):
        sys.path.insert(0, ii)
        import inputs
        import static_models as sm
        P = inputs.EX
        for i in "ACD":
            for a, a2 in (("일반", "일반"), ("ISA", "ISA"), ("연금", "연금저축")):
                close(c[a][i], sm.coef(i, P["assets"][i], a2, 10), 1e-12)
        close(sm.solve_lp(P, P["mini"]["W"], P["mini"]["M"])["obj"], r["obj"], 1e-6)
        direct = True
    return c2, r, v, direct


# ───────────────────────── 검산 2. 3부작 1부 — Huang(2008) ─────────────────────────

def check_part1():
    """r=5%, 이자세율 40%, 주식세율 20%, 인출 후 남는 비율 0.75, 1기간."""
    r, ti, tg, keep = 0.05, 0.40, 0.20, 0.75
    a = 1 + r * (1 - ti)
    out = {}
    for mu_s in (0.02, 0.08, 0.15):          # 주식 기대수익률을 바꿔도 답이 같아야 한다
        c = {"일반": {"주식": 1 + (1 - tg) * mu_s, "채권": a},
             "이연": {"주식": keep * (1 + mu_s), "채권": keep * (1 + r)}}
        s = {"일반": {"주식": 1 - tg}, "이연": {"주식": keep}}
        res = location_lp(c, {"일반": 100, "이연": 100}, {"주식": 80.0}, s=s, free=("일반",))
        close(res["x"]["이연"]["채권"], 100)                    # 이연계좌에는 채권
        close(res["lam"]["이연"] / res["lam"]["일반"], 0.764563, 1e-6)   # 채권 복제비용
        # 이연계좌에 주식을 담을 때의 자리값: c − s·μ
        close((c["이연"]["주식"] - keep * res["mu"]["주식"]) / res["lam"]["일반"], 0.755461, 1e-6)
        out[mu_s] = res["lam"]["이연"] / res["lam"]["일반"]
    # 닫힌 식: 복제비용 = keep·(1−θ)/(1−τ), θ = τ/a
    close(keep * (1 - theta(ti, a)) / (1 - ti), 0.764563, 1e-6)
    close(keep * (1 - theta(tg, a)) / (1 - tg), 0.755461, 1e-6)
    # 상태별 복제 확인
    x, y = keep / (1 - tg), -keep * tg / ((1 - tg) * a)
    for R in (-0.4, -0.2, 0.0, 0.2, 0.4):
        close(x * (1 + (1 - tg) * R) + y * a, keep * (1 + R), 1e-12)
    # 차입 제약(노트 3.1절): 일반 40, 이연 60, 목표 세후 주식 노출 55 → 이연계좌 주식 30.67
    res = location_lp(c, {"일반": 40, "이연": 60}, {"주식": 55.0}, s=s)
    close(res["x"]["이연"]["주식"], 30.67, 5e-3)
    return out


# ───────────────────────── 검산 3. 3부작 2부 — 실현 시점 ─────────────────────────

def check_part2():
    tau = 0.22
    phi = (1 - tau) * 1.08 ** 10 + tau                    # 과세이연 배수 = 세후계수
    close(phi, 1.904, 1e-3); close(1 - (phi ** 0.1 - 1) / 0.08, 0.169, 1e-3)
    V, B, k = 100.0, 40.0, 10                             # 동결효과의 손익분기 수익률
    cA = (1 - tau) * 1.06 ** k + tau

    def gap(rB):
        cB = (1 - tau) * (1 + rB) ** k + tau
        return realize_value(V - B, V, m=tau, th=theta(tau, cB), other=V * (1 - cA / cB))

    rB = brentq(gap, 0.0, 0.3)
    close(rB, 0.0669, 1e-4)
    cB = (1 - tau) * (1 + rB) ** k + tau
    close(V * 1.06 ** k - tau * (V * 1.06 ** k - B), (V - tau * (V - B)) * cB, 1e-9)
    L = 100.0                                             # 손실 확정의 가치 (m − θ)·L
    close((tau - theta(tau, 1.05 ** 5)) * L, 4.76, 5e-3)
    close((0.35 - theta(0.15, 1.05 ** 5)) * L, 23.25, 5e-3)
    return phi, rB


# ───────────────────────── 검산 4. 3부작 3부 — 연말 실현 ─────────────────────────

def check_part3():
    tau, bar, eps = 0.22, 250.0, 0.003
    th = theta(tau, 1.05 ** 5)
    close(th, 0.172, 1e-3); close(eps / (tau - th), 0.063, 1e-3); close(eps / th, 0.017, 1e-3)
    V, B = [2000.0, 3000.0], [2300.0, 2000.0]
    f, t = year_end_lp(V, B, 1000.0, bar, tau, th, eps)
    f2, _ = year_end_rule(V, B, 1000.0, bar, tau, th, eps)
    assert np.allclose(f, [1, 0]) and np.allclose(f2, f)
    close(t, 99.0); close(tau * (1000 - bar), 165.0)
    # X 덱: 이익 1,000 · 손실 400 → 77,  이익 300 · 손실 400 → 0
    close(tau * max(1000 - 400 - bar, 0), 77.0); close(tau * max(300 - 400 - bar, 0), 0.0)
    rng = np.random.default_rng(0)                        # 무작위 상태에서 LP와 판정식 비교
    for _ in range(500):
        K = rng.integers(1, 5)
        V = rng.uniform(500, 3000, K); B = V * rng.uniform(0.6, 1.4, K); Y0 = rng.uniform(-500, 1500)

        def obj(f):
            U = V - B
            return tau * max(Y0 + f @ U - bar, 0) - th * (f @ U) + eps * (f @ V)

        close(obj(year_end_lp(V, B, Y0, bar, tau, th, eps)[0]),
              obj(year_end_rule(V, B, Y0, bar, tau, th, eps)[0]), 1e-6)
    V, B = np.array([2000.0, 3000.0]), np.array([2300.0, 2000.0])
    assert np.maximum(B - V, 0).sum() == 300 and max(B.sum() - V.sum(), 0) == 0


# ───────────────────────── 사례 A. 서 과장 (규칙집) ─────────────────────────

def case_A():
    out = {}
    c2, r, v, direct = check_course_II()
    out["II 모형 직접 대조"] = direct
    out["세후계수"] = {a: {i: round(x, 4) for i, x in d.items()} for a, d in c2.items()}
    out["배치 LP"] = (r["x"], round(r["obj"], 1))
    out["λ"] = {a: round(x, 4) for a, x in r["lam"].items()}
    out["μ_C"] = round(r["mu"]["C"], 4)
    out["v"] = {a: round(x, 4) for a, x in v.items()}
    out["Z=v비율"] = round(v["연금"] / v["일반"], 4)
    out["λ비율"] = round(r["lam"]["연금"] / r["lam"]["일반"], 4)
    # 일반계좌의 세금도 위험을 나눈다고 보고 세후 노출 목표로 바꾼다(차입 불가)
    s = {"일반": {"C": 1 - TAU}, "연금": {"C": 1 - 0.055}}
    E = s["일반"]["C"] * 1000 + s["연금"]["C"] * 4000
    r2 = location_lp(c2, {"일반": 6000, "연금": 4000}, {"C": E}, s=s)
    gain_nominal = (c2["연금"]["C"] - c2["연금"]["D"]) - (c2["일반"]["C"] - c2["일반"]["D"])
    gain_matched = (c2["연금"]["C"] - c2["연금"]["D"]) - s["연금"]["C"] / s["일반"]["C"] * (c2["일반"]["C"] - c2["일반"]["D"])
    out["세후 노출 목표"] = round(E, 1)
    out["세후 노출 LP"] = (r2["x"], round(r2["obj"], 1))
    out["자리 1원의 이득(표시 목표)"] = round(gain_nominal, 4)
    out["자리 1원의 이득(세후 노출)"] = round(gain_matched, 4)
    out["세후 노출 λ비율"] = round(r2["lam"]["연금"] / r2["lam"]["일반"], 4)
    # 실현 시점: 경계 아래(15.4%)에서 미리 실현하고, 마지막 해 경계 위(34.5%)를 피한다
    m_low, m_high = TAU, TAU + ADD
    close(m_high, 0.345348, 1e-6)
    rows = {}
    for h in (9, 5, 1):
        ch = coef("C", "일반", h)
        th = theta(m_high, ch)
        rows[h] = (round(ch, 4), round(th, 4), round(100 * (th - m_low), 2), round(100 * (m_high - m_low * ch), 2))
        close(100 * (th - m_low) * ch, 100 * (m_high - m_low * ch), 1e-9)
    out["미리 실현(남은 해: c, θ, 오늘 값, T년 뒤 값)"] = rows
    out["손익분기 남은 해"] = next(h for h in range(1, 60) if coef("C", "일반", h) > m_high / m_low)
    # 새 돈 1원의 T년 뒤 값(자산 C)
    G = 1.06 ** 10
    # 기존보유 예제(4계좌): II M3.4 배치 LP와 M4 공동 QP
    lp, qp, direct2 = check_course_II_hold()
    out["II 결과 파일 직접 대조(LP·QP)"] = direct2
    out["기존보유 LP"] = dict(세후가치=round(lp["obj"], 1), ISA세금=round(lp["t_isa"], 1), eta=round(lp["eta"], 4),
                          lam={a: round(x, 4) for a, x in lp["lam"].items()}, Z={a: round(x, 4) for a, x in lp["Z"].items()})
    fmt = lambda q: dict(표시비중={i: round(100 * x, 1) for i, x in q["disp"].items()},
                         세후노출={i: round(100 * x, 1) for i, x in q["omega"].items()},
                         기대가치=round(q["value"], 1), 벌점=round(q["pen"], 1), 확실성등가=round(q["J"] * 15000, 1),
                         배치={a: {i: round(x) for i, x in d.items() if x > 0.5} for a, d in q["x"].items()})
    for g in (1, 4, 10):
        out[f"QP γ={g} (II)"] = fmt(qp[g])
    # 확장: 일반계좌와 ISA의 세금도 위험을 나눈다 (A는 매매차익 비과세라 1)
    sh = {"일반": {"A": 1.0, "C": 1 - TAU, "D": 1 - TAU}, "ISA": {"A": 1.0, "C": 1 - TAU_ISA, "D": 1 - TAU_ISA},
          "연금저축": {i: 0.945 for i in "ACD"}, "IRP": {i: 0.945 for i in "ACD"}}
    for g in (1, 4, 10):
        out[f"QP γ={g} (확장 s)"] = fmt(hold_qp(g, share=sh))
    out["새 돈 1,000"] = dict(일반=round(1000 * coef("C", "일반", 10), 1),
                           ISA=round(1000 * G - TAU_ISA * max(1000 * (G - 1) - 200, 0), 1),
                           연금_환급제외=round(1000 * G - 0.055 * (1000 * G - 400), 1),
                           연금_환급포함=round(1000 * G - 0.055 * (1000 * G - 400) + 600 * KAPPA * coef("C", "일반", 9), 1))
    return out


# ───────────────────────── 사례 B. 해외상장 ETF 두 바구니 (실제 제도) ─────────────────────────

def case_B():
    out = {}
    r, ti, tau, bar, eps, T, keep = 0.05, 0.154, 0.22, 250.0, 0.003, 5, 0.945
    a = 1 + r * (1 - ti)
    grow = a ** T                                         # 새 돈 1원의 세후 무위험 성장배수
    th = theta(tau, grow)
    out["성장배수, θ"] = (round(grow, 4), round(th, 4))
    V, B = np.array([2000.0, 3000.0]), np.array([2300.0, 2000.0])
    U = V - B
    out["판정 ETF1, ETF2"] = (round(realize_value(U[0], V[0], tau, th, eps), 2),
                            round(realize_value(U[1], V[1], tau, th, eps), 2))
    f, t = year_end_lp(V, B, 1000.0, bar, tau, th, eps)
    out["12월"] = dict(f=f.round(2), 세금=round(t, 1), 줄어든_세금=round(tau * 750 - t, 1),
                      늘어난_미래세금=round(th * 300, 2), 거래비용=eps * 2000)
    out["문턱(손실률, 이익률)"] = (round(eps / (tau - th), 4), round(eps / th, 4))
    f, t = year_end_lp(V, B, 0.0, bar, tau, th, eps)
    out["올해 실현이익 0"] = dict(f=f.round(2), 매도=f[1] * V[1], 값=round(th * 250, 2),
                             거래비용=eps * f[1] * V[1], 순이득=round(th * 250 - eps * f[1] * V[1], 2))
    # 실현 관리가 배치 순위를 바꾸는 갈림길 실효세율
    P = lambda t_eff: (1 - t_eff / grow) / (1 - t_eff)
    P_bond = ((1 + r) / a) ** T
    out["P 채권, 주식22%, 주식11%"] = (round(P_bond, 4), round(P(tau), 4), round(P(0.11), 4))
    out["갈림길 실효세율"] = round(brentq(lambda t_eff: P(t_eff) - P_bond, 1e-6, 0.5), 4)
    # 같은 답을 배치 LP로: 일반 6,000 · 연금 4,000, 세후 주식 노출 4,500 (주식 기대수익률 7%)
    G = 1.07 ** T
    for name, t_eff in (("관리 없음 22%", tau), ("관리 있음 11%", 0.11)):
        c = {"일반": {"주식": (1 - t_eff) * G + t_eff, "채권": grow},
             "연금": {"주식": keep * G, "채권": keep * (1 + r) ** T}}
        s = {"일반": {"주식": 1 - t_eff}, "연금": {"주식": keep}}
        res = location_lp(c, {"일반": 6000, "연금": 4000}, {"주식": 4500.0 * G}, s={k: {"주식": v["주식"] * G} for k, v in s.items()})
        out["배치 " + name] = {k: {i: round(x) for i, x in d.items()} for k, d in res["x"].items()}
    return out


if __name__ == "__main__":
    huang = check_part1()
    phi, rB = check_part2()
    check_part3()
    print("II 과정판  세후계수 표, M3.2 LP 14,853.1, M3.4 LP 23,858.5 · Z · η, M4 QP(γ=1,4,10), M2.5 1,839.2 재현")
    print("1부 Huang  이연계좌 자리값 ÷ 일반계좌 자리값 =", {k: round(v, 6) for k, v in huang.items()}, "(주식 기대수익률과 무관)")
    print("2부        과세이연 배수 %.3f, 손익분기 수익률 %.2f%%, 손실 확정 가치 4.76 · 23.25" % (phi, rB * 100))
    print("3부        연말 LP = 판정식 (K=2 손계산 165 → 99, 무작위 500개 상태 일치)")
    for title, case in (("사례 A — 서 과장 (규칙집)", case_A()), ("사례 B — 해외상장 ETF (실제 제도)", case_B()),
                        ("보강 — QP 손계산, θ 점화식, 실제로 낸 세율, 통합 매도 순서", check_extensions())):
        print("──", title)
        for k, v in case.items():
            print(f"  {k}: {v}")
