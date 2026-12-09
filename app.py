#!/usr/bin/env python3
"""TraceMint entry point.

Usage:
  python3 app.py serve [--port 8765] [--demo]
  python3 app.py memo DEMO [--format md|html|json] [--out FILE] [--demo]
  python3 app.py memo <solana-mint-address>          # live, needs COINGECKO_API_KEY

Without COINGECKO_API_KEY everything runs in clearly-labelled demo mode
(fictional DEMO / RUGGY tokens) so judges can run the full pipeline offline.
"""

from __future__ import annotations

import argparse
import json
import sys

from tracemint.agent import DueDiligenceAgent
from tracemint.client import CoinGeckoError, make_client
from tracemint.report import render_html, render_markdown
from tracemint.web import serve


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tracemint", description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_serve = sub.add_parser("serve", help="run the local Web UI")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8765)
    p_serve.add_argument("--demo", action="store_true", help="force demo data")

    p_memo = sub.add_parser("memo", help="generate one due-diligence memo")
    p_memo.add_argument("query", help="ticker (DEMO/RUGGY in demo mode) or Solana mint address")
    p_memo.add_argument("--format", choices=["md", "html", "json"], default="md")
    p_memo.add_argument("--out", help="write to file instead of stdout")
    p_memo.add_argument("--demo", action="store_true", help="force demo data")

    args = parser.parse_args(argv)
    if args.cmd == "serve":
        serve(args.host, args.port, args.demo)
        return 0

    try:
        memo = DueDiligenceAgent(make_client(args.demo)).run(args.query)
    except CoinGeckoError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    out = {"md": render_markdown, "html": render_html}.get(args.format)
    text = out(memo) if out else json.dumps(memo.to_dict(), indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"wrote {args.out} ({memo.mode} mode, risk {memo.risk_score}/100)")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
