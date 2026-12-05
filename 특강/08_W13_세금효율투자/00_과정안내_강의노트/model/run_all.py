"""예제 가계의 M0~M6 결과를 모두 계산해 results/results.json에 저장한다."""
import json, sys
import numpy as np
import inputs, rules as R, static_models as S, engine as E

P = inputs.EX
T = P["T"]
out = {}

# ---- M0·M2: 세후계수 ----
AS = ["A", "B", "C", "D", "E"]
ct = S.coef_table(P, AS)
out["coef"] = ct
out["gross"] = {i: S.gross(P["assets"][i]["g"], P["assets"][i]["d"], T) for i in AS}
out["path"] = {}
for i in AS:
    V, B = S.general_path(P["assets"][i]["g"], P["assets"][i]["d"], T)
    out["path"][i] = dict(V=V, B=B, gain=V - B, tax=R.TAU * (V - B) if R.TYPE[i] == "div" else 0.0)
out["isa_k"] = {i: S.isa_taxable(i, P["assets"][i], T) for i in AS}
out["coef_tau"] = {str(tp): {i: S.coef(i, P["assets"][i], "연금저축", T, tp) for i in AS} for tp in (0.033, 0.055, 0.165)}
# 단일 납입 1,000 (공제대상 600 + 미공제 400)
single = {}
for i in ("A", "B", "C"):
    G = out["gross"][i]
    row = dict(gen=1000 * ct["일반"][i], isa_marg=1000 * ct["ISA"][i],
               isa_alone=1000 * G - R.TAU_ISA * max(0, 1000 * out["isa_k"][i] - R.ISA_EXEMPT))
    for tp, nm in ((0.055, "55"), (0.165, "165")):
        row[f"pen_{nm}"] = 1000 * G - tp * (1000 * G - 400)
    refund = R.KAPPA * 600
    row["refund"] = refund
    row["refund_fv"] = refund * S.coef(i, P["assets"][i], "일반", T - 1)
    single[i] = row
out["single"] = single
G_irp = 0.7 * out["gross"]["C"] + 0.3 * out["gross"]["D"]
out["single_irp"] = dict(G=1000 * G_irp, pen_55=1000 * G_irp - 0.055 * (1000 * G_irp - 400),
                         pen_165=1000 * G_irp - 0.165 * (1000 * G_irp - 400))

# ---- M1: 추가 부담 ----
out["burden"] = [dict(F0=F0, I=I, over=R.over(I, F0), T=R.T_add(I, F0), H=R.H_add(I, F0))
                 for F0, I in [(1500, 300), (1500, 500), (1500, 600), (1500, 1000), (0, 600), (1900, 600), (1500, 400)]]

# ---- M3: 2계좌 손계산 예제와 4계좌 LP ----
m = P["mini"]
r = S.solve_lp(P, m["W"], m["M"])
out["mini"] = dict(lp=r, same=S.evaluate(P, m["W"], S.rule_same(m["W"], m["M"])),
                   bond=S.evaluate(P, m["W"], S.rule_priority(m["W"], m["M"], "D")),
                   coef={a: {i: S.coef(i, P["assets"][i], a, T) for i in m["M"]} for a in m["W"]})
h = P["hold"]; W, M = h["W"], h["M"]
lp = S.solve_lp(P, W, M)
rules = {"same": S.rule_same(W, M), "bond": S.rule_priority(W, M, "D"), "foreign": S.rule_priority(W, M, "C")}
pert = {}
for a in W:
    W2 = dict(W); W2[a] += 1
    pert[a] = S.solve_lp(P, W2, {i: M[i] + lp["w"][i] for i in M})["obj"] - lp["obj"]
