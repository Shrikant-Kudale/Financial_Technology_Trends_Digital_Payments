# Day 31: Capstone — Mini UPI Payment Gateway with Merkle Ledger & AML Fraud Filter

Scheduled date: 2025-10-31

## Capstone Architecture
```text
Client --signed request--> Gateway: verify HMAC -> idempotency -> validate
   -> AML filter -> debit/credit -> append ledger -> Merkle root (anchor externally)
```

## Formulas
- Success rate $=$ successful / submitted
- Conservation: $\sum balances_{before} = \sum balances_{after}$
- Merkle parent: $H(0x01 \,\|\, L \,\|\, R)$

## Scope and Limits
An educational, single-process, in-memory model. It is not connected to UPI and is not production ready: no PIN handling, persistence, concurrency control, or regulatory compliance. Review results are held, not settled.

## Standard Library Usage
```python
import uuid, json
from decimal import Decimal
req = {"ref": uuid.uuid4().hex, "amount": str(Decimal("10.00"))}
print(json.dumps(req, sort_keys=True))
```

## Practice
1. Add inclusion proofs from Day 10.
2. Add velocity and geo checks from Day 25.
3. Write unit tests for duplicate and tampered requests.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 31 capstone: mini UPI gateway, AML filter and Merkle ledger."""
import hashlib
import hmac
import json
import secrets
import uuid
from decimal import Decimal

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def merkle_root(items) -> str:
    """Domain-separated tree; an unpaired node is promoted."""
    level = [sha(b"\x00" + i.encode()) for i in items] or [sha(b"")]
    while len(level) > 1:
        level = [sha(b"\x01" + (level[i] + level[i + 1]).encode())
                 if i + 1 < len(level) else level[i]
                 for i in range(0, len(level), 2)]
    return level[0]

class Gateway:
    def __init__(self, balances):
        self.balances = dict(balances)
        self.key = secrets.token_bytes(32)  # shared demo client key
        self.ledger, self.results = [], {}

    def sign(self, request: dict) -> str:
        data = json.dumps(request, sort_keys=True).encode()
        return hmac.new(self.key, data, hashlib.sha256).hexdigest()

    def screen(self, payer, amount: Decimal):
        """Illustrative AML and velocity rules."""
        if amount > Decimal("100000"):
            return "REVIEW_LARGE_VALUE"
        near = [r for r in self.ledger if r["payer"] == payer
                and Decimal(r["amount"]) >= Decimal("45000")]
        if amount >= Decimal("45000") and len(near) >= 2:
            return "REVIEW_STRUCTURING"
        return None

    def pay(self, request: dict, signature: str) -> str:
        if not hmac.compare_digest(self.sign(request), signature):
            return "REJECT_SIGNATURE"
        ref, fingerprint = request["ref"], self.sign(request)
        if ref in self.results:  # idempotent retry
            old_print, status = self.results[ref]
            return status if old_print == fingerprint else "REJECT_REF_REUSE"
        payer, payee = request["payer"], request["payee"]
        amount = Decimal(request["amount"])
        if payer not in self.balances or payee not in self.balances or payer == payee:
            status = "REJECT_PARTY"
        elif not amount.is_finite() or amount <= 0 or amount > self.balances[payer]:
            status = "REJECT_AMOUNT"
        else:
            status = self.screen(payer, amount) or "SUCCESS"
        if status == "SUCCESS":
            self.balances[payer] -= amount
            self.balances[payee] += amount
            self.ledger.append(dict(request))
        self.results[ref] = (fingerprint, status)
        return status

    def root(self) -> str:
        return merkle_root([json.dumps(r, sort_keys=True) for r in self.ledger])

if __name__ == "__main__":
    gw = Gateway({"asha@demo": Decimal("500000"), "ravi@demo": Decimal("0")})
    for value in ("250.00", "48000", "49000", "47000", "150000"):
        req = {"ref": uuid.uuid4().hex, "payer": "asha@demo",
               "payee": "ravi@demo", "amount": value}
        print(value, gw.pay(req, gw.sign(req)))
    anchor = gw.root()
    print("Balances:", gw.balances, "\nRoot:", anchor)
    gw.ledger[0]["amount"] = "1.00"
    print("Tamper detected:", gw.root() != anchor)
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
