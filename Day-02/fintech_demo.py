"""Day 02: Gross (RTGS) versus deferred net (batch) settlement."""
from collections import defaultdict
from decimal import Decimal

# (payer bank, payee bank, amount in INR)
PAYMENTS = [
    ("A", "B", Decimal("500000")),
    ("B", "C", Decimal("350000")),
    ("C", "A", Decimal("400000")),
    ("A", "C", Decimal("100000")),
    ("B", "A", Decimal("250000")),
]

def gross_liquidity(payments):
    """RTGS settles each payment individually, so values simply add up."""
    return sum((amt for _, _, amt in payments), Decimal("0"))

def net_positions(payments):
    """Positive means the bank receives; negative means it must pay."""
    positions = defaultdict(Decimal)
    for payer, payee, amt in payments:
        positions[payer] -= amt
        positions[payee] += amt
    return dict(positions)

def net_liquidity(positions):
    """Only net debtors need to fund the settlement cycle."""
    return sum((-p for p in positions.values() if p < 0), Decimal("0"))

def netting_efficiency(gross, net):
    """Share of gross value that netting removes from funding needs."""
    return (Decimal("1") - net / gross) if gross else Decimal("0")

def choose_rail(amount: Decimal, instant: bool) -> str:
    """Teaching heuristic only; check current RBI/NPCI limits."""
    if instant and amount <= Decimal("500000"):
        return "IMPS"
    if amount >= Decimal("200000"):
        return "RTGS"
    return "NEFT"

if __name__ == "__main__":
    gross = gross_liquidity(PAYMENTS)
    positions = net_positions(PAYMENTS)
    net = net_liquidity(positions)
    assert sum(positions.values()) == 0, "netting must balance"
    print("Gross value:", gross)
    print("Net positions:", positions)
    print("Net funding:", net)
    print(f"Netting efficiency: {netting_efficiency(gross, net):.2%}")
    for amount, fast in (("1000", True), ("900000", False), ("5000", False)):
        print(amount, "->", choose_rail(Decimal(amount), fast))
