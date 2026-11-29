# 특강 VI·VII 과제 — 통화헤지와 세금효율 투자

통화헤지(특강 VII) 두 과제와 세금효율 투자(특강 VI) 두 과제다. 수강생은 통화헤지 하나와 세금 하나를 골라 **보고서 · 요약 영상(mp4) · 작동하는 MVP(HTML) · 모든 계산 과정의 Python 코드(zip)**를 낸다. 과제지는 각각 자체 완결형이다(정의 · 식 · 세법 · 데이터를 과제지 안에 모두 적었다).

| 과제 | 케이스 | 과제지 | 예시 MVP |
|---|---|---|---|
| 1 | 해외 부동산 통화헤지의 재설계 — 워싱턴 오피스 가치 하락 · 원/달러 1,425원, 다음 롤오버 계약금액 | [`A1_…Redesign`](1_Student/A1_Overseas_RE_Hedge_Redesign.pdf) | [`A1_RE_Hedge_Redesign_MVP.html`](2_Example_MVP/A1_RE_Hedge_Redesign_MVP.html) |
| 2 | 파라메트릭 통화 오버레이의 도입 심사 — 실제 FRED 자료, 학습 · 검증 · 잠근 테스트 | [`A2_…Overlay`](1_Student/A2_Parametric_FX_Overlay.pdf) | [`A2_Parametric_FX_Overlay_MVP.html`](2_Example_MVP/A2_Parametric_FX_Overlay_MVP.html) |
| 3 | 맞벌이 부부의 네 계좌 자산배치 — Huang 한국 적용 ① 모으는 시기(ISA · 연금저축 · IRP · 일반) | [`A3_…Accumulation`](1_Student/A3_Huang_Asset_Location_Accumulation.pdf) | [`A3_Asset_Location_MVP.html`](2_Example_MVP/A3_Asset_Location_MVP.html) |
| 4 | 일하는 은퇴자의 인출 설계 — Huang 한국 적용 ② 꺼내는 시기(퇴직금 IRP · 1,500만 원 · 연금수령한도) | [`A4_…Decumulation`](1_Student/A4_Huang_Decumulation_Korea.pdf) | [`A4_Decumulation_MVP.html`](2_Example_MVP/A4_Decumulation_MVP.html) |

- 공통 안내(선택 방법 · 제출물 규격 · 채점 기준 · Claude Code 프롬프트): [`0_Common_Guide.pdf`](1_Student/0_Common_Guide.pdf)
- 과제지는 md(원본) · docx(Word 네이티브 수식) · pdf가 함께 있다.
- 예시 MVP는 파일 하나로 브라우저에서 바로 열린다. 모두 검증 패널이 있고, 계산은 Python 기준 구현과 대조했다(과제 1~4 기준값 일치). **채점 기준값이 그대로 보이므로 수강생에게는 마감 뒤 공개한다.**
- 보너스: [`3_SDAM_Bonus/SDAM_FX_Tax_Integration_Review.pdf`](3_SDAM_Bonus/SDAM_FX_Tax_Integration_Review.pdf) — 네 엔진을 SDAM에 넣을 수 있는지 검토(결론: 통화 오버레이는 기관판 1순위로 지금 빠져 있는 층, 세금 엔진은 개인판 실행 층)

인물 · 기관 · 건물 · 금액은 가상이다. 과제 1의 환율 · 금리와 과제 2의 자료는 FRED 실제 값이다. 세법은 2026년 11월 기준이다.

## 이력

- 2026-11-29 신설 — 과제지 4종 · 공통 안내 · 예시 MVP 4종 · SDAM 통합 검토
- 2026-11-29 제출물에 계산 과정 Python 코드 zip 추가(run_all.py로 전 문항 재현 · 검증값 대조), 채점에서 재현성 10점
- 2026-11-29 `Assignment/W13_특강_Assignment/`로 넣음(W13 특별세션 통화헤지와 짝)(받은 이름 `SS_FX_Tax_Assignments`, 나중에 받은 `_1.zip` 판). 먼저 받은 zip과 따로 받은 PDF·HTML은 이 판과 같거나 옛 판이라 넣지 않음.
