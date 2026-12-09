"""CoinGecko onchain API client (live) with an identical demo twin.

Verified against docs.coingecko.com (Dec 2026):
  GET /onchain/search/pools?query=&network=solana&include=base_token,quote_token,dex
  GET /onchain/networks/solana/tokens/{address}?include=top_pools
  GET /onchain/networks/solana/tokens/{address}/info
  GET /onchain/networks/solana/tokens/{token_address}/pools
  GET /onchain/networks/solana/tokens/{token_address}/ohlcv/{timeframe}
  GET /onchain/networks/solana/tokens/{address}/top_holders   (Analyst+)
  GET /onchain/categories/{category_id}/pools                 (Analyst+)
Pro/Analyst keys: base https://pro-api.coingecko.com/api/v3,
header ``x-cg-pro-api-key``.  The key is read from COINGECKO_API_KEY only
and is never logged or written to disk.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request

from . import demo_data

NETWORK = "solana"
PRO_BASE = "https://pro-api.coingecko.com/api/v3"

DOCS = {
    "search_pools": "https://docs.coingecko.com/reference/search-pools",
    "token_data": "https://docs.coingecko.com/reference/token-data-contract-address",
    "token_info": "https://docs.coingecko.com/reference/token-info-contract-address",
    "top_pools": "https://docs.coingecko.com/reference/top-pools-contract-address",
    "token_ohlcv": "https://docs.coingecko.com/reference/token-ohlcv-token-address",
    "top_holders": "https://docs.coingecko.com/reference/top-token-holders-token-address",
    "category_pools": "https://docs.coingecko.com/reference/pools-category",
}


class CoinGeckoError(RuntimeError):
    pass


class LiveClient:
    mode = "live"

    def __init__(self, api_key: str | None = None, timeout: float = 20.0):
        self.api_key = api_key or os.environ.get("COINGECKO_API_KEY", "").strip()
        if not self.api_key:
            raise CoinGeckoError("COINGECKO_API_KEY is not set")
        self.timeout = timeout
        self.calls: list[dict] = []

    def _get(self, path: str, params: dict | None = None) -> dict:
        url = PRO_BASE + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={
            "x-cg-pro-api-key": self.api_key,
            "accept": "application/json",
            "user-agent": "TraceMint/0.1 (Superteam Long Tail hackathon)",
        })
        self.calls.append({"path": path, "params": params or {}})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:300]
            raise CoinGeckoError(f"CoinGecko HTTP {e.code} on {path}: {body}") from e
        except (urllib.error.URLError, TimeoutError) as e:
            raise CoinGeckoError(f"CoinGecko request failed on {path}: {e}") from e

    def search_pools(self, query: str) -> dict:
        return self._get("/onchain/search/pools", {
            "query": query, "network": NETWORK,
            "include": "base_token,quote_token,dex", "page": 1})

    def token_data(self, address: str) -> dict:
        return self._get(f"/onchain/networks/{NETWORK}/tokens/{address}",
                         {"include": "top_pools"})

    def token_info(self, address: str) -> dict:
        return self._get(f"/onchain/networks/{NETWORK}/tokens/{address}/info")

    def token_pools(self, address: str) -> dict:
        return self._get(f"/onchain/networks/{NETWORK}/tokens/{address}/pools",
                         {"include": "base_token,quote_token,dex", "page": 1})

    def token_ohlcv(self, address: str, timeframe: str = "day", limit: int = 30) -> dict:
        return self._get(
            f"/onchain/networks/{NETWORK}/tokens/{address}/ohlcv/{timeframe}",
            {"aggregate": 1, "limit": limit, "currency": "usd"})

    def top_holders(self, address: str, holders: int = 10) -> dict:
        return self._get(f"/onchain/networks/{NETWORK}/tokens/{address}/top_holders",
                         {"holders": holders})

    def category_pools(self, category_id: str) -> dict:
        return self._get(f"/onchain/categories/{category_id}/pools",
                         {"include": "base_token,network", "page": 1,
                          "sort": "h24_volume_usd_desc"})


class DemoClient:
    """Same interface, fictional payloads. Clearly labelled everywhere."""

    mode = "demo"

    def __init__(self):
        self.calls: list[dict] = []
        self._current = None

    def _token(self, address: str) -> dict:
        t = demo_data.find_demo_token(address)
        if t is None:
            raise CoinGeckoError(
                f"Demo mode only knows DEMO and RUGGY (got {address!r}). "
                "Set COINGECKO_API_KEY for live data on any Solana token.")
        self._current = t
        return t

    def search_pools(self, query: str) -> dict:
        self.calls.append({"path": "/onchain/search/pools", "params": {"query": query}})
        t = demo_data.find_demo_token(query)
        if t is None:
            raise CoinGeckoError(
                f"Demo mode only knows DEMO and RUGGY (got {query!r}). "
                "Set COINGECKO_API_KEY for live search.")
        self._current = t
        return demo_data.demo_pools(t)

    def token_data(self, address: str) -> dict:
        self.calls.append({"path": f"/onchain/networks/solana/tokens/{address}", "params": {}})
        return demo_data.demo_token_data(self._token(address))

    def token_info(self, address: str) -> dict:
        self.calls.append({"path": f"/onchain/networks/solana/tokens/{address}/info", "params": {}})
        return demo_data.demo_token_info(self._token(address))

    def token_pools(self, address: str) -> dict:
        self.calls.append({"path": f"/onchain/networks/solana/tokens/{address}/pools", "params": {}})
        return demo_data.demo_pools(self._token(address))

    def token_ohlcv(self, address: str, timeframe: str = "day", limit: int = 30) -> dict:
        self.calls.append({"path": f"/onchain/networks/solana/tokens/{address}/ohlcv/{timeframe}",
                           "params": {"limit": limit}})
        return demo_data.demo_ohlcv(self._token(address))

    def top_holders(self, address: str, holders: int = 10) -> dict:
        self.calls.append({"path": f"/onchain/networks/solana/tokens/{address}/top_holders",
                           "params": {"holders": holders}})
        return demo_data.demo_top_holders(self._token(address))

    def category_pools(self, category_id: str) -> dict:
        self.calls.append({"path": f"/onchain/categories/{category_id}/pools", "params": {}})
        return demo_data.demo_category_pools()


def make_client(force_demo: bool = False):
    """Live when a key is present, demo otherwise (or when forced)."""
    if force_demo or not os.environ.get("COINGECKO_API_KEY", "").strip():
        return DemoClient()
    return LiveClient()