lp["v_irp_cap"] = lp["v"]["IRP"] + R.IRP_RISK * lp["eta"]["irp"]
lp80 = S.solve_lp(P, W, M, irp_cap=0.8)
out["lp"] = dict(lp=lp, rules={k: dict(x=x, val=S.evaluate(P, W, x)) for k, x in rules.items()}, pert=pert,
                 lp80=lp80, tau={str(tp): S.solve_lp(P, W, M, tau_p=tp) for tp in (0.033, 0.165)},
                 coef={a: {i: (S.gross(P["assets"][i]["g"], P["assets"][i]["d"], T) if a == "ISA" else S.coef(i, P["assets"][i], a, T)) for i in M} for a in W})

# ---- M4: 공동 QP ----
qp = {}
for g in (1, 4, 10):
    for cap in (0.7, 0.8):
        qp[f"{g}_{cap}"] = S.solve_qp(P, W, ["A", "C", "D"], g, irp_cap=cap)
out["qp"] = qp
out["Sigma10"] = S.cov_matrix(P, ["A", "C", "D"], T).tolist()

# ---- M5: 10년 엔진 ----
STRATS = {"S1": dict(label="일반계좌만"),
          "S2": dict(label="일반 + ISA", isa=2000, isa_years=5),
          "S3": dict(label="일반 + 연금", ps=600, irp=300, pen_years=10),
          "S4": dict(label="전체 계좌", isa=2000, isa_years=5, ps=600, irp=300, pen_years=5)}
sim = {}
for k, st in STRATS.items():
    r = E.simulate(P, st)
    assert abs(r["conserve"]) < 1e-6
    sim[k] = dict(label=st["label"], **{kk: vv for kk, vv in r.items()})
out["sim"] = sim
grid = []
for n in range(0, 6):
    st = dict(isa=2000, isa_years=5, ps=600, irp=300, pen_years=n)
    r = E.simulate(P, st)
    grid.append(dict(pen_years=n, A=r["A"], B=r["B"], B3=r["B3"], approx=r["approx"]))
out["grid"] = grid
# 매도 분산: S1에서 마지막 해 차익 실현을 미리 나눠 하는 효과를 한 줄로 보여 주기 위한 수치
r1 = sim["S1"]
out["final_sale"] = dict(I10=r1["rows"][-1]["I"], g_final=r1["g_final"], T_fin=r1["T_fin"], H_fin=r1["H_fin"],
                         T_if_under=R.TAU * r1["g_final"])

# ---- M6: 검증 사례 ----
val = []
for tot in (1900, 2000, 2100):
    I = tot - P["F0"]
    val.append(dict(name=f"총 금융소득 {tot:,}", I=I, F0=P["F0"], over=R.over(I, P["F0"]), T=R.T_add(I, P["F0"]), H=R.H_add(I, P["F0"])))
for F0 in (0, 1500, 1900):
    val.append(dict(name=f"기존 금융소득 {F0:,}", I=600, F0=F0, over=R.over(600, F0), T=R.T_add(600, F0), H=R.H_add(600, F0)))
out["valid"] = val
Pz = dict(P); Pz["assets"] = {k: dict(v) for k, v in P["assets"].items()}
Pz["stock_cap"] = 1.0   # 검증 전용: 위험제약을 끄고 세금 규칙만 본다
Pz["assets"]["A"]["d"] = 0.0; Pz["assets"]["B"] = dict(g=0.06, d=0.0, vol=0.16)
rz = E.simulate(Pz, dict(alloc={"A": 0.5, "B": 0.5}), rebalance=False)
out["valid_nodist"] = dict(T=rz["T_sum"], A=rz["A"], expect=7500 * 1.05 ** 10 + 7500 * 1.06 ** 10)
Pg = dict(P); Pg["assets"] = {k: dict(v) for k, v in P["assets"].items()}
Pg["stock_cap"] = 1.0
Pg["assets"]["C"] = dict(g=0.0, d=0.06, vol=0.18)
rg = E.simulate(Pg, dict(alloc={"C": 1.0}), rebalance=False)
out["valid_nogain"] = dict(g_final=rg["g_final"], basis=rg["basis"]["C"], val=rg["val"]["일반"]["C"])
out["conserve"] = {k: sim[k]["conserve"] for k in sim}


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return float(o)
    return o


json.dump(clean(out), open("../results/results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved")
