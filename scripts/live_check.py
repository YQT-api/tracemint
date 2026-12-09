#!/usr/bin/env python3
"""Local live-verification harness (not part of the shipped product).

Feeds previously fetched live CoinGecko payloads (JSON files in a directory)
through the real TraceMint agent pipeline, so parsing can be checked against
live field shapes without embedding any credential handling in the entry
code. The shipped product reads COINGECKO_API_KEY from the environment.

Usage: python3 scripts/live_check.py <payload_dir> <query> <out.md>
Payload dir must contain: search_pools.json token_data.json token_info.json
token_pools.json ohlcv.json top_holders.json category_pools.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tracemint.agent import DueDiligenceAgent
from tracemint.report import render_markdown


class CachedLiveClient:
    mode = "live"

    def __init__(self, payload_dir):
        self.dir = payload_dir
        self.calls = []

    def _load(self, name):
        with open(os.path.join(self.dir, name)) as f:
            return json.load(f)

    def search_pools(self, query):
        return self._load("search_pools.json")

    def token_data(self, address):
        return self._load("token_data.json")

    def token_info(self, address):
        return self._load("token_info.json")

    def token_pools(self, address):
        return self._load("token_pools.json")

    def token_ohlcv(self, address, timeframe="day", limit=30):
        return self._load("ohlcv.json")

    def top_holders(self, address, holders=10):
        return self._load("top_holders.json")

    def category_pools(self, category_id):
        return self._load("category_pools.json")


def main(argv):
    payload_dir, query, out = argv[1], argv[2], argv[3]
    memo = DueDiligenceAgent(CachedLiveClient(payload_dir)).run(query)
    with open(out, "w") as f:
        f.write(render_markdown(memo))
    print(f"risk={memo.risk_score} verdict={memo.verdict}")
    print(f"flags={[(f.severity, f.title, f.points) for f in memo.flags]}")
    print(f"comparables={len(memo.comparables)} warnings={memo.warnings}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main(sys.argv)
