# Day 04: Card Networks (4-Party Model), Interchange Fees & Tokenization (`secrets`)

Scheduled date: 2025-10-04

## Architecture (Four-Party Model)
```text
Cardholder <-> Issuer bank <-> Card network <-> Acquirer bank <-> Merchant
```
Flow: authorization (seconds), clearing (batch), settlement (later), disputes and chargebacks.

## Concepts
- **MDR** is what the merchant pays. It contains **interchange** (to issuer), **scheme fees** and **acquirer margin**.
- **Tokenization** swaps the card number (PAN) for a surrogate restricted by merchant or device. It narrows PCI DSS exposure.
- Rates in the demo are illustrative; regulation caps or changes them by market.

## Formulas
$MDR = IC + SF + AM$ and $Net_{merchant} = A(1 - MDR)$

## Standard Library Usage
```python
import secrets, base64
token = secrets.token_hex(16)
blob = base64.urlsafe_b64encode(token.encode()).decode()  # encoding, not encryption
```

## Practice
1. Add a fixed per-transaction fee.
2. Add token expiry and revocation.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 04: Four-party card model, interchange split and tokenization."""
import secrets
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")

def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)

def luhn_valid(pan: str) -> bool:
    """Luhn checksum catches typing errors; it is not a security control."""
    total = 0
    for index, char in enumerate(reversed(pan)):
        digit = int(char)
        if index % 2 == 1:
            digit = digit * 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0

def split_fees(amount, mdr, interchange, scheme):
    """MDR covers interchange, scheme fee and the acquirer margin."""
    mdr_fee = money(amount * mdr)
    issuer = money(amount * interchange)
    network = money(amount * scheme)
    return {
        "merchant_receives": amount - mdr_fee,
        "issuer": issuer,
        "network": network,
        "acquirer": mdr_fee - issuer - network,
    }

class TokenVault:
    """Maps random tokens to card numbers; merchants keep only tokens."""

    def __init__(self):
        self._store = {}

    def tokenize(self, pan: str, merchant: str) -> str:
        if not (pan.isdigit() and luhn_valid(pan)):
            raise ValueError("invalid card number")
        token = "tok_" + secrets.token_urlsafe(18)
        self._store[token] = (pan, merchant)
        return token

    def detokenize(self, token: str, merchant: str) -> str:
        pan, owner = self._store[token]
        if owner != merchant:
            raise PermissionError("token is bound to another merchant")
        return pan

if __name__ == "__main__":
    vault = TokenVault()
    test_pan = "4111111111111111"  # public test number
    token = vault.tokenize(test_pan, "shop-1")
    print("Token:", token, "| last four:", test_pan[-4:])
    print(split_fees(Decimal("1000.00"), Decimal("0.020"),
                     Decimal("0.014"), Decimal("0.002")))
    try:
        vault.detokenize(token, "shop-2")
    except PermissionError as error:
        print("Blocked:", error)
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
