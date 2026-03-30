"""HTTP client for the Norges Bank SDMX REST API."""

from typing import Any, Dict, List, Optional

import requests

try:
    from .config import (
        API_PREFIX,
        BASE_URL,
        DEFAULT_FORMAT,
        DEFAULT_LOCALE,
        REQUEST_TIMEOUT_SECONDS,
        USER_AGENT,
    )
except ImportError:
    from config import (
        API_PREFIX,
        BASE_URL,
        DEFAULT_FORMAT,
        DEFAULT_LOCALE,
        REQUEST_TIMEOUT_SECONDS,
        USER_AGENT,
    )


class NorgesBankClient:
    """Client for the Norges Bank SDMX 2.1 REST API."""

    def __init__(self, base_url: str = BASE_URL) -> None:
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    def _headers(self) -> Dict[str, str]:
        return {
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        }

    def _url(self, path: str) -> str:
        return f"{self.base_url}{API_PREFIX}{path}"

    def _get(self, path: str, params: Optional[Dict[str, str]] = None) -> Any:
        url = self._url(path)
        resp = self.session.get(
            url, headers=self._headers(), params=params, timeout=REQUEST_TIMEOUT_SECONDS
        )
        if not resp.ok:
            raise RuntimeError(
                f"Norges Bank API error: {resp.status_code} for {url}. {resp.text[:300]}"
            )
        ct = resp.headers.get("content-type", "")
        if "json" in ct:
            return resp.json()
        return resp.text

    def list_dataflows(self) -> Any:
        """List all available dataflows (datasets)."""
        return self._get("/dataflow", params={"format": DEFAULT_FORMAT})

    def get_dataflow_structure(self, dataflow_id: str) -> Any:
        """Get the data structure definition (dimensions, codelists) for a dataflow.

        The ?references=all parameter tells the SDMX server to include
        all related metadata: codelists, concept schemes, constraints.
        """
        # First we need the DSD ID from the dataflow
        df_data = self.list_dataflows()
        dsd_id = None
        for df in df_data.get("data", {}).get("dataflows", []):
            if df["id"] == dataflow_id:
                # The structure URN contains the DSD reference
                struct_urn = df.get("structure", "")
                # Extract DSD ID from URN like:
                # urn:sdmx:org.sdmx.infomodel.datastructure.DataStructure=NB:DSD_EXR(1.0)
                if "DataStructure=NB:" in struct_urn:
                    dsd_part = struct_urn.split("DataStructure=NB:")[1]
                    dsd_id = dsd_part.split("(")[0]
                break

        if not dsd_id:
            raise RuntimeError(
                f"Dataflow '{dataflow_id}' not found. "
                "Use nb_list_dataflows() to see available dataflows."
            )

        return self._get(
            f"/datastructure/NB/{dsd_id}",
            params={"references": "all", "format": DEFAULT_FORMAT},
        )

    def get_data(
        self,
        dataflow_id: str,
        key: str = "",
        start_period: Optional[str] = None,
        end_period: Optional[str] = None,
        locale: str = DEFAULT_LOCALE,
    ) -> Any:
        """Fetch data from a dataflow.

        Args:
            dataflow_id: The dataflow ID (e.g. 'EXR', 'IR', 'SHORT_RATES')
            key: SDMX key filter as dot-separated dimension values.
                 Empty positions act as wildcards.
                 Example: 'B.USD.NOK.SP' or 'B.USD+EUR.NOK.SP'
            start_period: Start date (ISO format, e.g. '2024-01-01')
            end_period: End date (ISO format, e.g. '2026-03-30')
            locale: Language for labels ('en' or 'no')
        """
        params: Dict[str, str] = {"format": DEFAULT_FORMAT, "locale": locale}
        if start_period:
            params["startPeriod"] = start_period
        if end_period:
            params["endPeriod"] = end_period

        path = f"/data/{dataflow_id}"
        if key:
            path = f"{path}/{key}"

        return self._get(path, params=params)
