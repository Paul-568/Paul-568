# Binary Options Bot (Educational)

This project provides an **educational** binary-options style trading bot with:

- A configurable **loss multiplier** (set to 3x by default) after losing trades.
- Basic risk controls that can significantly reduce downside in simulations.
- Backtesting on CSV candle data.

> ⚠️ No strategy can guarantee profits or guarantee reducing losses by a fixed amount (such as 80%) in real markets.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 bot.py --data sample_data.csv --stake 10 --payout 0.82 --loss-multiplier 3
```

## CSV format

`sample_data.csv` must include:

- `timestamp`
- `open`
- `close`

The bot predicts the next candle direction using a simple momentum signal and places a binary call/put decision.

## Safety controls implemented

- Maximum martingale chain length
- Daily/session max loss stop
- Volatility filter (skip high-volatility periods)
- Cooldown after loss streaks
- Position size cap

These controls can *help* lower losses in backtests, but they do not guarantee future performance.
