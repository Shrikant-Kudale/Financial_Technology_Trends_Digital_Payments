# Day 14: Cross-Border Remittances, SWIFT gpi & Stablecoin Settlement Rails

Scheduled date: 2025-10-14

## Architecture
```text
Correspondent: Bank A -> Intermediary (nostro/vostro) -> Bank B   (SWIFT carries messages, not money)
Stablecoin:    Fiat on-ramp -> token transfer -> fiat off-ramp
```

## Concepts
- **SWIFT gpi** adds end-to-end tracking through a UETR, fee transparency and faster processing.
- Stablecoins carry reserve, de-peg, issuer and regulatory risk; legality differs by country.
- Demo prices are invented and do not rank real providers.

## Formula
Total cost $\% = 1 - \dfrac{amount\ received}{amount\ sent \times mid\ rate}$

## Standard Library Usage
```python
import uuid
from decimal import Decimal
print(uuid.uuid4(), (Decimal("100") * Decimal("85.00")))
```

## Practice
1. Find the break-even amount between two routes.
2. List compliance checks at each hop.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 14: Compare illustrative cross-border remittance routes."""
import uuid
from decimal import Decimal, ROUND_HALF_UP

# All fees, spreads and times are invented teaching values.
ROUTES = {
    "correspondent": {"fixed": "15", "pct": "0.000", "spread": "0.020",
                      "hops": ["sender bank", "correspondent", "receiver bank"],
                      "hours": 24},
    "fintech": {"fixed": "2", "pct": "0.005", "spread": "0.006",
                "hops": ["provider", "local payout"], "hours": 1},
    "stablecoin": {"fixed": "1", "pct": "0.002", "spread": "0.012",
                   "hops": ["on-ramp", "chain", "off-ramp"], "hours": 2},
}
MID_RATE = Decimal("85.00")  # illustrative INR per USD

def quote(route: str, usd: Decimal) -> dict:
    """Total cost includes explicit fees and the hidden FX spread."""
    cfg = ROUTES[route]
    fee = Decimal(cfg["fixed"]) + usd * Decimal(cfg["pct"])
    if usd <= fee:
        raise ValueError("amount does not cover fees")
    rate = MID_RATE * (1 - Decimal(cfg["spread"]))
    received = ((usd - fee) * rate).quantize(Decimal("0.01"), ROUND_HALF_UP)
    cost_pct = (1 - received / (usd * MID_RATE)) * 100
    return {"route": route, "inr": received,
            "cost_pct": cost_pct.quantize(Decimal("0.01")),
            "hours": cfg["hours"]}

def track(route: str) -> dict:
    """gpi-style tracking: one end-to-end reference across all hops."""
    reference = str(uuid.uuid4())
    events = [f"{step + 1}. {hop}: processed"
              for step, hop in enumerate(ROUTES[route]["hops"])]
    return {"uetr": reference, "events": events}

if __name__ == "__main__":
    for amount in (Decimal("100"), Decimal("5000")):
        print("Send USD", amount)
        results = [quote(name, amount) for name in ROUTES]
        for row in sorted(results, key=lambda r: r["inr"], reverse=True):
            print(" ", row["route"], row["inr"], f"{row['cost_pct']}%",
                  f"{row['hours']}h")
    print(track("correspondent"))
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
