# 특강 · 매크로투자

| 파일 | 내용 |
|---|---|
| [`W13_Macro_CTA_Textbook_Navy.pdf`](W13_Macro_CTA_Textbook_Navy.pdf) | 글로벌 매크로와 CTA — 교과서판 79장. 국면·분산·추세·위험 크기·인플레이션·통화 헤지의 원리(계산 풀이·손계산 12장 포함). pptx 원본 함께 |
| [`Soros_Reflexivity_Lecture_Navy.pdf`](Soros_Reflexivity_Lecture_Navy.pdf) | 재귀성과 호황·불황 사이클 — 조지 소로스 인터뷰로 읽는 글로벌 매크로, 33장(페데르센 『효율적으로 비효율적인 시장』 11.6~11.7절). pptx 원본 함께 |
| [`Global_Macro_Strategy_ZeroOne.pdf`](Global_Macro_Strategy_ZeroOne.pdf) | 글로벌 매크로 전략 — 중앙은행에서 재귀성까지, 41장(같은 책 11.2~11.6절). pptx 원본 함께 |
| [`캐리_Carry_모든자산의기대수익률신호/`](캐리_Carry_모든자산의기대수익률신호/Carry_Lecture_Deck.pdf) | 캐리 — 모든 자산의 기대수익률 신호(Koijen·Moskowitz·Pedersen·Vrugt 2018). 강의 덱 51장 · 손계산 워크북 11장, pptx 함께 |
| [`퀀트엣지_글로벌매크로전략_케이스덱·워크북/`](퀀트엣지_글로벌매크로전략_케이스덱·워크북/Quantedge_Macro_Strategy_Lecture.pdf) | 퀀트엣지 글로벌 매크로 전략 — 케이스 덱 39장 · 워크북 16장, pptx 함께 |
| [`Global_Macro_Masterclass/`](Global_Macro_Masterclass/) | 글로벌 매크로 마스터클래스: 본 덱 50장(테일러 준칙 같은 기계적 룰에서 소로스의 재귀성까지, 거시 대시보드 만들기) · 손계산 워크북 13장(테일러 준칙 2문제, 포지션 손익 2문제) · 케이스 「글로벌 매크로의 연금술 — 재귀성과 비대칭」 46장(『금융의 연금술』, 레버리지·LTV 순환). pptx 원본 함께 |

- 2026-12-05 `연기금후반부_보충/`에서 옮겨 와 특강으로 묶었다(원래 W13 본교재).
- 소로스 재귀성 덱, 글로벌 매크로 전략 덱, 마스터클래스, 캐리 덱도 같은 날 `연기금후반부_보충/`에서 옮겼다.
- 추가 장을 만든 스크립트는 `_build/w13_calc_slide/`.
- 함께 볼 자료: 통화헤지([`../07_W13_통화헤지/`](../07_W13_통화헤지/)), 추세추종([`../06_W13_트렌드팔로잉/`](../06_W13_트렌드팔로잉/)).

## 단계별 보충 (2026-12-05 `보충교재/`에서 옮김)

본편보다 먼저 보는 기초 단계다. 파일명의 `11-5주차`·`12-0주차` 같은 번호는 2024년 과정의 주차라 이 과정 주차와 다르다.


**0_기초 — 매크로 전략 강의덱과 참고자료**

| 자료 | 쪽 | 무엇을 다루나 |
|---|---:|---|
| [`12-0주차 글로벌 매크로 101.pdf`](0_%EA%B8%B0%EC%B4%88_%EB%A7%A4%ED%81%AC%EB%A1%9C%EC%A0%84%EB%9E%B5%EA%B0%95%EC%9D%98/12-0%EC%A3%BC%EC%B0%A8%20%EA%B8%80%EB%A1%9C%EB%B2%8C%20%EB%A7%A4%ED%81%AC%EB%A1%9C%20101.pdf) | 20 | **글로벌 매크로 101** — Wellington 웨비나 정리 — 글로벌 매크로란 무엇인가, 배분 효과, 유리한 환경, 위험 요소 |
| [`12-1주차 글로벌 매크로.pdf`](0_%EA%B8%B0%EC%B4%88_%EB%A7%A4%ED%81%AC%EB%A1%9C%EC%A0%84%EB%9E%B5%EA%B0%95%EC%9D%98/12-1%EC%A3%BC%EC%B0%A8%20%EA%B8%80%EB%A1%9C%EB%B2%8C%20%EB%A7%A4%ED%81%AC%EB%A1%9C.pdf) | 25 | **글로벌 매크로 전략** — 수요·공급 충격과 네 경제 환경, 연준 점도표, 국가 선택·캐리·교역조건·수익률 곡선·버블 거래 |
| [`12-2주차 캐리전략_Pedersen.pdf`](0_%EA%B8%B0%EC%B4%88_%EB%A7%A4%ED%81%AC%EB%A1%9C%EC%A0%84%EB%9E%B5%EA%B0%95%EC%9D%98/12-2%EC%A3%BC%EC%B0%A8%20%EC%BA%90%EB%A6%AC%EC%A0%84%EB%9E%B5_Pedersen.pdf) | 25 | **캐리 전략 (Pedersen)** — 자산군별 캐리의 정의와 수익 예측력, 위험 노출, 드로다운과 경기침체 위험 |
| [`Global Macro Risk Model for factors.pdf`](0_%EA%B8%B0%EC%B4%88_%EB%A7%A4%ED%81%AC%EB%A1%9C%EC%A0%84%EB%9E%B5%EA%B0%95%EC%9D%98/Global%20Macro%20Risk%20Model%20for%20factors.pdf) | 45 | **글로벌 매크로 위험 모형과 팩터** — 가치·모멘텀 수익을 글로벌 거시 위험요인으로 설명 (Cooper·Mitrache·Priestley 해설) |
| [`13주차 인플레이션 헤지전략.pdf`](0_%EA%B8%B0%EC%B4%88_%EB%A7%A4%ED%81%AC%EB%A1%9C%EC%A0%84%EB%9E%B5%EA%B0%95%EC%9D%98/13%EC%A3%BC%EC%B0%A8%20%EC%9D%B8%ED%94%8C%EB%A0%88%EC%9D%B4%EC%85%98%20%ED%97%A4%EC%A7%80%EC%A0%84%EB%9E%B5.pdf) | 50 | **인플레이션 헤지 전략** — 인플레이션 국면별 자산 성과와 헤지 포트폴리오 구성 |
| [`Getting to the Core.pdf`](0_%EA%B8%B0%EC%B4%88_%EB%A7%A4%ED%81%AC%EB%A1%9C%EC%A0%84%EB%9E%B5%EA%B0%95%EC%9D%98/Getting%20to%20the%20Core.pdf) | 43 | **Getting to the Core — 인플레이션 위험** — 근원·에너지 인플레이션 충격과 자산군별 베타 (Roussanov 웨비나 해설) |

