"""II 과정판(M0–M6)의 수학적 정식화 검산과, 이전 통합 수학 모형(특강VI/03_…/4_통합수학모형)과의 대조.

실행: uv run --with numpy --with scipy --with cvxpy python -B formal_model_check.py
II판의 model/ 폴더와 이전 모형의 unified_tax_model.py를 그대로 불러 쓴다. 금액 단위는 만 원.
"""
import os, sys, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
II = os.path.join(HERE, "..", "00_과정안내_강의노트", "model")
OLD = os.path.join(HERE, "..", "..", "특강VI_세금효율투자", "03_세금효율투자3부작_계좌배치·실현시점·세후전략", "4_통합수학모형")
sys.path.insert(0, II)
import inputs, rules as R, static_models as S, engine as E

P = inputs.EX
T = P["T"]
W, M = P["hold"]["W"], P["hold"]["M"]
AS3 = ["A", "C", "D"]


def close(a, b, tol=1e-6):
    assert abs(a - b) <= tol, (a, b)


def formal():
    out = {}
    # F1 세금 함수: 꺾은선, 기울기 15.4% → 34.5%
    close(R.T_add(600, 1500) + R.H_add(600, 1500), 0.154 * 600 + 0.345348 * 0 + (0.11 + 0.081348) * 100)
    out["한계부담 아래·위"] = (R.TAU, round(R.TAU + R.ADD_TAX + R.ADD_HEALTH, 6))
    # F2 세후계수: 닫힌 식 = 점화식
    for i in "ABCDE":
        g, d = P["assets"][i]["g"], P["assets"][i]["d"]
        q = 1 + g + d * (1 - R.TAU)
        V, B = S.general_path(g, d, T)
        close(V, q ** T, 1e-12); close(B, 1 + d * (1 - R.TAU) * (q ** T - 1) / (q - 1), 1e-12)
        if R.TYPE[i] == "div":
            close(S.coef(i, P["assets"][i], "일반", T), (1 - R.TAU) * V + R.TAU * B, 1e-12)
        G = S.gross(g, d, T)
        k = S.isa_taxable(i, P["assets"][i], T)
        close(k, d * (G - 1) / (g + d) if R.TYPE[i] == "dom" else G - 1, 1e-12)
    # F3 배치 LP: 쌍대 가능성, 상보성, 강쌍대성
    lp = S.solve_lp(P, W, M)
    c = {a: {i: (S.gross(P["assets"][i]["g"], P["assets"][i]["d"], T) if a == "ISA" else S.coef(i, P["assets"][i], a, T)) for i in AS3} for a in W}
    kk = {i: S.isa_taxable(i, P["assets"][i], T) for i in AS3}
    slack = {}
    for a in W:
        for i in AS3:
            tag = lp["lam"][a] + lp["mu"][i]
            if a == "IRP" and i in R.RISK:
                tag += lp["eta"]["irp"]
            if a == "ISA":
                tag += lp["eta"]["isa"] * R.TAU_ISA * kk[i]
            slack[a, i] = tag - c[a][i]
            assert slack[a, i] > -1e-7
            if lp["x"][a][i] > 1e-6:
                close(slack[a, i], 0, 1e-7)
    dual = sum(lp["lam"][a] * W[a] for a in W) + sum(lp["mu"][i] * M[i] for i in AS3) \
        + lp["eta"]["irp"] * R.IRP_RISK * W["IRP"] + lp["eta"]["isa"] * R.TAU_ISA * R.ISA_EXEMPT
    close(dual, lp["obj"], 1e-5)
    out["LP 세후가치 = 쌍대 목적값"] = (round(lp["obj"], 1), round(dual, 1))
    out["λ"] = {a: round(v, 4) for a, v in lp["lam"].items()}
    out["μ, η"] = ({i: round(v, 4) for i, v in lp["mu"].items()}, round(lp["eta"]["irp"], 4), lp["eta"]["isa"])
    out["v, Z"] = ({a: round(v, 4) for a, v in lp["v"].items()}, {a: round(v, 4) for a, v in lp["Z"].items()})
    out["비운 칸의 손해"] = {f"{a}-{i}": round(v, 4) for (a, i), v in slack.items() if v > 1e-7}
    # v의 방향 미분: 실제로 1만 원 늘려 다시 푼다
    for a in W:
        W2 = dict(W); W2[a] += 1
        d = S.solve_lp(P, W2, {i: M[i] + lp["w"][i] for i in M})["obj"] - lp["obj"]
        close(d, lp["v"][a] + (R.IRP_RISK * lp["eta"]["irp"] if a == "IRP" else 0), 1e-6)
    out["v_IRP (한도 함께)"] = round(lp["v"]["IRP"] + 0.7 * lp["eta"]["irp"], 4)
    # F4 공동 QP: KKT 가격표
    Sg = S.cov_matrix(P, AS3, T)
    qps = {}
    for g in (1, 4, 10):
        qp = S.solve_qp(P, W, AS3, g)
        om = np.array([qp["omega"][i] for i in AS3])
        mp = g * Sg @ om
        tags = {}
        for a in W:
            sa = 0.945 if a in ("연금저축", "IRP") else 1.0
            for n, i in enumerate(AS3):
                cn = c[a][i] - (R.TAU_ISA * kk[i] if a == "ISA" else 0)
                tag = cn - sa * mp[n]
                if i in R.RISK:
                    tag -= qp["stock_cap_dual"] * sum(W.values())  # cvxpy 쌍대는 1원당 목적 기준
                    if a == "IRP":
                        tag -= qp["irp_dual"] * sum(W.values())
                tags[a, i] = tag
        lam = {a: max(tags[a, i] for i in AS3) for a in W}
        for a in W:
            for i in AS3:
                if qp["x"][a][i] > 1:
                    close(tags[a, i], lam[a], 2e-4)
        qps[g] = dict(value=round(qp["value"], 1), pen=round(qp["pen"] * 15000, 1), CE=round(qp["J"] * 15000, 1),
                      omega={i: round(v, 4) for i, v in qp["omega"].items()}, disp={i: round(v, 4) for i, v in qp["disp"].items()},
                      lam={a: round(v, 4) for a, v in lam.items()}, mp=[round(v, 4) for v in mp],
                      stock_dual=round(qp["stock_cap_dual"] * 15000, 4), irp_dual=round(qp["irp_dual"] * 15000, 4))
    out["QP"] = qps
    # F5 엔진: 자금 보존과 평가
    ST = {"S1": {}, "S2": dict(isa=2000, isa_years=5), "S3": dict(ps=600, irp=300, pen_years=10),
          "S4": dict(isa=2000, isa_years=5, ps=600, irp=300, pen_years=5)}
    sim = {}
    for k, st in ST.items():
        r = E.simulate(P, st)
        close(r["conserve"], 0, 1e-6)
        close(r["A"], r["gen_net"] + r["isa_net"] + r["pen_val"] - R.TAU_LUMP * (r["pen_val"] - r["pen_nonded"]) + r["receivable"], 1e-9)
        sim[k] = dict(A=round(r["A"], 1), B=round(r["B"], 1), B3=round(r["B3"], 1), gross=round(r["gross"], 1),
                      T=round(r["T_run"], 1), H=round(r["H_run"], 1), end=round(r["end_total"], 1),
                      g_final=round(r["g_final"], 1), T_fin=round(r["T_fin"], 1), H_fin=round(r["H_fin"], 1))
    out["엔진"] = sim
    out["평가 B 할인 인수 (세전)"] = round(sum(1 / 20 / 1.03 ** k for k in range(20)), 4)
    out["평가 B 인수 (세후, 55세 시작)"] = round(sum((1 - R.annuity_rate(55 + k)) / 20 / 1.03 ** k for k in range(20)), 4)
    r1 = E.simulate(P, {})
    out["S1 마지막 매도: 차익, 세금+보험료, 15.4%였다면"] = (round(r1["g_final"], 1), round(r1["T_fin"] + r1["H_fin"], 1), round(R.TAU * r1["g_final"], 1))
    return out, lp, qps


