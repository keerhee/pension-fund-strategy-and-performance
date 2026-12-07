# 특강 VI — 세금효율 투자

> **새 과정판:** 2026-12-02에 이 자료를 M0–M6 · X 과정(강의 → 문제 → 풀이)으로 다시 짠 판이 상위 폴더 [`08_W13_세금효율투자/`](../)의 `0_`~`8_` 폴더에 있다. 기호(세후계수 c, 위험회피 γ, 한계가치 Z)와 예제 사례가 이 폴더 자료와 다르므로 숫자를 섞어 읽지 않는다.

같은 자산이라도 어느 계좌에 담고 언제 팔며 누가 사느냐에 따라 손에 남는 돈이 달라진다. 교과서 강의로 전체 그림을 보고, Huang(2008) 모형으로 한국 계좌(ISA · 연금저축 · IRP)의 자산배치를 세후 기준으로 푼다. 세율 · 한도는 2026년 11월 기준이다.

## 01_세금과투자_교과서덱

| 자료 | 쪽 | 무엇을 다루나 |
|---|---:|---|
| [`Tax_Efficient_Investing_Navy_Deck.pdf`](01_세금과투자_교과서덱/Tax_Efficient_Investing_Navy_Deck.pdf) | 53 | **세금과 투자** — 세후 성과를 높이는 자산 배치 · 실현 시점 · 세금 고객층 (초보자~중급자) |

## 02_Huang자산배치_최종본 (2026-11-28 다운로드)

| 자료 | 쪽 | 무엇을 다루나 |
|---|---:|---|
| [`1_Deck/…Deck_V.pdf`](02_Huang자산배치_최종본/1_Deck/Huang_Asset_Location_Korea_Deck_V.pdf) | 73 | **Huang 모형과 한국형 자산배치 V** — 자산배분과 자산배치의 분리 → 한국 상품별 · 계좌별 과세 → 김 교수 사례 → 동적 최적화 → 2026 세제 개정 → Claude Code 구현 |
| [`2_Lecture_Notes/…Lecture_Notes_V.md`](02_Huang자산배치_최종본/2_Lecture_Notes/Huang_Asset_Location_Korea_Lecture_Notes_V.md) | — | 강의노트 V판(md · pdf, 플로우차트 `flowchart.png`) |
| [`3_Workbook/…Workbook_II.pdf`](02_Huang자산배치_최종본/3_Workbook/Huang_Asset_Location_Korea_Workbook_II.pdf) | 10 | **손계산 워크북** — 김 교수 사례를 복리계수 네 개로 따라 계산 |
| [`4_ALM_Model/`](02_Huang자산배치_최종본/4_ALM_Model/) | — | 자산배분 · 자산배치 모델 패키지(Python, `python run_examples.py`), 세법은 `tax_rules_2026.py`, 수식 명세 [`docs/ALM_Model_Specification.pdf`](02_Huang자산배치_최종본/4_ALM_Model/docs/ALM_Model_Specification.pdf)(5쪽, md · docx 함께, 흐름도 `flowchart.png`), 결과 `outputs/` |
| [`4_ALM_Model/lecture/…Deck.pdf`](02_Huang자산배치_최종본/4_ALM_Model/lecture/Korea_ALM_Model_Deck.pdf) | 50 | **한국형 자산배분 · 자산배치 모델** — 모델 해설 강의덱(pptx 함께), 손계산 워크북 [`…Workbook.pdf`](02_Huang자산배치_최종본/4_ALM_Model/lecture/Korea_ALM_Model_Workbook.pdf) 11장 |
| [`5_MVP_App/Tax_Location_Advisor.html`](02_Huang자산배치_최종본/5_MVP_App/Tax_Location_Advisor.html) | — | 고객 데이터를 넣으면 최적 절세 배치와 보고서를 내는 HTML 앱(브라우저로 열기) |

폴더 안 `README.md`가 받은 원본 안내다(앱의 IRP Z 계산 가정, 보고서 버튼 제약 포함).

## 03_세금효율투자3부작_계좌배치·실현시점·세후전략 (2026-11-29 다운로드)

