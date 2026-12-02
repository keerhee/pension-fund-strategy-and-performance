"""M5 10년 현금흐름 엔진과 평가 A·B. 금액 단위는 만 원."""
import rules as R

PREF = {"연금저축": ["C", "B", "D", "E", "A"], "IRP": ["C", "B", "D", "E", "A"], "ISA": ["C", "B", "D", "E", "A"]}


def place(bal, target):
    """배치 규칙: 연금저축 → IRP → ISA 순서로 C, B, D를 먼저 담고 나머지는 일반계좌에 둔다."""
    left = dict(target)
    x = {a: {i: 0.0 for i in target} for a in R.ACC}
    for acc in ("연금저축", "IRP", "ISA"):
        room = bal.get(acc, 0.0)
        if room <= 1e-12:
            continue
        risk_room = R.IRP_RISK * room if acc == "IRP" else room
        for i in [j for j in PREF[acc] if j in target]:
            amt = min(left[i], room, risk_room) if i in R.RISK else min(left[i], room)
            x[acc][i] += amt; left[i] -= amt; room -= amt
            if i in R.RISK:
                risk_room -= amt
        if room > 1e-6:
            raise ValueError(f"{acc}: 한도 안에서 채울 자산이 모자란다 (남은 자리 {room:.1f})")
    for i in target:
        x["일반"][i] = left[i]
    return x


def contrib_plan(strat, t, isa_paid):
    isa = strat.get("isa", 0) if t <= strat.get("isa_years", 0) else 0
    isa_room = min(R.ISA_YEAR * t, R.ISA_TOTAL) - isa_paid        # 못 쓴 연간 한도는 이월
    if isa > isa_room + 1e-9:
        raise ValueError(f"{t}년 차 ISA 납입 {isa}이 한도 {isa_room}을 넘는다")
    pen_on = t <= strat.get("pen_years", 0)
    ps = strat.get("ps", 0) if pen_on else 0
    irp = strat.get("irp", 0) if pen_on else 0
    if ps + irp > R.PEN_YEAR + 1e-9:
        raise ValueError("연금 납입이 연 1,800을 넘는다")
    return isa, ps, irp


def annuity_pv(pen_val, pen_nonded, age0, ret_w=0.0):
    """평가 B: age0부터 20년 균등 수령(연초 수령), 인출기 수익률 ret_w, 할인율 3%."""
    n = R.PAY_YEARS
    if ret_w == 0:
        pay = pen_val / n
    else:
        pay = pen_val * ret_w / (1 - (1 + ret_w) ** -n) / (1 + ret_w)
    left, pv, tax_sum, sched = pen_nonded, 0.0, 0.0, []
    for k in range(n):
        age = age0 + k
        free = min(pay, left); left -= free
        taxable = pay - free
        rate = R.TAU_LUMP if taxable > 1500 else R.annuity_rate(age)
        tax = rate * taxable
        pv += (pay - tax) / (1 + R.DISC) ** k
        tax_sum += tax
        sched.append(dict(age=age, pay=pay, taxable=taxable, rate=rate, net=pay - tax, pv=(pay - tax) / (1 + R.DISC) ** k))
    return pv, tax_sum, pay, sched


