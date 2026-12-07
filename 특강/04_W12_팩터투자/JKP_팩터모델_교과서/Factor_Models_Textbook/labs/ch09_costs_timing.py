import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from qdl.facade import QDL
q = QDL()

# ---------- A. 신호별 회전율, 거래비용, 밴드(buy/hold spread) ----------
cols = ["me", "be_me", "ret_12_1", "ret_1_0", "ret_exc_lead1m", "common", "exch_main", "obs_main", "primary_sec"]
raw = q.load_char_dataset(country="kor", vintage="2020-", columns=cols, strict=False)
for c in ["common", "exch_main", "obs_main", "primary_sec"]:
    if c in raw:
        raw = raw[raw[c] == 1]
raw = raw.dropna(subset=["me", "ret_exc_lead1m"]).sort_values("eom")
signals = [s for s in ["be_me", "ret_12_1", "ret_1_0"] if s in raw.columns]
COST = 0.003                                         # 거래금액 1원당 비용 (편도 30bp)

def backtest(sig, enter=0.3, exit_=0.3):
    """상위 enter 매수·하위 enter 매도 (시가총액 가중). 이미 보유한 종목은 exit_ 안에 있으면 유지."""
    wL, wS = pd.Series(dtype=float), pd.Series(dtype=float)
    out = []
    for d, g in raw.dropna(subset=[sig]).groupby("eom"):
        g = g.set_index("id"); rk = g[sig].rank(pct=True)
        L = (rk >= 1 - enter) | (rk.index.isin(wL.index) & (rk >= 1 - exit_))
        S = (rk <= enter) | (rk.index.isin(wS.index) & (rk <= exit_))
        nL = g.loc[L, "me"] / g.loc[L, "me"].sum(); nS = g.loc[S, "me"] / g.loc[S, "me"].sum()
        traded = (nL.sub(wL, fill_value=0).abs().sum() + nS.sub(wS, fill_value=0).abs().sum())
        ret = (nL * g.loc[nL.index, "ret_exc_lead1m"]).sum() - (nS * g.loc[nS.index, "ret_exc_lead1m"]).sum()
        out.append({"eom": d, "gross": ret, "traded": traded})
        wL, wS = nL, nS
    df = pd.DataFrame(out).iloc[1:]                    # 첫 달은 포지션 구축이므로 제외
    gross = df["gross"].mean() * 12; cost = COST * df["traded"].mean() * 12
    return {"signal": sig, "band": f"{int(enter*100)}/{int(exit_*100)}",
            "turnover(월, 한쪽)": df["traded"].mean() / 4, "총수익(연)": gross,
            "비용(연)": cost, "순수익(연)": gross - cost,
            "순 Sharpe": (df["gross"] - COST * df["traded"]).mean() / (df["gross"] - COST * df["traded"]).std() * np.sqrt(12)}

rows = [backtest(s, 0.3, ex) for s in signals for ex in [0.3, 0.4, 0.5]]
print(pd.DataFrame(rows).round(4).to_string(index=False))

# ---------- B. 팩터 타이밍: 변동성 관리와 팩터 모멘텀 ----------
fac = q.load_factors(country="kor", dataset="factor", weighting="vw")
fac = fac.dropna(axis=1, thresh=int(0.9 * len(fac))).dropna()
sr = lambda x: x.mean() / x.std() * np.sqrt(12)

# (1) 변동성 관리: 직전 6개월 실현분산의 역수로 노출 조절, 전체 변동성은 원 팩터와 맞춤
var6 = fac.pow(2).rolling(6).mean().shift(1)
managed = (fac / var6)
managed = managed * (fac.std() / managed.std())
common = managed.dropna().index
print("\n변동성 관리 전후 Sharpe 중앙값:",
      round(fac.loc[common].apply(sr).median(), 3), "→", round(managed.loc[common].apply(sr).median(), 3))
print("변동성 관리로 Sharpe가 오른 팩터 비율:",
      round((managed.loc[common].apply(sr) > fac.loc[common].apply(sr)).mean(), 3))

# (2) 팩터 모멘텀: 직전 12개월 수익률이 양수인 팩터 매수, 음수인 팩터 매도 (동일가중)
past = fac.rolling(12).sum().shift(1)
sign = np.sign(past)
fm = (sign * fac).mean(axis=1).dropna()
ew = fac.mean(axis=1).loc[fm.index]
half = len(fm) // 2
print(f"동일가중 전체 팩터 Sharpe: 전반 {sr(ew.iloc[:half]):.2f}, 후반 {sr(ew.iloc[half:]):.2f}")
print(f"팩터 모멘텀      Sharpe: 전반 {sr(fm.iloc[:half]):.2f}, 후반 {sr(fm.iloc[half:]):.2f}")
