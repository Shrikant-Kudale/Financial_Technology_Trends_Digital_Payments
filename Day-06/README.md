# Day 06: Precision Financial Arithmetic in Python (`decimal.Decimal` vs. Float Pitfalls)

Scheduled date: 2025-10-06

## Pipeline
```text
Input string -> Decimal -> high-precision calculation -> quantize at a defined step -> store
```

## Concepts
- Binary floats cannot represent most decimal fractions exactly.
- Always construct from `str` or `int`.
- Rounding policy is a business rule: **half-even** reduces bias; **half-up** is common on invoices.
- Many ledgers store integer minor units (paise, cents).

## Formulas
- Compound amount: $A = P\left(1+\dfrac{r}{m}\right)^{mt}$
- EMI: $E = \dfrac{P r (1+r)^n}{(1+r)^n - 1}$ with monthly rate $r$

## Standard Library Usage
```python
from decimal import Decimal, getcontext, ROUND_HALF_UP
getcontext().prec = 28
print(Decimal("10.005").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
```

## Practice
1. Build an amortisation schedule whose final balance is exactly zero.
2. Allocate a total by unequal weights.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 06: Exact money arithmetic with decimal.Decimal."""
from decimal import (Decimal, ROUND_DOWN, ROUND_HALF_EVEN, ROUND_HALF_UP,
                     localcontext)

PAISA = Decimal("0.01")

def round_money(value: Decimal, mode=ROUND_HALF_EVEN) -> Decimal:
    return value.quantize(PAISA, rounding=mode)

def allocate(total: Decimal, parts: int) -> list:
    """Split an amount so that the shares add back to the exact total."""
    if parts <= 0 or total < 0 or total != total.quantize(PAISA):
        raise ValueError("need a non-negative 2dp total and positive parts")
    base = (total / parts).quantize(PAISA, rounding=ROUND_DOWN)
    shares = [base] * parts
    leftover = int((total - base * parts) / PAISA)
    for index in range(leftover):
        shares[index] += PAISA
    return shares

def compound(principal: Decimal, annual: Decimal, years: int, freq: int = 12):
    """A = P(1 + r/m)^(m*t), rounded only at the end."""
    with localcontext() as ctx:
        ctx.prec = 34
        factor = (Decimal(1) + annual / freq) ** (freq * years)
        return round_money(principal * factor)

def emi(principal: Decimal, annual: Decimal, months: int) -> Decimal:
    """Equated monthly instalment for a reducing-balance loan."""
    rate = annual / Decimal(12)
    if rate == 0:
        return round_money(principal / months, ROUND_HALF_UP)
    growth = (1 + rate) ** months
    return round_money(principal * rate * growth / (growth - 1), ROUND_HALF_UP)

if __name__ == "__main__":
    print("float :", 0.1 + 0.2, 0.1 + 0.2 == 0.3)
    print("Decimal:", Decimal("0.1") + Decimal("0.2"))
    # Constructing from a float copies its binary error.
    print("From float:", Decimal(0.1))
    for raw in ("2.345", "2.355"):
        value = Decimal(raw)
        print(raw, "even:", round_money(value),
              "half-up:", round_money(value, ROUND_HALF_UP))
    shares = allocate(Decimal("100.00"), 3)
    print(shares, "sum =", sum(shares))
    print("Compound:", compound(Decimal("100000"), Decimal("0.08"), 5))
    print("EMI:", emi(Decimal("500000"), Decimal("0.105"), 36))
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
