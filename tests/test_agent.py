import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tracemint.agent import DueDiligenceAgent
from tracemint.client import CoinGeckoError, DemoClient, LiveClient, make_client
from tracemint.report import render_html, render_markdown


class DemoPipelineTest(unittest.TestCase):
    def setUp(self):
        self.agent = DueDiligenceAgent(DemoClient())

    def test_healthy_demo_token_scores_low(self):
        memo = self.agent.run("DEMO")
        self.assertEqual(memo.mode, "demo")
        self.assertEqual(memo.token["symbol"], "DEMO")
        self.assertLess(memo.risk_score, 20, memo.flags)
        self.assertIn("LOW RISK", memo.verdict)

    def test_red_flag_token_scores_high(self):
        memo = self.agent.run("RUGGY")
        self.assertGreaterEqual(memo.risk_score, 65, memo.flags)
        titles = " ".join(f.title for f in memo.flags)
        self.assertIn("Mint authority still active", titles)
        self.assertIn("Extreme holder concentration", titles)

    def test_every_figure_has_a_source(self):
        memo = self.agent.run("DEMO")
        labels = {s.label for s in memo.sources}
        for expected in ("Price (USD)", "Total liquidity reserve (USD)",
                         "GT Score", "Top-10 holder share (%)"):
            self.assertIn(expected, labels)
        for s in memo.sources:
            self.assertTrue(s.endpoint.startswith("GET /onchain"), s)
            self.assertTrue(s.docs_url.startswith("https://docs.coingecko.com"), s)

    def test_comparables_include_subject(self):
        memo = self.agent.run("DEMO")
        self.assertTrue(any(c["is_subject"] for c in memo.comparables))
        self.assertGreaterEqual(len(memo.comparables), 3)

    def test_ohlcv_stats_derived(self):
        memo = self.agent.run("RUGGY")
        self.assertEqual(memo.price_stats["days"], 30)
        self.assertLess(memo.price_stats["drawdown_from_peak_pct"], -40)

    def test_unknown_demo_ticker_errors_clearly(self):
        with self.assertRaises(CoinGeckoError):
            self.agent.run("NOPE")

    def test_markdown_labels_demo_and_attributes(self):
        md = render_markdown(self.agent.run("DEMO"))
        self.assertIn("DEMO MODE", md)
        self.assertIn("Data by [CoinGecko]", md)
        self.assertIn("Source ledger", md)

    def test_html_is_self_contained(self):
        page = render_html(self.agent.run("RUGGY"))
        self.assertIn("<!DOCTYPE html>", page)
        self.assertIn("EXTREME RISK", page)
        self.assertIn("Data by", page)
        self.assertNotIn("http://", page.replace("https://", ""))


class ClientTest(unittest.TestCase):
    def test_no_key_means_demo(self):
        old = os.environ.pop("COINGECKO_API_KEY", None)
        try:
            self.assertEqual(make_client().mode, "demo")
            self.assertEqual(make_client(force_demo=True).mode, "demo")
        finally:
            if old is not None:
                os.environ["COINGECKO_API_KEY"] = old

    def test_live_client_requires_key(self):
        old = os.environ.pop("COINGECKO_API_KEY", None)
        try:
            with self.assertRaises(CoinGeckoError):
                LiveClient()
        finally:
            if old is not None:
                os.environ["COINGECKO_API_KEY"] = old

    def test_live_paths_are_documented_endpoints(self):
        client = LiveClient(api_key="test-key-not-real")
        seen = []
        client._get = lambda path, params=None: seen.append(path) or {}
        addr = "So11111111111111111111111111111111111111112"
        client.search_pools("SOL")
        client.token_data(addr)
        client.token_info(addr)
        client.token_pools(addr)
        client.token_ohlcv(addr)
        client.top_holders(addr)
        client.category_pools("pump-fun")
        self.assertEqual(seen, [
            "/onchain/search/pools",
            f"/onchain/networks/solana/tokens/{addr}",
            f"/onchain/networks/solana/tokens/{addr}/info",
            f"/onchain/networks/solana/tokens/{addr}/pools",
            f"/onchain/networks/solana/tokens/{addr}/ohlcv/day",
            f"/onchain/networks/solana/tokens/{addr}/top_holders",
            "/onchain/categories/pump-fun/pools",
        ])


