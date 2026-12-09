"""TraceMint agent: resolve -> gather -> verify -> score -> memo.

Design rule: the agent never invents a number.  Every figure in the memo
is copied from a CoinGecko response field (or, in demo mode, from the
labelled fictional payload) and recorded in a source ledger with the
endpoint and field path it came from.  Derived values (ratios, drawdown,
risk score) show their formula and inputs.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone

from .client import DOCS, CoinGeckoError

BASE58_RE = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")


def _f(value):
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def _attrs(payload: dict) -> dict:
    return ((payload or {}).get("data") or {}).get("attributes") or {}


def _included_index(payload: dict) -> dict:
    return {item.get("id"): item for item in (payload or {}).get("included") or []}


@dataclass
class Source:
    label: str
    value: str
    endpoint: str
    field_path: str
    docs_url: str


@dataclass
class Flag:
    severity: str  # high | medium | low | ok | unknown
    title: str
    evidence: str
    points: int


@dataclass
class Memo:
    query: str
    mode: str
    generated_at: str
    token: dict = field(default_factory=dict)
    market: dict = field(default_factory=dict)
    security: dict = field(default_factory=dict)
    holders: dict = field(default_factory=dict)
    pools: list = field(default_factory=list)
    ohlcv: list = field(default_factory=list)
    price_stats: dict = field(default_factory=dict)
    comparables: list = field(default_factory=list)
    flags: list = field(default_factory=list)
    risk_score: int = 0
    verdict: str = ""
    sources: list = field(default_factory=list)
    agent_log: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "query": self.query, "mode": self.mode,
            "generated_at": self.generated_at, "token": self.token,
            "market": self.market, "security": self.security,
            "holders": self.holders, "pools": self.pools,
            "ohlcv": self.ohlcv, "price_stats": self.price_stats,
            "comparables": self.comparables,
            "flags": [vars(f) for f in self.flags],
            "risk_score": self.risk_score, "verdict": self.verdict,
            "sources": [vars(s) for s in self.sources],
            "agent_log": self.agent_log, "warnings": self.warnings,
            "attribution": "Data by CoinGecko (onchain / GeckoTerminal).",
        }


class DueDiligenceAgent:
    def __init__(self, client):
        self.client = client

    # -- step 1: resolve ticker/address ------------------------------------
    def resolve(self, query: str, memo: Memo) -> str:
        q = query.strip()
        if BASE58_RE.match(q) and len(q) >= 32 and not q.isupper():
            memo.agent_log.append(f"Input looks like a Solana mint address; using it directly: {q}")
            return q
        if BASE58_RE.match(q) and len(q) >= 40:
            memo.agent_log.append(f"Input looks like a Solana mint address; using it directly: {q}")
            return q
        memo.agent_log.append(
            f"Resolving ticker {q!r} via GET /onchain/search/pools (network=solana)…")
        payload = self.client.search_pools(q)
        included = _included_index(payload)
        best = None
        for pool in payload.get("data") or []:
            rel = ((pool.get("relationships") or {}).get("base_token") or {}).get("data") or {}
            base = included.get(rel.get("id")) or {}
            battrs = base.get("attributes") or {}
            reserve = _f((pool.get("attributes") or {}).get("reserve_in_usd")) or 0
            exact = (battrs.get("symbol") or "").upper() == q.upper().lstrip("$")
            # Live check 2026-12-10: an impostor "Bonk" mint had ~9x the
            # reserve of real BONK. A CoinGecko-listed coin id is the
            # reliable identity signal, so it outranks raw liquidity.
            listed = bool(battrs.get("coingecko_coin_id"))
            score = (2 if exact else 0, 1 if listed else 0, reserve)
            if best is None or score > best[0]:
                best = (score, battrs)
        if not best or not best[1].get("address"):
            raise CoinGeckoError(f"No Solana pool found for {q!r}. Try the mint address.")
        address = best[1]["address"]
        memo.agent_log.append(
            f"Resolved to {best[1].get('name')} ({best[1].get('symbol')}) mint {address} "
            "— exact-symbol match, preferring CoinGecko-listed tokens over "
            "same-symbol impostors, then highest liquidity.")
        memo.sources.append(Source("Resolved mint address", address,
                                   "GET /onchain/search/pools",
                                   "included[].attributes.address (base_token)",
                                   DOCS["search_pools"]))
        return address

    # -- step 2: gather ------------------------------------------------------
    def _try(self, memo: Memo, label: str, fn, *args):
        try:
            out = fn(*args)
            memo.agent_log.append(f"Fetched {label}.")
            return out
        except CoinGeckoError as e:
            memo.warnings.append(f"{label} unavailable: {e}")
            memo.agent_log.append(f"Could not fetch {label}; continuing with partial data.")
            return None

    def run(self, query: str) -> Memo:
        memo = Memo(query=query, mode=self.client.mode,
                    generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
        memo.agent_log.append(
            "Plan: resolve token → pull market, security, pools, OHLCV, holders, "
            "category comparables from CoinGecko → run evidence-linked risk checks → write memo.")
        address = self.resolve(query, memo)

        token_data = self.client.token_data(address)  # core call: must succeed
        memo.agent_log.append("Fetched token market data (price, FDV, liquidity, volume).")
        info = self._try(memo, "token info / security", self.client.token_info, address)
        pools_p = self._try(memo, "top pools", self.client.token_pools, address)
        ohlcv_p = self._try(memo, "30d daily OHLCV", self.client.token_ohlcv, address)
        holders_p = self._try(memo, "top holders", self.client.top_holders, address)

        self._normalize(memo, address, token_data, info, pools_p, ohlcv_p, holders_p)

        # Comparables via the token's first GeckoTerminal category.
        cat_ids = memo.security.get("gt_category_ids") or []
        if cat_ids:
            comp = self._try(memo, f"category comparables ({cat_ids[0]})",
                             self.client.category_pools, cat_ids[0])
            if comp:
                self._comparables(memo, comp, address)
        else:
            memo.warnings.append("No category id on token info; comparables skipped.")

        self._risk(memo)
        memo.agent_log.append(
            f"Risk engine: {len(memo.flags)} checks, score {memo.risk_score}/100 → {memo.verdict}.")
        memo.agent_log.append("Memo written with a source ledger for every figure.")
        return memo

    # -- normalize -----------------------------------------------------------
    def _src(self, memo, label, value, endpoint, field_path, docs_key):
        if value is not None:
            # Live payloads carry extreme-precision decimal strings (e.g.
            # total_reserve_in_usd with 100+ digits); ledger shows 6 sig figs.
            num = _f(value)
            shown = f"{num:.6g}" if num is not None and not isinstance(value, int) else str(value)
            memo.sources.append(Source(label, shown, endpoint, field_path, DOCS[docs_key]))

    def _normalize(self, memo, address, token_data, info, pools_p, ohlcv_p, holders_p):
        a = _attrs(token_data)
        memo.token = {
            "address": a.get("address") or address,
            "name": a.get("name"), "symbol": a.get("symbol"),
            "decimals": a.get("decimals"),
            "coingecko_coin_id": a.get("coingecko_coin_id"),
            "network": "solana",
        }
        vol = a.get("volume_usd") or {}
        memo.market = {
            "price_usd": _f(a.get("price_usd")),
            "fdv_usd": _f(a.get("fdv_usd")),
            "market_cap_usd": _f(a.get("market_cap_usd")),
            "total_reserve_in_usd": _f(a.get("total_reserve_in_usd")),
            "volume_h24_usd": _f(vol.get("h24")),
            "normalized_total_supply": _f(a.get("normalized_total_supply")),
        }
        ep = "GET /onchain/networks/solana/tokens/{address}"
        self._src(memo, "Price (USD)", a.get("price_usd"), ep, "data.attributes.price_usd", "token_data")
        self._src(memo, "FDV (USD)", a.get("fdv_usd"), ep, "data.attributes.fdv_usd", "token_data")
        self._src(memo, "Market cap (USD)", a.get("market_cap_usd"), ep,
                  "data.attributes.market_cap_usd", "token_data")
        self._src(memo, "Total liquidity reserve (USD)", a.get("total_reserve_in_usd"), ep,
                  "data.attributes.total_reserve_in_usd", "token_data")
        self._src(memo, "24h volume (USD)", vol.get("h24"), ep,
                  "data.attributes.volume_usd.h24", "token_data")

        ia = _attrs(info) if info else {}
        holders = ia.get("holders") or {}
        dist = holders.get("distribution_percentage") or {}
        memo.security = {
            "gt_score": _f(ia.get("gt_score")),
            "gt_score_details": ia.get("gt_score_details") or {},
            "gt_verified": ia.get("gt_verified"),
            "mint_authority": ia.get("mint_authority"),
            "freeze_authority": ia.get("freeze_authority"),
            "is_honeypot": ia.get("is_honeypot"),
            "developer_holding_percentage": _f(ia.get("developer_holding_percentage")),
            "categories": ia.get("categories") or [],
            "gt_category_ids": ia.get("gt_category_ids") or [],
            "description": ia.get("description"),
            "websites": ia.get("websites") or [],
        }
        memo.holders = {
            "count": holders.get("count"),
            "top_10_pct": _f(dist.get("top_10")),
            "distribution": dist,
            "top_holders": (_attrs(holders_p).get("holders") if holders_p else []) or [],
        }
        ep_i = "GET /onchain/networks/solana/tokens/{address}/info"
        self._src(memo, "GT Score", ia.get("gt_score"), ep_i, "data.attributes.gt_score", "token_info")
        self._src(memo, "Mint authority", ia.get("mint_authority"), ep_i,
                  "data.attributes.mint_authority", "token_info")
        self._src(memo, "Freeze authority", ia.get("freeze_authority"), ep_i,
                  "data.attributes.freeze_authority", "token_info")
        self._src(memo, "Honeypot flag", ia.get("is_honeypot"), ep_i,
                  "data.attributes.is_honeypot", "token_info")
        self._src(memo, "Holder count", holders.get("count"), ep_i,
                  "data.attributes.holders.count", "token_info")
        self._src(memo, "Top-10 holder share (%)", dist.get("top_10"), ep_i,
                  "data.attributes.holders.distribution_percentage.top_10", "token_info")
        self._src(memo, "Developer holding (%)", ia.get("developer_holding_percentage"), ep_i,
                  "data.attributes.developer_holding_percentage", "token_info")

        # Pools: prefer the dedicated endpoint, fall back to included top_pools.
        pool_rows = []
        if pools_p:
            included = _included_index(pools_p)
            for p in pools_p.get("data") or []:
                pa = p.get("attributes") or {}
                dex_rel = ((p.get("relationships") or {}).get("dex") or {}).get("data") or {}
                dex = (included.get(dex_rel.get("id")) or {}).get("attributes") or {}
                pool_rows.append(self._pool_row(pa, dex.get("name")))
        if not pool_rows:
            for item in token_data.get("included") or []:
                if item.get("type") == "pool":
                    pool_rows.append(self._pool_row(item.get("attributes") or {}, None))
        memo.pools = sorted(pool_rows, key=lambda r: r["reserve_in_usd"] or 0, reverse=True)[:5]
        if memo.pools:
            top = memo.pools[0]
            self._src(memo, "Top pool liquidity (USD)", top["reserve_in_usd"],
                      "GET /onchain/networks/solana/tokens/{token_address}/pools",
                      "data[].attributes.reserve_in_usd", "top_pools")
            self._src(memo, "Top pool created", top["pool_created_at"],
                      "GET /onchain/networks/solana/tokens/{token_address}/pools",
                      "data[].attributes.pool_created_at", "top_pools")

        rows = []
        if ohlcv_p:
            rows = _attrs(ohlcv_p).get("ohlcv_list") or []
        memo.ohlcv = [r for r in rows if isinstance(r, (list, tuple)) and len(r) >= 6]
        memo.ohlcv.sort(key=lambda r: r[0])
        if len(memo.ohlcv) >= 2:
            closes = [float(r[4]) for r in memo.ohlcv]
            highs = [float(r[2]) for r in memo.ohlcv]
            peak = max(highs)
            last = closes[-1]
            memo.price_stats = {
                "days": len(memo.ohlcv),
                "first_close": closes[0], "last_close": last,
                "change_pct": (last / closes[0] - 1) * 100 if closes[0] else None,
                "drawdown_from_peak_pct": (last / peak - 1) * 100 if peak else None,
                "peak_high": peak,
            }
            self._src(memo, f"{len(memo.ohlcv)}d OHLCV candles", f"{len(memo.ohlcv)} rows",
                      "GET /onchain/networks/solana/tokens/{token_address}/ohlcv/day",
                      "data.attributes.ohlcv_list", "token_ohlcv")

    @staticmethod
    def _pool_row(pa: dict, dex_name) -> dict:
        tx = (pa.get("transactions") or {}).get("h24") or {}
        return {
            "address": pa.get("address"), "name": pa.get("name"), "dex": dex_name,
            "reserve_in_usd": _f(pa.get("reserve_in_usd")),
            "volume_h24_usd": _f((pa.get("volume_usd") or {}).get("h24")),
            "price_change_h24_pct": _f((pa.get("price_change_percentage") or {}).get("h24")),
            "buys_h24": tx.get("buys"), "sells_h24": tx.get("sells"),
            "pool_created_at": pa.get("pool_created_at"),
            "fdv_usd": _f(pa.get("fdv_usd")),
        }

    def _comparables(self, memo, payload, own_address):
        included = _included_index(payload)
        rows = []
        for p in payload.get("data") or []:
            pa = p.get("attributes") or {}
            rel = ((p.get("relationships") or {}).get("base_token") or {}).get("data") or {}
            base = (included.get(rel.get("id")) or {}).get("attributes") or {}
            net = ((p.get("relationships") or {}).get("network") or {}).get("data") or {}
            if net.get("id") not in (None, "solana"):
                continue
            rows.append({
                "name": base.get("name"), "symbol": base.get("symbol"),
                "address": base.get("address"),
                "is_subject": base.get("address") == own_address,
                "price_usd": _f(pa.get("base_token_price_usd")),
                "fdv_usd": _f(pa.get("fdv_usd")),
                "reserve_in_usd": _f(pa.get("reserve_in_usd")),
                # Live category pools use flat h24_volume_usd (verified
                # 2026-12-10); other pool endpoints nest volume_usd.h24.
                "volume_h24_usd": _f(pa.get("h24_volume_usd")
                                     if pa.get("h24_volume_usd") is not None
                                     else (pa.get("volume_usd") or {}).get("h24")),
                "price_change_h24_pct": _f((pa.get("price_change_percentage") or {}).get("h24")),
            })
        # One row per token (its most liquid pool), sorted by liquidity.
        best = {}
        for r in rows:
            key = r["address"] or r["symbol"]
            if key not in best or (r["reserve_in_usd"] or 0) > (best[key]["reserve_in_usd"] or 0):
                best[key] = r
        memo.comparables = sorted(best.values(),
                                  key=lambda r: r["reserve_in_usd"] or 0, reverse=True)[:6]
        if memo.comparables:
            self._src(memo, "Category comparables", f"{len(memo.comparables)} tokens",
                      "GET /onchain/categories/{category_id}/pools",
                      "data[].attributes + included base_token", "category_pools")

    # -- risk engine ---------------------------------------------------------
    def _risk(self, memo: Memo):
        m, s, h = memo.market, memo.security, memo.holders
        flags: list[Flag] = []

        def add(sev, title, evidence, points):
            flags.append(Flag(sev, title, evidence, points))

        liq = m.get("total_reserve_in_usd")
        if liq is None:
            add("unknown", "Liquidity unknown", "total_reserve_in_usd missing from token data.", 8)
        elif liq < 25_000:
            add("high", "Very thin liquidity",
                f"Total reserve ${liq:,.0f} across all pools — small sells can move price violently.", 22)
        elif liq < 150_000:
            add("medium", "Thin liquidity", f"Total reserve ${liq:,.0f} across all pools.", 12)
        elif liq < 500_000:
            add("low", "Moderate liquidity", f"Total reserve ${liq:,.0f} across all pools.", 5)
        else:
            add("ok", "Healthy liquidity", f"Total reserve ${liq:,.0f} across all pools.", 0)

        vol = m.get("volume_h24_usd")
        if vol is not None and liq:
            ratio = vol / liq
            if ratio > 3:
                add("high", "Volume dwarfs liquidity",
                    f"24h volume / liquidity = {ratio:.2f}x — churn or wash-trading pattern.", 12)
            elif ratio > 1.2:
                add("medium", "High turnover",
                    f"24h volume / liquidity = {ratio:.2f}x.", 6)
            else:
                add("ok", "Turnover in normal range",
                    f"24h volume / liquidity = {ratio:.2f}x.", 0)

        top10 = h.get("top_10_pct")
        if top10 is None:
            add("unknown", "Holder concentration unknown",
                "holders.distribution_percentage.top_10 not returned.", 8)
        elif top10 >= 50:
            add("high", "Extreme holder concentration",
                f"Top 10 wallets hold {top10:.1f}% of supply.", 20)
        elif top10 >= 35:
            add("medium", "High holder concentration",
                f"Top 10 wallets hold {top10:.1f}% of supply.", 11)
        elif top10 >= 20:
            add("low", "Moderate holder concentration",
                f"Top 10 wallets hold {top10:.1f}% of supply.", 5)
        else:
            add("ok", "Dispersed holders", f"Top 10 wallets hold {top10:.1f}% of supply.", 0)

        for key, label, pts in (("mint_authority", "Mint authority", 14),
                                ("freeze_authority", "Freeze authority", 12)):
            val = s.get(key)
            if val == "no":
                add("ok", f"{label} renounced", f"{key} = \"no\" in token info.", 0)
            elif val:
                add("high", f"{label} still active",
                    f"{key} = {val} — supply/transfers can be altered by that wallet.", pts)
            else:
                add("unknown", f"{label} unknown", f"{key} not returned (null).", 6)

        honey = s.get("is_honeypot")
        if honey is True:
            add("high", "Honeypot flagged", "is_honeypot = true in token info.", 25)
        elif honey is False:
            add("ok", "No honeypot flag", "is_honeypot = false in token info.", 0)
        else:
            add("unknown", "Honeypot status unknown", f"is_honeypot = {honey!r}.", 5)

        dev = s.get("developer_holding_percentage")
        if dev is not None:
            if dev >= 15:
                add("high", "Developer holds a large share",
                    f"developer_holding_percentage = {dev:.1f}%.", 12)
            elif dev >= 5:
                add("medium", "Developer holding is material",
                    f"developer_holding_percentage = {dev:.1f}%.", 6)
            else:
                add("ok", "Developer holding is small",
                    f"developer_holding_percentage = {dev:.1f}%.", 0)

        gt = s.get("gt_score")
        if gt is None:
            add("unknown", "GT Score unavailable", "gt_score not returned.", 5)
        elif gt < 40:
            add("high", "Low GT Score", f"gt_score = {gt:.1f}/100 (GeckoTerminal trust score).", 12)
        elif gt < 60:
            add("medium", "Middling GT Score", f"gt_score = {gt:.1f}/100.", 6)
        else:
            add("ok", "Solid GT Score", f"gt_score = {gt:.1f}/100.", 0)

        if memo.pools and memo.pools[0].get("pool_created_at"):
            try:
                created = datetime.strptime(
                    memo.pools[0]["pool_created_at"].replace("Z", "+0000"),
                    "%Y-%m-%dT%H:%M:%S%z")
                age_days = (datetime.now(timezone.utc) - created).days
                if age_days < 7:
                    add("high", "Pool is brand new",
                        f"Top pool created {memo.pools[0]['pool_created_at']} ({age_days}d ago).", 10)
                elif age_days < 30:
                    add("medium", "Pool is young",
                        f"Top pool created {memo.pools[0]['pool_created_at']} ({age_days}d ago).", 5)
                else:
                    add("ok", "Pool has history",
                        f"Top pool created {memo.pools[0]['pool_created_at']} ({age_days}d ago).", 0)
            except ValueError:
                pass

        dd = memo.price_stats.get("drawdown_from_peak_pct")
        if dd is not None:
            if dd <= -70:
                add("high", "Severe drawdown from 30d peak",
                    f"Last close is {dd:.1f}% below the 30d high (OHLCV-derived).", 10)
            elif dd <= -40:
                add("medium", "Large drawdown from 30d peak",
                    f"Last close is {dd:.1f}% below the 30d high (OHLCV-derived).", 6)
            else:
                add("ok", "No extreme drawdown",
                    f"Last close is {dd:.1f}% vs the 30d high (OHLCV-derived).", 0)

        if s.get("gt_verified") is False:
            add("low", "Not GT Verified",
                "gt_verified = false; metadata is unvetted.", 4)
        elif s.get("gt_verified") is True:
            add("ok", "GT Verified", "gt_verified = true.", 0)

        memo.flags = flags
        memo.risk_score = max(0, min(100, sum(f.points for f in flags)))
        score = memo.risk_score
        memo.verdict = (
            "LOW RISK — structure looks sound; still not financial advice" if score < 20 else
            "MODERATE RISK — proceed only with eyes open" if score < 40 else
            "HIGH RISK — multiple structural red flags" if score < 65 else
            "EXTREME RISK — avoid unless you can afford a total loss")
