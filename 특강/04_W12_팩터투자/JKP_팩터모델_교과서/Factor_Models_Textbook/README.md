# 팩터모형 교과서 (10장 + 부록 L)

## 목차

| 파일 | 장 |
|---|---|
| Factor_Models_Ch01.docx | 제1장 기업특성과 팩터의 언어 |
| Factor_Models_Ch02.docx | 제2장 Fama–French와 특성 정렬 팩터 |
| Factor_Models_Ch03.docx | 제3장 BARRA형 다요인 위험모형 |
| Factor_Models_Ch04.docx | 제4장 잠재팩터와 특성 조건부 모형 |
| Factor_Models_Ch05.docx | 제5장 SDF와 특성 기반 가격결정 |
| Factor_Models_Ch06.docx | 제6장 팩터 동물원과 다중검정 |
| Factor_Models_Ch07.docx | 제7장 재현성 논쟁과 베이지안·고차원 해법 |
| Factor_Models_Ch08.docx | 제8장 머신러닝과 비선형 팩터모형 |
| Factor_Models_Ch09.docx | 제9장 팩터 투자의 구현: 비용·타이밍·멀티에셋 |
| Factor_Models_Ch10.docx | 제10장 모형 선택, 거버넌스, 통합 캡스톤 |
| Factor_Models_Appendix_L_Lab_Guide.docx | 부록 L 실습 환경 가이드 (QDL과 JKP 데이터) |

## 실습 코드 (labs/)

각 장 실습 절의 코드를 그대로 옮긴 파일이다. 설치와 데이터 배치는 부록 L을 따른다.

- QDL 저장소: https://github.com/jaepil-choi/KAIST-BAF634-2025
- 코드는 저장소 최상위 폴더에서 실행한다 (data/chars, data/factors 배치 필요).
- `check_setup.py`: 설치·데이터 점검
- `colab_setup_cells.txt`: Colab에서 드라이브 연결과 저장소 복제에 쓰는 셀
- `ch02_ff3_regression_french.py`: Kenneth French 사이트에서 직접 내려받으므로 QDL 불필요
- `ch04_treasury_pca_fred.py`: FRED에서 직접 내려받으므로 QDL 불필요

데이터 파일은 포함하지 않는다. JKP 자료는 과목 배포 드라이브에서 받는다.
