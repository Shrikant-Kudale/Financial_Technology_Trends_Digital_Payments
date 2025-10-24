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
