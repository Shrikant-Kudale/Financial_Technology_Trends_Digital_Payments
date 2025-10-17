# Day 17: Robo-Advisory — Risk Profiling & Automated Portfolio Rebalancing

Scheduled date: 2025-10-17

## Architecture
```text
Questionnaire -> risk profile -> target allocation -> order generation -> monitoring -> rebalance
```

## Formulas
- Drift: $d_i = w_i - w_i^*$
- Trade: $T_i = V w_i^* - H_i$, with $\sum_i T_i = 0$ before rounding
- Two-asset variance: $\sigma_p^2 = w_1^2\sigma_1^2 + w_2^2\sigma_2^2 + 2w_1w_2\rho\sigma_1\sigma_2$
- Sharpe ratio: $(R_p - R_f)/\sigma_p$

## Concepts
Suitability, disclosure and registration rules apply to real advisers. Rebalancing has tax and transaction costs.

## Standard Library Usage
```python
import json
from decimal import Decimal
target = json.loads('{"equity": "0.55"}')
print(Decimal(target["equity"]))
```

## Practice
1. Rebalance using only new contributions.
2. Add a minimum trade size.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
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
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
