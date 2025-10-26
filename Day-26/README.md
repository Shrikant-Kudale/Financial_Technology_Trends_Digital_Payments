# Day 26: API Security in FinTech — HMAC Request Signing & Webhook Verification (`hmac`)

Scheduled date: 2025-10-26

## Flow
```text
Sender: canonical string -> HMAC-SHA256(secret) -> headers
Receiver: check time -> recompute over RAW body -> constant-time compare -> reject reused nonce
```

## Formula
$HMAC(K,m) = H\big((K' \oplus opad) \,\|\, H((K' \oplus ipad)\,\|\,m)\big)$

## Concepts
- Sign the raw bytes; re-serialising JSON can change them.
- Keep secrets in a secrets manager and rotate them. Use TLS as well.
- HMAC proves possession of a shared key; it does not give non-repudiation.
- In production the nonce cache must be shared across servers, and handlers must be idempotent.

## Standard Library Usage
```python
import hmac, hashlib, base64
mac = hmac.new(b"demo-only", b"message", hashlib.sha256).digest()
print(base64.b64encode(mac).decode())
```

## Practice
1. Support two active keys during rotation.
2. Add a key ID header.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 26: HMAC request signing with replay protection."""
import hashlib
import hmac
import json
import secrets
import time

TOLERANCE = 300  # seconds

def signing_string(method, path, timestamp, nonce, body: bytes) -> bytes:
    """Bind every security-relevant part of the request."""
    digest = hashlib.sha256(body).hexdigest()
    return "\n".join([method.upper(), path, str(timestamp), nonce,
                      digest]).encode()

def sign(secret: bytes, method, path, body: bytes, now=None) -> dict:
    timestamp = int(now if now is not None else time.time())
    nonce = secrets.token_hex(12)
    message = signing_string(method, path, timestamp, nonce, body)
    return {"X-Timestamp": str(timestamp), "X-Nonce": nonce,
            "X-Signature": hmac.new(secret, message, hashlib.sha256).hexdigest()}

class Verifier:
    def __init__(self, secret: bytes):
        self.secret = secret
        self.seen = {}  # nonce -> time after which it may be forgotten

    def verify(self, method, path, body: bytes, headers, now=None) -> str:
        now = now if now is not None else time.time()
        try:
            timestamp = int(headers["X-Timestamp"])
            nonce = headers["X-Nonce"]
            supplied = headers["X-Signature"]
        except (KeyError, ValueError):
            return "BAD_HEADERS"
        if abs(now - timestamp) > TOLERANCE:
            return "STALE"
        message = signing_string(method, path, timestamp, nonce, body)
        expected = hmac.new(self.secret, message, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected.encode(), supplied.encode()):
            return "BAD_SIGNATURE"
        self.seen = {n: t for n, t in self.seen.items() if t >= now}
        if nonce in self.seen:
            return "REPLAY"
        self.seen[nonce] = timestamp + TOLERANCE
        return "OK"

if __name__ == "__main__":
    key = secrets.token_bytes(32)
    server = Verifier(key)
    payload = json.dumps({"order": "A1", "amount": "99.00"}).encode()
    headers = sign(key, "POST", "/webhook", payload)
    print(server.verify("POST", "/webhook", payload, headers))
    print(server.verify("POST", "/webhook", payload, headers))
    print(server.verify("POST", "/webhook", payload + b" ", headers))
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
