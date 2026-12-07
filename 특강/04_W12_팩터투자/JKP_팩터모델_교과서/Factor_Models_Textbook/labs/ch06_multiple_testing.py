import numpy as np, pandas as pd
from scipy.stats import norm
from qdl.facade import QDL
q = QDL()

def load(country):
    fac = q.load_factors(country=country, dataset="factor", weighting="vw")
    fac = fac.dropna(axis=1, thresh=int(0.8 * len(fac)))
    mkt = q.load_factor_dataset(country=country, dataset="mkt", weighting="vw")
    col = [c for c in mkt.columns if "mkt" in c.lower() and pd.api.types.is_numeric_dtype(mkt[c])]  # 예: mkt_vw_exc
    date_col = "eom" if "eom" in mkt.columns else "date"
    m = pd.to_numeric(mkt.set_index(pd.to_datetime(mkt[date_col]))[col[0]], errors="coerce") if col else None
    return fac, m

def capm_t(fac, m):
    """팩터별 CAPM 알파의 t값 (시장 자료가 없으면 평균수익률의 t값)"""
    out = {}
    for c in fac.columns:
        y = fac[c].dropna()
        if m is not None:
            x = m.reindex(y.index)
            ok = x.notna(); y, x = y[ok], x[ok]
            X = np.column_stack([np.ones(len(y)), x.values.astype(float)])
            b, *_ = np.linalg.lstsq(X, y.values, rcond=None)
            e = y.values - X @ b
            se = np.sqrt(e.var(ddof=2) * np.linalg.inv(X.T @ X)[0, 0])
            out[c] = b[0] / se
        else:
            out[c] = y.mean() / (y.std() / np.sqrt(len(y)))
    return pd.Series(out)

def mt_reject(t, alpha=0.05):
    """Bonferroni, Holm, BH, BHY 기각 여부 (양측검정)"""
    p = 2 * (1 - norm.cdf(np.abs(t.values))); M = len(p); o = np.argsort(p); ps = p[o]
    k = np.arange(1, M + 1); c = (1 / k).sum()
    res = {"t>1.96": np.abs(t.values) > 1.96, "t>3.0": np.abs(t.values) > 3.0,
           "Bonferroni": p < alpha / M}
    holm = np.zeros(M, bool)
    for j, i in enumerate(o):
        if p[i] <= alpha / (M - j): holm[i] = True
        else: break
    res["Holm"] = holm
    for name, crit in [("BH", k / M * alpha), ("BHY", k / (M * c) * alpha)]:
        r = np.zeros(M, bool); passed = np.where(ps <= crit)[0]
        if len(passed): r[o[:passed.max() + 1]] = True
        res[name] = r
    return pd.DataFrame(res, index=t.index)

results = {}
for country in ["usa", "kor"]:
    try:
        fac, m = load(country)
    except FileNotFoundError:
        print(country, "자료 없음"); continue
    t = capm_t(fac, m)
    rej = mt_reject(t)
    results[country] = t
    print(f"\n[{country}] 팩터 {len(t)}개, 방향이 맞는(t>0) 비율 {np.mean(t > 0):.2f}")
    print((rej & (t.values[:, None] > 0)).mean().round(3).to_string())

if len(results) == 2:
    both = pd.concat(results, axis=1).dropna()
    print("\n두 나라 t값 상관:", round(both.corr().iloc[0, 1], 3),
          " 미국에서 유의(t>1.96)한 팩터가 한국에서도 양수인 비율:",
          round((both.loc[both["usa"] > 1.96, "kor"] > 0).mean(), 3))
