---
title: "세금효율 투자 II판의 수학적 정식화"
subtitle: "M0–M6을 다섯 개의 식 묶음으로 — 이전 통합 수학 모형과의 대조 포함"
version: "v1.0 — 2026-12-03"
---

# 세금효율 투자 II판의 수학적 정식화

> **요약.** 특강 VI II 과정판(M0–M6)의 계산을 다섯 개의 식 묶음으로 적는다. **F1 세금 함수**(꺾은선), **F2 세후계수**(닫힌 식), **F3 배치 LP**와 쌍대문제, **F4 공동 QP**와 최적 조건, **F5 10년 엔진**(상태와 전이식)이다. 기호와 숫자는 II판 통합 강의노트와 `model/`의 코드를 그대로 따른다. II판 본문에 없던 식(쌍대문제, 강쌍대성, 공동 QP의 최적 조건, 엔진의 전이식)은 II판 코드가 실제로 하는 계산을 식으로 옮긴 것이고 **[정식화]** 라고 표시했다. 끝에서 이전 통합 수학 모형(`08_W13_세금효율투자/09_이전자료_세금효율투자_I/03_…/4_통합수학모형`)과 대조한다. 같은 입력의 숫자 60항목은 모두 같고, 다른 점은 범위와 "자산 가격"의 정의 두 가지다.

[교육용] 계산 원리를 보여 주는 자료이며 투자·세무 자문이 아니다. 금액 단위는 만 원이다.

## 0. 지도

| 묶음 | 대상 | 식의 형태 | 입력 | 출력 | II판 모듈 |
|---|---|---|---|---|---|
| F1 | 세금 함수 | 꺾은선(볼록) | 그해 투자소득 $I$, 기존 금융소득 $F_0$ | 추가 부담 $\Phi$, 한계 부담 | M1 |
| F2 | 세후계수 | 닫힌 식 | 가격상승률 $g$, 분배율 $d$, 세율 | 계수 $c_{a,i}$ | M0, M2 |
| F3 | 배치 LP | 선형계획과 쌍대문제 | 계수, 계좌 잔액 $W$, 목표금액 $M$ | 배치 $x$, 쌍대가격, $v$, $Z$ | M3 |
| F4 | 공동 QP | 이차계획 | 계수, 잔액, 공분산, $\gamma$ | 배분과 배치, 확실성 등가 | M4 |
| F5 | 10년 엔진 | 상태와 전이식(점화식) | 전략 $\sigma$, 배치 규칙 $\pi$ | 연도별 장부, 평가 A와 B | M5, M6 |

다섯 묶음은 고정하는 것이 하나씩 줄어드는 순서다. F2는 계좌와 자산 하나를 고정하고, F3은 배분과 잔액을, F4는 잔액을 고정한다. F5는 한도와 경계, 시간을 모두 넣는 대신 배치를 규칙 $\pi$로 고정하고 납입 계획만 탐색한다.

## 1. 집합, 입력, 기호

| 구분 | 기호 | 내용 |
|---|---|---|
| 자산 | $i \in \{A,B,C,D,E\}$ | 위험자산 $\mathcal{R} = \{A,B,C\}$. A·B는 국내주식형, C는 해외주식형, D는 채권형, E는 예금 (R1) |
| 계좌 | $a \in \{\text{일반}, \text{ISA}, \text{연금저축}, \text{IRP}\}$ | 세후 지분 $s_a$는 일반·ISA 1, 연금 $1-\tau_P$ |
| 세율 | $\tau,\ \tau_{\text{ISA}},\ \tau_P,\ \kappa$ | 15.4%, 9.9%, 5.5%(평가 A는 16.5%), 13.2% |
| 경계 | $\bar F,\ \alpha,\ \beta$ | 2,000, 가산세율 11%, 보험료율 8.1348% (R7) |
| 한도 | $\rho,\ \bar s$ | IRP 위험자산 70% (R5), 전체 주식형 70% |
| 입력 | $g_i,\ d_i,\ \Sigma,\ F_0,\ W_0,\ T$ | 예제 가계(서 과장): $F_0 = 1{,}500$, $W_0 = 15{,}000$, $T = 10$ |

II판 기호표에 없어서 이 문서가 더한 기호는 다음뿐이다.

