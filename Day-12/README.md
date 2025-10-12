# Day 12: Smart Contracts, Gas Fees & Automated Market Makers ($x \cdot y = k$)

Scheduled date: 2025-10-12

## Architecture
```text
Wallet --signed tx--> Network --> Smart contract (AMM pool: reserves x, y) --> events
```

## Concepts
- A smart contract is deterministic on-chain code; bugs can be costly and hard to patch.
- Risks: reentrancy, oracle manipulation, front-running, impermanent loss.

## Formulas
- Constant product: $x \cdot y = k$
- Output with fee $f$: $\Delta y = \dfrac{y(1-f)\Delta x}{x + (1-f)\Delta x}$
- Spot price (Y per X): $P = y/x$
- Impermanent loss for price ratio $r$: $IL = \dfrac{2\sqrt r}{1+r} - 1$
- Gas fee: $units \times (base + tip)$

## Standard Library Usage
```python
from decimal import Decimal
k = Decimal("1000") * Decimal("2000000")
new_y = k / (Decimal("1000") + Decimal("10"))   # zero-fee case
```

## Practice
1. Add liquidity deposit and share tokens.
2. Plot price impact against trade size by hand for five sizes.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 12: Constant-product AMM and gas fee arithmetic."""
from decimal import Decimal

class Pool:
    """Keeps x * y = k; the fee stays in the pool, so k grows."""

    def __init__(self, x: Decimal, y: Decimal, fee: Decimal = Decimal("0.003")):
        if x <= 0 or y <= 0 or not 0 <= fee < 1:
            raise ValueError("invalid pool")
        self.x, self.y, self.fee = x, y, fee

    def quote(self, dx: Decimal) -> Decimal:
        """Output of Y for an input of X."""
        if dx <= 0:
            raise ValueError("input must be positive")
        effective = dx * (1 - self.fee)
        return self.y * effective / (self.x + effective)

    def swap(self, dx: Decimal, min_out: Decimal = Decimal("0")) -> Decimal:
        """Reject the trade if slippage exceeds the caller's limit."""
        dy = self.quote(dx)
        if dy < min_out:
            raise ValueError("slippage limit exceeded")
        self.x += dx
        self.y -= dy
        return dy

def impermanent_loss(price_ratio: Decimal) -> Decimal:
    """Value of providing liquidity relative to holding, minus one."""
    return 2 * price_ratio.sqrt() / (1 + price_ratio) - 1

def gas_fee(units: int, base_gwei: Decimal, tip_gwei: Decimal) -> Decimal:
    """Fee in ETH under an EIP-1559 style base fee plus priority tip."""
    return units * (base_gwei + tip_gwei) / Decimal(10 ** 9)

if __name__ == "__main__":
    pool = Pool(Decimal("1000"), Decimal("2000000"))
    for size in (Decimal("1"), Decimal("50")):
        spot = pool.y / pool.x
        out = pool.quote(size)
        impact = 1 - (out / size) / spot
        print(f"in={size} out={out:.2f} price impact={impact:.4%}")
    before = pool.x * pool.y
    received = pool.swap(Decimal("10"), min_out=Decimal("19000"))
    print("Received:", round(received, 2), "k grew:", pool.x * pool.y > before)
    print(f"IL at 2x price: {impermanent_loss(Decimal('2')):.4%}")
    print("Gas:", gas_fee(150000, Decimal("20"), Decimal("2")), "ETH")
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
