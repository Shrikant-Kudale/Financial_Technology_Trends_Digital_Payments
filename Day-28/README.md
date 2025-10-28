# Day 28: Green FinTech — ESG Scoring & Carbon Footprint Transaction Calculators

Scheduled date: 2025-10-28

## Pipeline
```text
Card / UPI transaction -> merchant category -> emission factor -> estimate -> user insight
```

## Formulas
- Emissions $= \sum_i spend_i \times factor_{c(i)}$
- ESG $= \sum_k w_k s_k$ with $\sum_k w_k = 1$
- Coverage $=$ spend with a factor / total spend

## Limits
Spend-based estimates are coarse. ESG ratings differ across providers; disclose methods and avoid greenwashing. Demo factors are invented.

## Standard Library Usage
```python
import json
from decimal import Decimal
factors = json.loads('{"fuel": 2.5}', parse_float=Decimal)
```

## Practice
1. Load factors from a versioned JSON file.
2. Test how weights change a ranking of three firms.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 28: Transaction carbon estimates and a weighted ESG score."""
from decimal import Decimal

# Invented kg CO2e per 100 currency units, for teaching only.
FACTORS = {"fuel": "2.50", "air_travel": "1.80", "groceries": "0.60",
           "electricity": "1.40", "public_transport": "0.30"}
ESG_WEIGHTS = {"environment": 0.4, "social": 0.3, "governance": 0.3}

def footprint(transactions) -> dict:
    """Spend-based estimate; unknown categories are reported, not ignored."""
    totals, unknown = {}, []
    for category, amount in transactions:
        if category not in FACTORS:
            unknown.append(category)
            continue
        kg = amount / 100 * Decimal(FACTORS[category])
        totals[category] = totals.get(category, Decimal("0")) + kg
    covered = sum(a for c, a in transactions if c in FACTORS)
    spend = sum(a for _, a in transactions)
    return {"by_category": totals,
            "total_kg": sum(totals.values(), Decimal("0")),
            "coverage": covered / spend if spend else Decimal("0"),
            "unknown": unknown}

def esg_score(pillars: dict, weights=ESG_WEIGHTS) -> float:
    """Weighted mean of 0-100 pillar scores."""
    if abs(sum(weights.values()) - 1) > 1e-9:
        raise ValueError("weights must sum to 1")
    if not all(0 <= pillars[k] <= 100 for k in weights):
        raise ValueError("scores must be between 0 and 100")
    return sum(pillars[k] * w for k, w in weights.items())

if __name__ == "__main__":
    spend = [("fuel", Decimal("3000")), ("groceries", Decimal("5000")),
             ("public_transport", Decimal("800")), ("misc", Decimal("1200"))]
    result = footprint(spend)
    for category, kg in result["by_category"].items():
        print(f"{category}: {kg:.2f} kg")
    print(f"Total: {result['total_kg']:.2f} kg, "
          f"coverage: {result['coverage']:.0%}, unknown: {result['unknown']}")
    firm = {"environment": 55, "social": 70, "governance": 82}
    print("Base ESG:", round(esg_score(firm), 2))
    tilted = {"environment": 0.6, "social": 0.2, "governance": 0.2}
    print("E-tilted:", round(esg_score(firm, tilted), 2))
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
