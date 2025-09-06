from fastapi import APIRouter
from pydantic import BaseModel
from datetime import date
from ..services.analytics import analyze_bond
from ..services.compare import compare_to_baseline
from ..services.explain import explain_bond

router = APIRouter()

class BondInput(BaseModel):
    face_value: float = 1000.0
    price: float
    coupon_rate_annual: float  # 0.05 for 5%
    coupon_frequency: int = 2  # 1,2,4
    settlement_date: date
    maturity_date: date
    day_count: str = "30/360"

@router.post("/analyze")
def analyze(payload: BondInput):
    analytics = analyze_bond(payload)
    analytics["explanation"] = explain_bond(analytics, payload)
    return analytics

class CompareInput(BondInput):
    alt_yield_annual: float = 0.04

@router.post("/compare")
def compare(payload: CompareInput):
    analytics = analyze_bond(payload)
    result = compare_to_baseline(analytics, payload.alt_yield_annual)
    return result
