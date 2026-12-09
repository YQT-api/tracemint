# 3-minute demo video script

**0:00–0:25 — Problem.** "Solana launches thousands of tokens a day. Before
buying, you need liquidity, holder concentration, mint/freeze authority and
honeypot status — in minutes. AI chatbots answer with invented numbers.
TraceMint is a due-diligence agent where every number is traced to its
CoinGecko source."

**0:25–0:55 — Healthy token (live if key ready, else DEMO).** Open Web UI,
run the token. Point at: risk score, snapshot cards, sparkline. "Price, FDV,
liquidity, volume — all CoinGecko onchain data, attributed on screen."

**0:55–1:35 — Red-flag token (RUGGY / a real sketchy mint).** Run it.
Walk the flags: thin liquidity, volume 7.5× liquidity, top-10 holds 69%,
mint + freeze authority still active, dev holds 31%. "Each flag cites the
exact field — `mint_authority`, `distribution_percentage.top_10` — no vibes."

**1:35–2:10 — Source ledger.** Scroll to the ledger. "Figure → endpoint →
JSON field → docs link. Derived values like drawdown show their formula.
Missing data becomes a flagged gap, never a guess. This is what
'grounded agent' means."

**2:10–2:40 — Comparables + agent log.** Same-category Solana tokens table;
agent log shows resolve → gather → score steps. "It resolved the ticker via
pool search, pulled seven CoinGecko endpoints, degraded gracefully on gaps."

**2:40–3:00 — Close.** "Zero dependencies, runs in 60 seconds, demo mode
offline, live mode with one env var. TraceMint: due diligence you can audit.
Data by CoinGecko."