계좌배치(어디에) → 실현 시점(언제·무엇을 팔까) → 두 결정을 묶은 실행 전략의 세 편. 한국 세제 2026-11-29 기준.

| 자료 | 쪽 | 무엇을 다루나 |
|---|---:|---|
| [`Tax_Efficient_Investing_Comprehensive_Notes_KR.md`](03_세금효율투자3부작_계좌배치·실현시점·세후전략/Tax_Efficient_Investing_Comprehensive_Notes_KR.md) | — | **종합 강의노트** — 세 편 전체를 한 문서로(여섯 가지 메시지부터) |
| [`1_Huang계좌배치/…Deck.pdf`](03_세금효율투자3부작_계좌배치·실현시점·세후전략/1_Huang계좌배치/Huang_Tax_Efficient_Investing_Deck.pdf) | 84 | **세금 효율적 투자** — Huang(2008) 계좌배치 모형과 정교화, 한국 적용, TDF 확장. 손계산 워크북 [`…Workbook.pdf`](03_세금효율투자3부작_계좌배치·실현시점·세후전략/1_Huang계좌배치/Huang_Tax_Efficient_Investing_Workbook.pdf) 19쪽 (PDF만 받음, 글꼴 Noto Sans CJK) |
| [`2_TaxTiming실현시점/Tax_Timing_Deck.pdf`](03_세금효율투자3부작_계좌배치·실현시점·세후전략/2_TaxTiming실현시점/Tax_Timing_Deck.pdf) | 56 | **Tax Timing — 언제, 무엇을 팔 것인가** — Ang(2014) 12장 · Constantinides(1983·1984), 과세이연 · 동결효과 · 택스로스 하베스팅 · 한국 해외주식 기본공제 · 대주주 판정 · 증여 이월과세, Claude Code 구현. 워크북 14쪽, 강의노트 II판 md (pptx 함께) |
| [`3_세후전략·ETF분할모형/Tax_Aware_Strategy_Deck.pdf`](03_세금효율투자3부작_계좌배치·실현시점·세후전략/3_세후전략·ETF분할모형/Tax_Aware_Strategy_Deck.pdf) | 65 | **세후 투자전략과 절세 분할 매수 모형** — 자산배분 · 계좌배치 · 실현 시점을 실행 전략으로, 선입선출 아래 ETF 바구니 최적화. 워크북 14쪽, 전략 제안 `Tax_Aware_Strategy_Proposals_KR.md`, 모형 수식 설계 `ETF_Split_Tax_Model_KR.md` (pptx 함께) |
| [`4_통합수학모형/Unified_Tax_Model_KR.md`](03_세금효율투자3부작_계좌배치·실현시점·세후전략/4_통합수학모형/Unified_Tax_Model_KR.md) | [덱 PDF](03_세금효율투자3부작_계좌배치·실현시점·세후전략/4_통합수학모형/Unified_Tax_Model_Deck.pdf) (62장) | **세금효율 투자 통합 수학 모형** — 세 편을 하나의 문제와 세 개의 가격(계좌 자리값 λ, 평가이익의 가격 θ, 올해 한계세율 m)으로 묶는다. 기호는 II 과정판 표준 기호표를 따르고, 사례는 서 과장(규칙집)과 해외상장 ETF 두 바구니(실제 제도)로 나눴다. 검산 코드 `unified_tax_model.py`(II 과정판 모형과 직접 대조) |

## 04_종합_교과서·강의덱 (2026-11-29 제작)

01~03 전체를 한 흐름으로 묶은 종합편. 교과서는 Claude Docs 원본을 내보낸 사본이다.

