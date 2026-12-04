# Data

The raw price files are not included in this repository.

The notebook expects one MTGStocks JSON file per set, named by the Scryfall set code:

```
Prices/
├── ema_prices.json
├── emn_prices.json
├── kld_prices.json
└── ...
```

Each file needs a `market` key holding a list of `[timestamp_ms, price]` pairs:

```json
{
  "market": [
    [1625097600000, 289.99],
    [1625184000000, 291.50]
  ]
}
```

The full list of set codes and their archetypes is the `SET_ARCHETYPES` dictionary in the notebook.
