# Day 20: InsurTech — Telematics, Parametric Insurance & Actuarial Risk Pooling

Scheduled date: 2025-10-20

## Architecture
```text
Sensors / weather index -> ingestion -> rating or trigger engine -> premium / automatic claim
```

## Formulas
- Pure premium $= frequency \times severity$
- Gross premium $= \dfrac{pure}{1 - load}$
- Pooled standard deviation per policy: $L\sqrt{p(1-p)/n}$
- Loss ratio $=$ claims / earned premium; combined ratio adds expense ratio

## Concepts
Parametric cover pays on an index, so it is fast but has **basis risk**: the payout may differ from actual loss. Telematics raises privacy and fairness questions.

## Standard Library Usage
```python
import math
print(math.sqrt(0.08 * 0.92 / 10000))
```

## Practice
1. Price the parametric cover from ten years of invented rainfall.
2. Show what correlated claims do to pooling.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 20: Telematics pricing, parametric payout and risk pooling."""
import math

def expected_premium(frequency, severity, expense_load=0.25):
    """Gross premium so that the load is a share of the premium."""
    if not 0 <= expense_load < 1:
        raise ValueError("load must be in [0, 1)")
    return frequency * severity / (1 - expense_load)

def telematics_factor(km, harsh_brakes, night_share):
    """Illustrative rating factor, bounded to protect customers."""
    per_100 = harsh_brakes / max(km, 1) * 100
    factor = 0.85 + 0.05 * per_100 + 0.30 * night_share
    return min(max(factor, 0.80), 1.50)

def parametric_payout(rain_mm, trigger=100.0, exit_=40.0, limit=50000.0):
    """Drought cover: pays linearly as rainfall falls below the trigger."""
    if rain_mm >= trigger:
        return 0.0
    share = (trigger - rain_mm) / (trigger - exit_)
    return limit * min(share, 1.0)

def pool_risk(n, probability, loss):
    """Mean and standard deviation of loss per policy.

    Assumes independent, identical risks. Catastrophes break this.
    """
    mean = probability * loss
    std = loss * math.sqrt(probability * (1 - probability) / n)
    return mean, std

if __name__ == "__main__":
    base = expected_premium(0.08, 40000)
    print(f"Base premium: {base:.2f}")
    drivers = {"careful": (900, 2, 0.05), "risky": (900, 40, 0.40)}
    for name, profile in drivers.items():
        factor = telematics_factor(*profile)
        print(name, round(factor, 3), round(base * factor, 2))
    for rain in (130, 80, 40, 10):
        print("rain", rain, "payout", round(parametric_payout(rain), 2))
    for size in (100, 10000, 1000000):
        mean, std = pool_risk(size, 0.08, 40000)
        print(f"n={size:>7} mean={mean:.0f} std per policy={std:.2f}")
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
