import numpy as np, pandas as pd
from qdl.facade import QDL
q = QDL()

# ---------- A. JKP 한국 팩터수익률의 PCA ----------
fac = q.load_factors(country="kor", dataset="factor", weighting="vw")
fac = fac.dropna(axis=1, thresh=int(0.9 * len(fac))).dropna()      # 결측 많은 팩터 제외
X = (fac - fac.mean()).values
eigval, eigvec = np.linalg.eigh(np.cov(X.T))
eigval, eigvec = eigval[::-1], eigvec[:, ::-1]
share = eigval / eigval.sum()
print("팩터 수", X.shape[1], "기간", fac.index.min().date(), "~", fac.index.max().date())
print("설명분산 상위 5:", np.round(share[:5], 3), " 누적:", np.round(share[:5].cumsum(), 3))

# 고유값 비율 (Ahn–Horenstein)과 K별 공분산 재구성 오차
kmax = min(10, len(eigval) - 1)
er = eigval[:kmax] / eigval[1:kmax + 1]
print("고유값 비율 최대 k =", int(np.argmax(er)) + 1)
S = np.cov(X.T)
for K in [1, 2, 3, 5]:
    V = eigvec[:, :K]
    S_K = V @ np.diag(eigval[:K]) @ V.T + np.diag(np.diag(S - V @ np.diag(eigval[:K]) @ V.T))
    print(f"K={K}: 공분산 재구성 상대오차 {np.linalg.norm(S - S_K) / np.linalg.norm(S):.3f}")

# 적재값 안정성: 전반부와 후반부 PC1의 코사인 유사도
h = len(X) // 2
v1 = np.linalg.eigh(np.cov(X[:h].T))[1][:, -1]
v2 = np.linalg.eigh(np.cov(X[h:].T))[1][:, -1]
print("PC1 적재값 안정성(|cos|):", round(abs(v1 @ v2), 3))

# ---------- B. 한국 종목 IPCA ----------
cols = ["me", "be_me", "ret_12_1", "ivol_capm_252d", "ret_exc_lead1m",
        "common", "exch_main", "obs_main", "primary_sec"]
raw = q.load_char_dataset(country="kor", vintage="2020-", columns=cols, strict=False)
for c in ["common", "exch_main", "obs_main", "primary_sec"]:
    if c in raw:
        raw = raw[raw[c] == 1]
chars = ["me", "be_me", "ret_12_1", "ivol_capm_252d"]
raw = raw.dropna(subset=chars + ["ret_exc_lead1m"])
# 특성을 월별 순위로 바꿔 [-0.5, 0.5]로 정규화 (Kelly–Pruitt–Su 방식)
raw[chars] = raw.groupby("eom")[chars].rank(pct=True) - 0.5

R_list, Z_list, dates = [], [], []
for d, g in raw.groupby("eom"):
    Z_list.append(np.column_stack([np.ones(len(g)), g[chars].values]))
    R_list.append(g["ret_exc_lead1m"].values)
    dates.append(d)

def ipca(R_list, Z_list, K, iters=200, tol=1e-8):
    L = Z_list[0].shape[1]
    Xm = np.column_stack([Z.T @ r / len(r) for r, Z in zip(R_list, Z_list)])  # 관리 포트폴리오
    G = np.linalg.svd(Xm, full_matrices=False)[0][:, :K]                   # 초기값
    for _ in range(iters):
        F = np.column_stack([np.linalg.solve(G.T @ Z.T @ Z @ G, G.T @ Z.T @ r)
                             for r, Z in zip(R_list, Z_list)])
        A = sum(np.kron(Z.T @ Z, np.outer(f, f)) for Z, f in zip(Z_list, F.T))
        b = sum(np.kron(Z.T @ r, f) for r, Z, f in zip(R_list, Z_list, F.T))
        G_new = np.linalg.qr(np.linalg.solve(A, b).reshape(L, K))[0]         # 정규화 Γ'Γ = I
        done = np.abs(G_new @ G_new.T - G @ G.T).max() < tol
        G = G_new
        if done:
            break
    F = np.column_stack([np.linalg.solve(G.T @ Z.T @ Z @ G, G.T @ Z.T @ r)
                         for r, Z in zip(R_list, Z_list)])
    return G, F

for K in [1, 2, 3]:
    G, F = ipca(R_list, Z_list, K)
    sse = sum(((r - Z @ G @ f) ** 2).sum() for r, Z, f in zip(R_list, Z_list, F.T))
    sst = sum((r ** 2).sum() for r in R_list)
    print(f"IPCA K={K}: total R2 = {1 - sse / sst:.3f}")

G, F = ipca(R_list, Z_list, 3)
print(pd.DataFrame(G, index=["const"] + chars, columns=["F1", "F2", "F3"]).round(2))
