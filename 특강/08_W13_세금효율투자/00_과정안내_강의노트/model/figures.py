"""강의노트 그림. results/results.json의 숫자만 쓴다."""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

for f in fm.findSystemFonts():
    if "NotoSansCJK" in f:
        fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Noto Sans CJK KR", "font.size": 14, "axes.unicode_minus": False,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#1F2937",
                     "axes.labelcolor": "#111827", "xtick.color": "#111827", "ytick.color": "#111827"})
NAVY, BLUE, GREEN, AMBER, RED, INK, GRAY, LIGHT = "#1B2C5E", "#2F6FDE", "#1E8E5A", "#D98A00", "#C8372D", "#111827", "#6B7280", "#E8EDF7"
o = json.load(open("../results/results.json", encoding="utf-8"))
OUT = "../fig/"
ACC = ["일반", "ISA", "연금저축", "IRP"]
NAME = {"A": "A 국내 성장주형", "B": "B 국내 고배당형", "C": "C 해외주식형", "D": "D 채권형"}


def save(fig, name):
    fig.savefig(OUT + name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def box(ax, x, y, w, h, text, fc=LIGHT, ec=NAVY, color=INK, fs=13, weight="bold"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=color, fontsize=fs, fontweight=weight, linespacing=1.35)


# 1 과정 지도
fig, ax = plt.subplots(figsize=(13, 4.4)); ax.set_xlim(0, 14); ax.set_ylim(0, 4.6); ax.axis("off")
mods = [("M0", "세후로\n생각하기"), ("M1", "한국 투자\n과세 지도"), ("M2", "세후계수"), ("M3", "배치 LP와\n한계가치 Z"),
        ("M4", "배분과 배치의\n공동 QP"), ("M5", "10년\n현금흐름 엔진"), ("M6", "검증과\nMVP")]
steps = ["과제의 목표", "과제 1–3절\n규칙과 입력", "실습 1", "실습 2", "실습 3", "실습 4", "검증 사례와\nHTML MVP"]
for k, ((m, t), s) in enumerate(zip(mods, steps)):
    x = 0.15 + k * 1.98
    box(ax, x, 2.55, 1.7, 1.75, f"{m}\n{t}", fc=NAVY, ec=NAVY, color="white", fs=13.5)
    box(ax, x, 0.35, 1.7, 1.25, s, fc="#FFF4DC", ec=AMBER, fs=12.5, weight="normal")
    ax.add_patch(FancyArrowPatch((x + 0.85, 2.5), (x + 0.85, 1.65), arrowstyle="-|>", mutation_scale=16, color=GRAY, lw=1.4))
    if k < 6:
        ax.add_patch(FancyArrowPatch((x + 1.72, 3.42), (x + 1.96, 3.42), arrowstyle="-|>", mutation_scale=16, color=NAVY, lw=1.8))
ax.text(0.15, 4.42, "강의 모듈 (예제 가계로 배운다)", fontsize=12.5, color=NAVY, fontweight="bold")
ax.text(0.15, 0.05, "김교수 과제에서 이어지는 곳 (과제 입력으로 직접 푼다)", fontsize=12.5, color="#8A5A00", fontweight="bold")
save(fig, "fig01_roadmap.png")

# 2 총수익률이 같아도 세후가치는 다르다
fig, ax = plt.subplots(figsize=(9.5, 4.6))
vals = [1000 * o["coef"]["일반"][i] for i in "ABC"]; pre = 1000 * o["gross"]["A"]
bars = ax.bar([NAME[i] + "\n(가격상승 %d%%, 분배 %d%%)" % gd for i, gd in zip("ABC", [(5, 1), (2, 4), (4, 2)])], vals, color=[NAVY, BLUE, GREEN], width=0.55)
ax.axhline(pre, color=RED, lw=1.8, ls="--"); ax.text(2.45, pre + 8, f"세금이 없을 때 {pre:,.0f}", color=RED, ha="right", fontsize=13, fontweight="bold")
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v - 60, f"{v:,.0f}", ha="center", color="white", fontsize=15, fontweight="bold")
    ax.text(b.get_x() + b.get_width() / 2, 1400, f"세금 탓에\n{pre - v:,.0f} 줄었다", ha="center", color="white", fontsize=13, fontweight="bold", linespacing=1.4)
