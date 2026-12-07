import numpy as np, pandas as pd
from qdl.facade import QDL

q = QDL()
cols = ["me", "be_me", "ret_12_1", "ivol_capm_252d", "ret_exc_lead1m", "gics",
        "common", "exch_main", "obs_main", "primary_sec"]
raw = q.load_char_dataset(country="kor", vintage="2020-", columns=cols, strict=False)

# 1) 기본 필터: 보통주, 주 거래소, 주 관측치, 필수 값 존재
for c in ["common", "exch_main", "obs_main", "primary_sec"]:
    if c in raw:
        raw = raw[raw[c] == 1]
raw = raw.dropna(subset=["me", "ret_exc_lead1m", "gics"])
raw["sector"] = raw["gics"].astype("int64").astype(str).str[:2]   # GICS 2자리 섹터

# 2) descriptor → style exposure: 1·99% winsorize, 시총가중 평균 0, 동일가중 표준편차 1
def zscore(x, w):
    x = x.clip(x.quantile(0.01), x.quantile(0.99))
    z = ((x - np.average(x.dropna(), weights=w[x.notna()])) / x.std()).clip(-3, 3)
    return z.fillna(0.0)                                  # 결측은 중립(0) 노출

def exposures(g):
    w = g["me"]
    return pd.DataFrame({
        "Size":     zscore(np.log(g["me"]), w),
        "Value":    zscore(np.log(g["be_me"].where(g["be_me"] > 0)), w),
        "Momentum": zscore(g["ret_12_1"], w),
        "Vol":      zscore(g["ivol_capm_252d"], w),
    }, index=g.index)

# 3) 한 달의 WLS 횡단면 회귀 (국가 + 섹터 + 스타일, 섹터 시총가중 합 = 0 제약)
def barra_cs(g):
    X_sty = exposures(g)
    D = pd.get_dummies(g["sector"], dtype=float)
    s = (D.mul(g["me"], axis=0).sum() / g["me"].sum()).values       # 섹터 시총 비중
    X = np.column_stack([np.ones(len(g)), D.values, X_sty.values])
    J = D.shape[1]
    C = np.delete(np.eye(X.shape[1]), J, axis=1)                    # 마지막 섹터 제거
    C[J, 1:J] = -s[:J-1] / s[J-1]                                    # 제약으로 복원
    Xr, w = X @ C, np.sqrt(g["me"].values)                           # 가중치: 시총의 제곱근
    b = np.linalg.solve(Xr.T @ (w[:, None] * Xr), Xr.T @ (w * g["ret_exc_lead1m"].values))
    f = C @ b
    names = ["Country"] + [f"S{c}" for c in D.columns] + list(X_sty.columns)
    return pd.Series(f, index=names)

f_hat = raw.groupby("eom").apply(barra_cs)            # 행: 노출 시점 t, 값: t+1 팩터수익률
f_hat.index = f_hat.index + pd.offsets.MonthEnd(1)    # 실현 시점으로 이동
print(f_hat[["Country", "Size", "Value", "Momentum", "Vol"]].describe().round(4))

# 4) JKP 특성 정렬 팩터와 비교 (부호 방향은 JKP 정의를 따름)
jkp = q.load_factors(country="kor", dataset="factor", weighting="vw",
                     factors=["market_equity", "be_me", "ret_12_1", "ivol_capm_252d"], strict=False)
jkp.index = jkp.index + pd.offsets.MonthEnd(0)
both = f_hat[["Size", "Value", "Momentum", "Vol"]].join(jkp, how="inner")
print(both.corr().loc[["Size", "Value", "Momentum", "Vol"],
                      ["market_equity", "be_me", "ret_12_1", "ivol_capm_252d"]].round(2))

# 5) 마지막 달의 포트폴리오 위험분해: 벤치마크(시총가중) 대비 Value 상위 50종목 동일가중
last = raw[raw["eom"] == raw["eom"].max()].copy()
Xs = exposures(last)
Dm = pd.get_dummies(last["sector"], dtype=float).add_prefix("S")
X = pd.concat([pd.Series(1.0, index=last.index, name="Country"), Dm, Xs], axis=1)
Sf = f_hat[X.columns].ewm(halflife=24).cov().iloc[-len(X.columns):]     # EWMA 팩터 공분산
spec = (last["ivol_capm_252d"] ** 2 * 21).fillna(last["ivol_capm_252d"].pow(2).median() * 21)  # 월 고유분산 근사

wb = last["me"] / last["me"].sum()
top = Xs["Value"].nlargest(50).index
wp = pd.Series(0.0, index=last.index); wp[top] = 1 / 50
wa = wp - wb                                                            # 액티브 비중
xa = X.T @ wa                                                           # 액티브 노출
fac_var = float(xa @ Sf.values @ xa)
spec_var = float((wa ** 2 * spec).sum())
te = np.sqrt(fac_var + spec_var)
print("액티브 노출:\n", xa[["Size", "Value", "Momentum", "Vol"]].round(2))
print(f"추적오차(월) {te:.4f}, 연율 {te*np.sqrt(12):.4f}, 팩터 비중 {fac_var/te**2:.2f}")
contrib = xa * (Sf.values @ xa) / te                                    # 팩터별 기여
print(contrib.sort_values(ascending=False).head(6).round(4))