| 자료 | 쪽 | 무엇을 다루나 |
|---|---:|---|
| [`Tax_Efficient_Investing_Textbook_KR.pdf`](04_종합_교과서·강의덱/Tax_Efficient_Investing_Textbook_KR.pdf) | 29 | **종합 교과서** 13장 + 참고문헌 — 네 가지 결정, 과세이연, 한국 과세 지도, Huang 복제비용, 정교화, 김 교수·ALM 모델, Tax Timing, 세금 고객층, TDF, 전략, 분할 모형, Claude Code, 연습문제 8개 (docx 함께, 수식은 그림) |
| [`Tax_Efficient_Investing_Synthesis_Deck.pdf`](04_종합_교과서·강의덱/Tax_Efficient_Investing_Synthesis_Deck.pdf) | 49 | **종합 강의덱**(report-navy-deck, 본문 20pt, Pretendard) — 여섯 부: 기초 · 계좌배치 이론 · 한국형 배치(ALM·상담 앱 화면) · 실현 시점 · 고객층·TDF · 전략·분할 모형 (pptx 함께) |

`_build/`(다시 만들 때 쓰는 스크립트)는 공개 저장소에 올리지 않는다.

## 05_최종팀과제_김교수2억자산관리 (2026-12-02 다운로드)

> 2026-12-06 이 폴더는 과정 순서에 맞춰 상위의 [`05_최종팀과제_김교수2억자산관리/`](../05_최종팀과제_김교수2억자산관리/)로 옮겼다.

| 자료 | 쪽 | 무엇을 다루나 |
|---|---:|---|
| [`KimProfessor_Final_Assignment_KR.pdf`](../05_최종팀과제_김교수2억자산관리/KimProfessor_Final_Assignment_KR.pdf) | 8 | **김교수의 2억 원 자산관리 실습과제** — 최종 팀별 과제(4팀, 기준일 2026-12-01). `4_ALM_Model/lecture/Korea_ALM_Model_Deck.pdf`의 세후계수 · 배치 LP · 공동 QP · λ와 Z를 실습하고, 10년 현금흐름(납입한도 · 금융소득종합과세 · 건강보험료)으로 확장해 HTML MVP를 만든다. 제출은 ZIP 1개와 시연 MP4 1개 (docx 함께) |

## 06_가계세후자산운용_최종본 (2026-12-01 다운로드)

가계 세후 자산운용의 네 단계 수학 절차(세후계수 → 배치 LP → 한계가치 Z → 공동 QP)를 덱 · 문서 · 앱으로 묶은 최종본이다. 세법은 2026년 기준이며 2026년 한시 특례는 반영하지 않았다.

| 자료 | 쪽 | 무엇을 다루나 |
|---|---:|---|
| [`1_LP_Z_QP_Deck/Tax_Location_LP_QP.pdf`](06_가계세후자산운용_최종본/1_LP_Z_QP_Deck/Tax_Location_LP_QP.pdf) | 33 | **세후 자산배치 최적화** — 배치 LP, 한계가치 Z, 공동 QP. 손계산 워크북 [`…Workbook.pdf`](06_가계세후자산운용_최종본/1_LP_Z_QP_Deck/Tax_Location_LP_QP_Workbook.pdf) 10쪽 |
| [`2_Document/Household_Tax_Aware_4Stage.md`](06_가계세후자산운용_최종본/2_Document/Household_Tax_Aware_4Stage.md) | — | **네 단계 수학 절차 완결형 문서** — md 원본(그림은 `fig/`)과 전체 흐름도 PNG. Word판(수식 네이티브)은 공개 저장소에 올리지 않는다 |
| [`3_4Stage_Deck/Household_Tax_Aware_4Stage_Deck_II.pdf`](06_가계세후자산운용_최종본/3_4Stage_Deck/Household_Tax_Aware_4Stage_Deck_II.pdf) | 52 | **네 단계 수학 절차 덱 II판** — 5장 '두 바구니 ETF' 포함. 손계산 워크북 II판 [`…Workbook_II.pdf`](06_가계세후자산운용_최종본/3_4Stage_Deck/Household_Tax_Aware_4Stage_Workbook_II.pdf) 14쪽 |
| [`4_MVP_App/Household_Tax_4Stage_Advisor.html`](06_가계세후자산운용_최종본/4_MVP_App/Household_Tax_4Stage_Advisor.html) | — | **4단계 추천 HTML 앱** — 고객 정보를 넣으면 4단계 추천과 보고서. 내려받은 파일에서는 '보고서 내려받기'가 동작하지 않으니 '요약 복사'나 브라우저 인쇄를 쓴다. 일반계좌 '취득분'은 종목코드가 다른 ETF를 뜻한다 |

