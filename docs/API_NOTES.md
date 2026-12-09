# CoinGecko API verification log

Verified 2026-12-10 against docs.coingecko.com reference pages (not from
memory). Base URL for Analyst/Pro keys: `https://pro-api.coingecko.com/api/v3`,
auth header `x-cg-pro-api-key`. Solana network id: `solana`.

| Endpoint | Docs page | Notes |
|---|---|---|
| `GET /onchain/search/pools` | reference/search-pools | `query`, `network=solana`, `include=base_token,quote_token,dex`, `page` |
| `GET /onchain/networks/{network}/tokens/{address}` | reference/token-data-contract-address | `include=top_pools`; fields `price_usd`, `fdv_usd`, `market_cap_usd`, `total_reserve_in_usd`, `volume_usd.h24`, `normalized_total_supply` |
| `GET /onchain/networks/{network}/tokens/{address}/info` | reference/token-info-contract-address | `gt_score(+details)`, `gt_verified`, `categories`, `gt_category_ids`, `holders.count`, `holders.distribution_percentage` (Solana buckets `top_10/11_20/21_40/rest`), `mint_authority`/`freeze_authority` (`"no"` = renounced), `is_honeypot` (bool or `"unknown"`), `developer_holding_percentage`; holders data in Beta |
| `GET /onchain/networks/{network}/tokens/{token_address}/pools` | reference/top-pools-contract-address | pool `reserve_in_usd`, `volume_usd`, `price_change_percentage`, `transactions`, `pool_created_at` |
| `GET /onchain/networks/{network}/tokens/{token_address}/ohlcv/{timeframe}` | reference/token-ohlcv-token-address | `timeframe=day`, `aggregate=1`, `limit≤1000`, `currency=usd`; rows `[ts,o,h,l,c,v]`; most-liquid pool |
| `GET /onchain/networks/{network}/tokens/{address}/top_holders` | reference/top-token-holders-token-address | **Analyst+**; `holders` param, Solana max 40; Beta |
| `GET /onchain/categories/{category_id}/pools` | reference/pools-category | **Analyst+**; `include=base_token,network`, `sort=h24_volume_usd_desc`, 20/page |

## Live verification (2026-12-10, BONK, Analyst key)

All 7 endpoints called once each against
`DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`; full memo in
`examples/sample-memo-bonk-live.md` (risk 22/100 MODERATE). Findings:

- `search/pools`: 20 pools. **Impostor risk is real**: a same-symbol "Bonk"
  mint (`BonkUg9t…`) had ~9× the reserve of real BONK but
  `coingecko_coin_id: null`, while real BONK carries `coingecko_coin_id:
  "bonk"`. Resolver now ranks exact symbol → CoinGecko-listed → liquidity.
- `tokens/{address}`: fields as documented; numeric values are strings,
  `total_reserve_in_usd` can carry 100+ decimal digits (ledger trims to
  6 significant figures). Symbol casing is `Bonk`, not `BONK`.
- `tokens/{address}/info`: as documented. BONK: `gt_score` 58.9,
  `gt_verified` true, mint/freeze authority `"no"`, `is_honeypot`
  `"unknown"` (string), `developer_holding_percentage` 0.0,
  `holders.count` 1,015,419, `distribution_percentage.top_10` "40.9598",
  `gt_category_ids` `["bonk-flippers", "charms-character"]`.
- `tokens/{address}/pools`: 20 pools, `volume_usd.h24` nested as documented,
  dex via `relationships.dex` + included.
- `ohlcv/day`: 30 rows, **newest first** (parser sorts ascending),
  `[ts,o,h,l,c,v]` floats; `meta.base/quote` present.
- `top_holders`: `data.type` is `top_holder`; holder objects are
  `{rank, address, label, amount, percentage, value}` (all numeric values
  strings) under `data.attributes.holders`, plus `last_updated_at`.
  Matches parser assumptions.
- `categories/{id}/pools`: `relationships.network.data.id` **is present**
  and the category spans networks (17 solana / 2 base / 1 ronin in page 1),
  so the Solana filter is required and works. **Field difference**: volume
  is flat `h24_volume_usd` (+ `h24_tx_count`), not nested `volume_usd.h24`;
  parser and demo payload updated accordingly.

## TODO / remaining

- [x] Run one live memo end-to-end and diff field names against demo payloads
      (especially `top_holders` holder object keys and category pool
      `relationships.network` presence). — done 2026-12-10, see above.
- [ ] Confirm rate-limit behaviour (Analyst 500 RPM per hackathon page) —
      current usage is ≤7 calls per memo, no caching yet.
- [ ] Optional: `GET /coins/{id}` reviewed metadata when `coingecko_coin_id`
      is present (categories/socials) — endpoint exists
      (reference/coins-id) but not wired yet.
- [ ] Optional: WebSocket `OnchainSimpleTokenPrice` for watchlist mode.
