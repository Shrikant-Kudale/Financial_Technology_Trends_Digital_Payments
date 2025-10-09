# Day 09: Cryptographic Hash Functions (`hashlib` SHA-256) & Tamper-Evident Audit Logs

Scheduled date: 2025-10-09

## Architecture
```text
E0 -> h0 = H(E0 || 0)  ->  h1 = H(E1 || h0)  ->  h2 = H(E2 || h1)  -> head anchored externally
```

## Concepts
- Properties: deterministic, preimage resistance, second-preimage resistance, collision resistance.
- A hash chain gives **tamper evidence**, not tamper prevention.
- Someone who controls the whole log can rebuild it, so store the head hash independently or sign it.
- Fast hashes such as plain SHA-256 are unsuitable for passwords.

## Formula
$h_i = SHA256(i, E_i, h_{i-1})$; generic collision work for an $n$-bit hash is about $2^{n/2}$.

## Standard Library Usage
```python
import hashlib
h = hashlib.sha256()
h.update(b"part-1")
h.update(b"part-2")
print(h.hexdigest())
```

## Practice
1. Persist the log as JSON lines.
2. Add an HMAC to each entry and compare the guarantees.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 09: Hash-chained, tamper-evident audit log."""
import hashlib
import json

GENESIS = "0" * 64

def canonical(record: dict) -> bytes:
    """Same data must always serialise to the same bytes."""
    return json.dumps(record, sort_keys=True, separators=(",", ":")).encode()

def entry_hash(index: int, event: dict, previous: str) -> str:
    body = {"index": index, "event": event, "prev": previous}
    return hashlib.sha256(canonical(body)).hexdigest()

class AuditLog:
    def __init__(self):
        self.entries = []

    def append(self, event: dict) -> str:
        previous = self.entries[-1]["hash"] if self.entries else GENESIS
        index = len(self.entries)
        digest = entry_hash(index, event, previous)
        self.entries.append({"index": index, "event": dict(event),
                             "prev": previous, "hash": digest})
        return digest

    def verify(self, expected_head: str = "") -> int:
        """Return -1 if intact, else the position of the first problem.

        Pass a head hash saved elsewhere to detect truncation or a
        complete rewrite of the chain.
        """
        previous = GENESIS
        for position, item in enumerate(self.entries):
            recomputed = entry_hash(position, item["event"], previous)
            if item["prev"] != previous or item["hash"] != recomputed:
                return position
            previous = item["hash"]
        if expected_head and previous != expected_head:
            return len(self.entries)
        return -1

if __name__ == "__main__":
    log = AuditLog()
    log.append({"user": "asha", "action": "login"})
    log.append({"user": "asha", "action": "pay", "amount": "250.00"})
    head = log.append({"user": "asha", "action": "logout"})
    print("Intact:", log.verify(head))
    # Simulate an insider editing history.
    log.entries[1]["event"]["amount"] = "2.50"
    print("First bad entry:", log.verify(head))
    # Avalanche effect: a tiny input change alters the whole digest.
    for text in (b"pay 100", b"pay 101"):
        print(text, hashlib.sha256(text).hexdigest())
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
