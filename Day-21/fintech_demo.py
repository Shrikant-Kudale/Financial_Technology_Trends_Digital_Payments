"""Day 21: Fractional units, round-up savings and goal-based SIP."""
from decimal import Decimal, ROUND_CEILING, ROUND_DOWN

PAISA = Decimal("0.01")

def fractional_units(amount: Decimal, nav: Decimal) -> Decimal:
    """Units are truncated so the investor never receives unpaid units."""
    return (amount / nav).quantize(Decimal("0.0001"), rounding=ROUND_DOWN)

def round_up(spends, step=Decimal("10")) -> Decimal:
    """Spare change from rounding each purchase up to the next step."""
    spare = Decimal("0")
    for spend in spends:
        ceiling = (spend / step).to_integral_value(ROUND_CEILING) * step
        spare += ceiling - spend
    return spare

def sip_future_value(monthly: Decimal, annual: Decimal, months: int):
    """Contributions at the start of each month (annuity due)."""
    rate = annual / 12
    if rate == 0:
        return monthly * months
    growth = ((1 + rate) ** months - 1) / rate
    return (monthly * growth * (1 + rate)).quantize(PAISA)

def required_sip(goal: Decimal, annual: Decimal, months: int) -> Decimal:
    """Invert the future value formula, rounding up to protect the goal."""
    rate = annual / 12
    if rate == 0:
        return (goal / months).quantize(PAISA, rounding=ROUND_CEILING)
    factor = ((1 + rate) ** months - 1) / rate * (1 + rate)
    return (goal / factor).quantize(PAISA, rounding=ROUND_CEILING)

if __name__ == "__main__":
    print("Units:", fractional_units(Decimal("500"), Decimal("1432.57")))
    spends = [Decimal(s) for s in ("43", "119.50", "260", "7.25")]
    print("Round-up savings:", round_up(spends))
    goal = Decimal("1000000")
    for annual in ("0", "0.08", "0.12"):
        need = required_sip(goal, Decimal(annual), 120)
        print(f"return {annual}: monthly SIP {need}")
    print("Check:", sip_future_value(
        required_sip(goal, Decimal("0.08"), 120), Decimal("0.08"), 120))
