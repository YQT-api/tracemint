# TraceMint memo — DemoCat (DEMO)

> ⚠️ **DEMO MODE** — fictional built-in data, shown so the full pipeline runs without an API key. Set `COINGECKO_API_KEY` for live CoinGecko data. Do not trade on these numbers.

- **Network:** Solana (`solana`)  ·  **Mint:** `DemoCatMint1111111111111111111111111111111`
- **Generated:** 2026-12-09 19:36 UTC  ·  **Mode:** demo
- **Risk score:** 10/100 — **LOW RISK — structure looks sound; still not financial advice**

## Snapshot

| Metric | Value |
|---|---|
| Price | $0.004213 |
| FDV | $4,213,000 |
| Market cap | $3,980,000 |
| Total liquidity (all pools) | $486,200 |
| 24h volume | $312,450 |
| Holders | 18420 |
| Top-10 holder share | 24.6% |
| GT Score | 78.4 |
| Mint / freeze authority | no / no |
| Honeypot | False |

## Price history (30d daily OHLCV, most liquid pool)

- Change over window: +53.9% ($0.003112 → $0.004791)
- Drawdown from window peak: -2.4% (peak high $0.004908)
- Derived from `ohlcv_list` closes/highs; formula shown, inputs in source ledger.

## Risk checks (evidence-linked)

- 🟡 **Moderate liquidity** (+5 pts) — Total reserve $486,200 across all pools.
- 🟢 **Turnover in normal range** (+0 pts) — 24h volume / liquidity = 0.64x.
- 🟡 **Moderate holder concentration** (+5 pts) — Top 10 wallets hold 24.6% of supply.
- 🟢 **Mint authority renounced** (+0 pts) — mint_authority = "no" in token info.
- 🟢 **Freeze authority renounced** (+0 pts) — freeze_authority = "no" in token info.
- 🟢 **No honeypot flag** (+0 pts) — is_honeypot = false in token info.
- 🟢 **Developer holding is small** (+0 pts) — developer_holding_percentage = 2.1%.
- 🟢 **Solid GT Score** (+0 pts) — gt_score = 78.4/100.
- 🟢 **Pool has history** (+0 pts) — Top pool created 2026-08-14T09:30:00Z (117d ago).
- 🟢 **No extreme drawdown** (+0 pts) — Last close is -2.4% vs the 30d high (OHLCV-derived).
- 🟢 **GT Verified** (+0 pts) — gt_verified = true.

## Top pools

| Pool | DEX | Liquidity | 24h volume | 24h Δ | Buys/Sells 24h | Created |
|---|---|---|---|---|---|---|
| DEMO / SOL | Raydium | $402,100 | $312,450 | +6.4% | 4120/3610 | 2026-08-14T09:30:00Z |

## Largest holders

| Rank | Wallet | Label | Share |
|---|---|---|---|
| 1 | `DemoHolderA111111111111111111111111111111` | Liquidity pool | 8.42% |
| 2 | `DemoHolderB111111111111111111111111111111` | — | 3.18% |
| 3 | `DemoHolderC111111111111111111111111111111` | — | 2.74% |
| 4 | `DemoHolderD111111111111111111111111111111` | CEX hot wallet | 2.31% |
| 5 | `DemoHolderE111111111111111111111111111111` | — | 1.96% |

## Same-category comparables (Solana)

| Token | Price | FDV | Liquidity | 24h volume | 24h Δ |
|---|---|---|---|---|---|
| DemoCat (DEMO) ⭐ | $0.004213 | $4,213,000 | $402,100 | $312,450 | +6.4% |
| PurrChain (PURR) | $0.001920 | $2,860,000 | $318,400 | $204,900 | +2.2% |
| WhiskerFi (WHISK) | $0.000764 | $1,528,000 | $141,700 | $96,300 | -4.0% |
| RuggyMoon (RUGGY) | $0.000087 | $87,000 | $6,100 | $48,200 | -38.7% |

## Source ledger — every figure, traced

| Figure | Value | Endpoint | Field |
|---|---|---|---|
| Resolved mint address | DemoCatMint1111111111111111111111111111111 | `GET /onchain/search/pools` | `included[].attributes.address (base_token)` |
| Price (USD) | 0.004213 | `GET /onchain/networks/solana/tokens/{address}` | `data.attributes.price_usd` |
| FDV (USD) | 4213000 | `GET /onchain/networks/solana/tokens/{address}` | `data.attributes.fdv_usd` |
| Market cap (USD) | 3980000 | `GET /onchain/networks/solana/tokens/{address}` | `data.attributes.market_cap_usd` |
| Total liquidity reserve (USD) | 486200 | `GET /onchain/networks/solana/tokens/{address}` | `data.attributes.total_reserve_in_usd` |
| 24h volume (USD) | 312450 | `GET /onchain/networks/solana/tokens/{address}` | `data.attributes.volume_usd.h24` |
| GT Score | 78.4 | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.gt_score` |
| Mint authority | no | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.mint_authority` |
| Freeze authority | no | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.freeze_authority` |
| Honeypot flag | False | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.is_honeypot` |
| Holder count | 18420 | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.holders.count` |
| Top-10 holder share (%) | 24.6 | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.holders.distribution_percentage.top_10` |
| Developer holding (%) | 2.1 | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.developer_holding_percentage` |
| Top pool liquidity (USD) | 402100.0 | `GET /onchain/networks/solana/tokens/{token_address}/pools` | `data[].attributes.reserve_in_usd` |
| Top pool created | 2026-08-14T09:30:00Z | `GET /onchain/networks/solana/tokens/{token_address}/pools` | `data[].attributes.pool_created_at` |
| 30d OHLCV candles | 30 rows | `GET /onchain/networks/solana/tokens/{token_address}/ohlcv/day` | `data.attributes.ohlcv_list` |
| Category comparables | 4 tokens | `GET /onchain/categories/{category_id}/pools` | `data[].attributes + included base_token` |

## Agent log

1. Plan: resolve token → pull market, security, pools, OHLCV, holders, category comparables from CoinGecko → run evidence-linked risk checks → write memo.
2. Resolving ticker 'DEMO' via GET /onchain/search/pools (network=solana)…
3. Resolved to DemoCat (DEMO) mint DemoCatMint1111111111111111111111111111111 — highest-liquidity exact-symbol pool.
4. Fetched token market data (price, FDV, liquidity, volume).
5. Fetched token info / security.
6. Fetched top pools.
7. Fetched 30d daily OHLCV.
8. Fetched top holders.
9. Fetched category comparables (demo-cat).
10. Risk engine: 11 checks, score 10/100 → LOW RISK — structure looks sound; still not financial advice.
11. Memo written with a source ledger for every figure.

---
Data by [CoinGecko](https://www.coingecko.com/en/api) (onchain / GeckoTerminal API).
TraceMint is a research aid, not financial advice. Verify before acting.
