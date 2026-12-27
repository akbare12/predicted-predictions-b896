# December Expiry Sniper

[![x](badge.svg)](https://make.fun/bounty/predicted-predictions-week-01)

Expiry convergence sniper for the Predicted Predictions Week 01 race on
predicted.gg (paper trading, no real funds).

## Strategy

Six favourites that all resolve 2027-01-01, inside the race window, so
the discount to $1 is actually collected at settlement instead of being
marked. Each leg is about 2.2% of equity: H200 rental average stays
under its strike, the export-control chip bill does not become law in
four days, no US strike on Cuba, no US invasion of Cuba, the US-Iran
ceasefire holds through December 31, and Google does not end December
with the best AI model.

Maker-first entry in two interleaved tranches per leg, then one
completion pass crossing only to the ask seen at build time for legs
still underfilled. Every order is tagged `mf1.<commit8>.<n>`.

## Estimates before entry

- Deploy: about $13,300 (13.3% of equity, slight tilt to the H200 leg)
- All-win settle: about +$1,340 before fees
- One flip: about -$1,100 (about -1.1% of equity)
- Spread/fee drag: assumed 1-2% of deployed

## Layout

- `bot.py` live sniper (stdlib only, key never committed)
- `main.py` sandbox entrypoint copying `PREDICTED.json` to the output dir
- `PREDICTED.json` bind-by-receipt file for the fresh predicted.gg agent
