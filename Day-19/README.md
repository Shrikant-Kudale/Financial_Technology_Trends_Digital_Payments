# Day 19: Moving Average Crossover & Momentum Signal Backtesting Basics

Scheduled date: 2025-10-19

## Pipeline
```text
Prices -> indicators -> signal (t) -> position (t to t+1) -> costs -> equity curve -> metrics
```

## Formulas
- $SMA_t(n) = \frac1n \sum_{i=0}^{n-1} P_{t-i}$
- Momentum: $P_t/P_{t-n} - 1$
- Max drawdown: $\min_t (E_t/\max_{s\le t}E_s - 1)$
- Kelly fraction (binary bet): $f^* = p - \dfrac{1-p}{b}$, with win probability $p$ and net odds $b$. Estimation error makes fractional Kelly common.

## Pitfalls
Look-ahead bias, survivorship bias, overfitting, ignored costs. A backtest does not predict returns.

## Standard Library Usage
```python
import random
rng = random.Random(7)          # reproducible, not for security
print(rng.gauss(0, 1))
```

## Practice
1. Split data into in-sample and out-of-sample periods.
2. Size positions with half-Kelly and compare drawdown.

## Commented Python Walkthrough
Same code as `fintech_demo.py`.

```python
"""Day 19: Moving-average crossover backtest without look-ahead."""
import math
import random

def synthetic_prices(n=300, seed=7):
    """Seeded random walk, so results say nothing about real markets."""
    rng = random.Random(seed)
    prices = [100.0]
    for _ in range(n - 1):
        prices.append(prices[-1] * math.exp(rng.gauss(0.0003, 0.012)))
    return prices

def sma(values, window, end):
    """Mean of the window ending at index `end` inclusive."""
    if end + 1 < window:
        return None
    return sum(values[end + 1 - window:end + 1]) / window

def momentum(values, lookback, end):
    return values[end] / values[end - lookback] - 1 if end >= lookback else None

def backtest(prices, fast=10, slow=30, cost=0.001):
    """Signal at day t decides the position held from t to t+1."""
    equity, position, trades = [1.0], 0, 0
    for t in range(len(prices) - 1):
        short, long_ = sma(prices, fast, t), sma(prices, slow, t)
        target = int(long_ is not None and short > long_)
        value = equity[-1]
        if target != position:
            value *= 1 - cost
            position = target
            trades += 1
        daily = prices[t + 1] / prices[t] - 1
        equity.append(value * (1 + position * daily))
    return equity, trades

def max_drawdown(curve):
    peak, worst = curve[0], 0.0
    for value in curve:
        peak = max(peak, value)
        worst = min(worst, value / peak - 1)
    return worst

if __name__ == "__main__":
    data = synthetic_prices()
    curve, n_trades = backtest(data)
    hold = [p / data[0] for p in data]
    print(f"Strategy: {curve[-1] - 1:.2%}, trades: {n_trades}")
    print(f"Buy and hold: {hold[-1] - 1:.2%}")
    print(f"Max drawdown: {max_drawdown(curve):.2%}")
    print(f"20-day momentum: {momentum(data, 20, len(data) - 1):.2%}")
```

## Run
```bash
python fintech_demo.py
```

*Educational material; not financial, legal or compliance advice.*
