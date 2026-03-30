"""MCP tool functions for the Norges Bank data API."""

from typing import Any, Dict, List, Optional

try:
    from .client import NorgesBankClient
    from .config import CURRENCY_ALIASES
except ImportError:
    from client import NorgesBankClient
    from config import CURRENCY_ALIASES

_client = NorgesBankClient()


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def _format_table(headers: List[str], rows: List[List[Any]]) -> str:
    """Format data as a pipe-separated text table."""
    str_rows = [[str(c) if c is not None else "" for c in row] for row in rows]
    widths = [len(h) for h in headers]
    for row in str_rows:
        for i, cell in enumerate(row):
            if i < len(widths):
                widths[i] = max(widths[i], len(cell))

    def pad(cells: List[str]) -> str:
        return " | ".join(c.ljust(widths[i]) if i < len(widths) else c for i, c in enumerate(cells))

    lines = [pad(headers), "-+-".join("-" * w for w in widths)]
    for row in str_rows:
        lines.append(pad(row))
    return "\n".join(lines)


def _parse_sdmx_json_data(data: Dict[str, Any]) -> str:
    """Parse SDMX-JSON data response into a readable text table.

    The SDMX-JSON format uses positional indices:
    - series keys like "0:1:0:0" map to dimension value positions
    - observation keys like "0", "1" map to time period positions
    """
    structure = data.get("data", {}).get("structure", {})
    datasets = data.get("data", {}).get("dataSets", [])

    if not datasets or not structure:
        return "No data returned."

    series_dims = structure.get("dimensions", {}).get("series", [])
    obs_dims = structure.get("dimensions", {}).get("observation", [])
    series_attrs = structure.get("attributes", {}).get("series", [])

    time_dim = obs_dims[0] if obs_dims else None
    time_values = time_dim.get("values", []) if time_dim else []

    all_series = datasets[0].get("series", {})

    if not all_series:
        return "No series in response."

    # Build output rows: one row per observation across all series
    headers = [d["name"] for d in series_dims] + ["Date", "Value"]
    rows: List[List[Any]] = []

    for series_key, series_data in all_series.items():
        # Decode series dimensions
        dim_indices = series_key.split(":")
        dim_labels = []
        for i, idx_str in enumerate(dim_indices):
            idx = int(idx_str)
            if i < len(series_dims):
                values = series_dims[i].get("values", [])
                if idx < len(values):
                    val = values[idx]
                    dim_labels.append(f"{val.get('name', val.get('id', ''))}")
                else:
                    dim_labels.append(str(idx))
            else:
                dim_labels.append(str(idx))

        # Decode observations
        observations = series_data.get("observations", {})
        for obs_key, obs_value in sorted(observations.items(), key=lambda x: int(x[0])):
            obs_idx = int(obs_key)
            date = time_values[obs_idx]["id"] if obs_idx < len(time_values) else obs_key
            value = obs_value[0] if isinstance(obs_value, list) else obs_value
            rows.append(dim_labels + [date, value])

    # If many rows, cap at 500 and note truncation
    truncated = False
    if len(rows) > 500:
        rows = rows[:500]
        truncated = True

    result = _format_table(headers, rows)
    if truncated:
        result += f"\n\n... truncated to 500 rows. Narrow your query with a more specific key or shorter time range."

    return result


def _resolve_currency(currency_input: str) -> str:
    """Resolve a currency name or alias to an ISO code."""
    normalized = currency_input.strip().lower()
    if normalized in CURRENCY_ALIASES:
        return CURRENCY_ALIASES[normalized]
    # If it's already an uppercase ISO code (3 letters), use as-is
    upper = currency_input.strip().upper()
    if len(upper) == 3 and upper.isalpha():
        return upper
    raise ValueError(
        f"Unknown currency: '{currency_input}'. "
        f"Use an ISO code (e.g. USD, EUR, SEK) or a common name (e.g. 'dollar', 'euro', 'pound')."
    )


# ---------------------------------------------------------------------------
# MCP Tools
# ---------------------------------------------------------------------------

