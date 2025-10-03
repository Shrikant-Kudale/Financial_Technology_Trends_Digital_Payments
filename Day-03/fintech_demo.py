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
