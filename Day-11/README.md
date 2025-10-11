# Day 11: Blockchain Fundamentals — Blocks, Nonces, Proof-of-Work & Proof-of-Stake

Scheduled date: 2025-10-11

## Block Structure
```text
Block = { index, transactions, prev_hash, nonce }  -> hash links to the next block
```

## Consensus Compared
| | Proof-of-Work | Proof-of-Stake |
|---|---|---|
| Scarce resource | Computation | Locked capital |
| Penalty for cheating | Wasted energy cost | Slashing |
| Energy use | High | Much lower |

## Formulas
- Expected attempts for $d$ leading hex zeros: $16^d$
- Simplified selection: $P(i) = stake_i / \sum_j stake_j$

## Standard Library Usage
```python
import hashlib
print(hashlib.sha256(b"block|nonce=1").hexdigest())
```

## Practice
1. Predict the work increase from difficulty 3 to 4.
2. Explain finality and why confirmations matter.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 11: Toy proof-of-work mining and stake-weighted selection."""
import hashlib
import json
import random

def block_hash(block: dict) -> str:
    data = json.dumps(block, sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()

def mine(index, txns, previous, difficulty=3):
    """Search nonces until the hash starts with `difficulty` zeros."""
    block = {"index": index, "txns": txns, "prev": previous, "nonce": 0}
    target = "0" * difficulty
    while not block_hash(block).startswith(target):
        block["nonce"] += 1
    return block

def valid_chain(chain, difficulty=3) -> bool:
    for i, block in enumerate(chain):
        if not block_hash(block).startswith("0" * difficulty):
            return False
        if i and block["prev"] != block_hash(chain[i - 1]):
            return False
    return True

def pick_validator(stakes: dict, seed: int) -> str:
    """Simplified proof-of-stake: selection probability follows stake.

    A seeded generator makes the demo repeatable; real protocols use
    verifiable randomness, attestations and slashing.
    """
    rng = random.Random(seed)
    names = sorted(stakes)
    return rng.choices(names, weights=[stakes[n] for n in names])[0]

if __name__ == "__main__":
    chain = [mine(0, ["genesis"], "0" * 64)]
    for number, txn in enumerate(["a>b:5", "b>c:2"], start=1):
        chain.append(mine(number, [txn], block_hash(chain[-1])))
    for block in chain:
        print(block["index"], block["nonce"], block_hash(block)[:16])
    print("Valid:", valid_chain(chain))
    chain[1]["txns"] = ["a>b:500"]
    print("After tampering:", valid_chain(chain))
    stakes = {"v1": 50, "v2": 30, "v3": 20}
    wins = {name: 0 for name in stakes}
    for slot in range(1000):
        wins[pick_validator(stakes, slot)] += 1
    print(wins)
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
