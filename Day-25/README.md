# Day 25: Real-Time Payment Fraud Detection — Velocity Checks & Geo-Anomaly Rules

Scheduled date: 2025-10-25

## Architecture
```text
Payment request -> feature store (recent activity) -> rules + model -> ALLOW / STEP_UP / BLOCK -> feedback
```

## Formulas
- Velocity: events per user in a sliding window
- Haversine: $d = 2R\arcsin\sqrt{\sin^2\frac{\Delta\phi}{2} + \cos\phi_1\cos\phi_2\sin^2\frac{\Delta\lambda}{2}}$
- Speed check: $d/\Delta t > v_{max}$
- Precision $= TP/(TP+FP)$; recall $= TP/(TP+FN)$

## Concepts
Latency budgets are tight. VPNs and shared devices cause false positives, so prefer step-up authentication for medium risk.

## Standard Library Usage
```python
from collections import deque
window = deque()
window.append(1)
window.popleft()
```

## Practice
1. Add a per-day amount velocity rule.
2. Tune thresholds against labelled events.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 25: Real-time fraud scoring with velocity and geo rules."""
import math
from collections import defaultdict, deque

def haversine_km(a, b) -> float:
    """Great-circle distance between (latitude, longitude) points."""
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * math.asin(math.sqrt(h))

class FraudEngine:
    """Keeps short per-user state; events must arrive in time order."""

    def __init__(self):
        self.recent = defaultdict(deque)
        self.last = {}
        self.devices = defaultdict(set)

    def score(self, user, ts, amount, place, device):
        reasons, points = [], 0
        window = self.recent[user]
        while window and ts - window[0] > 60:
            window.popleft()
        window.append(ts)
        if len(window) > 3:
            reasons.append("velocity")
            points += 40
        if user in self.last:
            prev_ts, prev_place = self.last[user]
            distance = haversine_km(prev_place, place)
            hours = max(ts - prev_ts, 1) / 3600
            if distance > 100 and distance / hours > 900:
                reasons.append("impossible_travel")
                points += 50
        if self.devices[user] and device not in self.devices[user]:
            reasons.append("new_device")
            points += 20
        if amount > 50000:
            reasons.append("high_amount")
            points += 20
        action = "BLOCK" if points >= 70 else "STEP_UP" if points >= 40 else "ALLOW"
        if action == "ALLOW":
            # Only trusted events update the location and device profile.
            self.last[user] = (ts, place)
            self.devices[user].add(device)
        return {"action": action, "score": points, "reasons": reasons}

if __name__ == "__main__":
    engine = FraudEngine()
    delhi, london = (28.61, 77.21), (51.51, -0.13)
    for ts in (0, 10, 20, 30):
        print(engine.score("u1", ts, 500, delhi, "phone"))
    print(engine.score("u1", 600, 90000, london, "unknown"))
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
