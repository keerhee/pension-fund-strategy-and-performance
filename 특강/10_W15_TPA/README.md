# 특강 VIII — 총포트폴리오 접근(TPA): 기초 · 사전학습 · 과제

통계 · 재무를 따로 배우지 않았어도 W15 TPA(Total Portfolio Approach, 총포트폴리오 접근) 과제 1–4를 해낼 수 있도록 정리한 독립 강좌다. 과제 계산은 숫자 도구 다섯 개(연율화 · 변동성과 상관 · 정규분포 확률 · 회귀의 베타 · t값)의 조합이고, TPA는 수익률이 아니라 기준 포트폴리오 대비 기여로 말한다. 계산은 Claude Code가 하고, 수강생은 숫자가 말이 되는지 판단한다.

| 자료 | 쪽 | 무엇을 다루나 |
|---|---:|---|
| [`1_W15_TPA_Prelearning_Deck.pdf`](1_W15_TPA_Prelearning_Deck.pdf) | 39 | **본편** — 1부 숫자와 친해지기(수익률 · 변동성 · 샤프비율 · 상관 · 정규분포 · 회귀 · t값) → 2부 TPA의 언어(사일로 · Reference Portfolio · 액티브 위험 · 교차항 · 팩터 렌즈 · 위험예산 · 평활 · 대리 묶음 · 분모 효과 · 거짓 음성 · 판정 · 결정 분해 · 대안 분포) → 3부 과제별 준비와 흔한 실수 → 4부 Claude Code 구현(순서 · 연습 2개 · 확인 · 문장 · 점검) |
| [`2_W15_TPA_Prelearning_Workbook.pdf`](2_W15_TPA_Prelearning_Workbook.pdf) | 25 | **손계산 워크북** — 본편의 식을 숫자로 한 번씩 따라가는 예제 18개(왼쪽 문제 · 오른쪽 단계별 풀이 · 아래 띠 해석). 예제 숫자는 과제지와 일부러 다르게 잡았다 |
| [`3_W15_TPA_Prelearning_Lecture_Notes.md`](3_W15_TPA_Prelearning_Lecture_Notes.md) | — | **강의노트** — 본편 · 워크북을 글로 푼 판(0 읽는 법 → 1부 숫자 → 2부 TPA의 언어 → 3부 과제별 지도 → 4부 Claude Code 첫걸음) |
| [`4_W15_TPA_Assignments/`](4_W15_TPA_Assignments/README.md) | — | **과제 네 개(설계 1·2 중 하나, 평가 3·4 중 하나)** — `1_Student/` 공통 안내 + 과제지 A1~A4(md · docx · pdf) · `2_Example_MVP/` 예시 MVP HTML 4개(**채점 기준값이 보이므로 마감 뒤 공개**) · `3_SDAM_Bonus/` SDAM 통합 검토 · `4_Reference_Python/` 교수용 기준 구현(**정답 수치 포함, 학생 배포 금지**) |
| [`5_W15_TPA_Navy_Textbook.pdf`](5_W15_TPA_Navy_Textbook.pdf) | 72 | **교과서판** — Total Portfolio Approach: 1장 사일로에서 TPA로 → 2장 4대 기관의 구현 → 3장 팩터 렌즈와 설계 → 4장 성과평가(Measuring What Matters) → 5장 대차대조표에서 시작하는 TPA. W15 본강의 강의본(74장)과는 다른 교과서판 정리본 |

순서는 본편 → 워크북 → 강의노트 → 과제 → 교과서판이며 파일명 앞 번호가 그 순서다. 본편 · 워크북 · 교과서판은 pptx 원본이 함께 있다. 수강생 배포용은 `4_W15_TPA_Assignments/1_Student/`의 PDF 5개다. W15 본강의(`../../W15_TPA/` 프라이머 · 제1부 · 제2부 · 실습데이터 · 케이스)와 함께 본다.

## 이력

- 2026-11-29 다운로드에서 받아 넣음(pptx · PDF 각 2개). PDF는 Pretendard로 다시 변환(임시 사본에서 Noto Sans CJK KR → Pretendard 치환, 코드용 고정폭 글꼴은 그대로).
- 2026-11-29 강의노트(md)와 과제 묶음(`TPA_Assignments_Full.zip`)을 받아 넣음. 함께 받은 `TPA_Assignments_Student.zip`의 PDF 5개는 `1_Student/`의 PDF와 같아(바이트 일치) 따로 두지 않음. 과제지 PDF는 받은 그대로(Noto Sans CJK)다.
- 2026-11-29 폴더 이름을 `특강VIII_TPA사전학습`에서 `10_W15_TPA`로 바꿈(과제까지 들어와 주제 이름으로).
- 2026-12-05 W15 교과서판(`W15_TPA_Navy_Textbook`, pdf · pptx)을 `연기금후반부_보충/`에서 옮겨 `5_`로 넣음. 보충 폴더에 있던 사전학습 덱 · 워크북 사본은 이 폴더 것과 pptx가 같고 PDF는 Pretendard 변환 전 판이라 지웠다.

## 단계별 보충 (2026-12-05 `보충교재/`에서 옮김)

1~5(사전학습 · 과제 · 교과서) 다음에 6 → 7 순서로 읽는다. 6은 "어느 기능에 얼마짜리 가치가 있는지" 재는 5단계 절차, 7은 그 심사 결과가 공시로 새어 나갈 때의 문제를 게임이론으로 푼다. 7은 `보충교재/15_포식적거래/`와 짝이다.


**실무 심화 — TPA 설계 프레임과 13F**

| 자료 | 쪽 | 무엇을 다루나 |
|---|---:|---|
| [`TPA_Framework_Brief_Deck_v01.pdf`](6_TPA_Framework_Brief_Deck_v01.pdf) | 28 | TPA 설계 프레임 v0.1 — 밖의 자산·부채 → 헤지 가능성 R² → 딜 심사 → 거버넌스 세 조건, 5단계 절차와 명제 7개 |
| [`13F_Predatory_Trading_3Agent_MBA_Deck.pdf`](7_13F_Predatory_Trading_3Agent_MBA_Deck.pdf) | 36 | 13F 전략적 공시와 포식적 거래 — 3-Agent 동적 게임 |
