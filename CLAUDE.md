# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

An MCP (Model Context Protocol) server that gives AI agents access to Norges Bank's open data API. Covers exchange rates, policy rate, government debt, money market data, bank liquidity, and the Regional Network survey. Built by Gervi Labs alongside MCP servers for SSB and FHI.

## Running

```bash
pip install -r requirements.txt
python server.py
```

Or with Docker:
```bash
docker compose up
```

Server runs on port 8007 (streamable HTTP). No auth required on either side.

There are no tests in this project.

## Architecture

**Framework**: FastMCP | **Transport**: streamable HTTP on port 8007 | **Upstream**: Norges Bank SDMX 2.1 REST API at `https://data.norges-bank.no/api/`

### Data flow

`server.py` creates a FastMCP instance and registers tools/prompts from `tools.py` and `entry_prompt.py` using `mcp.tool()()` / `mcp.prompt()()`. Tools call `NorgesBankClient` (in `client.py`), which makes HTTP requests to the SDMX API. Config constants and currency aliases live in `config.py`.

### Import pattern

All internal imports use a try/except pattern (`from .module` falling back to `from module`) so the code works both as a package and when run directly with `python server.py`.

### Tool design

Progressive discovery pattern: discover (`nb_list_dataflows`) -> explore (`nb_get_dataflow_structure`) -> query (`nb_get_data`). Two convenience wrappers (`nb_get_exchange_rate`, `nb_get_policy_rate`) handle the most common use cases. `nb_get_api_status` is a health check.

All tools return human-readable pipe-separated text tables, not raw SDMX JSON. The SDMX-JSON parsing in `_parse_sdmx_json_data` decodes positional indices (series keys like `"0:1:0:0"` and observation keys like `"0"`) into dimension labels and dates. Output is capped at 500 rows.

### Currency resolution

`nb_get_exchange_rate` accepts ISO codes or common names ("dollar", "euro", "pound"). Aliases are in the `CURRENCY_ALIASES` dict in `config.py`. Resolution: lowercase input -> alias lookup -> fallback to 3-letter uppercase as ISO code.

## Norges Bank SDMX API

### Endpoints
- `GET /api/dataflow` -- list all dataflows (datasets)
- `GET /api/datastructure/NB/{dsd_id}?references=all` -- dimensions/codelists for a dataflow
- `GET /api/data/{dataflow_id}/{key}?format=sdmx-json&startPeriod=...&endPeriod=...&locale=en` -- fetch data

### Key parameter
Dot-separated dimension values: `FREQ.BASE_CUR.QUOTE_CUR.TENOR`
- Empty positions = wildcards: `B..NOK.SP` (all currencies, spot)
- `+` for multiple values: `B.USD+EUR.NOK.SP`
- Frequency codes: `B` (business daily), `M` (monthly), `A` (annual)

### SDMX-JSON response structure
```
data.dataSets[0].series["dim_indices"].observations["time_index"] = [value]
data.structure.dimensions.series = [{id, name, values: [{id, name}]}]
data.structure.dimensions.observation = [{id, name, values: [{id, name}]}]
```
Dimension indices in series keys and time indices in observations map positionally to the values arrays.

### Key dataflows
`EXR` (exchange rates), `IR` (policy rate), `SHORT_RATES` (Nowa), `GOVT_GENERIC_RATES` (bond yields), `SEC` (securities), `LIQUIDITY_FORECAST`, `LIQUIDITY_STATISTICS`, `MONEY_MARKET`, `REGNET` (regional network survey), `FINANCIAL_INDICATORS`.

### DSD resolution
`get_dataflow_structure` in `client.py` first fetches all dataflows to extract the DSD ID from the dataflow's URN (`DataStructure=NB:{dsd_id}`), then fetches the structure definition. This is a two-request operation.
