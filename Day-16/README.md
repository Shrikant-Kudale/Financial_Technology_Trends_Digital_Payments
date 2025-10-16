# Day 16: Alternative Credit Scoring — Cash-Flow Underwriting & Scorecard Points

Scheduled date: 2025-10-16

## Pipeline
```text
Consented bank data -> features -> model (log-odds) -> points -> policy decision -> monitoring
```

## Scorecard Formulas
- Good:bad odds $= p_{good}/(1-p_{good})$
- $Score = Offset + Factor \cdot \ln(odds)$
- $Factor = PDO / \ln 2$
- $Offset = BaseScore - Factor \cdot \ln(BaseOdds)$
- $WoE_i = \ln(\%good_i / \%bad_i)$, $IV = \sum_i (\%good_i - \%bad_i) WoE_i$

With base 600 at 50:1 and PDO 20, odds of 100:1 score 620.

## Responsible Use
Obtain consent, avoid protected attributes and their proxies, test for bias, and give reasons for adverse decisions. The coefficients here are invented.

## Standard Library Usage
```python
import math, statistics
print(math.log(50), statistics.pstdev([1, 2, 3]))
```

## Practice
1. Add a rent-regularity feature.
2. Compute WoE for three income bands.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 16: Cash-flow features and a points-based credit scorecard."""
import math
import statistics

# Illustrative coefficients, not fitted to real data. Model predicts
# log-odds of being good: intercept + sum(coef * feature).
INTERCEPT = 0.2
COEFS = {"savings_rate": 3.0, "volatility": -2.0, "bounces": -0.7}

BASE_SCORE, BASE_ODDS, PDO = 600, 50, 20
FACTOR = PDO / math.log(2)
OFFSET = BASE_SCORE - FACTOR * math.log(BASE_ODDS)

def features(months) -> dict:
    """months holds (inflow, outflow, bounced_payments) per month."""
    inflows = [m[0] for m in months]
    total_in = sum(inflows)
    if total_in <= 0:
        raise ValueError("no income observed")
    return {
        "savings_rate": (total_in - sum(m[1] for m in months)) / total_in,
        "volatility": statistics.pstdev(inflows) / statistics.mean(inflows),
        "bounces": sum(m[2] for m in months),
    }

def log_odds(feats: dict) -> float:
    return INTERCEPT + sum(COEFS[k] * feats[k] for k in COEFS)

def score(feats: dict) -> int:
    return round(OFFSET + FACTOR * log_odds(feats))

def probability_of_default(feats: dict) -> float:
    return 1 / (1 + math.exp(log_odds(feats)))

def reasons(feats: dict) -> dict:
    """Points each feature adds or removes, for explainability."""
    return {k: round(FACTOR * COEFS[k] * feats[k], 1) for k in COEFS}

if __name__ == "__main__":
    steady = [(60000, 42000, 0), (61000, 43000, 0), (59000, 41000, 0)]
    erratic = [(80000, 78000, 1), (15000, 30000, 2), (50000, 49000, 0)]
    for name, history in (("steady", steady), ("erratic", erratic)):
        f = features(history)
        print(name, "score:", score(f),
              f"PD: {probability_of_default(f):.1%}")
        print("  ", reasons(f))
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
