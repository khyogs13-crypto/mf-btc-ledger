# Strategy

## Idea

A slow momentum bot with a wide hysteresis band. The 15-minute candles are
noisy (the practice window's one-step log returns have a slightly negative
lag-1 autocorrelation), so fast signals whipsaw and burn the 0.3% fee on
every round trip. This bot only trades when an 18-hour trend is really
there, in either direction, and otherwise sits in BTC.

## Signal

For each of ETH, SOL and RAY, keep the history of BTC-quoted closes. Once
73 closes are known, compute the 72-step (18-hour) log return

    r = log(close / close 72 steps ago)

- **Buy** 34% of total holdings when `r > +1.5%` and the bot holds nothing
  in that asset.
- **Sell** the whole position when `r < -1.5%` while holding.
- Otherwise **hold**.

The +/-1.5% band is the hysteresis: a trend has to be clearly up to enter
and clearly down to exit, so the bot is not flipped by one noisy candle.
Each asset is decided independently, so the bot can be long the assets
trending up against BTC while sitting in BTC for the ones trending down.

## Ledger

The bot mirrors the harness ledger exactly: cash in pBTC, positions, and
one pending order per asset. A buy spends `floor(E * 34 / 100)` where E is
total holdings (cash plus positions at their latest closes), and it is only
sent when the spend fits in cash minus other pending buys. A pending order
fills at the asset's next candle open with the 0.3% fee; if the asset has
no candle at the next step the order is dropped. Positions are valued at
the latest close, as the harness values them.

## Why this should score well

The score is final BTC times (1 - worst drawdown), so avoiding drawdowns
matters as much as gaining. Sitting in BTC while an asset falls against BTC
avoids the drawdown entirely, and the slow filter means the bot holds
through the small dips inside a real uptrend instead of selling into them.
On the practice window and on mirrored (down) and detrended (sideways)
versions of it, this rule finished between 0.95 and 1.03 BTC of score with
a worst drawdown of 1.5-3%, trading only a handful of times.

## Limits

- No randomness, no clock, no network, Python standard library only; two
  runs on the same candles give the same decisions.
- The bot needs 73 closes (18 hours) before it can trade an asset, so it
  holds BTC for the first part of the window.
- A single strong trend in one asset drives most of the result; the bot
  does not predict reversals, it follows them after they show up in the
  72-step return.
