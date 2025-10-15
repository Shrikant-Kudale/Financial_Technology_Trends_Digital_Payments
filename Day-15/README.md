# Day 15: Digital Lending, P2P Platforms & Buy-Now-Pay-Later (BNPL) Economics

Scheduled date: 2025-10-15

## Architecture
```text
Borrower <-> Platform (KYC, scoring, servicing) <-> Lender / P2P investors
BNPL: Shopper -> pays in parts;  Provider -> pays merchant upfront minus fee
```

## Concepts
- P2P lenders bear credit risk; the platform matches and services. Check current RBI rules for NBFC-P2P and digital lending.
- BNPL can be free to the shopper yet costly through late fees and over-borrowing.

## Formulas
- Expected loss: $EL = PD \times LGD \times EAD$
- Contribution: revenue $-$ funding $-$ credit loss $-$ operating cost
- Effective annual rate: $(1+i)^{12}-1$, where $i$ solves $\sum_t CF_t/(1+i)^t = 0$

## Standard Library Usage
```python
from datetime import date, timedelta
print(date(2025, 10, 15) + timedelta(days=14))
```

## Practice
1. Add a late fee and recompute the borrower's rate.
2. Find the break-even loss rate.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 15: BNPL schedules and lender unit economics."""
from datetime import date, timedelta
from decimal import Decimal, ROUND_DOWN

PAISA = Decimal("0.01")

def pay_in_n(amount: Decimal, start: date, parts: int = 4, gap: int = 14):
    """Equal instalments; the last one absorbs the rounding remainder."""
    base = (amount / parts).quantize(PAISA, rounding=ROUND_DOWN)
    schedule = [(start + timedelta(days=gap * i), base) for i in range(parts)]
    due, _ = schedule[-1]
    schedule[-1] = (due, amount - base * (parts - 1))
    return schedule

def irr(cashflows, low=0.0, high=1.0) -> float:
    """Periodic rate with NPV zero, found by bisection (floats are fine)."""
    def npv(rate):
        return sum(cf / (1 + rate) ** i for i, cf in enumerate(cashflows))
    if npv(low) * npv(high) > 0:
        raise ValueError("rate not bracketed")
    for _ in range(100):
        mid = (low + high) / 2
        if npv(low) * npv(mid) <= 0:
            high = mid
        else:
            low = mid
    return (low + high) / 2

def contribution(amount, merchant_fee, funding_rate, loss_rate, ops_cost,
                 days=42):
    """Profit per order; funding days approximate average exposure."""
    revenue = amount * merchant_fee
    funding = amount * funding_rate * Decimal(days) / Decimal(365)
    losses = amount * loss_rate
    return (revenue - funding - losses - ops_cost).quantize(PAISA)

if __name__ == "__main__":
    for due, value in pay_in_n(Decimal("4999.99"), date(2025, 10, 15)):
        print(due, value)
    for loss in ("0.01", "0.03", "0.06"):
        result = contribution(Decimal("5000"), Decimal("0.05"),
                              Decimal("0.12"), Decimal(loss), Decimal("20"))
        print("loss", loss, "contribution", result)
    # Borrower receives 10000 and repays 3 x 3500 monthly.
    monthly = irr([10000, -3500, -3500, -3500])
    print(f"Monthly {monthly:.3%}, effective annual {(1 + monthly) ** 12 - 1:.2%}")
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
