from __future__ import annotations
from dataclasses import dataclass
from datetime import date
from dateutil.relativedelta import relativedelta

@dataclass
class BondParams:
    face_value: float
    price: float
    coupon_rate_annual: float
    coupon_frequency: int
    settlement_date: date
    maturity_date: date
    day_count: str = "30/360"

def generate_cashflows(p: BondParams):
    cf = []
    period_months = 12 // p.coupon_frequency
    d = p.settlement_date
    while d < p.maturity_date:
        d += relativedelta(months=+period_months)
        amount = p.face_value * p.coupon_rate_annual / p.coupon_frequency
        if d >= p.maturity_date:
            amount += p.face_value
        cf.append((d, amount))
    return cf

def price_from_yield(p: BondParams, y):
    cf = generate_cashflows(p)
    f = p.coupon_frequency
    return sum(amt / ((1 + y / f) ** i) for i, (_, amt) in enumerate(cf, start=1))

def ytm_solve(p: BondParams, tol=1e-8, max_iter=200):
    lo, hi = 0.0, 0.5
    plo = price_from_yield(p, lo) - p.price
    phi = price_from_yield(p, hi) - p.price
    if plo * phi > 0:
        # rough fallback
        n = max(1, len(generate_cashflows(p)))
        approx = (p.face_value * p.coupon_rate_annual + (p.face_value - p.price)/n) / ((p.face_value + p.price)/2)
        return max(0.0, approx)
    for _ in range(max_iter):
        mid = 0.5 * (lo + hi)
        pmid = price_from_yield(p, mid) - p.price
        if abs(pmid) < tol:
            return mid
        if plo * pmid < 0:
            hi, phi = mid, pmid
        else:
            lo, plo = mid, pmid
    return mid  # last mid

def durations_and_convexity(p: BondParams, y):
    cf = generate_cashflows(p)
    f = p.coupon_frequency
    pv = 0.0
    weighted = 0.0
    convex = 0.0
    for i, (_, amt) in enumerate(cf, start=1):
        disc = (1 + y / f) ** i
        pv_i = amt / disc
        pv += pv_i
        t = i / f
        weighted += t * pv_i
        convex += pv_i * t * (t + 1/f)
    macaulay = (weighted / pv) if pv > 0 else 0.0
    modified = macaulay / (1 + y / f) if (1 + y / f) != 0 else 0.0
    convexity = convex / (pv * (1 + y / f)**2) if pv != 0 else 0.0
    return macaulay, modified, convexity, cf

def analyze_bond(payload):
    p = BondParams(**payload.model_dump())
    y = ytm_solve(p)
    macaulay, modified, convexity, cf = durations_and_convexity(p, y)
    warnings = []
    if modified > 7:
        warnings.append("High interest-rate sensitivity (duration).")
    if p.coupon_rate_annual < 0.02:
        warnings.append("Low coupon; greater price volatility.")
    return {
        "ytm_annual": y,
        "macaulay_duration": macaulay,
        "modified_duration": modified,
        "convexity": convexity,
        "cashflows": [{"date": d.isoformat(), "amount": round(a, 2)} for d, a in cf],
        "warnings": warnings,
    }
