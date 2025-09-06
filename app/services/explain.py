def explain_bond(analytics: dict, payload) -> str:
    y = analytics["ytm_annual"]
    dur = analytics["modified_duration"]
    pros, cons = [], []
    if y > payload.coupon_rate_annual:
        pros.append("Potential discount value (YTM above coupon).")
    else:
        pros.append("Stable coupon income.")
    if dur > 7:
        cons.append("Sensitive to rate moves (high duration).")
    if payload.coupon_rate_annual < 0.02:
        cons.append("Low coupon; more principal-dependence at maturity.")
    return (
        f"{payload.coupon_frequency}x coupon bond, est. YTM {y:.2%}, modified duration {dur:.2f}. "
        f"Pros: {('; '.join(pros) or 'Income-generating security')}. "
        f"Cons: {('; '.join(cons) or 'Standard rate risk')}."
    )
