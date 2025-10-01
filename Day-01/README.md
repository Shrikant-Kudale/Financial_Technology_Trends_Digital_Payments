# Day 01: Evolution of FinTech (FinTech 1.0 to 4.0) & Digital Banking Unbundling

Scheduled date: 2025-10-01

## Architecture
```text
Universal bank:  [Payments | Lending | Deposits | Wealth | Insurance]
                                   |  unbundling
Specialists:     [UPI app] [Digital lender] [Neo-bank] [Robo] [InsurTech]
                                   |  rebundling
Super-app / embedded platform:     one interface, many licensed providers
```

## Core Concepts
- **FinTech 1.0** built global financial links; **2.0** digitised banks; **3.0** brought non-bank challengers; **4.0** embeds finance inside other products.
- **Unbundling** attacks one profitable product. **Rebundling** recombines products to lower acquisition cost.
- Licensed activities (deposit taking, insurance underwriting) usually stay with regulated entities.

## Formula
Revenue at risk: $R_{risk} = \sum_i R_i \cdot s_i$, where $s_i$ is the share of product $i$ lost to challengers.

## Standard Library Usage
```python
import json
profile = {"era": "3.0", "channels": ["mobile", "api"]}
text = json.dumps(profile, sort_keys=True)   # stable key order
assert json.loads(text) == profile
```

## Practice
1. Add a sixth product line and its challenger.
2. Which product has the largest revenue at risk, and why?

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 01: Model FinTech eras and the unbundling of a universal bank."""
import json
from dataclasses import dataclass, asdict

# Era boundaries follow the commonly cited Arner-Barberis-Buckley framing,
# extended with a "4.0" label that is used informally in industry.
@dataclass(frozen=True)
class Era:
    name: str
    start: int
    driver: str

ERAS = [
    Era("FinTech 1.0", 1866, "Telegraph and transatlantic cable"),
    Era("FinTech 2.0", 1967, "ATMs, electronic payments, online banking"),
    Era("FinTech 3.0", 2008, "Smartphones, APIs, start-up challengers"),
    Era("FinTech 4.0", 2018, "Embedded finance, AI, open ecosystems"),
]

# Each bank product line and the specialist model that competes with it.
UNBUNDLED = {
    "payments": "UPI apps and wallets",
    "lending": "digital lenders and BNPL",
    "investing": "robo-advisors",
    "remittance": "cross-border specialists",
    "insurance": "InsurTech platforms",
}

def era_for(year: int) -> str:
    """Return the latest era that had started by the given year."""
    matches = [era.name for era in ERAS if era.start <= year]
    return matches[-1] if matches else "Pre-FinTech"

def revenue_at_risk(revenue: dict, share_lost: dict) -> float:
    """Sum of revenue multiplied by the share captured by challengers."""
    return sum(revenue[k] * share_lost.get(k, 0.0) for k in revenue)

if __name__ == "__main__":
    for year in (1900, 1990, 2012, 2025):
        print(year, "->", era_for(year))
    revenue = {"payments": 200.0, "lending": 500.0, "investing": 150.0}
    lost = {"payments": 0.30, "lending": 0.10, "investing": 0.20}
    print("Revenue at risk:", revenue_at_risk(revenue, lost))
    print(json.dumps([asdict(e) for e in ERAS], indent=2))
    print(json.dumps(UNBUNDLED, indent=2))
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
