"""계산 규칙집 (김교수 과제의 단순화 규칙, 기준일 2026-12-01). 금액 단위는 만 원."""
TAU = 0.154            # R2 일반계좌 이자·분배금, C·D 실현차익
TAU_ISA = 0.099        # R3 ISA 비과세 한도 초과분
ISA_EXEMPT = 200       # R3 ISA 비과세 한도
ISA_YEAR, ISA_TOTAL = 2000, 10000   # R3 납입한도
PEN_YEAR = 1800        # R4 연금저축+IRP 합산 납입한도
DED_PS, DED_ALL = 600, 900          # R4 세액공제 대상 한도
KAPPA = 0.132          # R4 세액공제율
IRP_RISK = 0.70        # R5 IRP 위험자산 한도
TAU_LUMP = 0.165       # R6 연금 외 수령
THRESH = 2000          # R7 금융소득 기준금액
ADD_TAX, ADD_HEALTH = 0.11, 0.081348  # R7 종합과세 가산율(실습 가정), 건강·장기요양 보험료율
DISC, PAY_YEARS = 0.03, 20          # R8 평가 B: 할인율, 분할수령 기간

# 자산 유형: dom = 국내주식형(매매차익 비과세), div = 팔 때 차익 전액 배당소득, dep = 예금
TYPE = {"A": "dom", "B": "dom", "C": "div", "D": "div", "E": "dep"}
RISK = ("A", "B", "C")
ACC = ("일반", "ISA", "연금저축", "IRP")
SHARE = {"일반": 1.0, "ISA": 1.0}   # 세후 지분: 연금계좌는 1 - tau_p (함수에서 채운다)


def over(I, F0):
    """기존 금융소득 F0만 있을 때보다 늘어난 2,000만 원 초과분."""
    return max(0.0, F0 + I - THRESH) - max(0.0, F0 - THRESH)


def T_add(I, F0):
    """추가 소득세."""
    return TAU * I + ADD_TAX * over(I, F0)


def H_add(I, F0):
    """추가 건강보험료와 장기요양보험료."""
    return ADD_HEALTH * over(I, F0)


def annuity_rate(age):
    return 0.055 if age < 70 else (0.044 if age < 80 else 0.033)
