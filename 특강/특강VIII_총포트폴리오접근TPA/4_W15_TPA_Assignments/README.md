# W15 TPA 과제 — 설계 둘, 평가 둘

W15 TPA(총자산 접근) 과제 네 개다. 수강생은 설계 과제(1·2) 하나와 평가 과제(3·4) 하나를 골라 **보고서 · 요약 영상(mp4) · 작동하는 MVP(HTML) · Python 코드 zip**을 낸다. 과제지는 각각 자체 완결형이다(정의 · 식 · 데이터 · 가정을 과제지 안에 모두 적었다).

| 과제 | 케이스 | 과제지 | 예시 MVP |
|---|---|---|---|
| 1 설계 | 네 부서가 모두 한도를 지켰다 — 2022년 동반 하락 뒤 사일로 X-ray, Reference 선택, 교차항, $\Sigma^{-1}\alpha$ 위험예산 재배분(실제 ETF 자료) | [`A1_Silo_Xray_Risk_Budget`](1_Student/A1_Silo_Xray_Risk_Budget.pdf) | [`A1_…_MVP.html`](2_Example_MVP/A1_Silo_Xray_Risk_Budget_MVP.html) |
| 2 설계 | 사모가 6%p 이겼다는 보고서 — 평활 풀기, 대리 묶음, 부가가치 분해, 밸런싱, 분모 효과와 비유동 상한 | [`A2_Private_Proxy_Unsmoothing`](1_Student/A2_Private_Proxy_Unsmoothing.pdf) | [`A2_…_MVP.html`](2_Example_MVP/A2_Private_Proxy_Unsmoothing_MVP.html) |
| 3 평가 | 3년 성적표 — 기준에 진 KFP, 거짓 음성 확률, 사후확률, 판정 유보 폭, 검정력 | [`A3_False_Negative_Evaluation_Rule`](1_Student/A3_False_Negative_Evaluation_Rule.pdf) | [`A3_…_MVP.html`](2_Example_MVP/A3_False_Negative_Evaluation_Rule_MVP.html) |
| 4 평가 | 기준에는 졌는데, 무엇이 졌나 — 세 결정 분해와 1만 개 실현가능 대안(실제 ETF 자료) | [`A4_Decision_Attribution_10000_Alternatives`](1_Student/A4_Decision_Attribution_10000_Alternatives.pdf) | [`A4_…_MVP.html`](2_Example_MVP/A4_Decision_Attribution_MVP.html) |

- 공통 안내(선택 방법 · 제출물 규격 · 채점 기준 · Claude Code 프롬프트): [`0_Common_Guide.pdf`](1_Student/0_Common_Guide.pdf)
- 과제지는 md(원본) · docx(Word 네이티브 수식, 저장소 제외) · pdf가 함께 있다.
- 예시 MVP는 파일 하나로 브라우저에서 바로 열린다. 모두 검증 패널이 있고 기본 입력에서 과제지 검증값을 모두 재현한다. **채점 기준값이 그대로 보이므로 수강생에게는 마감 뒤 공개한다.**
- 보너스: [`3_SDAM_Bonus/SDAM_TPA_Integration_Review.pdf`](3_SDAM_Bonus/SDAM_TPA_Integration_Review.pdf) — 네 엔진을 SDAM에 넣을 수 있는지 검토(결론: Reference와 결정 분해 평가가 지금 빠진 1순위 층, 메타 리뷰어에 판정 유보 규칙, 팩터 렌즈는 경고 모드부터, 비상장 심사는 유니버스 확장 시)
- `4_Reference_Python/`(교수용): 기준 구현과 검증값 대조(`python run_all.py` → 84개 항목 일치), MVP 원본과 빌드 스크립트. **정답 수치가 들어 있으므로 학생에게 배포하지 않는다.**

인물 · 부서 · 시나리오는 가상이다. 과제 1·4의 ETF 수익률과 FRED 금리·물가, 과제 2의 상장 수익은 실제 값이고, 과제 2의 사모·부동산 평가액과 과제 4의 전략 부가가치는 교육용 가정이다.
