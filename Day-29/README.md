# Day 29: Embedded Finance & Banking-as-a-Service (BaaS) Platforms

Scheduled date: 2025-10-29

## Layers
```text
End user -> Brand app (embedded finance) -> BaaS platform (APIs) -> Licensed sponsor bank
```

## Concepts
- Embedded payments, lending and insurance appear inside non-financial journeys.
- The licensed entity stays accountable; partner oversight, reconciliation and clear customer disclosure matter.
- Tenant isolation and idempotency are essential.

## Formula
Platform revenue $= TPV \times take\ rate + subscription\ fees$

## Standard Library Usage
```python
import secrets, hashlib
key = secrets.token_urlsafe(32)
stored = hashlib.sha256(key.encode()).hexdigest()  # suitable for high-entropy keys
```

## Practice
1. Reject an idempotency key reused with a different amount.
2. Add per-partner rate limits.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 29: A minimal Banking-as-a-Service sponsor-bank gateway."""
import hashlib
import hmac
import secrets
import uuid
from decimal import Decimal

class BaaSPlatform:
    """Partners call the platform; a licensed bank holds the accounts."""

    def __init__(self):
        self.partners, self.accounts, self.processed = {}, {}, {}

    def onboard(self, name, scopes):
        """Return the API key once; store only its hash."""
        key = secrets.token_urlsafe(32)
        digest = hashlib.sha256(key.encode()).hexdigest()
        self.partners[name] = {"hash": digest, "scopes": set(scopes)}
        return key

    def _authorise(self, partner, key, scope):
        record = self.partners.get(partner)
        digest = hashlib.sha256(key.encode()).hexdigest()
        if not record or not hmac.compare_digest(record["hash"], digest):
            raise PermissionError("bad credentials")
        if scope not in record["scopes"]:
            raise PermissionError("scope not granted")

    def open_account(self, partner, key, kyc_passed: bool):
        self._authorise(partner, key, "accounts")
        if not kyc_passed:
            raise ValueError("KYC required")
        account = str(uuid.uuid4())
        self.accounts[account] = {"owner": partner, "balance": Decimal("0")}
        return account

    def fund(self, partner, key, account, amount, idem_key):
        """Repeating an idempotency key returns the first result."""
        self._authorise(partner, key, "payments")
        if self.accounts[account]["owner"] != partner:
            raise PermissionError("not your account")
        if amount <= 0:
            raise ValueError("amount must be positive")
        cache_key = (partner, idem_key)
        if cache_key not in self.processed:
            self.accounts[account]["balance"] += amount
            self.processed[cache_key] = self.accounts[account]["balance"]
        return self.processed[cache_key]

if __name__ == "__main__":
    platform = BaaSPlatform()
    key = platform.onboard("ride-app", ["accounts", "payments"])
    wallet = platform.open_account("ride-app", key, kyc_passed=True)
    for _ in range(2):
        print(platform.fund("ride-app", key, wallet, Decimal("500"), "top-1"))
    other = platform.onboard("shop-app", ["payments"])
    try:
        platform.fund("shop-app", other, wallet, Decimal("1"), "x")
    except PermissionError as error:
        print("Blocked:", error)
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
