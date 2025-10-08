# Day 08: Open Banking, Account Aggregators & PSD2 Consent APIs

Scheduled date: 2025-10-08

## Architecture
```text
PSD2:   User -> TPP (AISP / PISP) -> Bank (ASPSP) API, with strong customer authentication
India:  FIP (data holder) -> Account Aggregator (consent manager) -> FIU (data user)
```

## Protocols
- OAuth 2.0 authorization code flow with PKCE; financial-grade profiles (FAPI); mutual TLS.
- Consent records purpose, scope, duration and frequency, and supports revocation.
- Account Aggregators pass encrypted data and are not meant to read or store it.

## Metric
API availability $= 1 - \dfrac{\text{downtime}}{\text{total time}}$

## Standard Library Usage
```python
import base64, hashlib, secrets
verifier = secrets.token_urlsafe(48)
challenge = base64.urlsafe_b64encode(
    hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()  # PKCE S256
```

## Practice
1. Add a maximum fetch count to each consent.
2. Log every access attempt.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 08: Consent-based account data access (teaching model)."""
import base64
import json
import secrets
from datetime import datetime, timedelta, timezone

DATA = {"user-1": {"balance": "42000.00", "transactions": ["salary", "rent"]}}
CONSENTS = {}

def create_consent(user, client, scopes, days=90):
    """Consent is specific, time-bound and revocable."""
    consent_id = secrets.token_urlsafe(16)
    CONSENTS[consent_id] = {
        "user": user,
        "client": client,
        "scopes": set(scopes),
        "expires": datetime.now(timezone.utc) + timedelta(days=days),
        "status": "AWAITING_AUTHORISATION",
    }
    return consent_id

def authorise(consent_id, user):
    """Stands in for strong customer authentication at the bank."""
    consent = CONSENTS[consent_id]
    if consent["user"] != user:
        raise PermissionError("wrong user")
    if consent["status"] != "AWAITING_AUTHORISATION":
        raise ValueError("consent cannot be authorised")
    consent["status"] = "ACTIVE"

def revoke(consent_id):
    CONSENTS[consent_id]["status"] = "REVOKED"

def fetch(consent_id, client, scope):
    """Check status, caller, expiry and scope before releasing data."""
    consent = CONSENTS.get(consent_id)
    if not consent or consent["status"] != "ACTIVE":
        return {"error": "consent_not_active"}
    if consent["client"] != client:
        return {"error": "client_mismatch"}
    if datetime.now(timezone.utc) >= consent["expires"]:
        return {"error": "consent_expired"}
    if scope not in consent["scopes"]:
        return {"error": "insufficient_scope"}
    return {scope: DATA[consent["user"]][scope]}

def basic_header(client_id, client_secret):
    """HTTP Basic is only encoding and must travel over TLS."""
    raw = f"{client_id}:{client_secret}".encode()
    return "Basic " + base64.b64encode(raw).decode()

if __name__ == "__main__":
    cid = create_consent("user-1", "budget-app", ["balance"])
    print(fetch(cid, "budget-app", "balance"))
    authorise(cid, "user-1")
    print(json.dumps(fetch(cid, "budget-app", "balance")))
    print(fetch(cid, "budget-app", "transactions"))
    revoke(cid)
    print(fetch(cid, "budget-app", "balance"))
    print(basic_header("demo-id", secrets.token_hex(8))[:20], "...")
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
