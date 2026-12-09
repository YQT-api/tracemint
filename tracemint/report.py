"""Memo rendering: Markdown + self-contained HTML, with attribution."""

from __future__ import annotations

import html

ATTRIBUTION = "Data by [CoinGecko](https://www.coingecko.com/en/api) (onchain / GeckoTerminal API)."


def fmt_usd(v, digits=0):
    if v is None:
        return "n/a"
    if abs(v) < 1 and v != 0:
        # Sub-dollar prices need significant digits, not fixed decimals:
        # $0.000001887 / $0.0111, never $0.000002 or $0.
        import math
        decimals = max(4, -math.floor(math.log10(abs(v))) + 3)
        return f"${v:.{decimals}f}"
    return f"${v:,.{digits}f}"


def fmt_pct(v, digits=1):
    return "n/a" if v is None else f"{v:+.{digits}f}%"


def _mode_banner(memo) -> str:
    if memo.mode == "demo":
        return ("> ⚠️ **DEMO MODE** — fictional built-in data, shown so the full "
                "pipeline runs without an API key. Set `COINGECKO_API_KEY` for live "
                "CoinGecko data. Do not trade on these numbers.")
    return "> Live data from the CoinGecko onchain API at generation time."


def render_markdown(memo) -> str:
    t, m, s, h = memo.token, memo.market, memo.security, memo.holders
    lines = [
        f"# TraceMint memo — {t.get('name')} ({t.get('symbol')})",
        "",
        _mode_banner(memo),
        "",
        f"- **Network:** Solana (`solana`)  ·  **Mint:** `{t.get('address')}`",
        f"- **Generated:** {memo.generated_at}  ·  **Mode:** {memo.mode}",
        f"- **Risk score:** {memo.risk_score}/100 — **{memo.verdict}**",
        "",
        "## Snapshot",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Price | {fmt_usd(m.get('price_usd'))} |",
        f"| FDV | {fmt_usd(m.get('fdv_usd'))} |",
        f"| Market cap | {fmt_usd(m.get('market_cap_usd'))} |",
        f"| Total liquidity (all pools) | {fmt_usd(m.get('total_reserve_in_usd'))} |",
        f"| 24h volume | {fmt_usd(m.get('volume_h24_usd'))} |",
        f"| Holders | {format(h['count'], ',') if isinstance(h.get('count'), int) else (h.get('count') if h.get('count') is not None else 'n/a')} |",
        f"| Top-10 holder share | {format(h['top_10_pct'], '.1f') + '%' if h.get('top_10_pct') is not None else 'n/a'} |",
        f"| GT Score | {format(s['gt_score'], '.1f') if s.get('gt_score') is not None else 'n/a'} |",
        f"| Mint / freeze authority | {s.get('mint_authority')} / {s.get('freeze_authority')} |",
        f"| Honeypot | {s.get('is_honeypot')} |",
        "",
    ]
    if memo.price_stats:
        ps = memo.price_stats
        lines += [
            f"## Price history ({ps['days']}d daily OHLCV, most liquid pool)",
            "",
            f"- Change over window: {fmt_pct(ps.get('change_pct'))} "
            f"({fmt_usd(ps.get('first_close'))} → {fmt_usd(ps.get('last_close'))})",
            f"- Drawdown from window peak: {fmt_pct(ps.get('drawdown_from_peak_pct'))} "
            f"(peak high {fmt_usd(ps.get('peak_high'))})",
            "- Derived from `ohlcv_list` closes/highs; formula shown, inputs in source ledger.",
            "",
        ]
    lines += ["## Risk checks (evidence-linked)", ""]
    icon = {"high": "🔴", "medium": "🟠", "low": "🟡", "ok": "🟢", "unknown": "⚪"}
    for f in memo.flags:
        lines.append(f"- {icon.get(f.severity, '•')} **{f.title}** (+{f.points} pts) — {f.evidence}")
    lines.append("")
    if memo.pools:
        lines += ["## Top pools", "",
                  "| Pool | DEX | Liquidity | 24h volume | 24h Δ | Buys/Sells 24h | Created |",
                  "|---|---|---|---|---|---|---|"]
        for p in memo.pools:
            lines.append(
                f"| {p.get('name')} | {p.get('dex') or 'n/a'} | {fmt_usd(p.get('reserve_in_usd'))} "
                f"| {fmt_usd(p.get('volume_h24_usd'))} | {fmt_pct(p.get('price_change_h24_pct'))} "
                f"| {p.get('buys_h24')}/{p.get('sells_h24')} | {p.get('pool_created_at')} |")
        lines.append("")
    if h.get("top_holders"):
        lines += ["## Largest holders", "", "| Rank | Wallet | Label | Share |", "|---|---|---|---|"]
        for holder in h["top_holders"][:10]:
            lines.append(f"| {holder.get('rank')} | `{holder.get('address')}` "
                         f"| {holder.get('label') or '—'} | {holder.get('percentage')}% |")
        lines.append("")
    if memo.comparables:
        lines += ["## Same-category comparables (Solana)", "",
                  "| Token | Price | FDV | Liquidity | 24h volume | 24h Δ |",
                  "|---|---|---|---|---|---|"]
        for c in memo.comparables:
            mark = " ⭐" if c.get("is_subject") else ""
            lines.append(
                f"| {c.get('name')} ({c.get('symbol')}){mark} | {fmt_usd(c.get('price_usd'))} "
                f"| {fmt_usd(c.get('fdv_usd'))} | {fmt_usd(c.get('reserve_in_usd'))} "
                f"| {fmt_usd(c.get('volume_h24_usd'))} | {fmt_pct(c.get('price_change_h24_pct'))} |")
        lines.append("")
    if memo.warnings:
        lines += ["## Data gaps", ""] + [f"- {w}" for w in memo.warnings] + [""]
    lines += ["## Source ledger — every figure, traced", "",
              "| Figure | Value | Endpoint | Field |", "|---|---|---|---|"]
    for src in memo.sources:
        lines.append(f"| {src.label} | {src.value} | `{src.endpoint}` | `{src.field_path}` |")
    lines += ["", "## Agent log", ""] + [f"{i+1}. {step}" for i, step in enumerate(memo.agent_log)]
    lines += ["", "---", ATTRIBUTION,
              "TraceMint is a research aid, not financial advice. Verify before acting."]
    return "\n".join(lines) + "\n"


