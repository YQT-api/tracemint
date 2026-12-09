"""Built-in demo payloads.

The shapes mirror the documented CoinGecko onchain API responses
(data.attributes / relationships / included) so the exact same parsing,
risk and rendering code runs in demo and live mode.  Every value here is
fictional and is labelled DEMO in the UI, the memo and the source ledger.
"""

from __future__ import annotations

import copy
import math
import time


def _ohlcv(base_price: float, drift: float, vol: float, days: int = 30):
    """Deterministic daily candles ending today: [ts, o, h, l, c, volume]."""
    now = int(time.time())
    day = 86400
    start = now - (days - 1) * day
    rows = []
    price = base_price
    for i in range(days):
        wave = math.sin(i / 3.1) * 0.06 + math.sin(i / 7.7) * 0.04
        open_ = price
        close = price * (1 + drift + wave * 0.35)
        high = max(open_, close) * (1 + abs(wave) * 0.5 + 0.012)
        low = min(open_, close) * (1 - abs(wave) * 0.5 - 0.01)
        volume = vol * (0.7 + 0.6 * abs(math.sin(i / 2.3)))
        rows.append([start + i * day, open_, high, low, close, round(volume, 2)])
        price = close
    return rows


DEMO_TOKENS = {
    "DEMO": {
        "address": "DemoCatMint1111111111111111111111111111111",
        "name": "DemoCat",
        "symbol": "DEMO",
        "price_usd": "0.004213",
        "fdv_usd": "4213000",
        "market_cap_usd": "3980000",
        "total_reserve_in_usd": "486200",
        "volume_h24": "312450",
        "gt_score": 78.4,
        "gt_verified": True,
        "holders_count": 18420,
        "top_10": "24.6",
        "mint_authority": "no",
        "freeze_authority": "no",
        "is_honeypot": False,
        "developer_holding_percentage": "2.1",
        "categories": ["Demo", "Cat-Themed"],
        "gt_category_ids": ["demo-cat"],
        "pool_name": "DEMO / SOL",
        "pool_address": "DemoPool111111111111111111111111111111111",
        "pool_reserve": "402100",
        "pool_created_at": "2026-08-14T09:30:00Z",
        "price_change_h24": "6.42",
        "buys_h24": 4120,
        "sells_h24": 3610,
        "ohlcv": _ohlcv(0.0031, 0.004, 280000),
        "top_holders": [
            {"rank": 1, "address": "DemoHolderA111111111111111111111111111111", "label": "Liquidity pool", "percentage": "8.42"},
            {"rank": 2, "address": "DemoHolderB111111111111111111111111111111", "label": None, "percentage": "3.18"},
            {"rank": 3, "address": "DemoHolderC111111111111111111111111111111", "label": None, "percentage": "2.74"},
            {"rank": 4, "address": "DemoHolderD111111111111111111111111111111", "label": "CEX hot wallet", "percentage": "2.31"},
            {"rank": 5, "address": "DemoHolderE111111111111111111111111111111", "label": None, "percentage": "1.96"},
        ],
    },
    "RUGGY": {
        "address": "RuggyMint222222222222222222222222222222222",
        "name": "RuggyMoon",
        "symbol": "RUGGY",
        "price_usd": "0.000087",
        "fdv_usd": "87000",
        "market_cap_usd": None,
        "total_reserve_in_usd": "6400",
        "volume_h24": "48200",
        "gt_score": 21.7,
        "gt_verified": False,
        "holders_count": 612,
        "top_10": "68.9",
        "mint_authority": "DemoDevWallet22222222222222222222222222222",
        "freeze_authority": "DemoDevWallet22222222222222222222222222222",
        "is_honeypot": "unknown",
        "developer_holding_percentage": "31.5",
        "categories": ["Demo", "Cat-Themed"],
        "gt_category_ids": ["demo-cat"],
        "pool_name": "RUGGY / SOL",
        "pool_address": "RuggyPool22222222222222222222222222222222",
        "pool_reserve": "6100",
        "pool_created_at": "2026-12-08T22:15:00Z",
        "price_change_h24": "-38.7",
        "buys_h24": 890,
        "sells_h24": 1540,
        "ohlcv": _ohlcv(0.00042, -0.055, 39000),
        "top_holders": [
            {"rank": 1, "address": "DemoDevWallet22222222222222222222222222222", "label": "Developer", "percentage": "31.5"},
            {"rank": 2, "address": "RuggyHolderB222222222222222222222222222222", "label": None, "percentage": "14.2"},
            {"rank": 3, "address": "RuggyHolderC222222222222222222222222222222", "label": None, "percentage": "9.8"},
            {"rank": 4, "address": "RuggyHolderD222222222222222222222222222222", "label": None, "percentage": "7.6"},
            {"rank": 5, "address": "RuggyHolderE222222222222222222222222222222", "label": None, "percentage": "5.8"},
        ],
    },
}

# Fictional same-category comparables for demo mode.
DEMO_COMPARABLES = [
    {"name": "DemoCat", "symbol": "DEMO", "address": DEMO_TOKENS["DEMO"]["address"],
     "price_usd": "0.004213", "fdv_usd": "4213000", "reserve_in_usd": "402100",
     "volume_h24": "312450", "price_change_h24": "6.42"},
    {"name": "PurrChain", "symbol": "PURR", "address": "PurrMint3333333333333333333333333333333333",
     "price_usd": "0.00192", "fdv_usd": "2860000", "reserve_in_usd": "318400",
     "volume_h24": "204900", "price_change_h24": "2.18"},
    {"name": "WhiskerFi", "symbol": "WHISK", "address": "WhiskMint44444444444444444444444444444444",
     "price_usd": "0.000764", "fdv_usd": "1528000", "reserve_in_usd": "141700",
     "volume_h24": "96300", "price_change_h24": "-4.05"},
    {"name": "RuggyMoon", "symbol": "RUGGY", "address": DEMO_TOKENS["RUGGY"]["address"],
     "price_usd": "0.000087", "fdv_usd": "87000", "reserve_in_usd": "6100",
     "volume_h24": "48200", "price_change_h24": "-38.7"},
]


