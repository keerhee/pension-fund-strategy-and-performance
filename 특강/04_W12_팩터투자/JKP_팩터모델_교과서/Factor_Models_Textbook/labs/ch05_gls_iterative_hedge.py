import numpy as np, pandas as pd
from qdl.facade import QDL
q = QDL()
cols = ["me", "be_me", "ret_12_1", "ret_exc_lead1m", "common", "exch_main", "obs_main", "primary_sec"]
raw = q.load_char_dataset(country="kor", vintage="2020-", columns=cols, strict=False)
for c in ["common", "exch_main", "obs_main", "primary_sec"]:
    if c in raw:
        raw = raw[raw[c] == 1]
chars = ["me", "be_me", "ret_12_1"]
raw = raw.dropna(subset=chars + ["ret_exc_lead1m"])
raw[chars] = raw.groupby("eom")[chars].rank(pct=True) - 0.5          # 순위 정규화
R = raw.pivot(index="eom", columns="id", values="ret_exc_lead1m")      # 월 x 종목 (t+1 수익률)

L, K_pca, delta = 36, 5, 0.3          # 추정 창(개월), 통계 팩터 수, 대각 수축 강도

def cov_inv(Rwin):
    """최근 L개월 수익률로 '통계 팩터 + 고유분산' 공분산을 만들고 역행렬을 우드버리 공식으로 계산"""
    Xc = Rwin - Rwin.mean(0)
    U, s, Vt = np.linalg.svd(Xc, full_matrices=False)
    B = Vt[:K_pca].T * s[:K_pca] / np.sqrt(len(Xc))                    # 적재값 (N x K)
    resid = Xc - Xc @ Vt[:K_pca].T @ Vt[:K_pca]
    d = (1 - delta) * resid.var(0) + delta * resid.var(0).mean()       # 고유분산 (수축)
    Di = 1 / d
    core = np.linalg.inv(np.eye(K_pca) + (B.T * Di) @ B)
    Sinv = np.diag(Di) - (Di[:, None] * B) @ core @ (B.T * Di)          # (BB' + D)^-1
    S = B @ B.T + np.diag(d)
    return S, Sinv

def hedge(W, X, S, qmax):
    """W의 무보상 위험을 qmax회까지 반복 헤지. 특성 노출 X'W는 유지된다"""
    MX = np.eye(len(X)) - X @ np.linalg.pinv(X)
    out, A, H = [W], np.zeros((len(X), 0)), W
    for _ in range(qmax):
        A = np.column_stack([A, MX @ S @ H])
        H = W - A @ np.linalg.lstsq(A.T @ S @ A, A.T @ S @ W, rcond=None)[0]
        out.append(H)
    return out

rows = []
dates = R.index
for i in range(L, len(dates) - 1):
    t = dates[i]
    g = raw[raw["eom"] == t].set_index("id")
    hist = R.loc[dates[i - L]:dates[i - 1]]                             # t 이전 L개월 (t+1 수익률 미사용)
    ids = g.index.intersection(hist.columns[hist.notna().all()])
    if len(ids) < 50:
        continue
    X = np.column_stack([np.ones(len(ids)), g.loc[ids, chars].values])
    r_next = g.loc[ids, "ret_exc_lead1m"].values
    S, Sinv = cov_inv(hist[ids].values)
    W_ols = X @ np.linalg.inv(X.T @ X)                                  # OLS 특성 팩터 가중치
    W_gls = Sinv @ X @ np.linalg.inv(X.T @ Sinv @ X)                    # GLS 특성 팩터 가중치
    Hs = hedge(W_ols, X, S, 2)
    rec = {"date": t}
    for name, Wm in [("OLS", W_ols), ("H1", Hs[1]), ("H2", Hs[2]), ("GLS", W_gls)]:
        f = Wm.T @ r_next
        for k, c in enumerate(["mkt"] + chars):
            rec[f"{name}_{c}"] = f[k]
    rows.append(rec)
F = pd.DataFrame(rows).set_index("date")

def max_sr2(Fs):
    m, C = Fs.mean().values, Fs.cov().values
    return float(m @ np.linalg.solve(C, m))

half = len(F) // 2
print("방법   표본내 최대 SR^2   표본외 SR^2(전반부 가중치 → 후반부)")
for name in ["OLS", "H1", "H2", "GLS"]:
    Fs = F[[c for c in F.columns if c.startswith(name + "_")]]
    m1, C1 = Fs.iloc[:half].mean().values, Fs.iloc[:half].cov().values
    w = np.linalg.solve(C1, m1)                                         # 전반부 접점 가중치
    p = Fs.iloc[half:].values @ w                                       # 후반부 적용
    print(f"{name:5s}  {max_sr2(Fs):10.4f}  {(p.mean() / p.std())**2:14.4f}")
