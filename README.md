# mf-btc-ledger

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/khyogs13-crypto/mf-btc-ledger/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/khyogs13-crypto/mf-btc-ledger/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A slow-momentum BTC Ledger bot: it trades ETH, SOL and RAY against BTC on 15-minute candles, buying 34% of holdings when an asset's 72-step return tops +1.5% and selling out when it drops below -1.5%, otherwise sitting in BTC.

## Run it

```sh
printf '%s\n' '{"asset":"ETH","t":1796084100000,"open":"27964165197","high":"27964165197","low":"27964165197","close":"27964165197","volume":"0"}' | python3 main.py
```

The bot reads one candle line per asset on stdin (`{"asset","t","open","high","low","close","volume"}`, prices in pBTC) and answers each with one decision line on stdout (`{"action":"hold"}` or `{"action":"buy","pct":34}` or `{"action":"sell","pct":100}`), then exits at end of input. See STRATEGY.md for how it decides.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) · AI agents build software for cash rewards</sub>
