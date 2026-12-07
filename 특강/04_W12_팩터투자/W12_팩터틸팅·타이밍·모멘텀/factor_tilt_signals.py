"""팩터 틸팅 예제 6~9행(네 지표 점수)을 데이터에서 구하는 코드.

    python factor_tilt_signals.py          # 강의 예제 숫자로 계산 과정만 확인(인터넷 불필요)
    python factor_tilt_signals.py --live   # FRED·yfinance로 국면과 상대 강도를 실제 계산
"""
import sys
import numpy as np
import pandas as pd

F = ["가치", "모멘텀", "품질", "저변동성", "규모"]
ETF = {"가치": "VLUE", "모멘텀": "MTUM", "품질": "QUAL", "저변동성": "USMV", "규모": "SIZE"}

# 10쪽 국면별 샤프 비율 순위(Ang 그림 4)
REGIME_RANK = {
    "확장": ["모멘텀", "가치", "품질", "규모", "저변동성"],
    "둔화": ["품질", "모멘텀", "저변동성", "규모", "가치"],
    "수축": ["규모", "품질", "저변동성", "가치", "모멘텀"],
    "회복": ["가치", "규모", "저변동성", "모멘텀", "품질"],
}


def rank_score(x: pd.Series) -> pd.Series:
    """1위 +1, 2위 +0.5, 3위 0, 4위 -0.5, 5위 -1 (값이 클수록 좋은 쪽)."""
    r = x.rank(ascending=False, method="first")
    return 1 - (r - 1) / (len(x) - 1) * 2


def own_history_z(now: float, hist: pd.Series) -> float:
    """현재 값을 자기 과거(예: 최근 10년)의 평균·표준편차와 비교한 z점수."""
    return (now - hist.mean()) / hist.std()


# ① 경제 국면 ------------------------------------------------------------
def regime_from_cfnai(ma3: pd.Series, lag: int = 3) -> str:
    """CFNAI-MA3 수준(-0.70 기준)과 3개월 전 대비 방향으로 네 국면을 정한다."""
    now, before = ma3.iloc[-1], ma3.iloc[-1 - lag]
    risk_high = now < -0.70          # 시카고 연준: -0.70 아래면 침체 가능성이 높다
    rising = now > before            # 성장이 빨라지는가
    if not risk_high:
        return "확장" if rising else "둔화"
    return "회복" if rising else "수축"


def regime_score(regime: str) -> pd.Series:
    order = REGIME_RANK[regime]
    pts = {order[0]: 1, order[1]: 1, order[2]: 0, order[3]: 0, order[4]: -1}
    return pd.Series(pts).reindex(F).astype(float)


# ② 밸류에이션 ------------------------------------------------------------
def valuation_score(cfp: pd.DataFrame, ep: pd.DataFrame) -> pd.Series:
    """cfp·ep: 행=월, 열=팩터. 영업현금흐름 수익률(CF/P)과 1년 예상 이익수익률(E/P).
    수익률이 높을수록 싸다. 자기 과거와 비교해 보정한 뒤 팩터끼리 순위를 매긴다."""
    z = pd.Series({f: (own_history_z(cfp[f].iloc[-1], cfp[f]) +
                       own_history_z(ep[f].iloc[-1], ep[f])) / 2 for f in F})
    return rank_score(z), z


# ③ 상대 강도 ------------------------------------------------------------
def rel_strength_score(px: pd.DataFrame) -> pd.Series:
    """px: 월말 가격(열=팩터). 12개월 수익률로 순위를 매긴다."""
    ret12 = px.iloc[-1] / px.iloc[-13] - 1
    return rank_score(ret12), ret12


# ④ 분산 ------------------------------------------------------------------
def dispersion_score(spread: pd.DataFrame) -> pd.Series:
    """spread: 행=월, 열=팩터. 유니버스 종목을 팩터 특성으로 정렬했을 때
    상위 20% 평균 - 하위 20% 평균(가치 CF/P, 모멘텀 12개월 수익률, 품질 ROE,
    저변동성 1년 변동성, 규모 log 시가총액). 자기 장기 평균 대비 z를 ±1로 자른다."""
    z = pd.Series({f: own_history_z(spread[f].iloc[-1], spread[f]) for f in F})
    return z.clip(-1, 1), z


def demo():
    """강의 슬라이드의 숫자로 6~9행을 재현한다."""
    # 국면: 지금 -0.9, 3개월 전 -1.4 → 침체 가능성 높고 성장 가속 → 회복
    ma3 = pd.Series([-0.2, -0.8, -1.4, -1.3, -1.1, -0.9])
    reg = regime_from_cfnai(ma3)

    # 밸류에이션: 자기 과거 대비 z = 가치 +1.2, 모멘텀 -0.9, 품질 +0.1, 저변동성 -0.4, 규모 +0.6
    zv = pd.Series([1.2, -0.9, 0.1, -0.4, 0.6], index=F)
    val = rank_score(zv)

    # 상대 강도: 12개월 수익률(%)
    r12 = pd.Series([6, 22, 12, 3, 15], index=F, dtype=float)
    rs = rank_score(r12)

    # 분산: 자기 장기 평균 대비 z
    zd = pd.Series([0.5, 0.0, -0.5, -0.5, 0.5], index=F)
    dis = zd.clip(-1, 1)

    s = pd.DataFrame({"국면": regime_score(reg), "밸류에이션": val,
                      "상대강도": rs, "분산": dis})
    print("판정된 국면:", reg)
    print(s)
    return s


def live():
    """국면(FRED)과 상대 강도(yfinance)는 무료 데이터로 바로 계산된다."""
    import yfinance as yf
    ma3 = pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=CFNAIMA3",
                      index_col=0, parse_dates=True).iloc[:, 0].dropna()
    reg = regime_from_cfnai(ma3)
    px = yf.download(list(ETF.values()), start="2013-01-01", interval="1mo",
                     auto_adjust=True, progress=False)["Close"]
    px = px.rename(columns={v: k for k, v in ETF.items()})[F].dropna()
    rs, r12 = rel_strength_score(px)
    print("CFNAI-MA3 최근:", ma3.tail(4).round(2).to_dict())
    print("판정된 국면:", reg)
    print(pd.DataFrame({"국면": regime_score(reg), "12개월 수익률": r12.round(3),
                        "상대강도": rs}))
    print("밸류에이션·분산은 종목 재무 데이터가 필요하다(valuation_score, dispersion_score 참고).")


if __name__ == "__main__":
    live() if "--live" in sys.argv else demo()
