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
