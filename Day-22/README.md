# Day 22: RegTech & SupTech — Automated Compliance Monitoring & Regulatory Sandboxes

Scheduled date: 2025-10-22

## Architecture
```text
Systems of record -> rule engine -> alerts / cases -> reports -> regulator (SupTech analytics)
```

## Concepts
- **RegTech** helps firms comply; **SupTech** helps supervisors supervise.
- A **regulatory sandbox** permits limited live testing with caps, disclosures and an exit plan.
- Version rules and keep evidence for each decision. Rule values here are invented policy.

## Metrics
Compliance rate $= 1 - flagged/total$; alert precision $= TP/(TP+FP)$.

## Standard Library Usage
```python
import json, hashlib
rules = {"LIM-01": {"max": 10000}}
version = hashlib.sha256(json.dumps(rules, sort_keys=True).encode()).hexdigest()[:12]
```

## Practice
1. Load rules thresholds from JSON.
2. Draft sandbox entry and exit criteria.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 22: Data-driven compliance rules with an auditable report."""
import json
from dataclasses import dataclass
from typing import Callable

@dataclass(frozen=True)
class Rule:
    rule_id: str
    description: str
    severity: str
    passes: Callable[[dict], bool]

# Illustrative internal policies, not quotations of any regulation.
RULES = [
    Rule("KYC-01", "Active customers have verified KYC", "high",
         lambda c: not c["active"] or c["kyc_verified"]),
    Rule("KYC-02", "KYC reviewed within the policy period", "medium",
         lambda c: c["days_since_review"] <= {"high": 730, "medium": 2920,
                                              "low": 3650}[c["risk"]]),
    Rule("CON-01", "Marketing only with consent", "medium",
         lambda c: not c["marketed"] or c["consent"]),
    Rule("LIM-01", "Basic-tier wallets stay within limit", "high",
         lambda c: c["tier"] != "basic" or c["balance"] <= 10000),
]

def evaluate(customers):
    """Missing data is reported as an error, never as a pass."""
    findings = []
    for customer in customers:
        for rule in RULES:
            try:
                status = "PASS" if rule.passes(customer) else "FAIL"
            except KeyError as missing:
                status = f"ERROR missing {missing}"
            if status != "PASS":
                findings.append({"customer": customer.get("id"),
                                 "rule": rule.rule_id,
                                 "severity": rule.severity,
                                 "status": status})
    return findings

def compliance_rate(customers, findings) -> float:
    flagged = {f["customer"] for f in findings}
    return 1 - len(flagged) / len(customers) if customers else 1.0

if __name__ == "__main__":
    good = {"id": "C1", "active": True, "kyc_verified": True, "risk": "low",
            "days_since_review": 100, "marketed": False, "consent": False,
            "tier": "full", "balance": 50000}
    bad = {**good, "id": "C2", "risk": "high", "days_since_review": 900,
           "marketed": True, "tier": "basic", "balance": 25000}
    incomplete = {"id": "C3", "active": True}
    population = [good, bad, incomplete]
    report = evaluate(population)
    print(json.dumps(report, indent=2))
    print(f"Fully compliant: {compliance_rate(population, report):.0%}")
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