def nb_list_dataflows() -> str:
    """List all available dataflows (datasets) from Norges Bank.

    Returns a table of dataflow IDs, names, and descriptions.
    This is the starting point for discovering what data is available.
    """
    try:
        data = _client.list_dataflows()
        dataflows = data.get("data", {}).get("dataflows", [])

        headers = ["ID", "Name (EN)", "Navn (NO)", "Description"]
        rows = []
        for df in dataflows:
            if df["id"] == "ANN_TEST":
                continue  # Skip internal test dataflow
            rows.append([
                df["id"],
                df.get("names", {}).get("en", df.get("name", "")),
                df.get("names", {}).get("no", ""),
                df.get("descriptions", {}).get("en", df.get("description", "")),
            ])

        return _format_table(headers, rows)

    except Exception as e:
        return f"Error listing dataflows: {e}"


def nb_get_dataflow_structure(dataflow_id: str) -> str:
    """Get the structure of a dataflow: its dimensions and valid codes/values.

    Args:
        dataflow_id: The dataflow ID (e.g. 'EXR', 'IR', 'SHORT_RATES').
                     Use nb_list_dataflows() to see available IDs.

    Returns the dimensions (filter axes) and their valid values, plus
    available codelists. This information tells you how to construct
    the 'key' parameter for nb_get_data().
    """
    try:
        data = _client.get_dataflow_structure(dataflow_id)
        codelists = data.get("data", {}).get("codelists", [])
        dsds = data.get("data", {}).get("dataStructures", [])

        sections: List[str] = [f"## Structure for dataflow: {dataflow_id}\n"]

        # Extract dimension info from the DSD
        if dsds:
            dsd = dsds[0]
            components = dsd.get("dataStructureComponents", {})
            dim_list = components.get("dimensionList", {}).get("dimensions", [])
            measure = components.get("measureList", {}).get("measures", [])

            if dim_list:
                sections.append("### Dimensions (used to build the key parameter)")
                sections.append("The key is dot-separated in this order:\n")
                for i, dim in enumerate(dim_list):
                    dim_id = dim.get("id", "")
                    # Find the concept name
                    concept_ref = dim.get("conceptIdentity", "")
                    codelist_ref = dim.get("localRepresentation", {}).get("enumeration", "")

                    # Extract codelist ID from URN
                    cl_id = ""
                    if "Codelist=NB:" in codelist_ref:
                        cl_id = codelist_ref.split("Codelist=NB:")[1].split("(")[0]

                    sections.append(f"  Position {i + 1}: {dim_id} (codelist: {cl_id})")

                sections.append("")

        # Format codelists
        if codelists:
            sections.append("### Available codes\n")
            for cl in codelists:
                cl_id = cl.get("id", "")
                cl_name = cl.get("name", "")
                codes = cl.get("codes", [])
                if not codes:
                    continue

                sections.append(f"**{cl_id}** ({cl_name}):")
                code_headers = ["Code", "Name (EN)", "Navn (NO)"]
                code_rows = []
                for code in codes:
                    code_rows.append([
                        code.get("id", ""),
                        code.get("names", {}).get("en", code.get("name", "")),
                        code.get("names", {}).get("no", ""),
                    ])
                sections.append(_format_table(code_headers, code_rows))
                sections.append("")

        # Add key construction hint
        sections.append("### How to build the key")
        sections.append(
            "Concatenate one value from each dimension with dots.\n"
            "Leave a position empty for wildcard (all values).\n"
            "Use + for multiple values in one position.\n\n"
            "Example for EXR: 'B.USD.NOK.SP' (business freq, USD, NOK, spot)\n"
            "Example with wildcard: 'B..NOK.SP' (all currencies)\n"
            "Example with multiple: 'B.USD+EUR+GBP.NOK.SP'"
        )

        return "\n".join(sections)

    except Exception as e:
        return f"Error getting structure for '{dataflow_id}': {e}"