ax.set_ylim(1300, 1850); ax.set_ylabel("10년 뒤 세후가치 (만 원)")
ax.set_title("일반계좌에 1,000만 원씩 10년 (세전 총수익률은 모두 연 6%)", fontsize=14, color=INK, loc="left")
save(fig, "fig02_same_return.png")

# 3 2,000만 원 경계
fig, ax = plt.subplots(figsize=(9.5, 4.8))
I = np.linspace(0, 1200, 241)
for F0, c in [(0, GREEN), (1500, NAVY), (1900, RED)]:
    y = [0.154 * i + (0.11 + 0.081348) * (max(0, F0 + i - 2000) - max(0, F0 - 2000)) for i in I]
    ax.plot(I, y, color=c, lw=2.6, label=f"기존 금융소득 {F0:,}")
    if F0 > 0:
        k = 2000 - F0; ax.plot([k], [0.154 * k], "o", color=c, ms=8)
        xy = (k + 40, 0.154 * k - 42) if F0 == 1500 else (25, 118)
        ax.annotate(f"{k:,}에서 꺾인다", (k, 0.154 * k), xytext=xy, color=c, fontsize=13, fontweight="bold",
                    arrowprops=None if F0 == 1500 else dict(arrowstyle="-", color=c, lw=1.2))
ax.text(900, 100, "기울기 15.4%", color=GREEN, fontsize=13, fontweight="bold", rotation=11)
ax.text(640, 262, "기울기 34.5%", color=RED, fontsize=13, fontweight="bold", rotation=24)
ax.set_xlabel("이번 투자에서 그해 생긴 과세대상 소득 (만 원)"); ax.set_ylabel("추가 소득세 + 추가 보험료 (만 원)")
ax.legend(frameon=False, fontsize=13, loc="upper left"); ax.set_xlim(0, 1200); ax.set_ylim(0, 420)
save(fig, "fig03_threshold.png")

# 4 세후계수 표
fig, ax = plt.subplots(figsize=(10, 4.6)); ax.axis("off"); ax.set_xlim(0, 5.3); ax.set_ylim(0, 5)
cols = list("ABCD")
for q, i in enumerate(cols):
    ax.text(1.75 + q * 0.9, 4.6, NAME[i].replace(" ", "\n", 1), ha="center", va="center", fontsize=12.5, fontweight="bold", color=NAVY, linespacing=1.3)
for p, a in enumerate(ACC):
    y = 3.45 - p * 0.95
    ax.text(0.62, y + 0.4, a + ("\n(한도 초과분 기준)" if a == "ISA" else "\n(인출세율 5.5%)" if a in ("연금저축", "IRP") else ""), ha="center", va="center", fontsize=12.5, fontweight="bold", color=INK, linespacing=1.3)
    for q, i in enumerate(cols):
        v = o["coef"][a][i]; diff = v - o["coef"]["일반"][i]
        fc = "#F3F4F6" if a == "일반" else ("#D9F0E3" if diff > 0.0005 else "#FADEDB")
        ax.add_patch(FancyBboxPatch((1.33 + q * 0.9, y), 0.84, 0.82, boxstyle="round,pad=0.0,rounding_size=0.05", fc=fc, ec="white", lw=2))
        ax.text(1.75 + q * 0.9, y + 0.52, f"{v:.4f}", ha="center", va="center", fontsize=15, fontweight="bold", color=INK)
        if a != "일반":
            ax.text(1.75 + q * 0.9, y + 0.2, f"{diff:+.4f}", ha="center", va="center", fontsize=12, color=GREEN if diff > 0 else RED, fontweight="bold")
ax.text(1.33, 0.25, "아래 작은 숫자는 일반계좌와의 차이다. 초록은 일반계좌보다 유리, 빨강은 불리하다.", fontsize=12, color=INK)
save(fig, "fig04_coef_grid.png")

# 5 가격표
L = o["lp"]["lp"]; lam, mu, eta = L["lam"], L["mu"], L["eta"]["irp"]
cM = {a: {i: o["coef"][a][i] for i in "ACD"} for a in ACC}
fig, ax = plt.subplots(figsize=(10.5, 5.2)); ax.axis("off"); ax.set_xlim(0, 5.2); ax.set_ylim(0, 5.5)
for q, i in enumerate("ACD"):
    ax.text(1.95 + q * 1.05, 5.12, f"{NAME[i]}\n자산 가격 μ = {mu[i]:.4f}", ha="center", va="center", fontsize=11.5, fontweight="bold", color=NAVY, linespacing=1.35)
