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
