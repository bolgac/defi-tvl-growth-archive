"""DefiLlama HTTP collector built on the Python standard library."""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request
from typing import Any

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 30.0
USER_AGENT = "defi-tvl-growth-archive/0.1.0"


class DefiLlamaError(RuntimeError):
    """Raised when a DefiLlama request fails or returns invalid data."""


class DefiLlamaCollector:
    """Fetches live data from the public DefiLlama TVL endpoints."""

    BASE_URL = "https://api.llama.fi"

    def __init__(self, timeout: float = DEFAULT_TIMEOUT, user_agent: str = USER_AGENT) -> None:
        self.timeout = timeout
        self.user_agent = user_agent

    def _fetch_json(self, path: str) -> Any:
        url = f"{self.BASE_URL}{path}"
        req = urllib.request.Request(
            url,
            headers={"User-Agent": self.user_agent, "Accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
        except urllib.error.URLError as exc:
            raise DefiLlamaError(f"GET {url} failed: {exc}") from exc
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DefiLlamaError(f"GET {url} returned invalid JSON: {exc}") from exc

    def fetch_chains(self) -> list[dict]:
        data = self._fetch_json("/v2/chains")
        if not isinstance(data, list):
            raise DefiLlamaError("/v2/chains: expected a list")
        return data

    def fetch_protocols(self) -> list[dict]:
        data = self._fetch_json("/protocols")
        if not isinstance(data, list):
            raise DefiLlamaError("/protocols: expected a list")
        return data

    def fetch_historical_chain_tvl(self, chain: str) -> list[dict]:
        data = self._fetch_json(f"/v2/historicalChainTvl/{chain}")
        if not isinstance(data, list):
            raise DefiLlamaError(f"/v2/historicalChainTvl/{chain}: expected a list")
        return data