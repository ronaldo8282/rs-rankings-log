# rs-rankings-log

Daily US stock Relative Strength (RS) rankings snapshots, stored as a dated
history database.

## Source

Rankings are sourced from the public repository
[Fred6725/rs-log](https://github.com/Fred6725/rs-log)
(`output/rs_stocks.csv`), generated daily by its author. All credit for the
rankings calculation goes to Fred6725. This repo only archives dated copies.

Columns include Rank, Ticker, Sector, Industry, Exchange, Relative Strength,
Percentile (RS rating), 1M/3M/6M RS percentiles, Price, MarketCap, Float,
ShortFloatPct, PctFrom52WkHigh, average volumes and RevenueGrowth.

## How it works

A GitHub Actions workflow (`.github/workflows/fetch-fred-rs.yml`) runs twice
daily (20:30 and 07:30 HKT) plus on manual dispatch. It downloads Fred's CSV,
validates it, and commits a snapshot only when the content changed:

- `data/YYYY-MM-DD.csv` — snapshot dated by Fred's update date
- `data/latest.csv` — most recent snapshot

This is a public repository, so Actions minutes are free. It replaces a
private self-computed RS job that cost ~65 Actions minutes per run.