| 기호 | 이름 | 쓰는 곳 |
|---|---|---|
| $\Delta,\ \Phi$ | 이번 투자로 늘어난 2,000 초과분, 추가 부담(소득세 + 보험료) | F1 |
| $\xi,\ \zeta$ | ISA 세금 제약의 쌍대가격, 주식형 상한의 쌍대가격 | F3, F4 |
| $L(W,M)$ | 배치 LP의 값 | F3 |
| $N,\ Q,\ U,\ K$ | ISA 납입원금, ISA 비과세 차익, 공제받지 않은 연금 원금, 환급금 | F5 |
| $n^{a}_t,\ \Gamma_t$ | 계좌 $a$의 그해 납입액, 연초 매도의 실현차익 | F5 |
| $\sigma,\ \pi$ | 전략(배분과 납입 계획), 배치 규칙 | F5 |

## 2. F1 세금 함수 (M1)

II판 M1.4의 두 식을 하나로 묶는다.

$$
\underbrace{\Delta(I;F_0)}_{\text{이번 투자로 늘어난 2,000 초과분}} \;=\; \big(F_0 + I - \bar F\big)^{+} \;-\; \big(F_0 - \bar F\big)^{+}, \qquad \bar F = 2{,}000,\quad x^{+} = \max(x,0)
$$

$$
\underbrace{\Phi(I;F_0)}_{\text{추가 부담}} \;=\; \underbrace{T}_{\text{추가 소득세}} + \underbrace{H}_{\text{추가 보험료}} \;=\; \underbrace{\tau\,I}_{15.4\%} \;+\; \big(\underbrace{\alpha}_{11\%} + \underbrace{\beta}_{8.1348\%}\big)\,\Delta(I;F_0)
$$

