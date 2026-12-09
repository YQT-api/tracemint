# TraceMint — Solana Token Due-Diligence Agent

> Paste a ticker or mint address. Get a risk memo where **every number is
> traced to the exact CoinGecko endpoint and field it came from.**

Built for the **Superteam Earn × CoinGecko "Long Tail" hackathon — AI Agents
track** by [@lookas-sanjok](https://superteam.fun/earn/t/lookas-sanjok).

![TraceMint memo](screenshots/memo-demo.png)

## Why

Solana launches thousands of tokens a day. A buyer has minutes to answer:
*is liquidity real, who holds the supply, can the dev mint or freeze, is
this a honeypot, how does it compare to its category?* Chatbots answer
with invented numbers. TraceMint answers with a **source ledger**: each
figure in the memo lists the CoinGecko endpoint and JSON field behind it,
derived values show their formula, and missing data is flagged as a gap —
never filled in.

## What the agent does (autonomously)

1. **Resolve** — ticker → Solana mint via CoinGecko pool search, ranked by
   exact symbol, then CoinGecko-listed (`coingecko_coin_id`), then liquidity —
   so a spoof token with deeper liquidity cannot impersonate the real one
   (verified live: a fake BONK pool held ~9x the real BONK liquidity).
   A mint address can also be given directly.
2. **Gather** — market data, security metadata, top pools, 30-day OHLCV,
   top holders, and same-category comparables. Partial failures degrade
   gracefully and are reported as data gaps.
3. **Verify & score** — 11 deterministic risk checks (liquidity depth,
   volume/liquidity churn, holder concentration, mint/freeze authority,
   honeypot, developer holding, GT Score, pool age, drawdown, verification),
   each citing its evidence, summed to a 0–100 risk score.
4. **Write the memo** — Markdown / HTML / JSON with snapshot cards, price
   sparkline, risk flags, pools, holders, comparables, agent log, and the
   full source ledger.

![Red-flag token memo](screenshots/memo-ruggy.png)

## Quick start (judges: 60 seconds, zero dependencies)

Python 3.10+ standard library only — nothing to install.

```bash
git clone <this-repo> && cd tracemint

# Web UI (demo mode if no API key is set)
python3 app.py serve            # → http://127.0.0.1:8765

# CLI memo
python3 app.py memo DEMO        # healthy fictional token
python3 app.py memo RUGGY       # red-flag fictional token
python3 app.py memo DEMO --format html --out memo.html
python3 app.py memo DEMO --format json

# Tests
python3 -m unittest discover -s tests -v
```

### Live mode

```bash
export COINGECKO_API_KEY=<your CoinGecko Analyst/Pro key>
python3 app.py memo <solana-mint-address>
python3 app.py memo BONK
python3 app.py serve
```

The key is read from the environment only (see `.env.example`), sent as the
`x-cg-pro-api-key` header, and never logged or written to disk. Without a
key the app runs in **demo mode**: fictional DEMO/RUGGY payloads in the real
API response shape, labelled DEMO in the UI, memo and ledger, so the full
pipeline runs offline.

## How CoinGecko API is used

Base: `https://pro-api.coingecko.com/api/v3`, auth header `x-cg-pro-api-key`.
All endpoints verified against [docs.coingecko.com](https://docs.coingecko.com)
and run end-to-end against live Analyst data on 2026-12-10 (BONK memo in
`examples/sample-memo-bonk-live.md`; see `docs/API_NOTES.md` for the
verification log, including live field-shape findings).

| Step | Endpoint | What TraceMint reads |
|---|---|---|
| Resolve ticker | `GET /onchain/search/pools?query=&network=solana&include=base_token,quote_token,dex` | base token address/symbol, pool reserve |
| Market snapshot | `GET /onchain/networks/solana/tokens/{address}?include=top_pools` | `price_usd`, `fdv_usd`, `market_cap_usd`, `total_reserve_in_usd`, `volume_usd.h24` |
| Security & holders | `GET /onchain/networks/solana/tokens/{address}/info` | `gt_score`, `gt_verified`, `mint_authority`, `freeze_authority`, `is_honeypot`, `developer_holding_percentage`, `holders.count`, `holders.distribution_percentage.top_10`, `gt_category_ids` |
| Liquidity pools | `GET /onchain/networks/solana/tokens/{token_address}/pools` | `reserve_in_usd`, `volume_usd.h24`, `price_change_percentage.h24`, `transactions.h24`, `pool_created_at` |
| Price history | `GET /onchain/networks/solana/tokens/{token_address}/ohlcv/day?limit=30` | `ohlcv_list` → change & drawdown (formula shown) |
| Largest wallets | `GET /onchain/networks/solana/tokens/{address}/top_holders` (Analyst+) | holder rank/address/label/percentage |
| Comparables | `GET /onchain/categories/{category_id}/pools` (Analyst+) | same-category Solana pools, deduped per token |

CoinGecko data is the product: remove it and there is no memo. Every
displayed figure is attributed — *"Data by CoinGecko (onchain /
GeckoTerminal API)"* — in the Web UI, HTML memo, Markdown memo and JSON.

## How Solana is used

- Every onchain call is scoped to network id **`solana`**; inputs are Solana
  SPL mint addresses or tickers resolved to mints through Solana DEX pools.
- The risk model is Solana-specific: mint/freeze authority status, holder
  distribution buckets (`top_10 / 11_20 / 21_40` as returned for Solana),
  Raydium-style pool liquidity, and developer-wallet holding share.
- Comparables are filtered to Solana pools in the token's category.
- Read-only by design: no wallet connection, no signing, no trading — the
  agent researches and reports; the human decides.

## Project layout

```
app.py                  CLI + Web UI entry point
tracemint/
  client.py             Live CoinGecko client + identical demo twin
  demo_data.py          Fictional payloads in real API shape (labelled)
  agent.py              Resolve → gather → risk engine → memo model
  report.py             Markdown/HTML rendering, sparkline, attribution
  web.py                Zero-dependency local Web UI
tests/test_agent.py     Pipeline, scoring, source-ledger and endpoint tests
docs/API_NOTES.md       Endpoint verification log + TODOs
docs/DEMO_SCRIPT.md     3-minute demo video script
examples/               Generated sample memos (demo + live BONK)
screenshots/            README/demo screenshots
```

## Roadmap

- Watchlist mode: re-run memos on a schedule, diff risk scores, alert on
  authority/liquidity changes (CoinGecko WebSocket `OnchainSimpleTokenPrice`).
- Wallet exposure scan: run the same checks over every token in a wallet.
- Telegram/Discord delivery of the memo.

## Disclaimer

TraceMint is a research aid, not financial advice. Demo-mode numbers are
fictional. Always verify on-chain before acting.