class LiveShapeTest(unittest.TestCase):
    """Payload shapes verified against the live Analyst API on 2026-12-10
    (BONK): category pools use flat h24_volume_usd, top_holders objects are
    rank/address/label/amount/percentage/value, is_honeypot may be the
    string "unknown", and total_reserve_in_usd can be a 100+ digit decimal.
    """

    def _stub_client(self):
        addr = "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263"

        class Stub:
            mode = "live"

            def search_pools(self, q):
                return {"data": [], "included": []}

            def token_data(self, a):
                return {"data": {"attributes": {
                    "address": addr, "name": "Bonk", "symbol": "Bonk",
                    "price_usd": "0.000001887", "fdv_usd": "166047468.3",
                    "market_cap_usd": "166047468.3",
                    "total_reserve_in_usd": "1312540." + "7" * 120,
                    "volume_usd": {"h24": "418673.28"}}}, "included": []}

            def token_info(self, a):
                return {"data": {"attributes": {
                    "gt_score": 58.9, "gt_verified": True,
                    "mint_authority": "no", "freeze_authority": "no",
                    "is_honeypot": "unknown",
                    "developer_holding_percentage": 0.0,
                    "gt_category_ids": ["bonk-flippers"],
                    "holders": {"count": 1015419, "distribution_percentage": {
                        "top_10": "40.9598", "11_20": "9.7438",
                        "21_40": "11.4235", "rest": "37.8729"}}}}}

            def token_pools(self, a):
                return {"data": [], "included": []}

            def token_ohlcv(self, a):
                return {"data": {"attributes": {"ohlcv_list": [
                    [1796774400, 1.8e-6, 1.9e-6, 1.7e-6, 1.887e-6, 1e5],
                    [1796688000, 2.0e-6, 2.1e-6, 1.9e-6, 2.0e-6, 1e5]]}}}

            def top_holders(self, a):
                return {"data": {"type": "top_holder", "attributes": {
                    "last_updated_at": "2026-12-09T19:33:27.131Z",
                    "holders": [{"rank": 1, "address": "51yZyDSnec4xnUv7XLRVYcDyV4x3wUtzrDcRaYbmQU5j",
                                 "label": None, "amount": "9345595173273.732",
                                 "percentage": "10.6207", "value": "17635017.06"}]}}}

            def category_pools(self, cid):
                return {"data": [{
                    "attributes": {"address": "pool1", "name": "Bonk / SOL",
                                   "base_token_price_usd": "0.000001887",
                                   "fdv_usd": "166047468.3",
                                   "reserve_in_usd": "185892.2",
                                   "h24_volume_usd": "123456.7",
                                   "price_change_percentage": {"h24": "-1.2"}},
                    "relationships": {
                        "base_token": {"data": {"id": f"solana_{addr}", "type": "token"}},
                        "network": {"data": {"id": "solana", "type": "network"}}}}],
                    "included": [{"id": f"solana_{addr}", "type": "token",
                                  "attributes": {"address": addr, "name": "Bonk",
                                                 "symbol": "Bonk"}}]}

        return Stub(), addr

    def test_live_shapes_parse(self):
        stub, addr = self._stub_client()
        memo = DueDiligenceAgent(stub).run(addr)
        self.assertEqual(memo.holders["top_holders"][0]["percentage"], "10.6207")
        self.assertEqual(len(memo.comparables), 1)
        self.assertAlmostEqual(memo.comparables[0]["volume_h24_usd"], 123456.7)
        self.assertTrue(memo.comparables[0]["is_subject"])
        titles = {f.title: f.severity for f in memo.flags}
        self.assertEqual(titles.get("Honeypot status unknown"), "unknown")
        self.assertEqual(titles.get("High holder concentration"), "medium")

    def test_resolve_prefers_listed_token_over_impostor(self):
        # Live 2026-12-10: impostor "Bonk" mint had ~9x real BONK reserve
        # but no coingecko_coin_id; resolution must pick the listed token.
        real = "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263"
        fake = "BonkUg9t46HnxF4erZzmnB4Ae6oEcDS4V66zqUoUhwWY"

        def pool(addr, reserve):
            return {"attributes": {"reserve_in_usd": str(reserve)},
                    "relationships": {"base_token": {"data": {"id": f"solana_{addr}"}}}}

        class Stub:
            mode = "live"

            def search_pools(self, q):
                return {"data": [pool(fake, 1_752_205), pool(real, 185_956)],
                        "included": [
                            {"id": f"solana_{fake}", "type": "token", "attributes": {
                                "address": fake, "name": "Bonk", "symbol": "Bonk",
                                "coingecko_coin_id": None}},
                            {"id": f"solana_{real}", "type": "token", "attributes": {
                                "address": real, "name": "Bonk", "symbol": "Bonk",
                                "coingecko_coin_id": "bonk"}}]}

        from tracemint.agent import Memo
        agent = DueDiligenceAgent(Stub())
        self.assertEqual(agent.resolve("BONK", Memo(query="BONK", mode="live",
                                                   generated_at="")), real)

    def test_source_ledger_trims_extreme_precision(self):
        stub, addr = self._stub_client()
        memo = DueDiligenceAgent(stub).run(addr)
        reserve = [s for s in memo.sources
                   if s.label == "Total liquidity reserve (USD)"][0]
        self.assertLess(len(reserve.value), 20, reserve.value)


if __name__ == "__main__":
    unittest.main()
