# Day 23: Digital Identity, e-KYC & Biometric Verification Workflows

Scheduled date: 2025-10-23

## Workflow
```text
Consent -> document capture -> signature / registry check -> liveness -> face match -> risk screening -> decision
```

## Concepts
- Biometric templates are sensitive and cannot be reissued like passwords; encrypt, minimise and limit retention.
- Collect only permitted identifiers and follow current KYC and data-protection law.
- Real signatures are asymmetric; HMAC here is a stand-in.

## Metrics
- False acceptance rate $FAR = FA / impostor\ attempts$
- False rejection rate $FRR = FR / genuine\ attempts$
- Raising the threshold lowers FAR and raises FRR.
- Cosine similarity: $\dfrac{a \cdot b}{\|a\|\|b\|}$

## Standard Library Usage
```python
import hmac, hashlib, secrets
key = secrets.token_bytes(32)
print(hmac.new(key, b"claims", hashlib.sha256).hexdigest())
```

## Practice
1. Add document expiry checks.
2. Route REVIEW cases to a queue.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 23: e-KYC workflow with signed document claims and face match."""
import hashlib
import hmac
import json
import math
import secrets

# HMAC stands in for the issuer's public-key digital signature.
ISSUER_KEY = secrets.token_bytes(32)

def sign(claims: dict) -> str:
    data = json.dumps(claims, sort_keys=True).encode()
    return hmac.new(ISSUER_KEY, data, hashlib.sha256).hexdigest()

def mask_id(number: str) -> str:
    """Display only the last four characters."""
    return "X" * max(len(number) - 4, 0) + number[-4:]

def cosine(a, b) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0

def verify_kyc(claims, signature, reference, selfie, live: bool) -> dict:
    """Decide APPROVE, REVIEW or REJECT with a stated reason."""
    if not hmac.compare_digest(sign(claims), signature):
        return {"decision": "REJECT", "reason": "signature invalid"}
    if not live:
        return {"decision": "REJECT", "reason": "liveness failed"}
    similarity = cosine(reference, selfie)
    if similarity >= 0.95:
        decision = "APPROVE"
    elif similarity >= 0.85:
        decision = "REVIEW"
    else:
        decision = "REJECT"
    return {"decision": decision, "reason": f"similarity {similarity:.3f}",
            "id": mask_id(claims["id_number"])}

if __name__ == "__main__":
    # Entirely fictitious identity and toy embedding vectors.
    claims = {"name": "Test Person", "id_number": "DEMO12345678"}
    signature = sign(claims)
    reference = [0.12, 0.80, 0.55, 0.10]
    for selfie in ([0.13, 0.79, 0.56, 0.09], [0.50, 0.60, 0.40, 0.30],
                   [0.90, 0.10, 0.10, 0.40]):
        print(verify_kyc(claims, signature, reference, selfie, live=True))
    altered = {**claims, "name": "Someone Else"}
    print(verify_kyc(altered, signature, reference, reference, live=True))
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
