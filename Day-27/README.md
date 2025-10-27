# Day 27: Cloud-Native Core Banking & Event-Driven Payment Microservices

Scheduled date: 2025-10-27

## Architecture
```text
API -> [payment.requested] -> Debit service -> [funds.debited] -> Credit service -> [completed]
                                                      on failure -> [credit.failed] -> Refund
```

## Patterns
- **Saga** with compensating actions, **transactional outbox**, **idempotent consumer**, dead-letter queue.
- Brokers commonly deliver at least once, so deduplicate.
- This single-process demo does not provide durability or crash recovery.

## Metrics
Availability of serial dependencies $A = \prod_i A_i$. Little's law: $L = \lambda W$.

## Standard Library Usage
```python
import uuid, json
event = {"id": str(uuid.uuid4()), "type": "payment.requested"}
print(json.dumps(event))
```

## Practice
1. Add retries with a dead-letter list.
2. Rebuild balances by replaying events.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 27: Event-driven payment saga with idempotent consumers."""
import uuid
from collections import deque
from decimal import Decimal

class Bus:
    """In-memory queue standing in for a durable message broker."""

    def __init__(self):
        self.queue, self.handlers, self.log = deque(), {}, []

    def subscribe(self, topic, handler):
        self.handlers[topic] = handler

    def publish(self, topic, data, event_id=None):
        self.queue.append((event_id or str(uuid.uuid4()), topic, data))

    def run(self):
        seen = set()  # a real consumer persists this with its state change
        while self.queue:
            event_id, topic, data = self.queue.popleft()
            if event_id in seen:
                continue
            seen.add(event_id)
            self.log.append((topic, data["payment"]))
            if topic in self.handlers:
                self.handlers[topic](data)

balances = {"asha": Decimal("1000"), "ravi": Decimal("100")}
bus = Bus()

def debit(data):
    if balances[data["payer"]] < data["amount"]:
        bus.publish("payment.failed", data)
        return
    balances[data["payer"]] -= data["amount"]
    bus.publish("funds.debited", data)

def credit(data):
    if data["payee"] not in balances:
        bus.publish("credit.failed", data)
        return
    balances[data["payee"]] += data["amount"]
    bus.publish("payment.completed", data)

def refund(data):
    """Compensating action instead of a distributed transaction."""
    balances[data["payer"]] += data["amount"]
    bus.publish("payment.reversed", data)

if __name__ == "__main__":
    bus.subscribe("payment.requested", debit)
    bus.subscribe("funds.debited", credit)
    bus.subscribe("credit.failed", refund)
    ok = {"payment": "p1", "payer": "asha", "payee": "ravi",
          "amount": Decimal("200")}
    bus.publish("payment.requested", ok, event_id="evt-1")
    bus.publish("payment.requested", ok, event_id="evt-1")  # duplicate
    bus.publish("payment.requested", {**ok, "payment": "p2", "payee": "ghost"})
    bus.run()
    print(balances)
    for record in bus.log:
        print(record)
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
