# Day 07: Double-Entry Bookkeeping & Immutable Ledger Data Modeling (`uuid`)

Scheduled date: 2025-10-07

## Data Model
```text
Account 1---* Line *---1 JournalEntry (id, memo, reverses)
```

## Concepts
- Accounting equation: Assets = Liabilities + Equity.
- Debits increase assets and expenses; credits increase liabilities, equity and income.
- A customer deposit is a **liability** of the bank.
- Immutability: correct errors with reversing entries. This in-memory demo shows the pattern; real systems enforce it in the database and add idempotency keys.

## Invariant
$\sum_k Debit_k = \sum_k Credit_k$ for every entry, so the trial balance sums to zero.

## Standard Library Usage
```python
import uuid
random_id = uuid.uuid4()
stable_id = uuid.uuid5(uuid.NAMESPACE_URL, "https://example.com/order/42")
```

## Practice
1. Add a three-line entry with a fee.
2. Reject a duplicate idempotency key.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 07: Append-only double-entry ledger."""
import uuid
from dataclasses import dataclass
from decimal import Decimal

@dataclass(frozen=True)
class Line:
    account: str
    debit: Decimal = Decimal("0")
    credit: Decimal = Decimal("0")

@dataclass(frozen=True)
class Entry:
    entry_id: str
    memo: str
    lines: tuple
    reverses: str = ""

class Ledger:
    def __init__(self):
        self._entries = []

    def post(self, memo, lines, reverses="") -> Entry:
        """Accept an entry only if debits equal credits."""
        for line in lines:
            if min(line.debit, line.credit) < 0 or (line.debit > 0) == (line.credit > 0):
                raise ValueError("each line needs exactly one positive side")
        debits = sum(line.debit for line in lines)
        credits = sum(line.credit for line in lines)
        if not lines or debits != credits:
            raise ValueError("unbalanced entry")
        entry = Entry(str(uuid.uuid4()), memo, tuple(lines), reverses)
        self._entries.append(entry)
        return entry

    def reverse(self, entry: Entry) -> Entry:
        """Corrections are new entries; history is never edited."""
        if any(e.reverses == entry.entry_id for e in self._entries):
            raise ValueError("already reversed")
        flipped = [Line(x.account, x.credit, x.debit) for x in entry.lines]
        return self.post("Reversal: " + entry.memo, flipped, entry.entry_id)

    def balance(self, account: str) -> Decimal:
        """Debit-positive balance, derived from history."""
        return sum((x.debit - x.credit for e in self._entries
                    for x in e.lines if x.account == account), Decimal("0"))

if __name__ == "__main__":
    book = Ledger()
    amount = Decimal("1000.00")
    # A deposit raises the bank's cash (asset) and what it owes (liability).
    deposit = book.post("Deposit", [Line("cash", debit=amount),
                                    Line("deposit:asha", credit=amount)])
    print(book.balance("cash"), book.balance("deposit:asha"))
    book.reverse(deposit)
    print(book.balance("cash"), book.balance("deposit:asha"))
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