**참고자료** — 외부 논문 · 리포트 · 웨비나 슬라이드. 권리는 각 원저작자에게 있다.

| 자료 | 쪽 | 출처 |
|---|---:|---|
| [`Global Macro Strategies 101`](0_%EA%B8%B0%EC%B4%88_%EB%A7%A4%ED%81%AC%EB%A1%9C%EC%A0%84%EB%9E%B5%EA%B0%95%EC%9D%98/%EC%B0%B8%EA%B3%A0%EC%9E%90%EB%A3%8C/Wellington_Endowus_2023_Global_Macro_Strategies_101_Webinar.pdf) | 10 | Wellington Management · Endowus 웨비나 슬라이드 (2023) |
| [`A Global Macroeconomic Risk Model for Value, Momentum, and Other Asset Classes`](0_%EA%B8%B0%EC%B4%88_%EB%A7%A4%ED%81%AC%EB%A1%9C%EC%A0%84%EB%9E%B5%EA%B0%95%EC%9D%98/%EC%B0%B8%EA%B3%A0%EC%9E%90%EB%A3%8C/Cooper_Mitrache_Priestley_2017_Global_Macroeconomic_Risk_Model_Value_Momentum.pdf) | 70 | Cooper·Mitrache·Priestley (2017) 논문 |
| [`A Global Macroeconomic Risk Model — 발표 슬라이드`](0_%EA%B8%B0%EC%B4%88_%EB%A7%A4%ED%81%AC%EB%A1%9C%EC%A0%84%EB%9E%B5%EA%B0%95%EC%9D%98/%EC%B0%B8%EA%B3%A0%EC%9E%90%EB%A3%8C/Cooper_Mitrache_Priestley_Global_Macroeconomic_Risk_Model_Wharton_Slides.pdf) | 23 | Cooper·Mitrache·Priestley, Wharton Jacobs Levy 발표 |
| [`Global Asset Allocation in Fixed Income Markets`](0_%EA%B8%B0%EC%B4%88_%EB%A7%A4%ED%81%AC%EB%A1%9C%EC%A0%84%EB%9E%B5%EA%B0%95%EC%9D%98/%EC%B0%B8%EA%B3%A0%EC%9E%90%EB%A3%8C/Ramaswamy_1997_Global_Asset_Allocation_in_Fixed_Income_Markets_BIS_WP46.pdf) | 35 | Ramaswamy, BIS Working Paper 46 (1997) |
| [`Tips from TIPS: the Informational Content of TIPS Prices`](0_%EA%B8%B0%EC%B4%88_%EB%A7%A4%ED%81%AC%EB%A1%9C%EC%A0%84%EB%9E%B5%EA%B0%95%EC%9D%98/%EC%B0%B8%EA%B3%A0%EC%9E%90%EB%A3%8C/DAmico_Kim_Wei_2016_Tips_from_TIPS_FEDS_2014-024.pdf) | 88 | D’Amico·Kim·Wei, Fed FEDS 2014-024 (2016 개정판) |
| [`Getting to the Core: Inflation Risks within and across Asset Classes`](0_%EA%B8%B0%EC%B4%88_%EB%A7%A4%ED%81%AC%EB%A1%9C%EC%A0%84%EB%9E%B5%EA%B0%95%EC%9D%98/%EC%B0%B8%EA%B3%A0%EC%9E%90%EB%A3%8C/Roussanov_Fang_Liu_Getting_to_the_Core_Inflation_Risks_Wharton_Webinar.pdf) | 24 | Roussanov·Fang·Liu, Wharton Jacobs Levy 웨비나 슬라이드 |
- 2026-12-06 `Supplementary_Modules/`의 캐리(15)와 퀀트엣지(12)를 폴더째 옮겼다. 캐리 덱 PDF는 여기 있던 11-22 판(Pretendard)을 캐리 폴더로 넣고, 모듈에 있던 11-12 판은 `캐리_…/_이전판/`에 두었다.
