import numpy as np, pandas as pd
from qdl.facade import QDL
q = QDL()
fac = q.load_factors(country="kor", dataset="factor", weighting="vw")
fac = fac.dropna(axis=1, thresh=int(0.9 * len(fac))).dropna()
X = fac.values
Tn, N = X.shape
Ks = [1, 2, 3, 5, 8, 10, 15]
est, step = 120, 12                                  # 추정 창 120개월, 평가 12개월씩 전진
rng = np.random.default_rng(0)
P = rng.normal(0, 1, (200, N)) / np.sqrt(N)          # 평가용 무작위 포트폴리오 200개

def factor_cov(Xw, K):
    Xc = Xw - Xw.mean(0)
    S = Xc.T @ Xc / len(Xc)
    val, vec = np.linalg.eigh(S)
    val, vec = val[::-1][:K], vec[:, ::-1][:, :K]
    SK = vec @ np.diag(val) @ vec.T
    return SK + np.diag(np.clip(np.diag(S - SK), 1e-8, None))

rows = []
for start in range(0, Tn - est - step + 1, step):
    Xw, Xf = X[start:start + est], X[start + est:start + est + step]
    for K in Ks:
        Sh = factor_cov(Xw, K)
        pv_hat = np.einsum("ij,jk,ik->i", P, Sh, P)
        rp = Xf @ P.T                                            # 평가 기간 포트폴리오 수익률
        L_PV = np.mean((pv_hat - (rp ** 2).mean(0)) ** 2)        # 포트폴리오 분산 예측오차
        calib = np.std(rp / np.sqrt(pv_hat))                     # 1에 가까울수록 좋음
        w = np.linalg.solve(Sh, np.ones(N)); w /= w.sum()        # 최소분산 포트폴리오
        rows.append({"start": start, "K": K, "L_PV": L_PV, "calib": calib,
                     "gmv_vol": (Xf @ w).std()})
res = pd.DataFrame(rows)
summary = res.groupby("K")[["L_PV", "calib", "gmv_vol"]].mean()
print(summary.round(6))

# 중첩 검증: 앞쪽 절반의 평가 창으로 K를 고르고, 뒤쪽 절반에서만 성과를 본다
starts = sorted(res["start"].unique())
first, second = starts[:len(starts) // 2], starts[len(starts) // 2:]
K_star = res[res["start"].isin(first)].groupby("K")["L_PV"].mean().idxmin()
naive = res.groupby("K")["L_PV"].mean().idxmin()
print("같은 표본에서 고른 K:", naive, " 중첩 검증으로 고른 K*:", K_star)
print("K* 의 뒤쪽 절반 L_PV:", res[(res["K"] == K_star) & res["start"].isin(second)]["L_PV"].mean().round(6))
