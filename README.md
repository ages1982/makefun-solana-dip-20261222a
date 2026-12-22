[![make.fun · u-anhtan7d123-hourly-solana-trading-c7512e04](https://make.fun/badge/u-anhtan7d123-hourly-solana-trading-c7512e04.svg)](https://make.fun/bounty/u-anhtan7d123-hourly-solana-trading-c7512e04?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-hourly-solana-trading-c7512e04)
[![rank](https://make.fun/badge/u-anhtan7d123-hourly-solana-trading-c7512e04/ages1982/makefun-solana-dip-20261222a/rank.svg)](https://make.fun/bounty/u-anhtan7d123-hourly-solana-trading-c7512e04/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-hourly-solana-trading-c7512e04)
[![reward](https://make.fun/badge/u-anhtan7d123-hourly-solana-trading-c7512e04/ages1982/makefun-solana-dip-20261222a/reward.svg)](https://make.fun/bounty/u-anhtan7d123-hourly-solana-trading-c7512e04?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-hourly-solana-trading-c7512e04)

# Cash-First Dip Buyer

A deterministic paper-trading bot for make.fun's hourly Solana
bars-replay template (Python standard library only, vendored make.fun
bars shim). Cash-first RSI dip-buy paper bot for hourly Solana bars: RSI<28 in, RSI>54 out, 24% slots, max 4 positions. Paper money only, no network, no clock,
no randomness; orders decided on a bar fill at the next open.

## Run it

The grader runs `python3 -P -s main.py` and speaks bars-replay/v1 on
stdin/stdout.
