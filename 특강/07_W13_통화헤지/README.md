# 특강 VII · 통화헤지 II — 최적 통화헤지

해외자산의 통화 노출을 얼마나, 어떻게 헤지할지 다룬다. 공분산이 0이면 100% 헤지가 최소분산이지만, 기대수익 · 비용 · 부채 · 유동성이 들어오면 비율이 그 기준점에서 움직인다. 목표는 비율로 세우되 실행은 계약금액으로 다시 계산하고, 제약과 표본 외 검증을 통과한 결과만 투자위원회 의결의 근거로 삼는다. 숫자와 시나리오는 교육용 가정이다.

| 자료 | 쪽 | 무엇을 다루나 |
|---|---:|---|
| [`1_W13_Currency_Hedging_Chapter.pdf`](1_W13_Currency_Hedging_Chapter.pdf) | 13 | **강의본 — W13 교과서판 제6장 발췌 — 통화 위험과 헤지** — 두 위험(효과와 비용) · 통화 3팩터 · 위험 최소화 헤지 비율과 도출 · 안전자산 통화와 경기순응 통화(원화) · 자산군별 헤지 · 경기순응 통화 국가 기금 사례 · NPS · Parametric Overlay와 성과 · 복습 질문 2개 |
| [`2_Currency_Hedging_Main_III.pdf`](2_Currency_Hedging_Main_III.pdf) | 54 | **최적 통화헤지의 이론과 실무 III(본편)** — 기본 지식(환율 기호 · 선물환) → I 해외자산 수익과 최소분산 헤지 → II 기대수익 · 비용 · 부채 · 유동성 → III 부동산 오버헤지와 금액 최적화 → IV 기금 전체 · 다통화 → V Parametric 정책과 실증 검증 → VI 투자위원회 의결 케이스 → VII Claude Code로 구현하기 |
| [`3_Currency_Hedging_Workbook.pdf`](3_Currency_Hedging_Workbook.pdf) | 22 | **최적 통화헤지 워크북** — 본편 결과를 손으로 다시 계산하는 연습문제 14개(어디 → 입력 → 출력 → 확인 → 피드백 다섯 칸) · 풀이와 투자위원회 의결문 두 건 예시 · 채점 기준 |

순서는 강의본 → 본편(Main) → 워크북이며 파일명 앞 번호가 그 순서다. 세 편 모두 pptx 원본이 함께 있다. W13 전체 교재(`특강/05_W13_매크로투자/W13_Macro_CTA_Textbook_Navy`, 79장)는 특강 매크로투자 폴더에 두고 여기에는 통화 장만 둔다. 캐리 덱·워크북(`../05_W13_매크로투자/캐리_Carry_모든자산의기대수익률신호/`)와 함께 본다.

## 이력

- 2026-11-28 `연기금후반부/`에서 옮겼다(pptx · Pretendard PDF, 2026-11-22 받음). 같은 날 다시 받은 pptx 세 개는 이 파일과 같아(MD5 일치) 지웠다.
- 2026-11-28 워크북(22장)을 받아 넣고 PDF는 Pretendard로 변환(임시 사본에서 글꼴 치환). 함께 받은 본편 I · II판은 III판의 이전 판이라, W13 덱 68장 판은 `연기금후반부/`의 79장 보강판보다 오래돼 지웠다.
- 2026-11-28 W13 교과서판(79장)의 제6장(61~71장)을 떼어 `W13_Currency_Hedging_Chapter`(13장)로 만듦: 표지는 1장을 고쳐 쓰고, 장 간지(60장)는 빼고, 복습은 79장에서 제6장 문항(Q7 · Q8)만 남김. 쪽번호는 새로 매김. PDF는 Pretendard로 변환.
- 2026-11-28 보는 순서(강의본 → Main → Workbook)대로 파일명 앞에 1_ · 2_ · 3_를 붙임.

- 2026-12-05 폴더 이름을 `07_W13_통화헤지`에서 `07_W13_통화헤지`로 바꿨다. 환헤지 종합판·7부작은 [`../특강VII_통화헤지_I/`](통화헤지_I/)에 있다.

## 단계별 보충 (2026-12-05 `보충교재/`에서 옮김)

본편보다 먼저 보는 기초 단계다. 파일명의 `11-5주차`·`12-0주차` 같은 번호는 2024년 과정의 주차라 이 과정 주차와 다르다.


**0_기초 — 국제금융 기초와 통화 참고자료**

| 자료 | 쪽 | 무엇을 다루나 |
|---|---:|---|
| [`12-2-1주차 국제금융_기초.pdf`](0_%EA%B8%B0%EC%B4%88_%EA%B5%AD%EC%A0%9C%EA%B8%88%EC%9C%B5/12-2-1%EC%A3%BC%EC%B0%A8%20%EA%B5%AD%EC%A0%9C%EA%B8%88%EC%9C%B5_%EA%B8%B0%EC%B4%88.pdf) | 28 | **국제금융 기초** — 무차익 환율, PPP, UIP·CIP, 선도 프리미엄 퍼즐, 피셔 방정식 |
| [`국제금융_기초2.pdf`](0_%EA%B8%B0%EC%B4%88_%EA%B5%AD%EC%A0%9C%EA%B8%88%EC%9C%B5/%EA%B5%AD%EC%A0%9C%EA%B8%88%EC%9C%B5_%EA%B8%B0%EC%B4%882.pdf) | 62 | **국제금융 기초 2** — PPP·UIP·피셔 방정식, 위험회피와 UIP, 통화위기 모형, 통화·금리 스왑 |

**참고자료** — 외부 논문 · 리포트 · 웨비나 슬라이드. 권리는 각 원저작자에게 있다.

| 자료 | 쪽 | 출처 |
|---|---:|---|
| [`Factor Investing in Currency Markets: Does it Make Sense?`](0_%EA%B8%B0%EC%B4%88_%EA%B5%AD%EC%A0%9C%EA%B8%88%EC%9C%B5/%EC%B0%B8%EA%B3%A0%EC%9E%90%EB%A3%8C/Amundi_Roncalli_et_al_2019_Factor_Investing_in_Currency_Markets_WP-89.pdf) | 116 | Baku·Hervé·Lezmi·Malongo·Roncalli·Xu, Amundi Working Paper 89 (2019) |
| [`Currency Management by International Fixed Income Mutual Funds`](0_%EA%B8%B0%EC%B4%88_%EA%B5%AD%EC%A0%9C%EA%B8%88%EC%9C%B5/%EC%B0%B8%EA%B3%A0%EC%9E%90%EB%A3%8C/Sialm_Zhu_2021_Currency_Management_by_International_Fixed_Income_Funds_NBER_w29082.pdf) | 62 | Sialm·Zhu, NBER Working Paper 29082 (2021) |
