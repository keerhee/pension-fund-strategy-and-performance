"""M2 세후계수, M3 배치 LP·쌍대가격·한계가치, M4 공동 QP."""
import numpy as np
from scipy.optimize import linprog
import rules as R


# ---------- M2 세후계수 ----------
def general_path(g, d, T):
    """일반계좌 1원의 평가액 V와 취득원가 B (분배금은 15.4% 떼고 재투자)."""
    V = B = 1.0
    for _ in range(T):
        net = d * V * (1 - R.TAU)
        V = V * (1 + g) + net
        B += net
    return V, B


def gross(g, d, T):
    return (1 + g + d) ** T


def isa_taxable(asset, a, T):
    """ISA 1원의 과세대상 순이익 k. 국내주식형은 매매차익을 빼고 분배금만 센다."""
    g, d = a["g"], a["d"]
    if R.TYPE[asset] == "dom":
        return d * sum((1 + g + d) ** t for t in range(T))
    return gross(g, d, T) - 1


def coef(asset, a, acc, T, tau_p=0.055, nonded=0.0):
    """세후계수 c[acc, asset]. ISA는 한도 초과(9.9%) 기준의 한계 계수."""
    g, d = a["g"], a["d"]
    if acc == "일반":
        V, B = general_path(g, d, T)
        return V - R.TAU * (V - B) if R.TYPE[asset] == "div" else V
    G = gross(g, d, T)
    if acc == "ISA":
        return G - R.TAU_ISA * isa_taxable(asset, a, T)
    return G * (1 - tau_p) + tau_p * nonded        # 연금저축, IRP


def coef_table(P, assets, T=None, tau_p=0.055):
    T = T or P["T"]
    return {acc: {i: coef(i, P["assets"][i], acc, T, tau_p) for i in assets} for acc in R.ACC}


# ---------- M3 배치 LP ----------
def solve_lp(P, W, M, tau_p=0.055, irp_cap=R.IRP_RISK, T=None):
    T = T or P["T"]
    accs = [a for a in R.ACC if a in W]
    assets = list(M)
    idx = {(a, i): n for n, (a, i) in enumerate((a, i) for a in accs for i in assets)}
    nx = len(idx)
    has_isa = "ISA" in accs
    nv = nx + (1 if has_isa else 0)
    c = np.zeros(nv)
    for (a, i), n in idx.items():
        A_ = P["assets"][i]
        c[n] = gross(A_["g"], A_["d"], T) if a == "ISA" else coef(i, A_, a, T, tau_p)
    if has_isa:
        c[nx] = -1.0
    Aeq, beq, eqname = [], [], []
    for a in accs:
        row = np.zeros(nv)
        for i in assets:
            row[idx[a, i]] = 1
        Aeq.append(row); beq.append(W[a]); eqname.append(("acc", a))
    for i in assets[:-1]:                       # 마지막 자산(채권) 목표는 중복이라 뺀다
        row = np.zeros(nv)
        for a in accs:
            row[idx[a, i]] = 1
        Aeq.append(row); beq.append(M[i]); eqname.append(("asset", i))
    Aub, bub, ubname = [], [], []
    if "IRP" in accs:
        row = np.zeros(nv)
        for i in assets:
            if i in R.RISK:
                row[idx["IRP", i]] = 1
        Aub.append(row); bub.append(irp_cap * W["IRP"]); ubname.append("irp")
    if has_isa:
        row = np.zeros(nv)
        for i in assets:
            row[idx["ISA", i]] = R.TAU_ISA * isa_taxable(i, P["assets"][i], T)
        row[nx] = -1
        Aub.append(row); bub.append(R.TAU_ISA * R.ISA_EXEMPT); ubname.append("isa")
    res = linprog(-c, A_ub=np.array(Aub) if Aub else None, b_ub=bub if Aub else None,
                  A_eq=np.array(Aeq), b_eq=beq, bounds=[(0, None)] * nv, method="highs")
    assert res.status == 0, res.message
    x = {a: {i: float(res.x[idx[a, i]]) for i in assets} for a in accs}
    lam = {nm[1]: -float(m) for nm, m in zip(eqname, res.eqlin.marginals) if nm[0] == "acc"}
    mu = {nm[1]: -float(m) for nm, m in zip(eqname, res.eqlin.marginals) if nm[0] == "asset"}
    mu[assets[-1]] = 0.0
    eta = {nm: -float(m) for nm, m in zip(ubname, res.ineqlin.marginals)} if Aub else {}
    tot = sum(M.values())
    w = {i: M[i] / tot for i in assets}
    v = {a: lam[a] + sum(w[i] * mu[i] for i in assets) for a in accs}
    Z = {a: v[a] / v["일반"] for a in accs}
    return dict(obj=-float(res.fun), x=x, lam=lam, mu=mu, eta=eta, v=v, Z=Z, w=w,
                t_isa=float(res.x[nx]) if has_isa else 0.0)


