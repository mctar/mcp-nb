---
name: Norges Bank Data
description: Query exchange rates, policy rates, government debt, money markets, and bank liquidity from Norges Bank's open data API via MCP tools.
---

# Norges Bank Data Skill

You have access to Norges Bank's open data API through MCP tools. Use them to answer questions about Norwegian exchange rates, interest rates, government debt, money markets, and bank liquidity.

## Available tools

- `nb_get_api_status()` — check connectivity
- `nb_list_dataflows()` — discover all datasets
- `nb_get_dataflow_structure(dataflow_id)` — see dimensions and valid codes for a dataset
- `nb_get_data(dataflow_id, key, start_period, end_period, locale)` — fetch data with SDMX key filter
- `nb_get_exchange_rate(currency, start_period, end_period, frequency)` — exchange rate lookup
- `nb_get_policy_rate(start_period, end_period, frequency)` — policy rate history

## When to use which tool

**For exchange rates**, use `nb_get_exchange_rate` directly. It accepts common names ("dollar", "euro", "pound", "yen", "swedish", "danish") or ISO codes (USD, EUR, GBP). No need to look up structure first.

**For the policy rate**, use `nb_get_policy_rate` directly.

**For anything else** (government bonds, money market, liquidity, regional network), follow the discovery workflow:
1. `nb_list_dataflows()` to find the right dataset ID
2. `nb_get_dataflow_structure(dataflow_id)` to learn the dimensions and valid codes
3. `nb_get_data(dataflow_id, key, ...)` to fetch data

## SDMX key format

The key is dot-separated dimension values. Position order is shown by `nb_get_dataflow_structure`. Leave positions empty for wildcards. Use `+` for multiple values.

Examples for the EXR dataflow (dimensions: FREQ.BASE_CUR.QUOTE_CUR.TENOR):
- `B.USD.NOK.SP` — daily USD/NOK spot
- `B.USD+EUR+GBP.NOK.SP` — daily USD, EUR, GBP vs NOK
- `B..NOK.SP` — all currencies, daily
- `M.USD.NOK.SP` — monthly USD/NOK
- `A.USD.NOK.SP` — annual USD/NOK

Frequency codes: `B` (business daily), `M` (monthly), `A` (annual).

## Key dataflows

| ID | What it has |
|----|-------------|
| `EXR` | Exchange rates — 40+ currencies vs NOK |
| `IR` | Policy rate, overnight lending rate, reserve rate |
| `SHORT_RATES` | Nowa (Norwegian overnight weighted average) |
| `GOVT_GENERIC_RATES` | Government bond yield curve |
| `SEC` | Government securities prices and yields |
| `MONEY_MARKET` | Aggregated money market data |
| `LIQUIDITY_FORECAST` | Bank system liquidity outlook |
| `REGNET` | Regional Network enterprise survey |
| `FINANCIAL_INDICATORS` | Financial indicators calculated by Norges Bank |

## Tips

- Dates use ISO format: `2024-01-01` or just `2024` for year-level.
- Set `locale` to `no` for Norwegian labels, `en` (default) for English.
- Results are capped at 500 rows. Narrow with a more specific key or shorter date range if truncated.
- TWI (trade-weighted index) and I44 (import-weighted index) are available as currencies in `nb_get_exchange_rate`.
- All data is freely available, no authentication needed.
