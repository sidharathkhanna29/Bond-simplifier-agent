def compare_to_baseline(analytics: dict, alt_yield_annual: float):
    y = analytics["ytm_annual"]
    diff = y - alt_yield_annual
    verdict = "beats" if diff > 0 else "falls short of"
    return {
        "bond_ytm": y,
        "alt_yield": alt_yield_annual,
        "diff": diff,
        "summary": f"Bond {verdict} the baseline by {abs(diff):.2%}."
    }