for p, a in enumerate(ACC):
    y = 3.75 - p * 1.05
    ax.text(0.68, y + 0.45, f"{a}\n자리값 λ = {lam[a]:.4f}", ha="center", va="center", fontsize=12.5, fontweight="bold", color=INK, linespacing=1.35)
    for q, i in enumerate("ACD"):
        tag = lam[a] + mu[i] + (eta if (a == "IRP" and i in "AC") else 0.0)
        amt = L["x"][a][i]; used = amt > 1e-6
        ax.add_patch(FancyBboxPatch((1.45 + q * 1.05, y), 1.0, 0.92, boxstyle="round,pad=0.0,rounding_size=0.05", fc="#D9F0E3" if used else "#F3F4F6", ec=GREEN if used else "#D1D5DB", lw=1.8))
        ax.text(1.95 + q * 1.05, y + 0.68, f"가격표 {tag:.4f}", ha="center", fontsize=12.5, color=INK)
        ax.text(1.95 + q * 1.05, y + 0.42, f"세후계수 {cM[a][i]:.4f}", ha="center", fontsize=12.5, color=INK, fontweight="bold")
        ax.text(1.95 + q * 1.05, y + 0.13, f"{amt:,.0f} 담는다" if used else f"비운다 ({cM[a][i] - tag:+.4f})", ha="center", fontsize=12.5, color=GREEN if used else RED, fontweight="bold")
ax.text(1.45, 0.28, f"IRP의 위험자산(A, C)에는 한도 가격 η = {eta:.4f}를 더한다. 담는 칸은 가격표와 세후계수가 같다.", fontsize=12, color=INK)
save(fig, "fig05_pricetag.png")

# 6 규칙 비교
R_ = o["lp"]["rules"]; best = L["obj"]
names = ["계좌마다\n같은 비중", "채권부터\n절세계좌", "해외주식부터\n절세계좌", "LP 최적 배치"]
vals = [R_["same"]["val"], R_["bond"]["val"], R_["foreign"]["val"], best]
fig, ax = plt.subplots(figsize=(9.5, 4.6))
bars = ax.bar(names, vals, color=[GRAY, GRAY, BLUE, NAVY], width=0.55)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 8, f"{v:,.1f}", ha="center", fontsize=14, fontweight="bold", color=INK)
    if v < best - 0.01:
        ax.text(b.get_x() + b.get_width() / 2, 23420, f"최적보다\n{best - v:,.1f} 적다", ha="center", fontsize=13, color="white", fontweight="bold", linespacing=1.4)
ax.set_ylim(23400, 23920); ax.set_ylabel("10년 뒤 세후가치 (만 원)")
save(fig, "fig06_rules.png")

# 7 QP
fig, ax = plt.subplots(figsize=(9.5, 4.8))
gs = [1, 4, 10]; bottom = np.zeros(3)
for i, c in zip("ACD", [NAVY, BLUE, "#9CA3AF"]):
    v = np.array([o["qp"][f"{g}_0.7"]["disp"][i] * 100 for g in gs])
    ax.bar([f"γ = {g}" for g in gs], v, bottom=bottom, color=c, width=0.5, label=NAME[i])
    for k in range(3):
        ax.text(k, 86 if i == "D" else bottom[k] + v[k] / 2, f"{v[k]:.0f}%", ha="center", va="center", color="white" if i != "D" else INK, fontsize=14, fontweight="bold")
    bottom += v
ax.axhline(70, color=RED, ls="--", lw=1.8); ax.text(2.42, 71.5, "주식형 상한 70%", color=RED, fontsize=13, fontweight="bold", ha="right")
ax.set_ylabel("표시잔액 비중 (%)"); ax.set_ylim(0, 108); ax.legend(frameon=False, ncol=3, fontsize=12.5, loc="upper center", bbox_to_anchor=(0.5, 1.13))
save(fig, "fig07_qp.png")

# 8 연도별 과세대상 소득
S = o["sim"]; yrs = np.arange(1, 11)
fig, ax = plt.subplots(figsize=(9.5, 4.8))
for k, c in [("S1", RED), ("S2", BLUE), ("S4", GREEN)]:
    ax.plot(yrs, [r["I"] for r in S[k]["rows"]], "-o", color=c, lw=2.4, ms=6, label=f"{k} {S[k]['label']}")
