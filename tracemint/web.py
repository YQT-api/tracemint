"""Zero-dependency local Web UI (stdlib http.server)."""

from __future__ import annotations

import html
import json
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .agent import DueDiligenceAgent
from .client import CoinGeckoError, make_client
from .report import CSS, render_html, render_markdown

HOME = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TraceMint — Solana token due-diligence agent</title><style>{css}
.hero{{text-align:center;padding:48px 0 8px}}
form{{display:flex;gap:10px;max-width:640px;margin:26px auto}}
input{{flex:1;padding:14px 16px;border-radius:12px;border:1px solid #334155;background:#111c30;color:#e2e8f0;font-size:16px}}
button{{padding:14px 22px;border:0;border-radius:12px;background:#2563eb;color:#fff;font-weight:700;cursor:pointer}}
.chips{{text-align:center}}.chips a{{display:inline-block;margin:4px;padding:8px 14px;border:1px solid #334155;border-radius:999px;color:#7dd3fc;text-decoration:none}}
.err{{max-width:640px;margin:16px auto;background:#450a0a;color:#fecaca;padding:12px 16px;border-radius:10px}}
</style></head><body><main>
<div class="hero"><h1>🪙 TraceMint</h1>
<p class="sub">Solana token due-diligence agent. Paste a ticker or mint address —<br>
get a risk memo where <b>every number is traced to its CoinGecko source</b>.</p>
<p class="sub">Mode: <b>{mode}</b>{mode_note}</p></div>
{error}
<form action="/memo" method="get">
<input name="q" placeholder="Ticker (e.g. DEMO) or Solana mint address" autofocus required>
<button type="submit">Run due diligence</button></form>
<div class="chips">
<a href="/memo?q=DEMO">▶ Demo: healthy token (DEMO)</a>
<a href="/memo?q=RUGGY">▶ Demo: red-flag token (RUGGY)</a>
</div>
<section><h2>What the agent does</h2><ol>
<li>Resolves the ticker to a Solana mint via CoinGecko pool search.</li>
<li>Pulls market, security (mint/freeze authority, honeypot, GT Score), pools,
30d OHLCV, holder concentration and same-category comparables.</li>
<li>Runs deterministic, evidence-linked risk checks — no invented numbers.</li>
<li>Writes a memo with a source ledger: figure → endpoint → field.</li></ol></section>
<footer>Data by <a href="https://www.coingecko.com/en/api">CoinGecko</a> (onchain / GeckoTerminal API).
Research aid, not financial advice.</footer>
</main></body></html>"""


def make_handler(force_demo: bool = False):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # quiet
            pass

        def _send(self, body: str, ctype="text/html; charset=utf-8", code=200):
            data = body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            if parsed.path == "/":
                client = make_client(force_demo)
                note = (" — fictional data; set COINGECKO_API_KEY for live."
                        if client.mode == "demo" else " — live CoinGecko data.")
                err = qs.get("error", [""])[0]
                err_html = f'<div class="err">{html.escape(err)}</div>' if err else ""
                self._send(HOME.format(css=CSS, mode=client.mode,
                                       mode_note=note, error=err_html))
                return
            if parsed.path in ("/memo", "/api/memo", "/memo.md"):
                q = (qs.get("q") or [""])[0].strip()
                if not q:
                    self._send("missing ?q=", "text/plain", 400)
                    return
                try:
                    memo = DueDiligenceAgent(make_client(force_demo)).run(q)
                except CoinGeckoError as e:
                    if parsed.path == "/api/memo":
                        self._send(json.dumps({"error": str(e)}), "application/json", 502)
                    else:
                        self.send_response(302)
                        self.send_header("Location", "/?error=" + urllib.parse.quote(str(e)))
                        self.end_headers()
                    return
                if parsed.path == "/api/memo":
                    self._send(json.dumps(memo.to_dict(), indent=2), "application/json")
                elif parsed.path == "/memo.md":
                    self._send(render_markdown(memo), "text/markdown; charset=utf-8")
                else:
                    page = render_html(memo)
                    back = ('<p><a href="/">← New lookup</a> · '
                            f'<a href="/memo.md?q={urllib.parse.quote(q)}">Markdown</a> · '
                            f'<a href="/api/memo?q={urllib.parse.quote(q)}">JSON</a></p>')
                    self._send(page.replace("<main>", "<main>" + back, 1))
                return
            self._send("not found", "text/plain", 404)

    return Handler


def serve(host: str = "127.0.0.1", port: int = 8765, force_demo: bool = False):
    server = ThreadingHTTPServer((host, port), make_handler(force_demo))
    mode = make_client(force_demo).mode
    print(f"TraceMint ({mode} mode) → http://{host}:{port}  (Ctrl-C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