02 Huang 최종본(계좌배치 V판·ALM 모델)과 03 3부작의 세후전략을 가계 한 집의 실행 절차로 이은 판이다. 특강 VI II 과정판의 M3–M5 숙련 부분 자료로도 쓴다.

## 그 밖

- `쇼릴_Huang자산배치_5분/` — 5분 쇼릴(원전은 이전판 강의노트 II)
- `_이전판/` — 덱 II판(50장, pptx · PDF)과 강의노트 II판. 최종본 V판으로 대체됨

## 이력

- 2026-11-28 `연기금후반부/`에서 옮겼다. Huang II판 세 편은 `_이전판/`에 있다(같은 파일이던 보충교재 `19_세금효율투자_자산배치/`는 2026-12-05 지웠다).
- 2026-11-28 최종본 zip(`Huang_Asset_Location_Korea_Final`)을 `02_…최종본/`으로 풀어 넣고 재정리. 덱 V판 PDF는 Pretendard로 다시 변환(받은 PDF는 Noto Sans CJK), 워크북은 pptx가 기존과 같아 기존 Pretendard PDF를 쓰고 중복 사본 삭제. 덱 · 강의노트 II판은 `_이전판/`으로.
- 2026-11-28 다운로드에 따로 받은 `ALM_Model_Specification.pdf`는 `4_ALM_Model/docs/`의 것과 같은 파일(MD5 일치)이라 다운로드 사본만 삭제.
- 2026-11-28 ALM 모델 강의덱(50장) · 워크북(11장)을 받아 `4_ALM_Model/lecture/`에 넣음(다운로드 `_1` 중복 사본 삭제). PDF는 Pretendard로 다시 변환(받은 PDF는 Noto Sans CJK).
- 2026-11-29 세금효율 투자 3부작 15개 파일을 받아 `03_세금효율투자3부작_계좌배치·실현시점·세후전략/`에 넣음. 기존 파일과 같은 사본은 없었고, Tax Timing 강의노트 I판은 II판(용어 정비본)과 겹쳐 삭제. Tax Timing · 세후전략 덱 · 워크북 PDF는 Pretendard로 다시 변환(받은 PDF는 Noto Sans CJK, 쪽수 같음).
- 2026-11-29 종합편 `04_종합_교과서·강의덱/` 신설 — 교과서(Claude Docs → docx·PDF)와 강의덱 49장.
- 2026-12-02 최종 팀과제 안내문(docx)을 받아 `05_최종팀과제_김교수2억자산관리/`에 넣음. PDF는 Pretendard로 변환(받은 docx는 Noto Sans CJK, 8쪽).
- 2026-12-03 3부작 폴더에 `4_통합수학모형/` 신설 — 세 편을 묶는 통합 수학 모형(md)과 검산 코드. 기호와 서 과장 사례 숫자를 II 과정판에 맞췄다. 같은 날 네이비 덱 `Unified_Tax_Model_Deck`(46장, pptx·PDF) 추가. 이어서 v1.1 — 공동 QP 해설(두 단계 읽기, 손계산 해), 실현 시점의 동적 모형(θ 점화식, 선택권의 값), 거래의 자리(실현은 일반계좌, 리밸런싱은 절세계좌)를 보강했고 덱은 62장이 됐다. v1.2 — II판 정식화(`08_W13_세금효율투자/07_F_수학적정식화`)와 대조해 사례 A ⑥-1의 자리값 표현 한 곳을 바로잡았다(숫자 60항목은 일치).
- 2026-12-05 `연기금후반부_보충/Tax_Aware_Household_Final/`을 `06_가계세후자산운용_최종본/`으로 옮김. 보충 폴더에 있던 세후 투자전략 덱 · 워크북 사본(03의 `3_세후전략·ETF분할모형/`과 pptx 같음, PDF는 Pretendard 변환 전 판), 환헤지 · 세후 과제 PDF 사본(`Assignment/W13_개인과제_통화헤지·세금효율/1_Student/`와 바이트 일치)과 zip 두 개(폴더와 같은 내용)는 지웠다.
