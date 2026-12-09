#!/usr/bin/env python3
"""Generate README screenshots from demo memos (Pillow; dev-only tool)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont

from tracemint.agent import DueDiligenceAgent
from tracemint.client import DemoClient
from tracemint.report import fmt_pct, fmt_usd

BG, CARD, TEXT, MUTED = (11, 18, 32), (17, 28, 48), (226, 232, 240), (148, 163, 184)


def font(size, bold=False):
    names = (["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if bold
             else ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"])
    for n in names:
        if os.path.exists(n):
            return ImageFont.truetype(n, size)
    return ImageFont.load_default()


def shot(query, path):
    memo = DueDiligenceAgent(DemoClient()).run(query)
    t, m, h = memo.token, memo.market, memo.holders
    W, H = 1280, 800
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((48, 36), f"TraceMint — {t['name']} ({t['symbol']})", font=font(38, True), fill=TEXT)
    d.text((48, 88), "Solana token due-diligence memo · DEMO MODE (fictional data)",
           font=font(20), fill=(253, 224, 71))
    color = (22, 163, 74) if memo.risk_score < 20 else (220, 38, 38)
    d.rounded_rectangle([48, 130, 1232, 250], 16, fill=CARD, outline=color, width=3)
    d.text((76, 150), f"{memo.risk_score}", font=font(72, True), fill=color)
    score_w = d.textlength(f"{memo.risk_score}", font=font(72, True))
    d.text((84 + score_w, 196), "/100 risk", font=font(22), fill=MUTED)
    d.text((430, 158), memo.verdict.split(" — ")[0], font=font(30, True), fill=TEXT)
    d.text((430, 202), "Every figure traced to its CoinGecko endpoint + field.",
           font=font(20), fill=MUTED)
    cards = [("PRICE", fmt_usd(m["price_usd"])), ("FDV", fmt_usd(m["fdv_usd"])),
             ("LIQUIDITY", fmt_usd(m["total_reserve_in_usd"])),
             ("24H VOLUME", fmt_usd(m["volume_h24_usd"])),
             ("HOLDERS", f"{h['count']:,}"), ("TOP-10 SHARE", f"{h['top_10_pct']:.1f}%")]
    for i, (k, v) in enumerate(cards):
        x = 48 + (i % 3) * 402
        y = 278 + (i // 3) * 128
        d.rounded_rectangle([x, y, x + 378, y + 108], 14, fill=CARD)
        d.text((x + 22, y + 16), k, font=font(16, True), fill=MUTED)
        d.text((x + 22, y + 44), v, font=font(34, True), fill=TEXT)
    y = 556
    d.text((48, y), "Risk checks", font=font(26, True), fill=TEXT)
    icon = {"high": (220, 38, 38), "medium": (217, 119, 6), "low": (234, 179, 8),
            "ok": (22, 163, 74), "unknown": (148, 163, 184)}
    shown = sorted(memo.flags, key=lambda f: -f.points)[:4]
    for f in shown:
        y += 42
        d.ellipse([52, y + 6, 68, y + 22], fill=icon[f.severity])
        d.text((82, y), f"{f.title}  (+{f.points})", font=font(22, True), fill=TEXT)
    d.text((48, H - 44), "Data by CoinGecko (onchain / GeckoTerminal API) · Not financial advice",
           font=font(18), fill=MUTED)
    img.save(path)
    print("wrote", path)


if __name__ == "__main__":
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
    os.makedirs(base, exist_ok=True)
    shot("DEMO", os.path.join(base, "memo-demo.png"))
    shot("RUGGY", os.path.join(base, "memo-ruggy.png"))
