# Day 03: Unified Payments Interface (UPI) Architecture, VPA & Two-Factor Auth Flow

Scheduled date: 2025-10-03

## Architecture
```text
Payer app (PSP) -> NPCI UPI switch -> Remitter bank (verify PIN, debit)
                                   -> Beneficiary bank (credit) -> status to both apps
```

## Protocols & Concepts
- **VPA** (`name@handle`) hides account number and IFSC.
- **Two factors:** a bound device (possession) plus UPI PIN (knowledge). On-device biometric options have also been introduced; check current NPCI rules.
- **Push** is initiated by the payer; a **collect** request is initiated by the payee and is subject to tighter rules.
- Timeouts leave a *pending* state that must be resolved by status check and reconciliation, not blind retry.

## Metrics
Technical decline rate $= TD / N$; business decline rate $= BD / N$; success rate $= 1 - TDR - BDR$ (assuming no pending items).

## Standard Library Usage
```python
import hashlib, hmac, uuid
ref = uuid.uuid4().hex
a = hashlib.sha256(b"payload").digest()
print(ref, hmac.compare_digest(a, a))
```

## Practice
1. Add a per-transaction limit.
2. Lock the account after three wrong PIN attempts.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 03: Simplified UPI push-payment flow (teaching simulation only)."""
import hashlib
import hmac
import re
import secrets
import uuid
from decimal import Decimal

VPA_PATTERN = re.compile(r"^[a-z0-9.\-_]{2,256}@[a-z]{2,64}$")

# Demo registry: the real mapping lives with PSPs and NPCI.
ACCOUNTS = {
    "asha@demobank": {"balance": Decimal("5000.00"), "device": "dev-77"},
    "ravi@testbank": {"balance": Decimal("800.00"), "device": "dev-12"},
}
SALT = secrets.token_bytes(16)

def pin_hash(pin: str) -> bytes:
    """Slow salted hash. Real UPI PINs are verified inside bank HSMs."""
    return hashlib.pbkdf2_hmac("sha256", pin.encode(), SALT, 100_000)

PIN_STORE = {"asha@demobank": pin_hash("4821")}

def valid_vpa(vpa: str) -> bool:
    return bool(VPA_PATTERN.match(vpa))

def pay(payer, payee, amount: Decimal, device: str, pin: str) -> dict:
    """Run validation, two factors, then debit and credit."""
    txn = {"txn_id": uuid.uuid4().hex, "amount": str(amount)}
    if not (valid_vpa(payer) and valid_vpa(payee)):
        return {**txn, "status": "INVALID_VPA"}
    if payer not in ACCOUNTS or payee not in ACCOUNTS or payer == payee:
        return {**txn, "status": "UNKNOWN_PARTY"}
    # Factor 1: possession of the bound device.
    if ACCOUNTS[payer]["device"] != device:
        return {**txn, "status": "DEVICE_NOT_BOUND"}
    # Factor 2: knowledge of the PIN, compared in constant time.
    if not hmac.compare_digest(PIN_STORE.get(payer, b""), pin_hash(pin)):
        return {**txn, "status": "BAD_PIN"}
    if amount <= 0 or ACCOUNTS[payer]["balance"] < amount:
        return {**txn, "status": "DECLINED_FUNDS"}
    ACCOUNTS[payer]["balance"] -= amount
    ACCOUNTS[payee]["balance"] += amount
    return {**txn, "status": "SUCCESS"}

if __name__ == "__main__":
    args = ("asha@demobank", "ravi@testbank", Decimal("250.00"))
    print(pay(*args, device="dev-77", pin="4821"))
    print(pay(*args, device="dev-99", pin="4821"))
    print(pay(*args, device="dev-77", pin="0000"))
    print({vpa: str(a["balance"]) for vpa, a in ACCOUNTS.items()})
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
