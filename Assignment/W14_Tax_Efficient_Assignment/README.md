# W14 세금효율 투자 과제 — 김교수의 2억 원 자산관리

가상 고객 김교수의 2억 원을 10년 동안 운용해 세금과 추가 건강보험료를 뺀 가치를 높이는 최종 팀과제(4팀, 기준일 2026-12-01)와 그 준비 자료. 모형은 특강 VI의 `Korea_ALM_Model_Deck`(세후계수 · 배치 LP · 공동 QP · λ와 Z)을 따른다.

## 1_Student (학생 배포용)

| 파일 | 쪽 | 내용 |
|---|---:|---|
| `KimProfessor_Final_Assignment_KR.pdf` | 8 | **과제 안내문** — 실습 1~4(단일 자산 검증 → LP와 λ·Z → QP → 10년 신규 현금 전략), HTML MVP 구현, ZIP 1개 + 시연 MP4 1개 제출 (docx 함께, 원본은 `특강/08_W13_세금효율투자/세금효율투자_I/05_…`) |
| `Tax_M2_M3_Deck.pdf` | 43 | **준비 강의 M2–M3** — 세후계수(1원이 10년 뒤 세후 몇 원)와 배치 LP·한계가치 Z. 과제의 실습 1·2에 대응 (pptx 함께) |
| `Tax_M2_M3_Workbook.pdf` | 13 | M2–M3 손계산 워크북 (pptx 함께) |
| `Tax_P2_P3_Problems.pdf` | 3 | 연습문제 P2–P3 — 세후계수와 배치 LP, 강의 예제와 다른 가계로 계산 1 + 판단 2 (md · docx 함께) |

## 2_Instructor (교수용 — 저장소에 올리지 않음)

| 파일 | 쪽 | 내용 |
|---|---:|---|
| `KimProfessor_Model_Answer_Deck_III.pdf` | 61 | **과제 모범답안 III (현행)** — II판에 배치 LP의 연금 계수 기준(인출세 16.5%, 그래서 연금에 채권 D가 먼저 담김)과 일반 + 연금 전략의 배치 민감도(C·B를 먼저 담으면 평가 A 33,905)를 밝혔다. 숫자는 II판과 같다. 61쪽 부록에 추가 가정 「인출기에도 연 3% 운용」의 현실 시나리오(연금 계수 5.5% 배치, 전체 계좌 35,746)를 더했다 (pptx 함께, 61쪽). 종합 강의노트 III판 `KimProfessor_Lecture_Note_III/`(zip 함께) |
| `KimProfessor_Model_Answer_Deck_II.pdf` | 60 | **과제 모범답안 II** — 실습 1~4 · 검증 · 민감도 · 추천안을 안내문 순서대로, Claude Code로 답안 재현 (pptx 함께) |
| `KimProfessor_Lecture_Note_II/` | — | **문제 · 해설 · 모범답안 종합 강의노트 II** (md + 그림 19개, zip 원본 함께). 결론: ISA 한도 채우기 +892, 연금 납입 득실은 평가 기준에 달림, 배분 변경(+1,288)이 계좌 효과(+1,055)보다 큼 |
| `Tax_P2_P3_Solutions.pdf` | 6 | 연습문제 P2–P3 풀이 (md · docx 함께) |
| `Tax_M2_M3_Package.zip` | — | M2–M3 묶음 원본(덱 · 워크북 · 연습문제 · 풀이). 낱개 파일과 같은 내용 |

- 덱 · 워크북 · 모범답안 PDF는 Pretendard로 다시 변환했다. 연습문제 · 풀이 PDF는 수식이 들어 있어 받은 그대로(Noto Sans CJK) 두었다.
- 2026-12-02 다운로드. 같은 날 모범답안을 점검해 III판을 만들었다(II판은 보관). 점검 기록은 `특강/08_W13_세금효율투자/_교수용/Model_Answer_Reconciliation_Note_INSTRUCTOR.md` 7절.