ax.axhline(500, color=INK, ls="--", lw=1.6); ax.text(1.05, 512, "경계까지 남은 여유 500 (= 2,000 − 기존 금융소득 1,500)", fontsize=12.5, color=INK, fontweight="bold")
ax.set_xticks(yrs); ax.set_xlabel("연차"); ax.set_ylabel("그해 과세대상 투자소득 (만 원)"); ax.set_ylim(0, 640)
ax.legend(frameon=False, fontsize=12.5, loc="center right")
save(fig, "fig08_income.png")

# 9 전략 비교
fig, ax = plt.subplots(figsize=(10, 5.0)); x = np.arange(4); w = 0.27
for j, (key, lab, c) in enumerate([("A", "평가 A (전액 현금화)", NAVY), ("B", "평가 B (인출기 수익률 0%)", AMBER), ("B3", "평가 B (인출기 수익률 3%)", GREEN)]):
    v = [S[k][key] for k in ("S1", "S2", "S3", "S4")]
    ax.bar(x + (j - 1) * w, v, w, color=c, label=lab)
    for xi, vi in zip(x, v):
        ax.text(xi + (j - 1) * w, vi + 40, f"{vi:,.0f}", ha="center", fontsize=12, color=INK, fontweight="bold", rotation=90)
ax.set_xticks(x); ax.set_xticklabels([f"{k} {S[k]['label']}" for k in ("S1", "S2", "S3", "S4")], fontsize=13)
ax.set_ylim(21500, 26400); ax.set_ylabel("세후가치 (만 원)"); ax.legend(frameon=False, fontsize=12.5, loc="upper left", ncol=1)
save(fig, "fig09_strategies.png")

# 12 연금 납입 햇수 탐색
fig, ax = plt.subplots(figsize=(9.5, 4.6)); g = o["grid"]; n = [r["pen_years"] for r in g]
for key, lab, c in [("B3", "평가 B (인출기 수익률 3%)", GREEN), ("A", "평가 A (전액 현금화)", NAVY), ("B", "평가 B (인출기 수익률 0%)", AMBER)]:
    ax.plot(n, [r[key] for r in g], "-o", color=c, lw=2.6, ms=7, label=lab)
ax.set_xlabel("연금을 납입하는 햇수 (ISA는 5년 납입으로 고정)"); ax.set_ylabel("세후가치 (만 원)")
ax.legend(frameon=False, fontsize=12.5, loc="upper left")
save(fig, "fig12_grid.png")

# 10 계좌 잔액 추이 (S4)
fig, ax = plt.subplots(figsize=(9.5, 4.6))
ys = [[r[f"end_{a}"] for r in S["S4"]["rows"]] for a in ACC]
ax.stackplot(yrs, ys, labels=ACC, colors=["#9CA3AF", BLUE, NAVY, GREEN])
ax.set_xticks(yrs); ax.set_xlim(1, 10); ax.set_xlabel("연차 (연말 기준)"); ax.set_ylabel("표시잔액 (만 원)")
ax.legend(frameon=False, ncol=4, fontsize=12.5, loc="upper left")
save(fig, "fig10_accounts.png")

# 11 여섯 단계
fig, ax = plt.subplots(figsize=(13, 2.6)); ax.set_xlim(0, 13.2); ax.set_ylim(0, 2.4); ax.axis("off")
st = ["① 연초 자산과\n취득원가 확인", "② 매도, 계좌별\n납입, 배분", "③ 가격상승과\n분배금 계산", "④ 소득세와\n추가 보험료 차감", "⑤ 순분배금\n재투자", "⑥ 기말잔액과\n과세대상 원금 기록"]
for k, t in enumerate(st):
    x = 0.1 + k * 2.2
    box(ax, x, 0.75, 1.9, 1.3, t, fc=LIGHT if k not in (1, 3) else "#FFF4DC", ec=NAVY if k not in (1, 3) else AMBER, fs=12.5)
    if k < 5:
        ax.add_patch(FancyArrowPatch((x + 1.92, 1.4), (x + 2.18, 1.4), arrowstyle="-|>", mutation_scale=16, color=NAVY, lw=1.8))
ax.text(0.1, 0.25, "노란 칸에서 세금이 생긴다: ②의 연초 매도 차익과 ③의 분배금이 그해 과세대상 소득으로 합쳐져 ④에서 계산된다.", fontsize=12.5, color=INK)
save(fig, "fig11_sixsteps.png")
print("figs ok")
