import numpy as np, pandas as pd
ids = ["DGS3MO", "DGS1", "DGS2", "DGS5", "DGS7", "DGS10", "DGS30"]
url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}&cosd=1990-01-01&fq=Monthly&fam=avg"
Y = pd.concat([pd.read_csv(url.format(s), index_col=0, parse_dates=True, na_values=".")
               .iloc[:, 0].rename(s) for s in ids], axis=1).dropna()
dY = Y.diff().dropna()                                 # 월별 금리 변화 (%p)
val, vec = np.linalg.eigh(np.cov(dY.T))
val, vec = val[::-1], vec[:, ::-1]
print("설명분산:", np.round(val[:3] / val.sum(), 3))
print(pd.DataFrame(vec[:, :3], index=ids, columns=["PC1", "PC2", "PC3"]).round(2))
