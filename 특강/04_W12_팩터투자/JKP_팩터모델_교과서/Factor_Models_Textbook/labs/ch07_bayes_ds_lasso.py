import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from sklearn.linear_model import LassoCV
from qdl.facade import QDL
q = QDL()

country = "usa"                                            # "kor"로 바꿔 한국 자료 실습
fac = q.load_factors(country=country, dataset="factor", weighting="vw")
fac = fac.dropna(axis=1, thresh=int(0.8 * len(fac))).dropna()
mkt = q.load_factor_dataset(country=country, dataset="mkt", weighting="vw")
col = [c for c in mkt.columns if "mkt" in c.lower() and pd.api.types.is_numeric_dtype(mkt[c])][0]
dcol = "eom" if "eom" in mkt.columns else "date"
m = pd.to_numeric(mkt.set_index(pd.to_datetime(mkt[dcol]))[col]).reindex(fac.index)
ok = m.notna(); fac, m = fac[ok], m[ok]

# ---------- A. CAPM 알파와 표준오차 ----------
X = sm.add_constant(m.values)
alpha, se = {}, {}
for c in fac.columns:
    r = sm.OLS(fac[c].values, X).fit()
    alpha[c], se[c] = r.params[0], r.bse[0]
a_hat, s = pd.Series(alpha), pd.Series(se)

# ---------- B. 상관 기반 군집으로 13개 테마 만들기 ----------
corr = fac.corr().values
dist = squareform(np.clip(1 - corr, 0, None), checks=False)
theme = pd.Series(fcluster(linkage(dist, "average"), 13, criterion="maxclust"), index=fac.columns)

# ---------- C. 계층 경험적 베이즈 수축 (모멘트 근사) ----------
mu = a_hat.mean()
tau2_w = max(a_hat.groupby(theme).var().mean() - (s ** 2).mean(), 1e-12)   # 테마 안 분산
g = a_hat.groupby(theme)
theme_mean = g.mean()
v_c = (tau2_w + (s ** 2).groupby(theme).mean()) / g.size()                  # 테마 평균의 표본분산
tau2_c = max(theme_mean.var() - v_c.mean(), 1e-12)                         # 테마 사이 분산
k_c = tau2_c / (tau2_c + v_c)
m_c = k_c * theme_mean + (1 - k_c) * mu                                     # 수축된 테마 평균
k_i = tau2_w / (tau2_w + s ** 2)
post = k_i * a_hat + (1 - k_i) * m_c.reindex(theme.values).values           # 사후평균
post_sd = np.sqrt(k_i * s ** 2)

res = pd.DataFrame({"alpha_ols": a_hat, "t_ols": a_hat / s, "alpha_post": post,
                    "z_post": post / post_sd, "theme": theme})
print(f"[{country}] 팩터 {len(res)}개")
print("OLS 재현율 (t > 1.96):     ", round((res.t_ols > 1.96).mean(), 3))
print("사후 재현율 (z > 1.96):    ", round((res.z_post > 1.96).mean(), 3))
print("수축 계수 평균 (k_i):      ", round(k_i.mean(), 3))
print(res.groupby("theme")[["alpha_ols", "alpha_post"]].mean().mul(100).round(2))  # 월 %

# ---------- D. Feng–Giglio–Xiu 이중 선택 LASSO ----------
test = fac                                      # 시험자산: 모든 팩터 포트폴리오
Er = test.mean().values
cov = test.apply(lambda col: fac.apply(lambda f: np.cov(col, f)[0, 1]))   # 팩터 x 시험자산 공분산

def ds_lasso(g_name):
    h_names = [c for c in fac.columns if c != g_name]
    Cg = cov.loc[g_name].values
    Ch = cov.loc[h_names].values.T
    Chs = (Ch - Ch.mean(0)) / Ch.std(0)
    I1 = np.flatnonzero(LassoCV(cv=5, max_iter=5000).fit(Chs, Er).coef_)
    I2 = np.flatnonzero(LassoCV(cv=5, max_iter=5000).fit(Chs, Cg).coef_)
    I = np.union1d(I1, I2)
    Xf = sm.add_constant(np.column_stack([Cg, Ch[:, I]]) if len(I) else Cg[:, None])
    r = sm.OLS(Er, Xf).fit(cov_type="HC1")
    return r.params[1], r.tvalues[1], len(I1), len(I2)

for g_name in [c for c in ["be_me", "ret_12_1", "ope_be", "at_gr1"] if c in fac.columns]:
    lam, t, n1, n2 = ds_lasso(g_name)
    print(f"{g_name:10s} λ_g = {lam: .4f}, t = {t: .2f}  (선택된 통제 팩터: 1단계 {n1}, 2단계 {n2})")
