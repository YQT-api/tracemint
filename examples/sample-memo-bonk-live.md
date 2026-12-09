# TraceMint memo — Bonk (Bonk)

> Live data from the CoinGecko onchain API at generation time.

- **Network:** Solana (`solana`)  ·  **Mint:** `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- **Generated:** 2026-12-09 19:40 UTC  ·  **Mode:** live
- **Risk score:** 22/100 — **MODERATE RISK — proceed only with eyes open**

## Snapshot

| Metric | Value |
|---|---|
| Price | $0.000001887 |
| FDV | $166,047,468 |
| Market cap | $166,047,468 |
| Total liquidity (all pools) | $1,312,541 |
| 24h volume | $418,673 |
| Holders | 1,015,419 |
| Top-10 holder share | 41.0% |
| GT Score | 58.9 |
| Mint / freeze authority | no / no |
| Honeypot | unknown |

## Price history (30d daily OHLCV, most liquid pool)

- Change over window: -33.2% ($0.000002824 → $0.000001887)
- Drawdown from window peak: -34.4% (peak high $0.000002875)
- Derived from `ohlcv_list` closes/highs; formula shown, inputs in source ledger.

## Risk checks (evidence-linked)

- 🟢 **Healthy liquidity** (+0 pts) — Total reserve $1,312,541 across all pools.
- 🟢 **Turnover in normal range** (+0 pts) — 24h volume / liquidity = 0.32x.
- 🟠 **High holder concentration** (+11 pts) — Top 10 wallets hold 41.0% of supply.
- 🟢 **Mint authority renounced** (+0 pts) — mint_authority = "no" in token info.
- 🟢 **Freeze authority renounced** (+0 pts) — freeze_authority = "no" in token info.
- ⚪ **Honeypot status unknown** (+5 pts) — is_honeypot = 'unknown'.
- 🟢 **Developer holding is small** (+0 pts) — developer_holding_percentage = 0.0%.
- 🟠 **Middling GT Score** (+6 pts) — gt_score = 58.9/100.
- 🟢 **Pool has history** (+0 pts) — Top pool created 2026-05-01T00:00:04Z (222d ago).
- 🟢 **No extreme drawdown** (+0 pts) — Last close is -34.4% vs the 30d high (OHLCV-derived).
- 🟢 **GT Verified** (+0 pts) — gt_verified = true.

## Top pools

| Pool | DEX | Liquidity | 24h volume | 24h Δ | Buys/Sells 24h | Created |
|---|---|---|---|---|---|---|
| Bonk / SOL | Orca | $186,618 | $168,665 | -0.8% | 3581/4537 | 2026-05-01T00:00:04Z |
| Bonk / USDC | Meteora | $185,956 | $152,032 | +0.6% | 1178/1040 | 2026-05-01T01:08:20Z |
| Bonk / SOL | Orca | $80,333 | $228 | +1.5% | 8/65 | 2023-07-05T14:39:01Z |
| Bonk / SOL | Orca | $47,784 | $3,676 | -0.8% | 161/313 | 2023-07-05T14:33:04Z |
| Bonk / SOL | Meteora | $30,522 | $7,260 | +0.2% | 50/50 | 2024-03-19T03:11:43Z |

## Largest holders

| Rank | Wallet | Label | Share |
|---|---|---|---|
| 1 | `51yZyDSnec4xnUv7XLRVYcDyV4x3wUtzrDcRaYbmQU5j` | — | 10.6207% |
| 2 | `9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM` | Wallet 3 | 9.4858% |
| 3 | `5LnceirzvTMr1Knv2gnw71iM96q35PEGeRZ7iRiXYzA7` | — | 6.0996% |
| 4 | `3B7XAQrLoEMDEGvX8569F9GRb9PcXXocJmj5wvhhei9z` | — | 3.0554% |
| 5 | `8Mm46CsqxiyAputDUp2cXHg41HE3BfynTeMBDwzrMZQH` | — | 2.9535% |
| 6 | `7Uc3WjHJrx39jFXLoAj4xSJZvHnwdFuaPocp4Me8YvYG` | — | 2.2244% |
| 7 | `AVPKzX2QZ8E23SWR728yhMTnnqr9UjAZdgemfaE3qHg5` | — | 2.0249% |
| 8 | `2Ejnns2Fd5gsZdFJbnkZmQEwbrgoiMc2ikKcS2z2Ps3e` | — | 1.7768% |
| 9 | `Am8MAEorCMAKxphqjAz3Ff59NEwPm4W2eS3DQLi2B4hg` | — | 1.4755% |
| 10 | `1tjoQzWg21ceMAhyLVs4s2Zc1Pm27mLTcJ9EfEFu7km` | — | 1.2432% |

## Same-category comparables (Solana)

| Token | Price | FDV | Liquidity | 24h volume | 24h Δ |
|---|---|---|---|---|---|
| Ponke (PONKE) | $0.01108 | $6,129,955 | $800,591 | $9,994 | +1.1% |
| Bonk (Bonk) ⭐ | $0.000001893 | $166,047,468 | $186,618 | $168,665 | -0.8% |
| bonkcoin (bonk) | $0.00005359 | $53,564 | $92,658 | $7,570,512 | +27.3% |
| bonkcoin (BONK) | $0.0000000004280 | $30,318 | $12,918 | $95,437 | +364.4% |
| no risk no porsche (RISK) | $0.000002118 | $2,306 | $2,250 | $1,648 | -31.4% |
| bonkcoin (bonk) | $0.00009298 | $1,953 | $2,082 | $54,616 | -25.4% |

## Source ledger — every figure, traced

| Figure | Value | Endpoint | Field |
|---|---|---|---|
| Resolved mint address | DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 | `GET /onchain/search/pools` | `included[].attributes.address (base_token)` |
| Price (USD) | 1.88703e-06 | `GET /onchain/networks/solana/tokens/{address}` | `data.attributes.price_usd` |
| FDV (USD) | 1.66047e+08 | `GET /onchain/networks/solana/tokens/{address}` | `data.attributes.fdv_usd` |
| Market cap (USD) | 1.66047e+08 | `GET /onchain/networks/solana/tokens/{address}` | `data.attributes.market_cap_usd` |
| Total liquidity reserve (USD) | 1.31254e+06 | `GET /onchain/networks/solana/tokens/{address}` | `data.attributes.total_reserve_in_usd` |
| 24h volume (USD) | 418673 | `GET /onchain/networks/solana/tokens/{address}` | `data.attributes.volume_usd.h24` |
| GT Score | 58.9061 | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.gt_score` |
| Mint authority | no | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.mint_authority` |
| Freeze authority | no | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.freeze_authority` |
| Honeypot flag | unknown | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.is_honeypot` |
| Holder count | 1015419 | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.holders.count` |
| Top-10 holder share (%) | 40.9598 | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.holders.distribution_percentage.top_10` |
| Developer holding (%) | 0 | `GET /onchain/networks/solana/tokens/{address}/info` | `data.attributes.developer_holding_percentage` |
| Top pool liquidity (USD) | 186618 | `GET /onchain/networks/solana/tokens/{token_address}/pools` | `data[].attributes.reserve_in_usd` |
| Top pool created | 2026-05-01T00:00:04Z | `GET /onchain/networks/solana/tokens/{token_address}/pools` | `data[].attributes.pool_created_at` |
| 30d OHLCV candles | 30 rows | `GET /onchain/networks/solana/tokens/{token_address}/ohlcv/day` | `data.attributes.ohlcv_list` |
| Category comparables | 6 tokens | `GET /onchain/categories/{category_id}/pools` | `data[].attributes + included base_token` |

## Agent log

1. Plan: resolve token → pull market, security, pools, OHLCV, holders, category comparables from CoinGecko → run evidence-linked risk checks → write memo.
2. Resolving ticker 'BONK' via GET /onchain/search/pools (network=solana)…
3. Resolved to Bonk (Bonk) mint DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 — exact-symbol match, preferring CoinGecko-listed tokens over same-symbol impostors, then highest liquidity.
4. Fetched token market data (price, FDV, liquidity, volume).
5. Fetched token info / security.
6. Fetched top pools.
7. Fetched 30d daily OHLCV.
8. Fetched top holders.
9. Fetched category comparables (bonk-flippers).
10. Risk engine: 11 checks, score 22/100 → MODERATE RISK — proceed only with eyes open.
11. Memo written with a source ledger for every figure.

---
Data by [CoinGecko](https://www.coingecko.com/en/api) (onchain / GeckoTerminal API).
TraceMint is a research aid, not financial advice. Verify before acting.
