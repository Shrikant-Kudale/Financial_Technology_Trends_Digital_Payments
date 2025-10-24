# Day 24: Anti-Money Laundering (AML) — Structuring/Smurfing Rule Detection

Scheduled date: 2025-10-24

## Pipeline
```text
Transactions -> screening and rules -> alerts -> analyst investigation -> report to FIU if warranted
```

## Concepts
- Stages of laundering: placement, layering, integration.
- **Structuring / smurfing** splits value to avoid reporting thresholds.
- An alert is a lead for human review, not proof of wrongdoing.
- Reporting thresholds and timelines are set by law; demo values are synthetic.

## Rules and Metrics
- Structuring: $count\{0.9T \le a < T\} \ge k$ within window $W$
- Precision $= TP/(TP+FP)$, recall $= TP/(TP+FN)$

## Standard Library Usage
```python
from collections import defaultdict
from datetime import timedelta
buckets = defaultdict(list)
buckets["A1"].append(timedelta(days=1))
```

## Practice
1. Add a rapid in-and-out rule.
2. Measure precision on labelled synthetic data.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 24: Detect possible structuring and fan-in with simple rules."""
from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal

# Illustrative threshold and tuning values for synthetic data.
THRESHOLD = Decimal("50000")
NEAR = Decimal("0.90")
WINDOW = timedelta(days=3)

def group_by(transactions, key):
    groups = defaultdict(list)
    for txn in sorted(transactions, key=lambda t: t["time"]):
        groups[txn[key]].append(txn)
    return groups

def structuring_alerts(transactions, min_count=3):
    """Several just-below-threshold cash deposits in a short window."""
    near = [t for t in transactions if t["type"] == "cash"
            and THRESHOLD * NEAR <= t["amount"] < THRESHOLD]
    alerts = []
    for account, items in group_by(near, "to").items():
        for i, first in enumerate(items):
            window = [t for t in items[i:]
                      if t["time"] - first["time"] <= WINDOW]
            if len(window) >= min_count:
                alerts.append({"rule": "STRUCTURING", "account": account,
                               "count": len(window),
                               "total": sum(t["amount"] for t in window)})
                break
    return alerts

def fan_in_alerts(transactions, min_sources=4):
    """Many distinct senders into one account within the window."""
    alerts = []
    transfers = [t for t in transactions if t["type"] == "transfer"]
    for account, items in group_by(transfers, "to").items():
        for first in items:
            sources = {t["from"] for t in items
                       if timedelta(0) <= t["time"] - first["time"] <= WINDOW}
            if len(sources) >= min_sources:
                alerts.append({"rule": "FAN_IN", "account": account,
                               "sources": len(sources)})
                break
    return alerts

if __name__ == "__main__":
    start = datetime(2025, 10, 1, 10, 0)
    data = [{"type": "cash", "from": "cash", "to": "A1",
             "amount": Decimal(v), "time": start + timedelta(hours=20 * i)}
            for i, v in enumerate(("49000", "48500", "49900"))]
    data += [{"type": "transfer", "from": f"S{i}", "to": "M9",
              "amount": Decimal("9000"), "time": start + timedelta(hours=i)}
             for i in range(5)]
    for alert in structuring_alerts(data) + fan_in_alerts(data):
        print(alert)
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