def simulate(P, strat, rebalance=True):
    T, W0, F0, A_ = P["T"], P["W0"], P["F0"], P["assets"]
    alloc = {i: w for i, w in strat.get("alloc", P["alloc"]).items() if w > 0}
    if sum(alloc[i] for i in alloc if i in R.RISK) > P["stock_cap"] + 1e-9:
        raise ValueError("주식형 비중이 위험제약을 넘는다")
    val = {a: {i: 0.0 for i in alloc} for a in R.ACC}
    basis = {i: 0.0 for i in alloc}
    isa_principal = isa_exempt = isa_paid = 0.0
    nonded = {"연금저축": 0.0, "IRP": 0.0}
    refund_in = 0.0
    sums = dict(T=0.0, H=0.0, refund=0.0, gross=0.0)
    rows = []
    for t in range(1, T + 1):
        # ① 연초 자산 확인, ② 매도·납입·배분
        gen = sum(val["일반"].values()) + (W0 if t == 1 else 0.0) + refund_in
        sums["refund"] += refund_in
        isa, ps, irp = contrib_plan(strat, t, isa_paid)
        if isa + ps + irp > gen + 1e-9:
            raise ValueError(f"{t}년 차 납입 재원이 모자란다")
        bal = {"일반": gen - isa - ps - irp, "ISA": sum(val["ISA"].values()) + isa,
               "연금저축": sum(val["연금저축"].values()) + ps, "IRP": sum(val["IRP"].values()) + irp}
        Wtot = sum(bal.values())
        if rebalance or t == 1:
            des = place(bal, {i: alloc[i] * Wtot for i in alloc})
        else:                                   # 재조정 없이 줄어든 만큼만 비례 매도
            des = {a: dict(val[a]) for a in R.ACC}
            cur = sum(val["일반"].values())
            for i in alloc:
                des["일반"][i] = val["일반"][i] * bal["일반"] / cur if cur > 0 else alloc[i] * bal["일반"]
        realized = 0.0
        for i in alloc:
            cur, new = val["일반"][i], des["일반"][i]
            if new < cur - 1e-12:
                if R.TYPE[i] == "div":
                    realized += max(0.0, (cur - new) * (1 - basis[i] / cur))
                basis[i] *= new / cur
            else:
                basis[i] += new - cur
        val = des
        snap = {a: dict(des[a]) for a in R.ACC}
        isa_principal += isa; isa_paid += isa
        ded_ps = min(ps, R.DED_PS)
        ded_irp = min(irp, R.DED_ALL - ded_ps)
        nonded["연금저축"] += ps - ded_ps
        nonded["IRP"] += irp - ded_irp
        start = {a: sum(val[a].values()) for a in R.ACC}
        # ③ 가격상승과 분배금
        dist = {i: A_[i]["d"] * val["일반"][i] for i in alloc}
        gain_all = sum((A_[i]["g"] + A_[i]["d"]) * val[a][i] for a in R.ACC for i in alloc)
        sums["gross"] += gain_all
        for i in alloc:
            val["일반"][i] *= 1 + A_[i]["g"]
        # ④ 세금과 보험료, ⑤ 순분배금 재투자
        gross_dist = sum(dist.values())
        I = gross_dist + realized
        Tt, Ht = R.T_add(I, F0), R.H_add(I, F0)
        net = gross_dist - Tt - Ht
        if net >= 0:
            for i in alloc:
                share = dist[i] / gross_dist * net if gross_dist > 0 else 0.0
                val["일반"][i] += share; basis[i] += share
        else:                                   # 분배금으로 모자라면 차익이 없는 자산부터 판다
            need = -net
            for i in [j for j in ("D", "E", "A", "B") if j in alloc]:
                s = min(need, val["일반"][i])
                if s > 0:
                    basis[i] *= (val["일반"][i] - s) / val["일반"][i]
                    val["일반"][i] -= s; need -= s
            if need > 1e-6:
                raise ValueError(f"{t}년 차 세금 재원이 모자란다")
        sums["T"] += Tt; sums["H"] += Ht
        for i in alloc:
            if R.TYPE[i] == "dom":
                isa_exempt += A_[i]["g"] * val["ISA"][i]
            for a in ("ISA", "연금저축", "IRP"):
                val[a][i] *= 1 + A_[i]["g"] + A_[i]["d"]
        refund_in = R.KAPPA * (ded_ps + ded_irp)
        end = {a: sum(val[a].values()) for a in R.ACC}
        rows.append(dict(year=t, age=P["age"] + t - 1, isa_in=isa, ps_in=ps, irp_in=irp, realized=realized,
                         dist=gross_dist, I=I, over=R.over(I, F0), T=Tt, H=Ht, refund_next=refund_in,
                         **{f"start_{a}": start[a] for a in R.ACC}, **{f"end_{a}": end[a] for a in R.ACC},
                         stock_share=sum(snap[a][i] for a in R.ACC for i in alloc if i in R.RISK) / Wtot,
                         place=snap))
    # 자금 보존: 기초자산 + 수익 + 받은 환급금 - 낸 세금·보험료 = 기말자산
    end_total = sum(sum(val[a].values()) for a in R.ACC)
    conserve = W0 + sums["gross"] + sums["refund"] - sums["T"] - sums["H"] - end_total
    # ---- 최종 평가 ----
    I10 = rows[-1]["I"]
    g_final = sum(max(0.0, val["일반"][i] - basis[i]) for i in alloc if R.TYPE[i] == "div")
    T_fin = R.T_add(I10 + g_final, F0) - R.T_add(I10, F0)
    H_fin = R.H_add(I10 + g_final, F0) - R.H_add(I10, F0)
    gen_net = sum(val["일반"].values()) - T_fin - H_fin
    isa_val = sum(val["ISA"].values())
    isa_taxable = isa_val - isa_principal - isa_exempt
    isa_tax = R.TAU_ISA * max(0.0, isa_taxable - R.ISA_EXEMPT)
    isa_net = isa_val - isa_tax
    pen_val = sum(val[a][i] for a in ("연금저축", "IRP") for i in alloc)
    pen_nonded = nonded["연금저축"] + nonded["IRP"]
    pen_tax_A = R.TAU_LUMP * (pen_val - pen_nonded)
    receivable = refund_in
    A = gen_net + isa_net + pen_val - pen_tax_A + receivable
    pv, tax_sum, pay, sched = annuity_pv(pen_val, pen_nonded, P["age"] + T, 0.0)
    B = gen_net + isa_net + pv + receivable
    approx = gen_net + isa_net + pen_val * (1 - 0.055) + receivable
    pv3 = annuity_pv(pen_val, pen_nonded, P["age"] + T, R.DISC)[0]
    B3 = gen_net + isa_net + pv3 + receivable
    return dict(rows=rows, A=A, B=B, B3=B3, approx=approx, gen_end=sum(val["일반"].values()), gen_net=gen_net,
                g_final=g_final, T_fin=T_fin, H_fin=H_fin, isa_val=isa_val, isa_taxable=isa_taxable,
                isa_tax=isa_tax, isa_net=isa_net, pen_val=pen_val, pen_nonded=pen_nonded, pen_tax_A=pen_tax_A,
                pen_pv=pv, pen_tax_B=tax_sum, pay=pay, sched=sched, receivable=receivable,
                T_sum=sums["T"] + T_fin, H_sum=sums["H"] + H_fin, T_run=sums["T"], H_run=sums["H"],
                refund_sum=sums["refund"] + receivable, gross=sums["gross"], end_total=end_total,
                conserve=conserve, basis=dict(basis), val={a: dict(val[a]) for a in R.ACC})
