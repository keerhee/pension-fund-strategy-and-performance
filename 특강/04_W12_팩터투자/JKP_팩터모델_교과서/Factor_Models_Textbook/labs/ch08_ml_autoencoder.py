import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, ElasticNetCV
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.inspection import permutation_importance
from qdl.facade import QDL
q = QDL()

# ---------- 1. 자료: 특성 순위 정규화, 다음 달 초과수익률 ----------
want = ["me", "be_me", "ret_12_1", "ret_1_0", "ivol_capm_252d", "beta_60m", "ope_be", "at_gr1"]
raw = q.load_char_dataset(country="kor", vintage="2020-",
                          columns=want + ["ret_exc_lead1m", "common", "exch_main", "obs_main", "primary_sec"],
                          strict=False)
for c in ["common", "exch_main", "obs_main", "primary_sec"]:
    if c in raw:
        raw = raw[raw[c] == 1]
chars = [c for c in want if c in raw.columns]
raw = raw.dropna(subset=["ret_exc_lead1m"])
raw[chars] = raw.groupby("eom")[chars].rank(pct=True) - 0.5      # [-0.5, 0.5]
raw[chars] = raw[chars].fillna(0.0)                                 # 결측 = 중앙값
raw = raw.sort_values("eom")

# ---------- 2. 시간순 분할: 훈련 / 검증 / 평가 ----------
months = raw["eom"].unique()
n = len(months)
tr_m, va_m, te_m = months[: int(n * .5)], months[int(n * .5): int(n * .75)], months[int(n * .75):]
part = lambda m: raw[raw["eom"].isin(m)]
tr, va, te = part(tr_m), part(va_m), part(te_m)

def r2_oos(y, p):                  # 평균을 빼지 않는 표본 외 R² (Gu–Kelly–Xiu 정의)
    return 1 - ((y - p) ** 2).sum() / (y ** 2).sum()

def long_short(df, p):             # 월별 상위 10% 매수, 하위 10% 매도 (동일가중)
    d = df.assign(p=p)
    ls = d.groupby("eom").apply(lambda g: g.loc[g.p >= g.p.quantile(.9), "ret_exc_lead1m"].mean()
                                        - g.loc[g.p <= g.p.quantile(.1), "ret_exc_lead1m"].mean())
    return ls.mean() / ls.std() * np.sqrt(12)

models = {
    "OLS": LinearRegression(),
    "ElasticNet": ElasticNetCV(l1_ratio=[.1, .5, .9], cv=3),
    "RandomForest": RandomForestRegressor(n_estimators=200, max_depth=6, min_samples_leaf=100, n_jobs=-1, random_state=0),
    "GBRT": HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=300, min_samples_leaf=100,
                                          validation_fraction=None, random_state=0),
    "NN(32,16)": MLPRegressor(hidden_layer_sizes=(32, 16), alpha=1e-3, early_stopping=True, random_state=0),
}
X_fit = pd.concat([tr, va])[chars].values; y_fit = pd.concat([tr, va])["ret_exc_lead1m"].values
rows = []
for name, m in models.items():
    m.fit(X_fit, y_fit)
    p = m.predict(te[chars].values)
    rows.append({"model": name, "R2_oos(%)": 100 * r2_oos(te["ret_exc_lead1m"].values, p),
                 "LS_Sharpe": long_short(te, p)})
print(pd.DataFrame(rows).round(3).to_string(index=False))

# ---------- 3. 무엇이 예측을 움직이는가: 순열 중요도 ----------
imp = permutation_importance(models["GBRT"], te[chars].values, te["ret_exc_lead1m"].values,
                             n_repeats=5, random_state=0, scoring="r2")
print(pd.Series(imp.importances_mean, index=chars).sort_values(ascending=False).round(5))

# ---------- 4. 조건부 오토인코더 (numpy 구현, K개 잠재팩터) ----------
def cae(df, months_fit, months_val, K=3, H=16, lr=0.01, epochs=300, lam=1e-4, seed=0):
    rng = np.random.default_rng(seed); L = len(chars)
    P = {"W1": rng.normal(0, .3, (L, H)), "b1": np.zeros(H), "W2": rng.normal(0, .3, (H, K)),
         "W3": rng.normal(0, .3, (L, K))}
    mom = {k: np.zeros_like(v) for k, v in P.items()}; vel = {k: np.zeros_like(v) for k, v in P.items()}
    data = {m: (g[chars].values, g["ret_exc_lead1m"].values) for m, g in df.groupby("eom")}
    def forward(Z, r, P):
        Hh = Z @ P["W1"] + P["b1"]; A = np.maximum(Hh, 0); B = A @ P["W2"]     # 베타 네트워크 (비선형)
        x = Z.T @ r / len(r); f = P["W3"].T @ x                                 # 팩터 네트워크 (관리 포트폴리오)
        return Hh, A, B, x, f
    def loss(ms, P):
        s = t = 0.0
        for m in ms:
            Z, r = data[m]; *_, B, x, f = forward(Z, r, P); s += ((r - B @ f) ** 2).sum(); t += (r ** 2).sum()
        return 1 - s / t
    best, best_P = -np.inf, None
    for ep in range(epochs):
        G = {k: np.zeros_like(v) for k, v in P.items()}
        for m in months_fit:
            Z, r = data[m]; Hh, A, B, x, f = forward(Z, r, P)
            e = (B @ f - r) / len(r)
            dB = np.outer(e, f); df_ = B.T @ e
            G["W2"] += A.T @ dB; dA = dB @ P["W2"].T; dH = dA * (Hh > 0)
            G["W1"] += Z.T @ dH; G["b1"] += dH.sum(0); G["W3"] += np.outer(x, df_)
        for k in P:                                                             # Adam
            g = G[k] / len(months_fit) + lam * P[k]
            mom[k] = .9 * mom[k] + .1 * g; vel[k] = .999 * vel[k] + .001 * g ** 2
            P[k] -= lr * (mom[k] / (1 - .9 ** (ep + 1))) / (np.sqrt(vel[k] / (1 - .999 ** (ep + 1))) + 1e-8)
        if ep % 10 == 0:
            v = loss(months_val, P)
            if v > best: best, best_P = v, {k: w.copy() for k, w in P.items()}
    return best_P, lambda ms: loss(ms, best_P)

for K in [1, 3, 5]:
    P, total_r2 = cae(raw, tr_m, va_m, K=K)
    print(f"CAE K={K}: 평가 구간 total R² = {100 * total_r2(te_m):.2f}%")