$$
\underbrace{\Phi'(I)}_{\text{한계 부담}} \;=\; \begin{cases} \tau = 15.4\%, & F_0 + I < \bar F \\ \tau + \alpha + \beta = 34.5\%, & F_0 + I > \bar F \end{cases}
$$

$\Phi$는 꺾이는 점이 하나인 볼록한 꺾은선이다. 꺾이는 점은 $I = \bar F - F_0$이고 서 과장은 500이다. 볼록하다는 것은 같은 소득을 여러 해에 나누면 부담이 줄거나 같다는 뜻이다. M5에서 "10년 차 말에 한 번에 팔아 412.3을 더 냈다"는 결과가 이 성질에서 나온다. 검증 값은 $I = 600$에서 추가 소득세 103.4, 추가 보험료 8.1이다.

## 3. F2 세후계수 (M0, M2)

$$
q = 1 + \underbrace{g}_{\text{가격상승률}} + \underbrace{d\,(1-\tau)}_{\text{세후 분배금 재투자}}, \qquad \underbrace{V_T}_{\text{평가액}} = q^{\,T}, \qquad \underbrace{B_T}_{\text{취득원가}} = 1 + d\,(1-\tau)\,\frac{q^{\,T}-1}{q-1}
$$

$$
c_{\text{일반},i} = \begin{cases} V_T & \text{A·B (매매차익 비과세), E (예금)} \\ V_T - \tau\,(V_T - B_T) & \text{C·D (팔 때 차익에 15.4\%)} \end{cases}
$$

$$
\underbrace{G_T}_{\text{세금 없는 성장 배수}} = (1+g+d)^{T}, \qquad \underbrace{k_i}_{\text{1원의 과세대상 순이익}} = \begin{cases} G_T - 1 & \text{C·D·E} \\ d\,\dfrac{G_T - 1}{g+d} & \text{A·B} \end{cases}, \qquad c_{\text{ISA},i} = G_T - \tau_{\text{ISA}}\,k_i
$$

$$
c_{\text{연금},i} = G_T\,(1-\tau_P) + \underbrace{\tau_P\,n}_{\text{공제받지 않은 원금은 과세하지 않는다}}
$$

C·D의 일반계좌 계수는 다음처럼 나뉜다(M2.7).

$$
c_{\text{일반},i} = \underbrace{(1-\tau)\,V_T}_{\text{평가액 전체에 세금을 낸 값}} + \underbrace{\tau\,B_T}_{\text{취득원가에는 세금이 없다}}
$$

| 계좌 | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| 세금이 없을 때 $G_T$ | 1.7908 | 1.7908 | 1.7908 | 1.3439 | 1.2801 |
| 일반계좌 | 1.7650 | 1.6895 | 1.6595 | 1.2848 | 1.2328 |
| ISA (한도 초과분 기준) | 1.7778 | 1.7387 | 1.7126 | 1.3099 | 1.2524 |
| 연금저축·IRP (5.5%) | 1.6924 | 1.6924 | 1.6924 | 1.2700 | 1.2097 |

계수는 $(a,i)$에서 실수로 가는 함수 하나다. F3과 F4는 이 표만 받아 쓴다. 계수가 담지 못하는 것은 계좌 단위의 공제(ISA 200), 고객 단위의 경계(F1), 한도와 시점이고, 차례로 F3의 변수 $t_{\text{ISA}}$, F5의 $\Phi$, F5의 한도 제약이 맡는다.

## 4. F3 배치 LP (M3)

### 4.1 원문제

$$
\underbrace{L(W, M)}_{\text{배치 LP의 값}} \;=\; \max_{x \ge 0,\ t_{\text{ISA}} \ge 0}\quad \underbrace{\sum_{a}\sum_{i} c_{a,i}\,x_{a,i}}_{\text{세후가치의 합}} \;-\; \underbrace{t_{\text{ISA}}}_{\text{ISA 세금}}
$$

$$
\underbrace{\sum_i x_{a,i} = W_a}_{\text{계좌 잔액 }(\lambda_a)}, \quad \underbrace{\sum_a x_{a,i} = M_i}_{\text{자산 목표 }(\mu_i)}, \quad \underbrace{\sum_{i \in \mathcal{R}} x_{\text{IRP},i} \le \rho\,W_{\text{IRP}}}_{\text{IRP 한도 }(\eta),\ \rho = 0.7}, \quad \underbrace{t_{\text{ISA}} \ge \tau_{\text{ISA}}\Big(\sum_i k_i\,x_{\text{ISA},i} - 200\Big)}_{\text{ISA 세금 }(\xi)}
$$

ISA 칸의 계수에는 세금을 떼기 전의 $G_T$를 쓰고, 세금은 변수 $t_{\text{ISA}}$ 하나로 계좌 전체에 한 번 매긴다. 괄호 안은 그 제약의 쌍대가격 이름이다.

### 4.2 쌍대문제 [정식화]

$$
\min_{\lambda,\ \mu,\ \eta \ge 0,\ 0 \le \xi \le 1}\quad \underbrace{\sum_a \lambda_a W_a}_{\text{계좌 자리의 값}} + \underbrace{\sum_i \mu_i M_i}_{\text{자산 목표의 값}} + \underbrace{\eta\,\rho\,W_{\text{IRP}}}_{\text{IRP 한도의 값}} + \underbrace{200\,\tau_{\text{ISA}}\,\xi}_{\text{ISA 비과세 한도의 값}}
$$

쌍대문제의 제약이 가격표다. II판 M3.5와 M3.8의 식 그대로다.

$$
\underbrace{c_{a,i}}_{\text{세후계수}} \;\le\; \underbrace{\lambda_a}_{\text{계좌 자리값}} + \underbrace{\mu_i}_{\text{자산 가격}} \quad (\text{IRP의 위험자산은 } +\,\eta), \qquad x_{a,i} > 0 \;\Rightarrow\; \text{등호}
$$

ISA 세금이 양수이면 $\xi = 1$이고, 이때 ISA 칸의 세후계수는 $G_T - \tau_{\text{ISA}} k_i$(한도 초과분 기준 계수)가 된다. 기존보유 예제의 값은 다음과 같다.

| 쌍대가격 | 값 | 쌍대가격 | 값 |
|---|---:|---|---:|
| $\lambda_{\text{일반}}$ | 1.2848 | $\mu_A$ | 0.4802 |
| $\lambda_{\text{ISA}}$ | 1.3099 | $\mu_C$ | 0.4027 |
| $\lambda_{\text{연금저축}}$ | 1.2897 | $\eta$ | 0.0197 |
| $\lambda_{\text{IRP}}$ | 1.2700 | $\xi$ | 1 |

**강쌍대성 [정식화].** 원문제의 값과 쌍대문제의 값이 같다. 세후가치 23,858.5가 네 가지 값으로 남김없이 나뉜다.

| 항 | 계산 | 값 |
|---|---|---:|
| 계좌 자리의 값 | $\sum_a \lambda_a W_a$ | 19,323.0 |
| 자산 목표의 값 | $\sum_i \mu_i M_i$ | 4,460.6 |
| IRP 한도의 값 | $\eta \times 2{,}800$ | 55.1 |
| ISA 비과세 한도의 값 | $200 \times 9.9\% \times 1$ | 19.8 |
| 합계 | | 23,858.5 |

**비운 칸의 손해.** 가격표에서 세후계수를 뺀 값이다. 일반계좌 C 0.0281, ISA A 0.0122, 연금저축 A 0.0775, 연금저축 D 0.0197, IRP A 0.0775이고 담은 일곱 칸은 0이다.

### 4.3 한계가치와 Z

$$
\underbrace{v_a}_{\text{계좌 } a \text{의 한계가치}} = \lambda_a + \sum_i \underbrace{w_i}_{\text{목표 비중}}\,\mu_i, \qquad \underbrace{Z_a}_{\text{상대 한계가치}} = \frac{v_a}{v_{\text{일반}}}
$$

$v_a$는 배치 LP의 값을 정해진 방향으로 미분한 값이다 [정식화].

$$
v_a \;=\; \frac{d}{d\varepsilon}\,L\big(\underbrace{W + \varepsilon\,e_a}_{\text{계좌 } a \text{에 } \varepsilon \text{을 더한다}},\ \underbrace{M + \varepsilon\,w}_{\text{목표도 같은 비중으로 늘린다}}\big)\Big|_{\varepsilon = 0}
$$

| 계좌 | 자리값 $\lambda$ | 한계가치 $v$ | $Z$ | 1만 원 늘려 다시 푼 값 |
|---|---:|---:|---:|---:|
| 일반 | 1.2848 | 1.5822 | 1.0000 | 1.5822 |
| ISA | 1.3099 | 1.6072 | 1.0158 | 1.6072 |
| 연금저축 | 1.2897 | 1.5870 | 1.0031 | 1.5870 |
| IRP | 1.2700 | 1.5674 | 0.9906 | 1.5811 |

IRP는 잔액이 늘면 한도도 $\rho$만큼 늘어나므로 다시 푼 값이 $v_{\text{IRP}} + \rho\,\eta = 1.5811$이다. 등식 하나가 중복이어서 쌍대가격은 유일하지 않지만($\mu_D = 0$으로 고정), $v_a$는 정규화와 무관하다.

## 5. F4 공동 QP (M4)

$$
\underbrace{\omega_i}_{\text{자산 } i \text{의 세후 노출비중}} = \frac{1}{W_0}\sum_a \underbrace{s_a}_{\text{세후 지분}}\,x_{a,i}
$$

$$
\max_{x \ge 0,\ t_{\text{ISA}} \ge 0}\quad \underbrace{\frac{1}{W_0}\left(\sum_a \sum_i c_{a,i}\,x_{a,i} - t_{\text{ISA}}\right)}_{\text{세후 기대가치 (1원당)}} \;-\; \underbrace{\frac{\gamma}{2}\;\omega^{\top}\,\Sigma_T\;\omega}_{\text{위험 벌점}}
$$

$$
\underbrace{\sum_i x_{a,i} = W_a}_{\text{계좌 잔액 }(\lambda_a)}, \qquad \underbrace{\sum_{i \in \mathcal{R}} x_{\text{IRP},i} \le \rho\,W_{\text{IRP}}}_{\text{IRP 한도 }(\eta)}, \qquad \underbrace{\sum_a \sum_{i \in \mathcal{R}} x_{a,i} \le \bar s\,W_0}_{\text{주식형 상한 }(\zeta),\ \bar s = 0.7}
$$

ISA 세금 제약은 F3과 같다. 자산 목표 제약이 빠지고 위험 벌점과 주식형 상한이 들어온다. 공분산은 $\Sigma_T = 10 \times \Sigma_{\text{연간}}$이다.

**최적 조건 [정식화].** 쌍대가격을 $W_0$를 곱한 금액 단위로 적으면 F3의 가격표에서 자산 가격 $\mu_i$ 자리에 "세후 지분 × 한계 위험 벌점"이 들어간다. ISA 칸의 세후계수는 한도 초과분 기준 계수다.

$$
\underbrace{c_{a,i}}_{\text{세후계수}} \;\le\; \underbrace{\lambda_a}_{\text{계좌 자리값}} + \underbrace{s_a\,\gamma\,(\Sigma_T\,\omega)_i}_{\text{세후 지분 × 한계 위험 벌점}} + \underbrace{\zeta\,\mathbf{1}[i \in \mathcal{R}]}_{\text{주식형 상한}} + \underbrace{\eta\,\mathbf{1}[a = \text{IRP},\ i \in \mathcal{R}]}_{\text{IRP 한도}}
$$

$\mathbf{1}[\cdot]$은 조건이 맞으면 1, 아니면 0이다. 담은 칸($x_{a,i} > 0$)에서는 등호가 성립한다.

| $\gamma$ | 세후 노출비중 A · C · D | 세후 기대가치 | 위험 벌점 | 확실성 등가 | $\lambda$ 일반 · ISA · 연금 | $\zeta$ |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 38.0% · 30.2% · 29.6% | 24,059.1 | 1,061.3 | 22,997.8 | — | 0.2582 |
| 4 | 18.7% · 24.5% · 54.6% | 22,292.6 | 1,846.5 | 20,446.1 | 1.2369 · 1.2619 · 1.2247 | 0 |
| 10 | 8.0% · 11.1% · 78.8% | 20,618.9 | 1,687.3 | 18,931.6 | 1.1445 · 1.1695 · 1.1374 | 0 |

$\gamma = 4$의 한계 위험 벌점은 A 0.5281, C 0.4949, D 0.0480이다. 일반계좌에서 A는 $1.7650 - 0.5281 = 1.2369$, D는 $1.2848 - 0.0480 = 1.2369$로 같고, 이 값이 일반계좌의 자리값이다. 위험 벌점의 근거는 확실성 등가의 근사다(M4.6).

$$
\underbrace{CE}_{\text{확실성 등가}} \;\approx\; E[W_T] \;-\; \frac{\gamma}{2}\,\frac{\mathrm{Var}(W_T)}{E[W_T]}
$$

**F3과 F4의 관계.** 배분을 고정하면 F4는 F3과 같은 배치를 준다. 배분을 풀어 주면 $\gamma$가 양을 정하고 자리 순서는 세후계수의 상대적 우위가 정한다. 분리가 깨지는 곳은 차입 금지, IRP 한도, 주식형 상한 세 군데다(M4.6).

## 6. F5 10년 엔진 (M5, M6) [정식화]

II판 M5.2의 여섯 단계와 `model/engine.py`의 계산을 식으로 옮긴다.

### 6.1 상태, 결정, 규칙

$$
\underbrace{S_t}_{\text{연초 상태}} = \Big(\underbrace{x_{a,i}}_{\text{보유금액}},\ \underbrace{B_i}_{\text{취득원가}},\ \underbrace{N}_{\text{ISA 납입원금}},\ \underbrace{Q}_{\text{ISA 비과세 차익}},\ \underbrace{U}_{\text{공제받지 않은 연금 원금}},\ \underbrace{K}_{\text{들어올 환급금}}\Big)
$$

결정은 전략 $\sigma$ 하나다. 배분 $w$와 연도별 납입액 $n^{\text{ISA}}_t$, $n^{\text{PS}}_t$, $n^{\text{IRP}}_t$를 담는다. 배치는 해마다 최적화하지 않고 규칙 $\pi$로 정한다. $\pi$는 연금저축, IRP, ISA 순서로 C, B, D를 먼저 담고(IRP는 위험자산 70%까지) 나머지를 일반계좌에 둔다. F3과 F4에서 찾은 자리 순서다.

### 6.2 연초: 납입과 배치 (단계 ①②)

$$
\underbrace{W_{\text{일반},t}}_{\text{일반계좌 잔액}} = \sum_i x_{\text{일반},i} + \underbrace{K_t}_{\text{환급금}} - \underbrace{\big(n^{\text{ISA}}_t + n^{\text{PS}}_t + n^{\text{IRP}}_t\big)}_{\text{절세계좌 납입}}, \qquad W_{a,t} = \sum_i x_{a,i} + n^{a}_t \quad (a \ne \text{일반})
$$

첫해에는 일반계좌의 보유금액 자리에 현금 $W_0$가 들어간다.

$$
\underbrace{\sum_{s \le t} n^{\text{ISA}}_s \le \min(2{,}000\,t,\ 10{,}000)}_{\text{R3: 이월되는 ISA 한도}}, \qquad \underbrace{n^{\text{PS}}_t + n^{\text{IRP}}_t \le 1{,}800}_{\text{R4: 연금 납입한도}}, \qquad \underbrace{\sum_{i \in \mathcal{R}} w_i \le 0.7}_{\text{위험제약}}
$$

납입액의 합은 일반계좌에 있는 돈을 넘을 수 없다. 넘으면 엔진이 오류로 멈춘다.

$$
\underbrace{M_{i,t}}_{\text{그해 목표금액}} = \underbrace{w_i}_{\text{고정 배분}}\,\sum_a W_{a,t}, \qquad \underbrace{x_t}_{\text{연초 배치}} = \underbrace{\pi}_{\text{배치 규칙}}\big(W_t,\ M_t\big)
$$

$$
\underbrace{\Gamma_t}_{\text{연초 매도의 실현차익}} = \sum_{i \in \{C, D\}} \underbrace{\big(x^{-}_{i} - x_{i}\big)^{+}}_{\text{판 금액}}\,\underbrace{\Big(1 - \frac{B_i}{x^{-}_{i}}\Big)^{+}}_{\text{평균법 차익률}}, \qquad B_i \leftarrow \begin{cases} B_i\,x_i / x^{-}_i & \text{팔 때} \\ B_i + (x_i - x^{-}_i) & \text{살 때} \end{cases}
$$

$x^{-}_i$는 배치를 바꾸기 전 일반계좌의 금액이다.

### 6.3 연중: 수익, 세금, 재투자 (단계 ③④⑤)

$$
\underbrace{I_t}_{\text{그해 과세대상 투자소득}} = \underbrace{\sum_i d_i\,x_{\text{일반},i}}_{\text{분배금 } D_t} + \Gamma_t, \qquad \underbrace{\Phi_t}_{\text{그해 낸 세금과 보험료}} = \Phi(I_t;\,F_0)
$$

$$
\underbrace{x_{\text{일반},i}}_{\text{기말 금액}} \leftarrow (1+g_i)\,x_{\text{일반},i} + \underbrace{\frac{d_i\,x_{\text{일반},i}}{D_t}\,\big(D_t - \Phi_t\big)}_{\text{순분배금 재투자}}, \qquad B_i \leftarrow B_i + \frac{d_i\,x_{\text{일반},i}}{D_t}\,\big(D_t - \Phi_t\big)
$$

순분배금이 음수이면 차익이 없는 자산부터 팔아 세금을 낸다.

$$
x_{a,i} \leftarrow (1+g_i+d_i)\,x_{a,i}\ \ (a \ne \text{일반}), \qquad N \leftarrow N + n^{\text{ISA}}_t, \qquad Q \leftarrow Q + \sum_{i \in \{A,B\}} g_i\,x_{\text{ISA},i}
$$

$$
\underbrace{K_{t+1}}_{\text{다음 해 초 환급금}} = \kappa\,\underbrace{\Big[\min\big(n^{\text{PS}}_t,\,600\big) + \min\big(n^{\text{IRP}}_t,\ 900 - \min(n^{\text{PS}}_t,\,600)\big)\Big]}_{\text{공제대상 납입액}}
$$

$$
\underbrace{U}_{\text{공제받지 않은 원금}} \leftarrow U + \big(n^{\text{PS}}_t + n^{\text{IRP}}_t\big) - \frac{K_{t+1}}{\kappa}
$$

### 6.4 최종 평가

$$
\underbrace{A}_{\text{평가 A}} = \underbrace{\sum_i x_{\text{일반},i} - \big[\Phi(I_T + \Gamma_{\text{끝}}) - \Phi(I_T)\big]}_{\text{일반계좌: 미실현 차익 } \Gamma_{\text{끝}} \text{을 마지막 해에 실현}} + \underbrace{V_{\text{ISA}} - \tau_{\text{ISA}}\big(V_{\text{ISA}} - N - Q - 200\big)^{+}}_{\text{ISA: 과세대상 순이익에서 200을 뺀다}} + \cdots
$$

$$
\cdots + \underbrace{P - 0.165\,(P - U)}_{\text{연금: 공제받지 않은 원금을 빼고 16.5\%}} + \underbrace{K_{T+1}}_{\text{환급채권}}
$$

$P$는 10년 차 말 연금 잔액, $V_{\text{ISA}}$는 ISA 잔액, $\Gamma_{\text{끝}}$은 일반계좌 C·D의 미실현 차익이다. 평가 B는 연금 부분만 다음 현재가치로 바꾼다(M5.5).

$$
\underbrace{PV}_{\text{연금의 현재가치}} = \sum_{k=0}^{19} \frac{\overbrace{P/20}^{\text{해마다 받는 금액}} \times \left(1 - \overbrace{\tau_{P,k}}^{\text{그해 나이의 세율}}\right)}{(1.03)^{k}}
$$

세금을 내기 전의 인수 $\sum_k (1/20)/1.03^k$는 0.7662이고, 55세부터의 세율을 넣으면 0.7257이다.

### 6.5 자금 보존과 탐색

$$
\underbrace{W_0}_{\text{기초자산}} + \underbrace{\sum_t R_t}_{\text{가격상승과 분배금}} + \underbrace{\sum_t K_t}_{\text{받은 환급금}} - \underbrace{\sum_t (T_t + H_t)}_{\text{낸 소득세와 보험료}} = \underbrace{W_{10}}_{\text{10년 차 말 표시잔액}}
$$

S1에서는 15,000 + 9,503.2 − 695.4 − 6.3 = 23,801.6이다.

$$
\max_{\sigma \in \mathcal{S}}\ \ \underbrace{A(\sigma)}_{\text{평가 A}} \quad \text{또는} \quad \underbrace{B(\sigma)}_{\text{평가 B}}, \qquad \underbrace{\sigma}_{\text{전략}} = \big(\underbrace{w}_{\text{배분}},\ \underbrace{n^{\text{ISA}}_t,\ n^{\text{PS}}_t,\ n^{\text{IRP}}_t}_{\text{연도별 납입}}\big), \qquad \underbrace{\pi}_{\text{배치 규칙}} \text{은 고정}
$$

| 전략 | 평가 A | 평가 B (인출기 0%) | 평가 B (인출기 3%) |
|---|---:|---:|---:|
| S1 일반계좌만 | 23,057.5 | 23,057.5 | 23,057.5 |
| S2 일반 + ISA | 23,826.1 | 23,826.1 | 23,826.1 |
| S3 일반 + 연금 | 23,414.0 | 22,062.4 | 24,801.2 |
| S4 전체 계좌 | 23,823.8 | 23,054.8 | 24,613.1 |

엔진은 최적화 문제가 아니라 평가 함수다. 전략의 집합 $\mathcal{S}$를 정해 놓고 격자로 탐색하므로 결과는 "탐색 범위 안에서의 최선"이다. S1의 정적 어림 23,669.4와 엔진 23,057.5의 차이 611.8은 해마다 하는 리밸런싱, 그때 실현되는 차익, 2,000 경계에서 나온다(M5.9).

## 7. 검증은 불변식이다 (M6)

| 불변식 | 식의 어느 성질인가 | 값 |
|---|---|---|
| 경계값 | F1의 $\Delta$는 $F_0 + I \le \bar F$에서 0 | 투자소득 500까지 초과분 0 |
| 분배 없이 가격상승만 | F2에서 $d = 0$이면 A·B의 세금 0 | 최종가치 25,648.1 |
| 가격상승 없이 분배만 | F2에서 $g = 0$이면 $B_T = V_T$ | 차익 0.0 |
| 가격표 | F3의 쌍대 가능성과 상보성 | 12칸 모두 성립 |
| 강쌍대성 | F3의 두 값이 같다 | 23,858.5 |
| 방향 미분 | $v_a$ = 1만 원 늘려 다시 푼 값 | 네 계좌 모두 일치 |
| QP 최적 조건 | F4의 가격표 | $\gamma$ = 1, 4, 10 |
| 자금 보존 | F5의 보존식 | S1–S4 오차 0.01 미만 |
| 불가능한 입력 | F5의 한도 제약 | 오류로 멈춘다 |

## 8. 이전 통합 수학 모형과의 대조

대상은 `08_W13_세금효율투자/09_이전자료_세금효율투자_I/03_…/4_통합수학모형/Unified_Tax_Model_KR.md`와 `unified_tax_model.py`다. `formal_model_check.py`가 두 모형을 같은 입력으로 돌려 비교한다.

### 8.1 같은 것: 숫자 60항목

| 묶음 | 대조한 것 | 항목 수 | 결과 |
|---|---|---:|---|
| F2 | 세후계수 4계좌 × 4자산 | 16 | 같다 |
| F1 | 추가 부담 ($I = 600$, $F_0 = 1{,}500$) | 1 | 같다 |
| F3 | 세후가치, 배치 12칸, $\lambda$, $\mu$, $v$, $Z$ | 28 | 같다 |
| F4 | $\gamma$ = 1, 4, 10의 세후 기대가치, 위험 벌점, 세후 노출 | 15 | 같다 |

### 8.2 다른 것: 범위와 정의

| 항목 | II판 정식화 (이 문서) | 이전 통합 수학 모형 |
|---|---|---|
| 세금 규칙 | [규칙집] 한 벌 | [규칙집]과 [실제 제도](해외주식 22%, 공제 250) 두 벌 |
| 수익률 | 해마다 같다. 손실이 없다 | 변동이 있다. 손실 확정과 선택권의 값을 다룬다 |
| 실현 시점 | 2,000 경계 앞에서 매도를 나누는 문제 하나 | 평가이익의 가격 $\theta$, 한계세율 $m$, 판정식 |
| 10년 문제 | 규칙 $\pi$를 고정한 엔진과 격자 탐색 | 벨만 식과 해마다 푸는 근사 QP [확장 설계] |
| 세후 지분 | 일반계좌와 ISA는 1 | 일반계좌 $1-\tau$로 넓힌 경우도 다룬다 [확장 설계] |
| 최종 평가 | 평가 A(16.5%)와 평가 B(분할수령 현재가치) | 세후계수의 평가 세율 5.5% |
| 자산 | A–E | A–D (예금 없음) |
| 풀이 도구 | LP는 HiGHS, QP는 cvxpy(CLARABEL) | LP는 HiGHS, QP는 SLSQP. 값은 같다 |

### 8.3 주의할 한 곳: "자산 가격"이 두 가지다

| | II판 F3의 $\mu_C$ | 이전 모형 3.4절의 $\pi_C$ |
|---|---|---|
| 값 | 0.4027 | 0.4469 |
| 고정하는 것 | 표시잔액 목표 $\sum_a x_{a,C} = M_C$ | 세후 노출 목표 $\sum_a s_a x_{a,C}$ |
| C의 마지막 1원이 놓이는 자리 | ISA (C 7,500이 연금계좌 4,800을 넘친다) | 연금계좌 ($\gamma = 4$에서는 C 3,893이 연금계좌 안에 든다) |
| 계산 | $1.7126 - 1.3099$ | $(1.6924 - 1.2700) / 0.945$ |

두 값은 모순이 아니다. 고정하는 제약과 마지막 1원의 자리가 다르다. 같은 이유로 연금저축의 자리값도 II판 배치 LP에서는 1.2897이고 세후 노출을 고정한 배치 LP에서는 1.2700이다. 이전 문서 v1.1의 사례 A ⑥-1은 뒤의 값을 "⑤의 LP 자리값"이라고 적어 II판 M3의 값으로 읽힐 수 있었다. v1.2에서 "세후 노출을 고정한 배치 LP의 자리값"으로 고쳤다.

## 9. 재현

```bash
uv run --with numpy --with scipy --with cvxpy python -B formal_model_check.py
```

II판의 `00_과정안내_강의노트/model/`과 이전 모형의 `unified_tax_model.py`를 그대로 불러 쓴다. 검산이 모두 통과하면 "대조 60항목, 다른 항목 0"이 찍힌다.
