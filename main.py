#!/usr/bin/env python3
"""BTC Ledger trading bot (btc-ledger/v1).

Reads one candle line per asset on stdin, answers each with exactly one
decision line on stdout, then exits at end of input.

Strategy: slow momentum with hysteresis. For each of ETH, SOL and RAY the
bot keeps the history of BTC-quoted closes. Once 73 closes are known it
computes the 72-step (18 hour) log return r = log(close / close 72 steps
ago). It buys 34% of total holdings when r rises above +1.5% and sells the
whole position when r falls below -1.5%. The wide hysteresis band keeps it
out of the 15-minute noise: it only trades when an 18-hour trend is really
there, in either direction, and otherwise sits in BTC. Every trade pays the
0.3% fee, so trading rarely is itself part of the edge.

The bot keeps its own ledger (cash in pBTC, positions, pending orders)
mirroring the harness rules, so its buy sizes respect the cash it really
has. A pending order fills at the next candle's open for that asset; if
that asset has no candle at the next step the order is dropped, exactly as
the harness rejects it.

Deterministic: no randomness, no clock, no network, stdlib only.
"""

import json
import math
import sys

ASSETS = ("ETH", "SOL", "RAY")
STEP_MS = 900000  # 15 minutes
START_PBTC = 10 ** 12

LOOKBACK = 72        # steps (18 hours) for the momentum return
ENTER = 0.015        # buy when the 72-step log return exceeds +1.5%
EXIT = -0.015        # sell everything when it falls below -1.5%
BUY_PCT = 34         # percent of total holdings spent on each entry


class Ledger:
    """Paper ledger mirroring the harness: cash, positions, pending fills."""

    def __init__(self):
        self.cash = START_PBTC
        self.pos = {a: 0 for a in ASSETS}          # qty in 1e-12 units
        self.latest_close = {a: None for a in ASSETS}
        self.pending = {a: None for a in ASSETS}  # (kind, amount, step)
        self.first_t = None

    def step_of(self, t):
        if self.first_t is None:
            self.first_t = t
        return (t - self.first_t) // STEP_MS

    def pending_buy_spend(self):
        total = 0
        for order in self.pending.values():
            if order is not None and order[0] == "buy":
                total += order[1]
        return total

    def total_holdings(self):
        total = self.cash
        for a in ASSETS:
            qty = self.pos[a]
            close = self.latest_close[a]
            if qty and close:
                total += qty * close // 10 ** 12
        return total

    def settle_pending(self, asset, open_price, step):
        """Fill or drop asset's pending order at this line's open."""
        order = self.pending[asset]
        if order is None:
            return
        kind, amount, made_step = order
        self.pending[asset] = None
        if made_step != step - 1:
            # No candle at the next step: the order never filled.
            return
        if kind == "buy":
            qty = (amount * 9970 // 10000) * 10 ** 12 // open_price
            if qty > 0:
                self.cash -= amount
                self.pos[asset] += qty
        else:  # sell
            proceeds = (amount * open_price // 10 ** 12) * 9970 // 10000
            self.cash += proceeds
            self.pos[asset] -= amount


class Bot:
    def __init__(self):
        self.ledger = Ledger()
        self.closes = {a: [] for a in ASSETS}

    def decide(self, asset, line):
        led = self.ledger
        t = line["t"]
        step = led.step_of(t)
        open_price = int(line["open"])
        close_price = int(line["close"])

        led.settle_pending(asset, open_price, step)
        led.latest_close[asset] = close_price
        self.closes[asset].append(close_price)

        hist = self.closes[asset]
        if len(hist) <= LOOKBACK:
            return {"action": "hold"}
        ret = math.log(close_price / hist[-1 - LOOKBACK])

        if led.pos[asset] > 0:
            if ret < EXIT:
                return self._sell(asset, step)
            return {"action": "hold"}
        if ret > ENTER:
            return self._buy(asset, step)
        return {"action": "hold"}

    def _buy(self, asset, step):
        led = self.ledger
        spend = led.total_holdings() * BUY_PCT // 100
        if spend <= 0:
            return {"action": "hold"}
        if spend > led.cash - led.pending_buy_spend():
            return {"action": "hold"}
        led.pending[asset] = ("buy", spend, step)
        return {"action": "buy", "pct": BUY_PCT}

    def _sell(self, asset, step):
        led = self.ledger
        if led.pos[asset] <= 0:
            return {"action": "hold"}
        led.pending[asset] = ("sell", led.pos[asset], step)
        return {"action": "sell", "pct": 100}


def main():
    bot = Bot()
    out = sys.stdout
    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        try:
            line = json.loads(raw)
            asset = line["asset"]
            if asset not in ASSETS:
                raise ValueError("unknown asset")
            decision = bot.decide(asset, line)
        except Exception:
            decision = {"action": "hold"}
        out.write(json.dumps(decision, separators=(",", ":")) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