def nb_get_data(
    dataflow_id: str,
    key: str = "",
    start_period: Optional[str] = None,
    end_period: Optional[str] = None,
    locale: str = "en",
) -> str:
    """Fetch data from a Norges Bank dataflow.

    Args:
        dataflow_id: The dataflow ID (e.g. 'EXR', 'IR', 'SHORT_RATES').
        key: SDMX key filter. Dot-separated dimension values.
             Empty string or omitted = all data (may be large).
             Empty positions = wildcard for that dimension.
             Examples:
               'B.USD.NOK.SP'         — daily USD/NOK spot rate
               'B.USD+EUR.NOK.SP'     — daily USD and EUR vs NOK
               'B..NOK.SP'            — all currencies vs NOK daily
               'M.USD.NOK.SP'         — monthly USD/NOK
        start_period: Start date in ISO format (e.g. '2024-01-01' or '2024').
        end_period: End date in ISO format (e.g. '2026-03-30' or '2026').
        locale: 'en' for English labels, 'no' for Norwegian.

    Returns formatted data table.
    """
    try:
        data = _client.get_data(
            dataflow_id=dataflow_id,
            key=key,
            start_period=start_period,
            end_period=end_period,
            locale=locale,
        )

        # Extract the dataflow name for context
        structure = data.get("data", {}).get("structure", {})
        name = structure.get("name", dataflow_id)
        desc = structure.get("description", "")

        header = f"## {name}"
        if desc:
            header += f"\n{desc}"
        if start_period or end_period:
            period_str = f"{start_period or '...'} to {end_period or '...'}"
            header += f"\nPeriod: {period_str}"
        header += f"\nKey: {key or '(all)'}\n"

        table = _parse_sdmx_json_data(data)

        return f"{header}\n{table}"

    except Exception as e:
        return f"Error fetching data from '{dataflow_id}': {e}"


def nb_get_exchange_rate(
    currency: str,
    start_period: Optional[str] = None,
    end_period: Optional[str] = None,
    frequency: str = "B",
) -> str:
    """Get exchange rates for a currency against NOK.

    A convenience tool that wraps nb_get_data() for the common case
    of looking up exchange rates.

    Args:
        currency: Currency code (e.g. 'USD', 'EUR') or common name
                  (e.g. 'dollar', 'euro', 'pound', 'yen', 'swedish').
                  Use 'TWI' for the trade-weighted index or 'I44' for
                  the import-weighted index.
        start_period: Start date (e.g. '2024-01-01'). Defaults to last 30 days.
        end_period: End date (e.g. '2026-03-30'). Defaults to today.
        frequency: 'B' for business daily (default), 'M' for monthly, 'A' for annual.

    Returns exchange rate data as a formatted table.
    """
    try:
        code = _resolve_currency(currency)
        key = f"{frequency}.{code}.NOK.SP"
        return nb_get_data(
            dataflow_id="EXR",
            key=key,
            start_period=start_period,
            end_period=end_period,
        )
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"Error fetching exchange rate for '{currency}': {e}"


def nb_get_policy_rate(
    start_period: Optional[str] = None,
    end_period: Optional[str] = None,
    frequency: str = "B",
) -> str:
    """Get Norges Bank's key policy rate (styringsrenten).

    Returns the policy rate, overnight lending rate, and reserve rate.

    Args:
        start_period: Start date (e.g. '2020-01-01'). Defaults to last year.
        end_period: End date. Defaults to today.
        frequency: 'B' for business daily (default), 'M' for monthly, 'A' for annual.

    Returns rate data as a formatted table.
    """
    try:
        key = f"{frequency}..."
        return nb_get_data(
            dataflow_id="IR",
            key=key,
            start_period=start_period,
            end_period=end_period,
        )
    except Exception as e:
        return f"Error fetching policy rate: {e}"


def nb_get_api_status() -> str:
    """Check the Norges Bank API status with a minimal request.

    Makes a lightweight request to verify the API is reachable.
    """
    try:
        data = _client.list_dataflows()
        dataflows = data.get("data", {}).get("dataflows", [])
        return (
            f"Norges Bank API is online.\n"
            f"Available dataflows: {len(dataflows)}\n"
            f"Base URL: {_client.base_url}"
        )
    except Exception as e:
        return f"Norges Bank API error: {e}"
