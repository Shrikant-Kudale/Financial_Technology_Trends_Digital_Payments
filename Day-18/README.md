# Day 18: Algorithmic Trading Basics — Order Books, Bid-Ask Spread & VWAP/TWAP

Scheduled date: 2025-10-18

## Architecture
```text
Orders -> gateway (risk checks) -> matching engine (price-time priority) -> trades -> market data
```

## Formulas
- Spread: $S = P_{ask} - P_{bid}$; midpoint $M = (P_{ask}+P_{bid})/2$
- $VWAP = \dfrac{\sum P_i Q_i}{\sum Q_i}$
- $TWAP = \dfrac{1}{n}\sum P_i$ for equal intervals
- Implementation shortfall (buy): average fill price $-$ decision price

## Concepts
Market orders favour speed, limit orders favour price. Wider spreads usually signal lower liquidity.

## Standard Library Usage
```python
import heapq
heap = []
heapq.heappush(heap, (101.0, 1))
print(heapq.heappop(heap))
```

## Practice
1. Add order cancellation.
2. Slice a large order into equal TWAP child orders.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 18: Price-time priority order book with VWAP and TWAP."""
import heapq
from itertools import count

class OrderBook:
    def __init__(self):
        self.bids, self.asks = [], []  # heaps of [key, seq, price, qty]
        self.seq = count()

    def limit(self, side: str, price: float, qty: int):
        """Match against the opposite side, then rest any remainder."""
        if side not in ("buy", "sell") or price <= 0 or qty <= 0:
            raise ValueError("invalid order")
        buying = side == "buy"
        book = self.asks if buying else self.bids
        trades = []
        while qty and book:
            best = book[0]
            crosses = price >= best[2] if buying else price <= best[2]
            if not crosses:
                break
            filled = min(qty, best[3])
            trades.append((best[2], filled))  # resting price applies
            qty -= filled
            best[3] -= filled
            if best[3] == 0:
                heapq.heappop(book)
        if qty:
            own = self.bids if buying else self.asks
            key = -price if buying else price
            heapq.heappush(own, [key, next(self.seq), price, qty])
        return trades

    def spread(self):
        if not (self.bids and self.asks):
            return None
        return self.asks[0][2] - self.bids[0][2]

def vwap(trades) -> float:
    volume = sum(q for _, q in trades)
    return sum(p * q for p, q in trades) / volume if volume else 0.0

def twap(prices) -> float:
    """Assumes prices sampled at equal time intervals."""
    return sum(prices) / len(prices)

if __name__ == "__main__":
    book = OrderBook()
    for order in (("sell", 101.0, 50), ("sell", 102.0, 80),
                  ("buy", 99.0, 60), ("buy", 100.0, 40)):
        book.limit(*order)
    print("Spread:", book.spread())
    fills = book.limit("buy", 102.0, 90)
    print("Fills:", fills)
    print(f"VWAP: {vwap(fills):.4f}  TWAP: {twap([100.5, 101.0, 102.0]):.4f}")
    print("Spread after:", book.spread())
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