def compare(lp, qps):
    """이전 통합 수학 모형과 같은 입력으로 대조한다."""
    sys.path.insert(0, OLD)
    import unified_tax_model as U
    rows = []
    def row(name, new, old, tol):
        rows.append((name, new, old, "같다" if abs(new - old) <= tol else "다르다"))
    for a in R.ACC:
        for i in U.ASSET:
            row(f"세후계수 {a} {i}", S.coef(i, P["assets"][i], a, T), U.coef(i, a, T), 1e-9)
    row("추가 부담 I=600, F0=1500", R.T_add(600, 1500) + R.H_add(600, 1500),
        U.tax(600, 500, U.TAU, U.TAU + U.ADD), 1e-9)
    ul = U.hold_lp(0.70)
    row("LP 세후가치", lp["obj"], ul["obj"], 1e-4)
    for a in W:
        for i in AS3:
            row(f"LP 배치 {a} {i}", lp["x"][a][i], ul["x"][a][i], 1e-4)
    for key in ("lam", "mu", "v", "Z"):
        if key in ul:
            for k2 in lp[key]:
                row(f"LP {key} {k2}", lp[key][k2], ul[key][k2], 1e-6)
    for g in (1, 4, 10):
        uq = U.hold_qp(g)
        row(f"QP γ={g} 세후 기대가치", qps[g]["value"], uq["value"], 0.5)
        row(f"QP γ={g} 위험 벌점", qps[g]["pen"], uq["pen"] * 15000 if uq["pen"] < 10 else uq["pen"], 0.5)
        for i in AS3:
            row(f"QP γ={g} 세후 노출 {i}", qps[g]["omega"][i], uq["omega"][i], 2e-3)
    # 이전 모형 3.4절의 '자산 가격'(세후 노출 목표)과 II M3의 자산 가격(표시잔액 목표)
    obj, lam2, mu2 = U.qp_inner_lp(U.hold_qp(4)["omega"])
    extra = dict(prev_inner_lam={a: round(v, 4) for a, v in lam2.items()}, prev_inner_mu={i: round(v, 4) for i, v in mu2.items()},
                 II_lam={a: round(v, 4) for a, v in lp["lam"].items()}, II_mu={i: round(v, 4) for i, v in lp["mu"].items()},
                 ul_keys=sorted(ul.keys()))
    return rows, extra


if __name__ == "__main__":
    out, lp, qps = formal()
    print(json.dumps(out, ensure_ascii=False, indent=1, default=float))
    rows, extra = compare(lp, qps)
    bad = [r for r in rows if r[3] != "같다"]
    print(f"\n대조 {len(rows)}항목, 다른 항목 {len(bad)}")
    for r in bad:
        print("  다르다:", r[0], round(r[1], 4), round(r[2], 4))
    print(json.dumps(extra, ensure_ascii=False, indent=1))
