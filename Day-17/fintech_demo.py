"""Day 17: Risk profiling and threshold-based portfolio rebalancing."""
from decimal import Decimal, ROUND_HALF_UP

# Illustrative model portfolios; not investment advice.
MODELS = {
    "conservative": {"equity": "0.30", "debt": "0.60", "gold": "0.10"},
    "balanced": {"equity": "0.55", "debt": "0.35", "gold": "0.10"},
    "growth": {"equity": "0.75", "debt": "0.15", "gold": "0.10"},
}

def risk_profile(answers: dict) -> str:
    """Each answer is scored 1 (cautious) to 5 (comfortable with risk).

    A short horizon caps risk regardless of attitude.
    """
    if not all(1 <= v <= 5 for v in answers.values()):
        raise ValueError("scores must be between 1 and 5")
    average = sum(answers.values()) / len(answers)
    if answers["horizon"] <= 1 or average < 2.5:
        return "conservative"
    return "balanced" if average < 4 else "growth"

def weights(holdings: dict) -> dict:
    total = sum(holdings.values())
    return {k: v / total for k, v in holdings.items()}

def rebalance(holdings: dict, profile: str, band=Decimal("0.05")) -> dict:
    """Trade back to target only if some asset drifts beyond the band.

    Positive values mean buy; negative values mean sell.
    """
    target = {k: Decimal(v) for k, v in MODELS[profile].items()}
    current = weights(holdings)
    if all(abs(current[k] - target[k]) <= band for k in target):
        return {}
    total = sum(holdings.values())
    return {k: (total * target[k] - holdings[k]).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP) for k in target}

if __name__ == "__main__":
    answers = {"horizon": 4, "loss_tolerance": 3, "income_stability": 4}
    profile = risk_profile(answers)
    holdings = {"equity": Decimal("720000"), "debt": Decimal("220000"),
                "gold": Decimal("60000")}
    print("Profile:", profile)
    print({k: f"{v:.1%}" for k, v in weights(holdings).items()})
    trades = rebalance(holdings, profile)
    print("Trades:", {k: str(v) for k, v in trades.items()})
    after = {k: holdings[k] + trades.get(k, 0) for k in holdings}
    print("After:", rebalance(after, profile) or "within band")
