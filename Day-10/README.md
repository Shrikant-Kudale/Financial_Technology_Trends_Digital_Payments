# Day 10: Merkle Trees — Building & Verifying Transaction Inclusion Proofs

Scheduled date: 2025-10-10

## Structure
```text
            root
        h01234
     h0123       h4 (promoted)
   h01   h23
  h0 h1 h2 h3
```

## Concepts
- One 32-byte root commits to every transaction and its order.
- Light clients verify inclusion without downloading all data.
- Prefix bytes separate leaves from internal nodes (the approach in RFC 6962). Bitcoin instead duplicates an odd node and uses double SHA-256.
- A proof shows inclusion under a root; the root itself must come from a trusted source.

## Formulas
Proof length $\le \lceil \log_2 n \rceil$; parent $= H(0x01 \,\|\, L \,\|\, R)$.

## Standard Library Usage
```python
import hashlib, base64
root = hashlib.sha256(b"demo").digest()
print(base64.b64encode(root).decode())
```

## Practice
1. Serialise a proof to JSON using hex strings.
2. Count proof size for one million transactions.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 10: Merkle tree with inclusion proofs and domain separation."""
import hashlib

def sha(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()

def leaf_hash(item: str) -> bytes:
    return sha(b"\x00" + item.encode())

def node_hash(left: bytes, right: bytes) -> bytes:
    return sha(b"\x01" + left + right)

def build_levels(items):
    """Level 0 holds leaves; an unpaired node is promoted unchanged."""
    if not items:
        raise ValueError("at least one transaction is required")
    levels = [[leaf_hash(item) for item in items]]
    while len(levels[-1]) > 1:
        current = levels[-1]
        parents = []
        for i in range(0, len(current), 2):
            if i + 1 < len(current):
                parents.append(node_hash(current[i], current[i + 1]))
            else:
                parents.append(current[i])
        levels.append(parents)
    return levels

def make_proof(levels, index):
    """Collect (sibling_is_left, sibling_hash) from leaf to root."""
    if not 0 <= index < len(levels[0]):
        raise IndexError("leaf index out of range")
    proof = []
    for level in levels[:-1]:
        sibling = index ^ 1
        if sibling < len(level):
            proof.append((sibling < index, level[sibling]))
        index //= 2
    return proof

def verify(item, proof, root):
    digest = leaf_hash(item)
    for is_left, sibling in proof:
        if is_left:
            digest = node_hash(sibling, digest)
        else:
            digest = node_hash(digest, sibling)
    return digest == root

if __name__ == "__main__":
    txns = ["a>b:10", "b>c:25", "c>a:5", "a>c:40", "b>a:15"]
    levels = build_levels(txns)
    root = levels[-1][0]
    print("Root:", root.hex())
    for position, txn in enumerate(txns):
        proof = make_proof(levels, position)
        print(txn, "hashes:", len(proof), "valid:", verify(txn, proof, root))
    print("Forged:", verify("a>b:1000", make_proof(levels, 0), root))
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
