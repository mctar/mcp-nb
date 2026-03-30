def nb_entry_prompt() -> str:
    return (
        """## Norges Bank MCP Server
Access Norges Bank's open data: exchange rates, policy rate, government securities, money market data, and more.

**TOOLS:**
- `nb_list_dataflows()` — discover all available datasets
- `nb_get_dataflow_structure(dataflow_id)` — see dimensions and valid codes for a dataset
- `nb_get_data(dataflow_id, key, start_period, end_period)` — fetch data with SDMX key filter
- `nb_get_exchange_rate(currency, start_period, end_period)` — quick exchange rate lookup
- `nb_get_policy_rate(start_period, end_period)` — current and historical policy rate
- `nb_get_api_status()` — verify API connectivity

**RECOMMENDED WORKFLOW:**
1. `nb_list_dataflows()` — see what's available
2. `nb_get_dataflow_structure('EXR')` — understand the dimensions and codes
3. `nb_get_data('EXR', 'B.USD.NOK.SP', '2024-01-01', '2026-03-30')` — fetch data

**KEY FORMAT:**
The SDMX key is dot-separated dimension values in order. Leave positions empty for wildcards.
- `B.USD.NOK.SP` — daily USD/NOK spot rate
- `B.USD+EUR+GBP.NOK.SP` — multiple currencies
- `M..NOK.SP` — all currencies, monthly

**MAIN DATAFLOWS:**
- `EXR` — Exchange rates (40+ currencies vs NOK)
- `IR` — Policy rate (key rate, overnight lending, reserve rate)
- `SHORT_RATES` — Nowa rate
- `SEC` — Government securities prices/yields
- `GOVT_GENERIC_RATES` — Generic government bond yields
- `MONEY_MARKET` — Money market data
- `REGNET` — Regional Network survey
- `FINANCIAL_INDICATORS` — Financial indicators
- `LIQUIDITY_FORECAST` / `LIQUIDITY_STATISTICS` — Bank liquidity

**NOTES:**
- No authentication required.
- All data is freely available under open license.
- Exchange rate tool accepts common names: 'dollar', 'euro', 'pound', 'yen', 'swedish'.
- Use frequency codes: B (business daily), M (monthly), A (annual).
"""
    )
