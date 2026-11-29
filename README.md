# Market Reservoirs

Animated capital-flow dashboard. Tanks = asset classes, sectors and crypto; tank level = position in 52-week range; pipes = relative strength vs SPY (price-based proxy for rotation, not measured dollar flow).

## Live data
A GitHub Actions workflow (`.github/workflows/refresh.yml`) runs every 6 hours, runs `scripts/update_data.py`, and commits a fresh `data.json`.

Sources (no API keys needed):
- Yahoo Finance chart endpoint (unofficial): weekly ETF prices
- DefiLlama stablecoins API: stablecoin supply
- CoinGecko global API: crypto market-cap split

ETF fund flows have no free API and are not auto-updated. Edit the `etf_flows` block in `data.json` by hand (source: etf.com daily flows).

## Host it
Repo Settings -> Pages -> Deploy from branch -> `main` / root. Then open the Pages URL.

Not investment advice.