def _pool_payload(t: dict) -> dict:
    return {
        "id": f"solana_{t['pool_address']}",
        "type": "pool",
        "attributes": {
            "address": t["pool_address"],
            "name": t["pool_name"],
            "pool_created_at": t["pool_created_at"],
            "base_token_price_usd": t["price_usd"],
            "fdv_usd": t["fdv_usd"],
            "market_cap_usd": t["market_cap_usd"],
            "price_change_percentage": {"h24": t["price_change_h24"]},
            "transactions": {"h24": {"buys": t["buys_h24"], "sells": t["sells_h24"]}},
            "volume_usd": {"h24": t["volume_h24"]},
            "reserve_in_usd": t["pool_reserve"],
        },
        "relationships": {
            "base_token": {"data": {"id": f"solana_{t['address']}", "type": "token"}},
            "dex": {"data": {"id": "raydium", "type": "dex"}},
        },
    }


def demo_token_data(t: dict) -> dict:
    return {
        "data": {
            "id": f"solana_{t['address']}",
            "type": "token",
            "attributes": {
                "address": t["address"],
                "name": t["name"],
                "symbol": t["symbol"],
                "decimals": 6,
                "coingecko_coin_id": None,
                "total_supply": "1000000000000000.0",
                "normalized_total_supply": "1000000000",
                "price_usd": t["price_usd"],
                "fdv_usd": t["fdv_usd"],
                "total_reserve_in_usd": t["total_reserve_in_usd"],
                "volume_usd": {"h24": t["volume_h24"]},
                "market_cap_usd": t["market_cap_usd"],
            },
            "relationships": {"top_pools": {"data": [{"id": f"solana_{t['pool_address']}", "type": "pool"}]}},
        },
        "included": [_pool_payload(t)],
    }


def demo_token_info(t: dict) -> dict:
    return {
        "data": {
            "id": f"solana_{t['address']}",
            "type": "token",
            "attributes": {
                "address": t["address"],
                "name": t["name"],
                "symbol": t["symbol"],
                "decimals": 6,
                "coingecko_coin_id": None,
                "websites": [],
                "description": f"{t['name']} is a fictional token used only for TraceMint demo mode.",
                "gt_score": t["gt_score"],
                "gt_score_details": {"pool": 80.0, "transaction": 72.0, "creation": 90.0,
                                     "info": 85.0, "holders": 76.0},
                "gt_verified": t["gt_verified"],
                "categories": t["categories"],
                "gt_category_ids": t["gt_category_ids"],
                "holders": {
                    "count": t["holders_count"],
                    "distribution_percentage": {"top_10": t["top_10"], "11_20": "9.4",
                                                "21_40": "11.2", "rest": "54.8"},
                },
                "mint_authority": t["mint_authority"],
                "freeze_authority": t["freeze_authority"],
                "is_honeypot": t["is_honeypot"],
                "is_nsfw": False,
                "developer_holding_percentage": t["developer_holding_percentage"],
            },
        }
    }


def demo_pools(t: dict) -> dict:
    return {"data": [_pool_payload(t)], "included": [
        {"id": f"solana_{t['address']}", "type": "token",
         "attributes": {"address": t["address"], "name": t["name"], "symbol": t["symbol"]}},
        {"id": "raydium", "type": "dex", "attributes": {"name": "Raydium"}},
    ]}


def demo_ohlcv(t: dict) -> dict:
    return {"data": {"id": f"solana_{t['pool_address']}", "type": "ohlcv",
                     "attributes": {"ohlcv_list": copy.deepcopy(t["ohlcv"])}}}


def demo_top_holders(t: dict) -> dict:
    return {"data": {"id": f"solana_{t['address']}", "type": "top_holder",
                     "attributes": {"holders": copy.deepcopy(t["top_holders"])}}}


def demo_category_pools() -> dict:
    data, included = [], []
    for c in DEMO_COMPARABLES:
        data.append({
            "id": f"solana_pool_{c['symbol']}", "type": "pool",
            "attributes": {
                "address": f"pool_{c['symbol']}", "name": f"{c['symbol']} / SOL",
                "base_token_price_usd": c["price_usd"], "fdv_usd": c["fdv_usd"],
                "market_cap_usd": None,
                "price_change_percentage": {"h24": c["price_change_h24"]},
                # Live category pools use flat h24_volume_usd (verified 2026-12-10).
                "h24_volume_usd": c["volume_h24"],
                "reserve_in_usd": c["reserve_in_usd"],
            },
            "relationships": {"base_token": {"data": {"id": f"solana_{c['address']}", "type": "token"}},
                              "network": {"data": {"id": "solana", "type": "network"}}},
        })
        included.append({"id": f"solana_{c['address']}", "type": "token",
                         "attributes": {"address": c["address"], "name": c["name"], "symbol": c["symbol"]}})
    return {"data": data, "included": included}


def find_demo_token(query: str):
    q = query.strip().upper().lstrip("$")
    if q in DEMO_TOKENS:
        return DEMO_TOKENS[q]
    for t in DEMO_TOKENS.values():
        if query.strip() == t["address"]:
            return t
    return None
