import io, zipfile, requests
import pandas as pd, yfinance as yf, statsmodels.api as sm
from statsmodels.regression.rolling import RollingOLS

FF_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{}_CSV.zip"

def french_monthly(name):
    """French 라이브러리 CSV의 첫 번째 월간 표를 읽어 소수 단위로 반환"""
    raw = requests.get(FF_URL.format(name), timeout=60).content
    zf = zipfile.ZipFile(io.BytesIO(raw))
    lines = zf.read(zf.namelist()[0]).decode("latin-1").splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(","))  # 헤더 줄
    cols = [c.strip() for c in lines[start].split(",")[1:]]
    rows = []
    for l in lines[start + 1:]:
        key = l.split(",")[0].strip()
        if not (key.isdigit() and len(key) == 6):      # 월간 표가 끝나면 중단
            break
        rows.append([key] + [float(v) for v in l.split(",")[1:]])
    df = pd.DataFrame(rows, columns=["ym"] + cols)
    df.index = pd.PeriodIndex(pd.to_datetime(df.pop("ym"), format="%Y%m"), freq="M")
    return df.replace([-99.99, -999], float("nan")) / 100

# 1) 팩터: FF3 (5요인은 "F-F_Research_Data_5_Factors_2x3")
ff = french_monthly("F-F_Research_Data_Factors").loc["2010-01":]

# 2) 펀드 월간 수익률
px = yf.download("VBR", start="2009-12-01", interval="1mo",
                 auto_adjust=True)["Close"].squeeze()
ret = px.pct_change().dropna()
ret.index = ret.index.to_period("M")

# 3) 정렬 후 회귀 (Newey-West, 시차 6)
df = pd.concat([ret.rename("R"), ff], axis=1, join="inner")
y = df["R"] - df["RF"]
X = sm.add_constant(df[["Mkt-RF", "SMB", "HML"]])
res = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
print(res.summary())

# 4) 성과귀속: 연율화한 평균 기여
contrib = (X * res.params).mean() * 12
print(contrib, y.mean() * 12)

# 5) 36개월 rolling beta
roll = RollingOLS(y, X, window=36).fit()
roll.params[["Mkt-RF", "SMB", "HML"]].plot()
