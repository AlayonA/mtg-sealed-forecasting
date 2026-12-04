# MTG Sealed Product Price Forecasting

Time series forecasting of secondary-market prices for Magic: The Gathering sealed booster boxes. The project builds a 5-year daily price dataset for 70 sets, forecasts prices with Facebook Prophet, tests whether the Expected Value (EV) of a box's singles predicts its sealed price, and turns 6-month forecasts into Buy / Hold / Sell signals.

## What's in the notebook

| Section | What it does |
|---|---|
| 1. Set metadata | Pulls physical sets from the last 10 years via the Scryfall API |
| 2. Price data | Loads per-set MTGStocks price histories into one master dataset |
| 3. Cleaning | Deduplicates, fills short gaps, removes spikes and outliers |
| 4. Exploratory analysis | Price history and total return by archetype |
| 5. Prophet setup | Logistic growth model with MTG calendar events as holidays (B&R announcements, Pro Tours, set releases, Standard rotation) |
| 6. Backtesting | 180-day holdout, scored with MAPE |
| 7. EV regression | OLS of sealed price on weighted singles EV |
| 8. Forecast and signals | 6-month forecast per set, Buy / Hold / Sell table |
| 9. Naive baseline | Prophet vs. last-known-price forecast |

Sets are grouped into four archetypes: **Out of Print**, **Volatile Chase** (Masters / Horizons reprint sets), **Standard**, and **IP Branding** (Universes Beyond).

## Key results

- **Backtest:** 60 sets tested, 54 under the 20% MAPE threshold, average MAPE 10.25%. Out of Print sets were the most predictable (average 8.01%).
- **EV regression:** EV is a significant predictor of sealed price (p < 0.001), but explains only 25% of the variance (R² = 0.250). Each \$1 of EV adds about \$0.27 to sealed price, on top of a baseline of about \$143.
- **Signals:** 49 BUY, 8 HOLD, 13 SELL across 70 sets.
- **Naive baseline:** Prophet beat the naive forecast on 27 of 60 sets, mostly long-history Out of Print sets.

## Repository layout

```
.
├── notebooks/
│   └── mtg_sealed_price_forecasting.ipynb
├── data/
│   └── README.md        # expected price file layout
├── requirements.txt
└── README.md
```

## Running it

The notebook was developed in Google Colab.

1. Open `notebooks/mtg_sealed_price_forecasting.ipynb` in Colab (or Jupyter with `pip install -r requirements.txt`).
2. Place the per-set price files where the loader expects them: `/content/Prices/<set_code>_prices.json` (see `data/README.md`). If you run outside Colab, change that path in `add_set_from_file` and `load_mtgstocks_json`.
3. Run all cells top to bottom. The Scryfall EV step makes many API calls and is throttled, so it takes a while.

The notebook writes `master_sealed_prices.csv` and `buy_hold_sell.csv` to the working directory.

## Data and limitations

- Price histories come from MTGStocks and were captured by hand, one set at a time. The dataset is a snapshot from April 2026 and does not update automatically.
- MTGStocks history goes back about 5 years, so older sets start around mid-2021 rather than at release.
- EV uses current Scryfall singles prices, not historical EV, so the EV analysis is cross-sectional rather than a lagged (Granger-style) test.
- EV slot weights are fixed averages, not set-specific collation rates.

## Disclaimer

This is a data science project, not financial advice.
