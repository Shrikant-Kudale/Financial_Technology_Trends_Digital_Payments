"""Day 30: Take rate, CAC, LTV, churn and payback."""
from decimal import Decimal

def take_rate(net_revenue: Decimal, tpv: Decimal) -> Decimal:
    return net_revenue / tpv if tpv else Decimal("0")

def cac(marketing_spend: Decimal, new_customers: int) -> Decimal:
    if new_customers <= 0:
        raise ValueError("need new customers")
    return marketing_spend / new_customers

def churn(start_customers: int, lost: int) -> Decimal:
    return Decimal(lost) / Decimal(start_customers)

def ltv(monthly_revenue, gross_margin, monthly_churn,
        monthly_discount=Decimal("0.01")) -> Decimal:
    """Discounted margin over a geometrically decaying customer.

    First month margin arrives now, so the sum is m(1+d)/(d+c).
    """
    if monthly_discount + monthly_churn <= 0:
        raise ValueError("churn plus discount must be positive")
    margin = monthly_revenue * gross_margin
    return margin * (1 + monthly_discount) / (monthly_discount + monthly_churn)

def payback_months(acquisition_cost, monthly_revenue, gross_margin):
    """Simple payback, ignoring churn and discounting."""
    return acquisition_cost / (monthly_revenue * gross_margin)

if __name__ == "__main__":
    tpv, revenue = Decimal("50000000"), Decimal("450000")
    print(f"Take rate: {take_rate(revenue, tpv):.2%}")
    cost = cac(Decimal("600000"), 1500)
    arpu, margin = Decimal("120"), Decimal("0.60")
    print("CAC:", cost)
    for lost in (200, 500, 1000):
        c = churn(10000, lost)
        value = ltv(arpu, margin, c)
        print(f"churn {c:.0%}: LTV {value:.2f}, LTV/CAC {value / cost:.2f}")
    print(f"Payback: {payback_months(cost, arpu, margin):.1f} months")
