# Day 13: Central Bank Digital Currencies (CBDC) — Retail vs. Wholesale Architectures

Scheduled date: 2025-10-13

## Architectures
```text
Wholesale: Central bank <-> banks (interbank and securities settlement)
Retail:    Central bank -> intermediaries -> public wallets (two-tier)
```

## Design Choices
| Dimension | Options |
|---|---|
| Access | Account-based or token-based |
| Ledger | Centralised or distributed |
| Privacy | Tiered by value and risk |
| Offline | Secure hardware, with double-spend risk |

- A CBDC is a direct central bank liability; commercial bank deposits and UPI balances are not.
- Holding limits and zero interest help limit bank disintermediation.

## Invariant
$\sum_i balance_i = issued - redeemed$

## Standard Library Usage
```python
import secrets
serial = secrets.token_hex(16)   # 128 random bits
```

## Practice
1. Add redemption back to the central bank.
2. Discuss privacy versus AML needs.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 13: Two-tier retail CBDC with holding limits and token mode."""
import secrets
from decimal import Decimal

class CentralBank:
    """Issues currency to intermediaries, who distribute it to users."""

    def __init__(self, holding_limit: Decimal):
        self.issued = Decimal("0")
        self.balances = {}
        self.limit = holding_limit
        self.retail = set()

    def open_wallet(self, name: str, retail: bool = True):
        self.balances[name] = Decimal("0")
        if retail:
            self.retail.add(name)

    def issue(self, intermediary: str, amount: Decimal):
        if amount <= 0 or intermediary in self.retail:
            raise ValueError("issue positive amounts to intermediaries only")
        self.balances[intermediary] += amount
        self.issued += amount

    def transfer(self, source: str, target: str, amount: Decimal):
        if amount <= 0 or self.balances[source] < amount:
            raise ValueError("invalid amount or insufficient funds")
        if source == target:
            raise ValueError("source and target must differ")
        if target in self.retail and self.balances[target] + amount > self.limit:
            raise ValueError("holding limit exceeded")
        self.balances[source] -= amount
        self.balances[target] += amount

class TokenRegistry:
    """Bearer-style token: whoever presents the secret can redeem once."""

    def __init__(self):
        self.live = {}

    def mint(self, value: Decimal) -> str:
        serial = secrets.token_hex(16)
        self.live[serial] = value
        return serial

    def redeem(self, serial: str) -> Decimal:
        if serial not in self.live:
            raise ValueError("unknown or already spent token")
        return self.live.pop(serial)

if __name__ == "__main__":
    cb = CentralBank(holding_limit=Decimal("100000"))
    cb.open_wallet("bank-a", retail=False)
    cb.open_wallet("meera")
    cb.issue("bank-a", Decimal("500000"))
    cb.transfer("bank-a", "meera", Decimal("2500"))
    assert sum(cb.balances.values()) == cb.issued
    print(cb.balances)
    tokens = TokenRegistry()
    note = tokens.mint(Decimal("500"))
    print("Redeemed:", tokens.redeem(note))
    try:
        tokens.redeem(note)
    except ValueError as error:
        print("Double spend blocked:", error)
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