def evaluate(P, W, x, tau_p=0.055, T=None):
    """어떤 배치든 같은 평가식으로 세후 최종가치를 계산한다."""
    T = T or P["T"]
    val, k = 0.0, 0.0
    for a in x:
        for i, amt in x[a].items():
            A_ = P["assets"][i]
            if a == "ISA":
                val += gross(A_["g"], A_["d"], T) * amt
                k += isa_taxable(i, A_, T) * amt
            else:
                val += coef(i, A_, a, T, tau_p) * amt
    return val - R.TAU_ISA * max(0.0, k - R.ISA_EXEMPT)


def rule_same(W, M):
    tot = sum(M.values())
    return {a: {i: W[a] * M[i] / tot for i in M} for a in W}


def rule_priority(W, M, first, irp_cap=R.IRP_RISK):
    """first 자산부터 절세계좌(연금저축 → IRP → ISA)를 채우고 나머지는 일반계좌에 둔다."""
    left = dict(M)
    x = {a: {i: 0.0 for i in M} for a in W}
    order = [first] + [i for i in M if i != first]
    for a in [a for a in ("연금저축", "IRP", "ISA") if a in W]:
        room = W[a]
        risk_room = irp_cap * W[a] if a == "IRP" else room
        for i in order:
            amt = min(left[i], room, risk_room if i in R.RISK else room)
            x[a][i] += amt; left[i] -= amt; room -= amt
            if i in R.RISK:
                risk_room -= amt
        if room > 1e-9:                          # IRP 한도 때문에 남은 자리는 안전자산으로
            for i in [j for j in M if j not in R.RISK]:
                amt = min(left[i], room)
                x[a][i] += amt; left[i] -= amt; room -= amt
    for i in M:
        x["일반"][i] = left[i]
    return x


# ---------- M4 공동 QP ----------
def cov_matrix(P, assets, T):
    n = len(assets)
    S = np.zeros((n, n))
    for p, i in enumerate(assets):
        for q, j in enumerate(assets):
            rho = 1.0 if i == j else P["corr"].get((i, j), P["corr"].get((j, i), 0.0))
            S[p, q] = rho * P["assets"][i]["vol"] * P["assets"][j]["vol"]
    return T * S                                  # 10년 공분산을 T x 연간 공분산으로 근사


def solve_qp(P, W, assets, gamma, tau_p=0.055, irp_cap=R.IRP_RISK, T=None, stock_cap=None):
    import cvxpy as cp
    T = T or P["T"]
    accs = list(W)
    W0 = sum(W.values())
    cmat = np.array([[gross(P["assets"][i]["g"], P["assets"][i]["d"], T) if a == "ISA"
                      else coef(i, P["assets"][i], a, T, tau_p) for i in assets] for a in accs])
    kvec = np.array([isa_taxable(i, P["assets"][i], T) for i in assets])
    s = np.array([1 - tau_p if a in ("연금저축", "IRP") else 1.0 for a in accs])
    risk = np.array([1.0 if i in R.RISK else 0.0 for i in assets])
    Sig = cov_matrix(P, assets, T)
    x = cp.Variable((len(accs), len(assets)), nonneg=True)
    t = cp.Variable(nonneg=True)
    omega = (s @ x) / W0
    cons = [cp.sum(x, axis=1) == np.array([W[a] for a in accs]),
            t >= R.TAU_ISA * (kvec @ x[accs.index("ISA")] - R.ISA_EXEMPT),
            x[accs.index("IRP")] @ risk <= irp_cap * W["IRP"],
            cp.sum(x @ risk) <= (stock_cap or P["stock_cap"]) * W0]
    value = (cp.sum(cp.multiply(cmat, x)) - t) / W0
    pen = gamma / 2 * cp.quad_form(omega, cp.psd_wrap(Sig))
    prob = cp.Problem(cp.Maximize(value - pen), cons)
    prob.solve(solver=cp.CLARABEL)
    X = np.maximum(x.value, 0)
    X[X < 1e-4] = 0
    om = (s @ X) / W0
    return dict(gamma=gamma, x={a: {i: float(X[p, q]) for q, i in enumerate(assets)} for p, a in enumerate(accs)},
                value=float((np.sum(cmat * X) - t.value)) , pen=float(gamma / 2 * om @ Sig @ om),
                J=float(prob.value), omega={i: float(om[q]) for q, i in enumerate(assets)},
                disp={i: float(X[:, q].sum() / W0) for q, i in enumerate(assets)},
                stock_cap_dual=float(cons[3].dual_value), irp_dual=float(cons[2].dual_value))