def sparkline_svg(ohlcv, width=720, height=180) -> str:
    if len(ohlcv) < 2:
        return ""
    closes = [float(r[4]) for r in ohlcv]
    lo, hi = min(closes), max(closes)
    span = (hi - lo) or 1.0
    pts = []
    for i, c in enumerate(closes):
        x = 8 + i * (width - 16) / (len(closes) - 1)
        y = height - 14 - (c - lo) / span * (height - 34)
        pts.append(f"{x:.1f},{y:.1f}")
    up = closes[-1] >= closes[0]
    color = "#16a34a" if up else "#dc2626"
    return (
        f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" '
        f'aria-label="Price history sparkline">'
        f'<polyline fill="none" stroke="{color}" stroke-width="2.5" '
        f'points="{" ".join(pts)}"/>'
        f'<text x="8" y="14" font-size="12" fill="#64748b">high {fmt_usd(hi)}</text>'
        f'<text x="8" y="{height - 2}" font-size="12" fill="#64748b">low {fmt_usd(lo)}</text>'
        "</svg>")


def render_html(memo, standalone: bool = True) -> str:
    t, m, s, h = memo.token, memo.market, memo.security, memo.holders
    e = html.escape
    icon = {"high": "🔴", "medium": "🟠", "low": "🟡", "ok": "🟢", "unknown": "⚪"}
    score_color = ("#16a34a" if memo.risk_score < 20 else "#d97706"
                   if memo.risk_score < 40 else "#ea580c" if memo.risk_score < 65 else "#dc2626")
    demo = ('<div class="demo">⚠️ DEMO MODE — fictional built-in data. '
            'Set COINGECKO_API_KEY for live CoinGecko data.</div>') if memo.mode == "demo" else ""

    def card(label, value):
        return f'<div class="card"><div class="k">{e(label)}</div><div class="v">{e(str(value))}</div></div>'

    cards = "".join([
        card("Price", fmt_usd(m.get("price_usd"))),
        card("FDV", fmt_usd(m.get("fdv_usd"))),
        card("Liquidity (all pools)", fmt_usd(m.get("total_reserve_in_usd"))),
        card("24h volume", fmt_usd(m.get("volume_h24_usd"))),
        card("Holders", h.get("count") if h.get("count") is not None else "n/a"),
        card("Top-10 share", f"{h['top_10_pct']:.1f}%" if h.get("top_10_pct") is not None else "n/a"),
        card("GT Score", f"{s['gt_score']:.1f}" if s.get("gt_score") is not None else "n/a"),
        card("Mint / freeze", f"{s.get('mint_authority')} / {s.get('freeze_authority')}"),
    ])
    flags = "".join(
        f'<li>{icon.get(f.severity, "•")} <b>{e(f.title)}</b> '
        f'<span class="pts">+{f.points}</span><br><span class="ev">{e(f.evidence)}</span></li>'
        for f in memo.flags)
    pools = "".join(
        f"<tr><td>{e(str(p.get('name')))}</td><td>{e(str(p.get('dex') or 'n/a'))}</td>"
        f"<td>{fmt_usd(p.get('reserve_in_usd'))}</td><td>{fmt_usd(p.get('volume_h24_usd'))}</td>"
        f"<td>{fmt_pct(p.get('price_change_h24_pct'))}</td>"
        f"<td>{p.get('buys_h24')}/{p.get('sells_h24')}</td></tr>" for p in memo.pools)
    comps = "".join(
        f"<tr class='{'subject' if c.get('is_subject') else ''}'><td>{e(str(c.get('name')))} "
        f"({e(str(c.get('symbol')))}){' ⭐' if c.get('is_subject') else ''}</td>"
        f"<td>{fmt_usd(c.get('price_usd'))}</td><td>{fmt_usd(c.get('fdv_usd'))}</td>"
        f"<td>{fmt_usd(c.get('reserve_in_usd'))}</td><td>{fmt_usd(c.get('volume_h24_usd'))}</td>"
        f"<td>{fmt_pct(c.get('price_change_h24_pct'))}</td></tr>" for c in memo.comparables)
    sources = "".join(
        f"<tr><td>{e(src.label)}</td><td>{e(src.value)}</td>"
        f"<td><code>{e(src.endpoint)}</code></td><td><code>{e(src.field_path)}</code></td>"
        f"<td><a href='{e(src.docs_url)}'>docs</a></td></tr>" for src in memo.sources)
    log = "".join(f"<li>{e(step)}</li>" for step in memo.agent_log)
    warnings = "".join(f"<li>{e(w)}</li>" for w in memo.warnings)

    body = f"""
<header><h1>🪙 {e(str(t.get('name')))} <span>({e(str(t.get('symbol')))})</span></h1>
<p class="sub">Solana mint <code>{e(str(t.get('address')))}</code> · {e(memo.generated_at)} · mode: {e(memo.mode)}</p>{demo}</header>
<section class="verdict" style="border-color:{score_color}">
<div class="score" style="color:{score_color}">{memo.risk_score}<small>/100 risk</small></div>
<div><b>{e(memo.verdict)}</b><p>Deterministic checks over CoinGecko data — every point below cites its evidence.</p></div></section>
<section class="cards">{cards}</section>
<section><h2>Price history (30d daily OHLCV)</h2>{sparkline_svg(memo.ohlcv)}
<p class="sub">Data by CoinGecko (onchain OHLCV, most liquid pool).</p></section>
<section><h2>Risk checks</h2><ul class="flags">{flags}</ul></section>
<section><h2>Top pools</h2><table><tr><th>Pool</th><th>DEX</th><th>Liquidity</th><th>24h vol</th><th>24h Δ</th><th>Buys/Sells</th></tr>{pools}</table></section>
<section><h2>Same-category comparables</h2><table><tr><th>Token</th><th>Price</th><th>FDV</th><th>Liquidity</th><th>24h vol</th><th>24h Δ</th></tr>{comps}</table></section>
{'<section><h2>Data gaps</h2><ul>' + warnings + '</ul></section>' if warnings else ''}
<section><h2>Source ledger — every figure, traced</h2>
<table><tr><th>Figure</th><th>Value</th><th>Endpoint</th><th>Field</th><th></th></tr>{sources}</table></section>
<section><h2>Agent log</h2><ol>{log}</ol></section>
<footer>Data by <a href="https://www.coingecko.com/en/api">CoinGecko</a> (onchain / GeckoTerminal API).
TraceMint is a research aid, not financial advice.</footer>
"""
    if not standalone:
        return body
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TraceMint — {e(str(t.get('symbol')))} due-diligence memo</title>
<style>{CSS}</style></head><body><main>{body}</main></body></html>"""


CSS = """
:root{color-scheme:light dark}
body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#0b1220;color:#e2e8f0}
main{max-width:920px;margin:0 auto;padding:28px 20px 48px}
h1{margin:0;font-size:30px}h1 span{color:#94a3b8}h2{margin:30px 0 10px;font-size:19px}
.sub{color:#94a3b8}.demo{background:#713f12;color:#fde68a;padding:10px 14px;border-radius:10px;margin-top:12px}
.verdict{display:flex;gap:20px;align-items:center;border:2px solid;border-radius:14px;padding:16px 20px;margin-top:20px;background:#111c30}
.score{font-size:52px;font-weight:800}.score small{font-size:15px;color:#94a3b8}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin-top:18px}
.card{background:#111c30;border:1px solid #1e293b;border-radius:12px;padding:14px}
.card .k{color:#94a3b8;font-size:12px;text-transform:uppercase;letter-spacing:.06em}
.card .v{font-size:21px;font-weight:700;margin-top:4px;word-break:break-word}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid #1e293b}
th{color:#94a3b8}tr.subject{background:#172554}
.flags{list-style:none;padding:0}.flags li{background:#111c30;border:1px solid #1e293b;border-radius:10px;padding:10px 14px;margin:8px 0}
.pts{color:#f59e0b;font-weight:700}.ev{color:#cbd5e1}
code{font-size:12px;color:#7dd3fc;word-break:break-all}
footer{margin-top:36px;color:#94a3b8;font-size:13px}a{color:#38bdf8}
"""
