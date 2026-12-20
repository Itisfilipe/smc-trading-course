#!/usr/bin/env python3
"""Render real-OHLC walkthrough charts for Ch. 0.1 (Before/After Context Maps) and Ch. 4 (Playbook 2 · ICT 2022 Model).

Generates 4 real-data charts x 3 locales (12 PNGs):
  - g40_contexto_real_nq.png   (1680x740 · Ch. 0.1 Bullish CME NQ 2023-06-12 Before vs. After M15)
  - g41_contexto_real_win.png  (1680x740 · Ch. 0.1 Bearish B3 WIN 2024-01-11 Before vs. After M15)
  - ict22_01_bull_nq.png       (1440x1180 · Ch. 4.3 Real Bullish Unicorn ICT 2022 · CME NQ 2026-07-21)
  - ict22_02_bear_nq.png       (1440x1180 · Ch. 4.3 Real Bearish MSS+FVG ICT 2022 · CME NQ 2026-11-17)
"""
from __future__ import annotations

import argparse
import html
import json
import math
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SCRATCH_DIR = Path(tempfile.gettempdir()) / "smc_walkthroughs_svg"

LOCALE_DIRS = {
    "pt-br": ROOT / "assets/img",
    "en-us": ROOT / "assets/img/en-us",
    "es-latam": ROOT / "assets/img/es-latam",
}

# Canonical handbook palette
BG = "#fffdee"
GRID = "#ece7d5"
BULL = "#37f09c"
BEAR = "#1a1c26"
WICK = "#000000"
INK = "#171a21"
MUTED = "#57606a"
DIVIDER = "#1e293b"
GREEN = "#15803d"
RED = "#c62828"
PURPLE = "#6d28d9"
BLUE = "#1d4ed8"
TEAL = "#00838f"
ORANGE = "#c2410c"
AMBER = "#b45309"


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def nice_ticks(lo: float, hi: float, n: int = 6) -> list[float]:
    span = max(hi - lo, 1e-6)
    raw = span / max(n - 1, 1)
    exp = 10 ** math.floor(math.log10(raw))
    frac = raw / exp
    step = (1.0 if frac <= 1.5 else 2.0 if frac <= 3.0 else 5.0 if frac <= 7.0 else 10.0) * exp
    start = math.ceil(lo / step) * step
    ticks = []
    v = start
    while v <= hi + 1e-9:
        ticks.append(v)
        v += step
    return ticks


def fmt_px(v: float, is_win: bool) -> str:
    return f"{v:,.0f}" if is_win else f"{v:,.2f}"


def draw_panel_frame(
    parts: list[str],
    bars: list,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    ylo: float,
    yhi: float,
    *,
    is_win: bool = False,
    date_fmt: str = "hm",
    right_pad_bars: float = 1.5,
):
    n = len(bars)
    usable = (x1 - x0) - 18.0
    dx = usable / max(n - 1 + right_pad_bars, 1.0)
    bw = max(3.6, min(11.5, dx * 0.58))

    def cx(i: float) -> float:
        return x0 + 10.0 + i * dx

    def py(p: float) -> float:
        return y1 - ((p - ylo) / max(yhi - ylo, 1e-6)) * (y1 - y0)

    # Grid & right Y-axis ticks
    ticks = nice_ticks(ylo, yhi, 6)
    for tv in ticks:
        yt = py(tv)
        if y0 + 4 <= yt <= y1 - 4:
            parts.append(f'<line x1="{x0:.1f}" y1="{yt:.1f}" x2="{x1:.1f}" y2="{yt:.1f}" stroke="{GRID}" stroke-width="1"/>')
            parts.append(
                f'<text x="{x1 + 7:.1f}" y="{yt + 3.2:.1f}" font-size="9.5" font-weight="600" fill="{MUTED}">{fmt_px(tv, is_win)}</text>'
            )

    # Frame axes
    parts.append(f'<line x1="{x0:.1f}" y1="{y1:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#cbd5e1" stroke-width="1"/>')
    parts.append(f'<line x1="{x1:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#cbd5e1" stroke-width="1"/>')

    # X-axis labels (5 evenly spaced)
    step = max(1, n // 5)
    for idx in range(0, n, step):
        ts = bars[idx][0]
        lbl = ts[11:16] if date_fmt == "hm" else f"{ts[8:10]}/{ts[5:7]} {ts[11:16]}"
        parts.append(
            f'<text x="{cx(idx):.1f}" y="{y1 + 15:.1f}" font-size="9.2" font-weight="600" fill="{MUTED}" text-anchor="middle">{lbl}</text>'
        )

    return cx, py, bw


def draw_candles(parts: list[str], bars: list, cx, py, bw: float) -> None:
    for i, b in enumerate(bars):
        o, h, l, c = b[1], b[2], b[3], b[4]
        x = cx(i)
        fill = BULL if c >= o else BEAR
        top = py(max(o, c))
        bot = py(min(o, c))
        parts.append(f'<line x1="{x:.1f}" y1="{py(h):.1f}" x2="{x:.1f}" y2="{py(l):.1f}" stroke="{WICK}" stroke-width="1.15"/>')
        parts.append(
            f'<rect x="{x - bw / 2:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{max(bot - top, 1.8):.1f}" '
            f'rx="0.9" fill="{fill}" stroke="{WICK}" stroke-width="0.95"/>'
        )


def draw_pill(
    parts: list[str],
    cx_p: float,
    cy_p: float,
    txt: str,
    *,
    stroke: str,
    fill: str,
    text_color: str | None = None,
    font_size: float = 10.0,
    h: float = 22.0,
    solid: bool = False,
) -> tuple[float, float, float, float]:
    w = len(txt) * font_size * 0.56 + 18.0
    x1, y1 = cx_p - w / 2.0, cy_p - h / 2.0
    if solid:
        parts.append(f'<rect x="{x1:.1f}" y="{y1:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5.5" fill="{stroke}"/>')
        tc = text_color or "#ffffff"
    else:
        parts.append(f'<rect x="{x1:.1f}" y="{y1:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5.5" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
        tc = text_color or stroke
    parts.append(f'<text x="{cx_p:.1f}" y="{cy_p + 3.5:.1f}" font-size="{font_size}" font-weight="800" fill="{tc}" text-anchor="middle">{esc(txt)}</text>')
    return x1, y1, x1 + w, y1 + h


def draw_rail_tags(parts: list[str], tags: list[dict], x_right: float, y0: float, y1: float) -> None:
    tags = sorted(tags, key=lambda d: d["y"])
    placed: list[float] = []
    for d in tags:
        y = max(y0 + 10.0, min(y1 - 10.0, d["y"]))
        for py_prev in placed:
            if abs(y - py_prev) < 19.0:
                y = py_prev + 19.0
        placed.append(y)
        lbl = d["label"]
        w = max(84.0, len(lbl) * 5.7 + 14.0)
        parts.append(f'<rect x="{x_right + 4:.1f}" y="{y - 8.5:.1f}" width="{w:.1f}" height="17" rx="4" fill="{d["fill"]}"/>')
        parts.append(
            f'<text x="{x_right + 10:.1f}" y="{y + 3.2:.1f}" font-size="9.2" font-weight="800" fill="{d.get("fg", "#ffffff")}">{esc(lbl)}</text>'
        )


def draw_footer(parts: list[str], x1: float, x2: float, y: float, txt: str, tone: str = "blue") -> None:
    tones = {
        "blue": ("#eef5ff", "#93c5fd"),
        "green": ("#edfbf3", "#86efac"),
        "red": ("#fef2f2", "#fca5a5"),
        "amber": ("#fff7ed", "#fdba74"),
        "purple": ("#f5f3ff", "#c4b5fd"),
    }
    bg, brd = tones.get(tone, tones["blue"])
    bw = x2 - x1
    avail = bw - 28.0
    fs = 11.8
    if len(txt) * 6.2 > avail:
        fs = max(9.8, round(avail / (len(txt) * 0.54), 1))
    parts.append(f'<rect x="{x1:.1f}" y="{y:.1f}" width="{bw:.1f}" height="42" rx="8" fill="{bg}" stroke="{brd}" stroke-width="1.2"/>')
    parts.append(f'<text x="{x1 + 14:.1f}" y="{y + 25:.1f}" font-size="{fs:.1f}" font-weight="600" fill="#1f2328">{esc(txt)}</text>')


def svg_header(w: int, h: int, title: str, subtitle: str, badge: tuple[str, str, str] | None = None) -> list[str]:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<style>text { font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; }</style>',
        f'<rect width="{w}" height="{h}" fill="{BG}"/>',
        f'<text x="36" y="38" font-size="19.5" font-weight="800" fill="{INK}">{esc(title)}</text>',
        f'<text x="36" y="60" font-size="13" font-weight="500" fill="{MUTED}">{esc(subtitle)}</text>',
    ]
    if badge:
        btxt, bstroke, bfill = badge
        bw = max(112.0, len(btxt) * 7.2 + 24.0)
        bx = w - 36.0 - bw
        parts.append(f'<rect x="{bx:.1f}" y="20" width="{bw:.1f}" height="32" rx="7" fill="{bfill}" stroke="{bstroke}" stroke-width="1.4"/>')
        parts.append(f'<text x="{bx + bw / 2:.1f}" y="40.5" font-size="12" font-weight="800" fill="{bstroke}" text-anchor="middle">{esc(btxt)}</text>')
    return parts


# ============================================================================
# 1. g40_contexto_real_nq (1680x740) — Ch. 0.1 Real Bullish Before/After (CME NQ 2023-06-12 M15)
# ============================================================================
G40_TEXT = {
    "pt-br": {
        "title": "Exemplo Real 1 · Mapeando os 3 Passos + Cenário B (Compra · CME NQ · M15)",
        "sub": "CME NQ · 2023-06-12 (ET) · Primeiro você desenha Viés/DOL, Narrativa, Área de Contexto e Invalidação — só depois pensa em gatilho",
        "p1": "1. ANTES da Abertura (09:30 ET) · Mapa 3 Passos + Cenário B",
        "p2": "2. DEPOIS (até 13:45 ET) · Reação no POI → Entrega na Área de Contexto",
        "dol": "① Viés + Alvo (DOL · BSL 14,687.50)",
        "poi": "② Narrativa · POI Discount (14,573.75–14,584.50)",
        "ctx": "③ ÁREA DE CONTEXTO (POI → DOL · só compras aqui)",
        "inv": "Invalidação / Cenário B: fechar abaixo → vira venda até SSL",
        "tap": "Toque no POI (10:15) · Invalidação respeitada",
        "hit": "DOL entregue (13:43) · Ideia encerrada",
        "f1": "Cenário A (compra): POI Discount → DOL 14,687.50. Cenário B (venda) só abre se M15 fechar abaixo de 14,573.75.",
        "f2": "O mapa guiou o dia inteiro: respeitou a invalidação, reagiu no POI e cruzou a Área de Contexto até o DOL.",
    },
    "en-us": {
        "title": "Real Walkthrough 1 · Mapping the 3 Steps + Scenario B (Bullish · CME NQ · M15)",
        "sub": "CME NQ · 2023-06-12 (ET) · First draw Bias/DOL, Narrative, Context Area, and Invalidation — only then think about entry triggers",
        "p1": "1. BEFORE Open (09:30 ET) · 3-Step Map + Scenario B",
        "p2": "2. AFTER (through 13:45 ET) · POI Reaction → Delivery Across Context Area",
        "dol": "① Bias + Target (DOL · BSL 14,687.50)",
        "poi": "② Narrative · Discount POI (14,573.75–14,584.50)",
        "ctx": "③ CONTEXT AREA (POI → DOL · longs only inside)",
        "inv": "Invalidation / Scenario B: close below → flips short to SSL",
        "tap": "POI tap (10:15) · Invalidation held",
        "hit": "DOL delivered (13:43) · Idea complete",
        "f1": "Scenario A (long): Discount POI → DOL 14,687.50. Scenario B (short) unlocks ONLY if M15 closes below 14,573.75.",
        "f2": "The pre-open map framed the entire session: invalidation held, POI launched price across the Context Area into DOL.",
    },
    "es-latam": {
        "title": "Ejemplo Real 1 · Mapeando los 3 Pasos + Escenario B (Compra · CME NQ · M15)",
        "sub": "CME NQ · 2023-06-12 (ET) · Primero dibujas Sesgo/DOL, Narrativa, Área de Contexto e Invalidación — recién después piensas en gatillos",
        "p1": "1. ANTES de la Apertura (09:30 ET) · Mapa 3 Pasos + Escenario B",
        "p2": "2. DESPUÉS (hasta 13:45 ET) · Reacción en POI → Entrega en Área de Contexto",
        "dol": "① Sesgo + Objetivo (DOL · BSL 14,687.50)",
        "poi": "② Narrativa · POI Discount (14,573.75–14,584.50)",
        "ctx": "③ ÁREA DE CONTEXTO (POI → DOL · solo compras)",
        "inv": "Invalidación / Escenario B: cerrar debajo → pasa a venta",
        "tap": "Toque en POI (10:15) · Invalidación respetada",
        "hit": "DOL entregado (13:43) · Idea terminada",
        "f1": "Escenario A (compra): POI Discount → DOL 14,687.50. Escenario B (venta) solo se abre si M15 cierra bajo 14,573.75.",
        "f2": "El mapa guió toda la sesión: respetó la invalidación, reaccionó en el POI y cruzó el Área de Contexto al DOL.",
    },
}


def render_g40(bars: dict, loc: str) -> str:
    t = G40_TEXT[loc]
    m15_all = bars["g32"]["m15"]
    # Trim cleanly: start from 2023-06-11 21:00 (still includes the 18:15 POI level clearly) or full 80 bars?
    # Full 80 bars is 18:00..13:45; let's use index 0..61 for Before (up to 09:30) and 0..79 for After (Wait: 62 bars in 700px = 11px/bar, super crisp!)
    # Even cleaner: start from 0 (18:00) so the POI origin at 18:15 is visible!
    before = [b for b in m15_all if b[0] <= "2023-06-12 09:30:00-04:00"]
    after = m15_all
    ylo, yhi = 14536.0, 14722.0
    dol_px = 14687.5
    poi_lo, poi_hi = 14573.75, 14584.5

    parts = svg_header(1680, 740, t["title"], t["sub"])
    parts.append(f'<text x="36" y="96" font-size="14" font-weight="800" fill="{INK}">{esc(t["p1"])}</text>')
    parts.append(f'<text x="866" y="96" font-size="14" font-weight="800" fill="{INK}">{esc(t["p2"])}</text>')

    # ---- Left Panel (Before 09:30 ET) ----
    x0, y0, x1, y1 = 36.0, 114.0, 742.0, 614.0
    cx1, py1, bw1 = draw_panel_frame(parts, before, x0, y0, x1, y1, ylo, yhi, is_win=False, date_fmt="hm", right_pad_bars=6.0)
    # ③ Context Area shaded green corridor (POI top -> DOL)
    x_ctx_s = cx1(len(before) - 1) - 18.0
    parts.append(
        f'<rect x="{x0:.1f}" y="{py1(dol_px):.1f}" width="{x1 - x0:.1f}" height="{py1(poi_hi) - py1(dol_px):.1f}" '
        f'fill="#22c55e" fill-opacity="0.08"/>'
    )
    # ② Narrative POI box (Discount)
    parts.append(
        f'<rect x="{cx1(1):.1f}" y="{py1(poi_hi):.1f}" width="{x1 - cx1(1):.1f}" height="{max(6.0, py1(poi_lo) - py1(poi_hi)):.1f}" '
        f'fill="#06b6d4" fill-opacity="0.22" stroke="{TEAL}" stroke-width="1.2"/>'
    )
    # ① DOL line
    parts.append(f'<line x1="{x0:.1f}" y1="{py1(dol_px):.1f}" x2="{x1:.1f}" y2="{py1(dol_px):.1f}" stroke="{PURPLE}" stroke-width="1.7" stroke-dasharray="6,4"/>')
    # Scenario B invalidation line (< 14,573.75)
    parts.append(f'<line x1="{x0:.1f}" y1="{py1(poi_lo):.1f}" x2="{x1:.1f}" y2="{py1(poi_lo):.1f}" stroke="{RED}" stroke-width="1.45" stroke-dasharray="4,3"/>')
    draw_candles(parts, before, cx1, py1, bw1)
    # Projected Scenario A arrow (POI -> DOL) on right blank space
    xa = cx1(len(before) + 2.5)
    parts.append(f'<line x1="{xa:.1f}" y1="{py1(poi_hi):.1f}" x2="{xa:.1f}" y2="{py1(dol_px) + 8:.1f}" stroke="{GREEN}" stroke-width="2.2" stroke-dasharray="4,3"/>')
    parts.append(f'<polygon points="{xa:.1f},{py1(dol_px) + 2:.1f} {xa - 5:.1f},{py1(dol_px) + 12:.1f} {xa + 5:.1f},{py1(dol_px) + 12:.1f}" fill="{GREEN}"/>')
    # Labels
    parts.append(f'<text x="{x0 + 10:.1f}" y="{py1(dol_px) - 7:.1f}" font-size="10.5" font-weight="800" fill="{PURPLE}">{esc(t["dol"])}</text>')
    parts.append(f'<text x="{x0 + 10:.1f}" y="{py1((dol_px + poi_hi) / 2.0) - 24:.1f}" font-size="10.2" font-weight="800" fill="{GREEN}">{esc(t["ctx"])}</text>')
    parts.append(f'<text x="{x1 - 12:.1f}" y="{py1(poi_hi) - 7:.1f}" font-size="10.2" font-weight="800" fill="{TEAL}" text-anchor="end">{esc(t["poi"])}</text>')
    parts.append(f'<text x="{x0 + 10:.1f}" y="{py1(poi_lo) + 14:.1f}" font-size="9.8" font-weight="800" fill="{RED}">{esc(t["inv"])}</text>')
    draw_rail_tags(
        parts,
        [
            {"y": py1(dol_px), "label": "DOL 14,687.50", "fill": PURPLE},
            {"y": py1(poi_hi), "label": "POI 14,584.50", "fill": TEAL},
            {"y": py1(poi_lo), "label": "INV 14,573.75", "fill": RED},
        ],
        x1, y0, y1,
    )

    # ---- Right Panel (After · Full Delivery) ----
    rx0, ry0, rx1, ry1 = 866.0, 114.0, 1568.0, 614.0
    cx2, py2, bw2 = draw_panel_frame(parts, after, rx0, ry0, rx1, ry1, ylo, yhi, is_win=False, date_fmt="hm", right_pad_bars=2.0)
    parts.append(
        f'<rect x="{rx0:.1f}" y="{py2(dol_px):.1f}" width="{rx1 - rx0:.1f}" height="{py2(poi_hi) - py2(dol_px):.1f}" '
        f'fill="#22c55e" fill-opacity="0.08"/>'
    )
    parts.append(
        f'<rect x="{cx2(1):.1f}" y="{py2(poi_hi):.1f}" width="{rx1 - cx2(1):.1f}" height="{max(6.0, py2(poi_lo) - py2(poi_hi)):.1f}" '
        f'fill="#06b6d4" fill-opacity="0.22" stroke="{TEAL}" stroke-width="1.2"/>'
    )
    parts.append(f'<line x1="{rx0:.1f}" y1="{py2(dol_px):.1f}" x2="{rx1:.1f}" y2="{py2(dol_px):.1f}" stroke="{PURPLE}" stroke-width="1.7" stroke-dasharray="6,4"/>')
    parts.append(f'<line x1="{rx0:.1f}" y1="{py2(poi_lo):.1f}" x2="{rx1:.1f}" y2="{py2(poi_lo):.1f}" stroke="{RED}" stroke-width="1.35" stroke-dasharray="4,3"/>')
    # Vertical cutoff line showing where Panel 1 ended (09:30)
    i_open = len(before) - 1
    parts.append(f'<line x1="{cx2(i_open):.1f}" y1="{ry0:.1f}" x2="{cx2(i_open):.1f}" y2="{ry1:.1f}" stroke="{AMBER}" stroke-width="1.2" stroke-dasharray="4,3"/>')
    parts.append(f'<text x="{cx2(i_open) - 5:.1f}" y="{ry0 + 13:.1f}" font-size="9.2" font-weight="800" fill="{AMBER}" text-anchor="end">09:30</text>')
    draw_candles(parts, after, cx2, py2, bw2)
    # Mark tap candle (10:15) and DOL hit candle (13:30/13:45)
    i_tap = next(i for i, b in enumerate(after) if b[0] >= "2023-06-12 10:15")
    i_hit = next(i for i, b in enumerate(after) if i > i_open and b[2] >= dol_px)
    parts.append(f'<circle cx="{cx2(i_tap):.1f}" cy="{py2(after[i_tap][3]):.1f}" r="4.5" fill="{TEAL}" stroke="#ffffff" stroke-width="1.5"/>')
    draw_pill(parts, cx2(i_tap) - 68.0, py2(14552.0), t["tap"], stroke=TEAL, fill="#ecfeff", font_size=9.5, h=21)
    parts.append(f'<circle cx="{cx2(i_hit):.1f}" cy="{py2(dol_px):.1f}" r="4.8" fill="{GREEN}" stroke="#ffffff" stroke-width="1.5"/>')
    draw_pill(parts, cx2(i_hit) - 96.0, py2(14708.0), t["hit"], stroke=GREEN, fill="#edfbf3", font_size=9.6, h=21)
    draw_rail_tags(
        parts,
        [
            {"y": py2(dol_px), "label": "DOL 14,687.50", "fill": PURPLE},
            {"y": py2(poi_hi), "label": "POI 14,584.50", "fill": TEAL},
            {"y": py2(poi_lo), "label": "INV 14,573.75", "fill": RED},
        ],
        rx1, ry0, ry1,
    )

    parts.append(f'<line x1="36" y1="654" x2="824" y2="654" stroke="{DIVIDER}" stroke-width="1.25"/>')
    parts.append(f'<line x1="866" y1="654" x2="1644" y2="654" stroke="{DIVIDER}" stroke-width="1.25"/>')
    draw_footer(parts, 36, 824, 672, t["f1"], tone="blue")
    draw_footer(parts, 866, 1644, 672, t["f2"], tone="green")
    parts.append("</svg>")
    return "\n".join(parts)


# ============================================================================
# 2. g41_contexto_real_win (1680x740) — Ch. 0.1 Real Bearish Before/After (B3 WIN 2024-01-11 M15)
# ============================================================================
G41_TEXT = {
    "pt-br": {
        "title": "Exemplo Real 2 · Mapeando os 3 Passos + Cenário B (Venda · B3 WIN · M15)",
        "sub": "B3 WIN · 2024-01-11 (BRT) · Mesma sequência na ponta vendedora: Viés/DOL → Narrativa (Premium) → Área de Contexto + Invalidação",
        "p1": "1. ANTES do Reteste (10:45 BRT) · Mapa 3 Passos + Cenário B",
        "p2": "2. DEPOIS (até 12:45 BRT) · Rejeição no Premium → Entrega no DOL",
        "inv": "Invalidação / Cenário B: fechar acima do LH (133,060) → vira compra",
        "poi": "② Narrativa · Reteste no Premium (> 132,208)",
        "ctx": "③ ÁREA DE CONTEXTO (Premium → DOL · só vendas)",
        "dol": "① Viés + Alvo (DOL · M15 SSL 131,355)",
        "rej": "Rejeição no Premium (11:15 · 132,430)",
        "hit": "DOL varrido (12:00 · 130,985)",
        "f1": "Cenário A (venda): Premium (> 132,208) → DOL 131,355. Cenário B (compra) só abre se M15 fechar acima de 133,060.",
        "f2": "O preço subiu ao Premium, respeitou a invalidação, rejeitou forte e entregou todo o espaço até o DOL.",
    },
    "en-us": {
        "title": "Real Walkthrough 2 · Mapping the 3 Steps + Scenario B (Bearish · B3 WIN · M15)",
        "sub": "B3 WIN · 2024-01-11 (BRT) · Exact same 3-step map on the short side: Bias/DOL → Narrative (Premium) → Context Area + Invalidation",
        "p1": "1. BEFORE Retest (10:45 BRT) · 3-Step Map + Scenario B",
        "p2": "2. AFTER (through 12:45 BRT) · Premium Rejection → DOL Delivery",
        "inv": "Invalidation / Scenario B: close above LH (133,060) → flips bullish",
        "poi": "② Narrative · Retest into Premium (> 132,208)",
        "ctx": "③ CONTEXT AREA (Premium → DOL · shorts only)",
        "dol": "① Bias + Target (DOL · M15 SSL 131,355)",
        "rej": "Premium rejection (11:15 · 132,430)",
        "hit": "DOL swept (12:00 · 130,985)",
        "f1": "Scenario A (short): Premium (> 132,208) → DOL 131,355. Scenario B (long) unlocks ONLY if M15 closes above 133,060.",
        "f2": "Price pulled back into Premium, respected invalidation, rejected cleanly, and delivered straight through DOL.",
    },
    "es-latam": {
        "title": "Ejemplo Real 2 · Mapeando los 3 Pasos + Escenario B (Venta · B3 WIN · M15)",
        "sub": "B3 WIN · 2024-01-11 (BRT) · Misma secuencia en el lado vendedor: Sesgo/DOL → Narrativa (Premium) → Área de Contexto + Invalidación",
        "p1": "1. ANTES del Retest (10:45 BRT) · Mapa 3 Pasos + Escenario B",
        "p2": "2. DESPUÉS (hasta 12:45 BRT) · Rechazo en Premium → Entrega al DOL",
        "inv": "Invalidación / Escenario B: cerrar sobre LH (133,060) → pasa a compra",
        "poi": "② Narrativa · Retest en Premium (> 132,208)",
        "ctx": "③ ÁREA DE CONTEXTO (Premium → DOL · solo ventas)",
        "dol": "① Sesgo + Objetivo (DOL · M15 SSL 131,355)",
        "rej": "Rechazo en Premium (11:15 · 132,430)",
        "hit": "DOL barrido (12:00 · 130,985)",
        "f1": "Escenario A (venta): Premium (> 132,208) → DOL 131,355. Escenario B (compra) solo abre si M15 cierra sobre 133,060.",
        "f2": "El precio subió al Premium, respetó la invalidación, rechazó con fuerza y entregó todo el espacio hasta el DOL.",
    },
}


def render_g41(bars: dict, loc: str) -> str:
    t = G41_TEXT[loc]
    m15_all = bars["pb1"]["pb1_01_risk_short"]["m15"]
    before = [b for b in m15_all if b[0] <= "2024-01-11 10:45:00-03:00"]
    after = m15_all
    ylo, yhi = 130800.0, 133400.0
    lh_inv = 133060.0
    eq_px = 132207.5
    dol_px = 131355.0

    parts = svg_header(1680, 740, t["title"], t["sub"])
    parts.append(f'<text x="36" y="96" font-size="14" font-weight="800" fill="{INK}">{esc(t["p1"])}</text>')
    parts.append(f'<text x="866" y="96" font-size="14" font-weight="800" fill="{INK}">{esc(t["p2"])}</text>')

    # ---- Left Panel (Before 10:45 BRT) ----
    x0, y0, x1, y1 = 36.0, 114.0, 742.0, 614.0
    cx1, py1, bw1 = draw_panel_frame(parts, before, x0, y0, x1, y1, ylo, yhi, is_win=True, date_fmt="hm", right_pad_bars=6.0)
    # Premium Narrative band (eq -> lh_inv)
    parts.append(
        f'<rect x="{x0:.1f}" y="{py1(lh_inv):.1f}" width="{x1 - x0:.1f}" height="{py1(eq_px) - py1(lh_inv):.1f}" '
        f'fill="#22c55e" fill-opacity="0.09"/>'
    )
    # Context Area corridor (eq -> dol)
    parts.append(
        f'<rect x="{x0:.1f}" y="{py1(eq_px):.1f}" width="{x1 - x0:.1f}" height="{py1(dol_px) - py1(eq_px):.1f}" '
        f'fill="#ef4444" fill-opacity="0.08"/>'
    )
    parts.append(f'<line x1="{x0:.1f}" y1="{py1(lh_inv):.1f}" x2="{x1:.1f}" y2="{py1(lh_inv):.1f}" stroke="{GREEN}" stroke-width="1.5" stroke-dasharray="4,3"/>')
    parts.append(f'<line x1="{x0:.1f}" y1="{py1(eq_px):.1f}" x2="{x1:.1f}" y2="{py1(eq_px):.1f}" stroke="{AMBER}" stroke-width="1.4" stroke-dasharray="5,4"/>')
    parts.append(f'<line x1="{x0:.1f}" y1="{py1(dol_px):.1f}" x2="{x1:.1f}" y2="{py1(dol_px):.1f}" stroke="{PURPLE}" stroke-width="1.7" stroke-dasharray="6,4"/>')
    draw_candles(parts, before, cx1, py1, bw1)
    # Projected Scenario A arrow (Premium -> DOL)
    xa = cx1(len(before) + 2.5)
    parts.append(f'<line x1="{xa:.1f}" y1="{py1(132450):.1f}" x2="{xa:.1f}" y2="{py1(dol_px) - 8:.1f}" stroke="{RED}" stroke-width="2.2" stroke-dasharray="4,3"/>')
    parts.append(f'<polygon points="{xa:.1f},{py1(dol_px) - 2:.1f} {xa - 5:.1f},{py1(dol_px) - 12:.1f} {xa + 5:.1f},{py1(dol_px) - 12:.1f}" fill="{RED}"/>')
    parts.append(f'<text x="{x0 + 10:.1f}" y="{py1(lh_inv) - 7:.1f}" font-size="9.8" font-weight="800" fill="{GREEN}">{esc(t["inv"])}</text>')
    parts.append(f'<text x="{x1 - 12:.1f}" y="{py1(132700):.1f}" font-size="10.0" font-weight="800" fill="{AMBER}" text-anchor="end">{esc(t["poi"])}</text>')
    parts.append(f'<text x="{x0 + 10:.1f}" y="{py1(131480):.1f}" font-size="10.0" font-weight="800" fill="{RED}">{esc(t["ctx"])}</text>')
    parts.append(f'<text x="{x0 + 10:.1f}" y="{py1(dol_px) + 14:.1f}" font-size="10.2" font-weight="800" fill="{PURPLE}">{esc(t["dol"])}</text>')
    draw_rail_tags(
        parts,
        [
            {"y": py1(lh_inv), "label": "INV 133,060", "fill": GREEN},
            {"y": py1(eq_px), "label": "50% 132,208", "fill": AMBER},
            {"y": py1(dol_px), "label": "DOL 131,355", "fill": PURPLE},
        ],
        x1, y0, y1,
    )

    # ---- Right Panel (After · Full Delivery) ----
    rx0, ry0, rx1, ry1 = 866.0, 114.0, 1568.0, 614.0
    cx2, py2, bw2 = draw_panel_frame(parts, after, rx0, ry0, rx1, ry1, ylo, yhi, is_win=True, date_fmt="hm", right_pad_bars=2.0)
    parts.append(
        f'<rect x="{rx0:.1f}" y="{py2(lh_inv):.1f}" width="{rx1 - rx0:.1f}" height="{py2(eq_px) - py2(lh_inv):.1f}" '
        f'fill="#22c55e" fill-opacity="0.09"/>'
    )
    parts.append(
        f'<rect x="{rx0:.1f}" y="{py2(eq_px):.1f}" width="{rx1 - rx0:.1f}" height="{py2(dol_px) - py2(eq_px):.1f}" '
        f'fill="#ef4444" fill-opacity="0.08"/>'
    )
    parts.append(f'<line x1="{rx0:.1f}" y1="{py2(lh_inv):.1f}" x2="{rx1:.1f}" y2="{py2(lh_inv):.1f}" stroke="{GREEN}" stroke-width="1.4" stroke-dasharray="4,3"/>')
    parts.append(f'<line x1="{rx0:.1f}" y1="{py2(eq_px):.1f}" x2="{rx1:.1f}" y2="{py2(eq_px):.1f}" stroke="{AMBER}" stroke-width="1.35" stroke-dasharray="5,4"/>')
    parts.append(f'<line x1="{rx0:.1f}" y1="{py2(dol_px):.1f}" x2="{rx1:.1f}" y2="{py2(dol_px):.1f}" stroke="{PURPLE}" stroke-width="1.7" stroke-dasharray="6,4"/>')
    i_cut = len(before) - 1
    parts.append(f'<line x1="{cx2(i_cut):.1f}" y1="{ry0:.1f}" x2="{cx2(i_cut):.1f}" y2="{ry1:.1f}" stroke="{AMBER}" stroke-width="1.2" stroke-dasharray="4,3"/>')
    parts.append(f'<text x="{cx2(i_cut) - 5:.1f}" y="{ry0 + 13:.1f}" font-size="9.2" font-weight="800" fill="{AMBER}" text-anchor="end">10:45</text>')
    draw_candles(parts, after, cx2, py2, bw2)
    i_rej = next(i for i, b in enumerate(after) if b[0] >= "2024-01-11 11:15")
    i_hit = next(i for i, b in enumerate(after) if i > i_cut and b[3] <= dol_px)
    parts.append(f'<circle cx="{cx2(i_rej):.1f}" cy="{py2(after[i_rej][2]):.1f}" r="4.5" fill="{RED}" stroke="#ffffff" stroke-width="1.5"/>')
    draw_pill(parts, cx2(i_rej) - 48.0, py2(132830.0), t["rej"], stroke=RED, fill="#fff7f7", font_size=9.5, h=21)
    parts.append(f'<circle cx="{cx2(i_hit):.1f}" cy="{py2(dol_px):.1f}" r="4.8" fill="{PURPLE}" stroke="#ffffff" stroke-width="1.5"/>')
    draw_pill(parts, cx2(i_hit) - 96.0, py2(130970.0), t["hit"], stroke=PURPLE, fill="#f5f3ff", font_size=9.5, h=21)
    draw_rail_tags(
        parts,
        [
            {"y": py2(lh_inv), "label": "INV 133,060", "fill": GREEN},
            {"y": py2(eq_px), "label": "50% 132,208", "fill": AMBER},
            {"y": py2(dol_px), "label": "DOL 131,355", "fill": PURPLE},
        ],
        rx1, ry0, ry1,
    )

    parts.append(f'<line x1="36" y1="654" x2="824" y2="654" stroke="{DIVIDER}" stroke-width="1.25"/>')
    parts.append(f'<line x1="866" y1="654" x2="1644" y2="654" stroke="{DIVIDER}" stroke-width="1.25"/>')
    draw_footer(parts, 36, 824, 672, t["f1"], tone="red")
    draw_footer(parts, 866, 1644, 672, t["f2"], tone="green")
    parts.append("</svg>")
    return "\n".join(parts)


# ============================================================================
# 3 & 4. Playbook 2 (ICT 2022 Model) Real Dual-Panel Charts (1440x1180)
# ============================================================================
ICT22_TEXT = {
    "ict22_01_bull_nq": {
        "pt-br": {
            "title": "ICT 2022 Caso 1 · Compra Unicorn (Sweep + MSS + BB/FVG) · NY AM",
            "sub": "CME NQ/MNQ · 2026-07-21 (ET) · Limite 29,117.00 (Fib 0.528 Discount) · Stop 29,063.25 (53.75 pts) · BE +1R (29,170.75) · +2R (29,224.50)",
            "badge": "+2R GAIN",
            "p1": "1. M15 · Contexto de Sessão, Sweep na Abertura 00:00 e DOL Externo (Pre-NY BSL)",
            "p2": "2. M1 · Sweep SSL → MSS com Deslocamento → Limite Unicorn (BB + FVG) no Discount → +2R",
            "zoom": "Zoom M1 ↓",
            "swp": "① Sweep SSL (00:00 Open)",
            "mss": "② MSS + Deslocamento",
            "uni": "③ Unicorn (BB + FVG · Discount)",
            "eq": "50% EQ MSS (29,120.00)",
            "tp_lbl": "+2R (10:31)",
            "entry": "Entrada 29,117.00",
            "stop": "Stop 29,063.25",
            "be": "BE 29,170.75",
            "target": "Alvo 29,224.50",
            "foot": "Sweep da SSL (10:10) na Killzone NY AM → deslocamento +50 pts com MSS e Unicorn (BB+FVG) → limite no Discount (10:21) entrega +2R às 10:31.",
        },
        "en-us": {
            "title": "ICT 2022 Case 1 · Bullish Unicorn (Sweep + MSS + BB/FVG) · NY AM",
            "sub": "CME NQ/MNQ · 2026-07-21 (ET) · Limit 29,117.00 (Fib 0.528 Discount) · Stop 29,063.25 (53.75 pts) · BE +1R (29,170.75) · +2R (29,224.50)",
            "badge": "+2R WIN",
            "p1": "1. M15 · Session Context, 00:00 Open SSL Sweep & External DOL (Pre-NY BSL)",
            "p2": "2. M1 · SSL Sweep → Displacement MSS → Unicorn (BB + FVG) Discount Limit → +2R",
            "zoom": "M1 Zoom ↓",
            "swp": "① SSL Sweep (00:00 Open)",
            "mss": "② Displacement MSS",
            "uni": "③ Unicorn (BB + FVG · Discount)",
            "eq": "50% MSS EQ (29,120.00)",
            "tp_lbl": "+2R (10:31)",
            "entry": "Entry 29,117.00",
            "stop": "Stop 29,063.25",
            "be": "BE 29,170.75",
            "target": "Target 29,224.50",
            "foot": "NY AM Killzone SSL sweep (10:10) → +50-pt displacement MSS leaving Unicorn (BB+FVG) → Discount limit fill (10:21) delivers +2R at 10:31.",
        },
        "es-latam": {
            "title": "ICT 2022 Caso 1 · Compra Unicorn (Sweep + MSS + BB/FVG) · NY AM",
            "sub": "CME NQ/MNQ · 2026-07-21 (ET) · Límite 29,117.00 (Fib 0.528 Discount) · Stop 29,063.25 (53.75 pts) · BE +1R (29,170.75) · +2R (29,224.50)",
            "badge": "+2R GAIN",
            "p1": "1. M15 · Contexto de Sesión, Sweep en Apertura 00:00 y DOL Externo (Pre-NY BSL)",
            "p2": "2. M1 · Sweep SSL → MSS con Desplazamiento → Límite Unicorn (BB + FVG) en Discount → +2R",
            "zoom": "Zoom M1 ↓",
            "swp": "① Sweep SSL (00:00 Open)",
            "mss": "② MSS + Desplazamiento",
            "uni": "③ Unicorn (BB + FVG · Discount)",
            "eq": "50% EQ MSS (29,120.00)",
            "tp_lbl": "+2R (10:31)",
            "entry": "Entrada 29,117.00",
            "stop": "Stop 29,063.25",
            "be": "BE 29,170.75",
            "target": "Objetivo 29,224.50",
            "foot": "Sweep de SSL (10:10) en Killzone NY AM → desplazamiento +50 pts con MSS y Unicorn (BB+FVG) → límite en Discount (10:21) entrega +2R a las 10:31.",
        },
    },
    "ict22_02_bear_nq": {
        "pt-br": {
            "title": "ICT 2022 Caso 2 · Venda MSS + FVG/Breaker no Premium · NY PM",
            "sub": "CME NQ/MNQ · 2026-11-17 (ET) · Limite 27,040.00 (Fib 0.511 Premium) · Stop 27,084.00 (44.00 pts) · BE +1R (26,996.00) · +2R (26,952.00)",
            "badge": "+2R GAIN",
            "p1": "1. M15 · Fluxo Baixista da Manhã, Sweep na Abertura 13:30 e DOL (Lunch Low)",
            "p2": "2. M1 · Sweep BSL (13:30) → MSS com Deslocamento → Limite FVG no Premium → +2R",
            "zoom": "Zoom M1 ↓",
            "swp": "① Sweep BSL (13:30 Open)",
            "mss": "② MSS + Deslocamento",
            "uni": "③ FVG + BB (Premium)",
            "eq": "50% EQ MSS (27,039.00)",
            "tp_lbl": "+2R (13:47)",
            "entry": "Entrada 27,040.00",
            "stop": "Stop 27,084.00",
            "be": "BE 26,996.00",
            "target": "Alvo 26,952.00",
            "foot": "Sweep na abertura NY PM (13:30) → deslocamento −52.5 pts fechando abaixo do swing (13:35) com FVG/BB → limite no Premium (13:37) entrega +2R às 13:47.",
        },
        "en-us": {
            "title": "ICT 2022 Case 2 · Bearish MSS + FVG/Breaker in Premium · NY PM",
            "sub": "CME NQ/MNQ · 2026-11-17 (ET) · Limit 27,040.00 (Fib 0.511 Premium) · Stop 27,084.00 (44.00 pts) · BE +1R (26,996.00) · +2R (26,952.00)",
            "badge": "+2R WIN",
            "p1": "1. M15 · Bearish Morning Flow, 13:30 Open Sweep & External DOL (Lunch Low)",
            "p2": "2. M1 · BSL Sweep (13:30) → Displacement MSS → Premium FVG Limit → +2R",
            "zoom": "M1 Zoom ↓",
            "swp": "① BSL Sweep (13:30 Open)",
            "mss": "② Displacement MSS",
            "uni": "③ FVG + BB (Premium)",
            "eq": "50% MSS EQ (27,039.00)",
            "tp_lbl": "+2R (13:47)",
            "entry": "Entry 27,040.00",
            "stop": "Stop 27,084.00",
            "be": "BE 26,996.00",
            "target": "Target 26,952.00",
            "foot": "NY PM open sweep (13:30) → −52.5-pt displacement MSS (13:35) leaving FVG/BB → Premium limit fill (13:37) delivers +2R at 13:47.",
        },
        "es-latam": {
            "title": "ICT 2022 Caso 2 · Venta MSS + FVG/Breaker en Premium · NY PM",
            "sub": "CME NQ/MNQ · 2026-11-17 (ET) · Límite 27,040.00 (Fib 0.511 Premium) · Stop 27,084.00 (44.00 pts) · BE +1R (26,996.00) · +2R (26,952.00)",
            "badge": "+2R GAIN",
            "p1": "1. M15 · Flujo Bajista de la Mañana, Sweep en Apertura 13:30 y DOL (Lunch Low)",
            "p2": "2. M1 · Sweep BSL (13:30) → MSS con Desplazamiento → Límite FVG en Premium → +2R",
            "zoom": "Zoom M1 ↓",
            "swp": "① Sweep BSL (13:30 Open)",
            "mss": "② MSS + Desplazamiento",
            "uni": "③ FVG + BB (Premium)",
            "eq": "50% EQ MSS (27,039.00)",
            "tp_lbl": "+2R (13:47)",
            "entry": "Entrada 27,040.00",
            "stop": "Stop 27,084.00",
            "be": "BE 26,996.00",
            "target": "Objetivo 26,952.00",
            "foot": "Sweep en apertura NY PM (13:30) → desplazamiento −52.5 pts con MSS (13:35) dejando FVG/BB → límite en Premium (13:37) entrega +2R a las 13:47.",
        },
    },
}


def render_ict22(bars: dict, case_id: str, loc: str) -> str:
    t = ICT22_TEXT[case_id][loc]
    is_bull = case_id == "ict22_01_bull_nq"
    if is_bull:
        m15 = bars["pb2"]["pb2_06_bpr"]["m15"]
        m1 = [b for b in bars["pb2"]["pb2_06_bpr"]["m1"] if "09:56" <= b[0][11:16] <= "10:36"]
        dol_px = 29246.25
        open00 = 29073.0
        swp_ts, swp_px = "10:10", 29064.25
        mss_sw_ts, mss_lvl, mss_brk_ts = "10:14", 29137.25, "10:18"
        bb_ts, bb_lo, bb_hi = "10:14", 29117.0, 29137.25
        fvg_ts, fvg_lo, fvg_hi = "10:18", 29105.25, 29147.0
        eq_px = 29120.0
        entry, stop, be_px, tp_px = 29117.0, 29063.25, 29170.75, 29224.5
        fill_ts, tp_ts = "10:21", "10:31"
    else:
        m15 = bars["pb2"]["pb2_09_pm_be"]["m15"]
        m1 = [b for b in bars["pb2"]["pb2_09_pm_be"]["m1"] if "13:20" <= b[0][11:16] <= "13:52"]
        dol_px = 26793.0
        open00 = None
        swp_ts, swp_px = "13:30", 27083.0
        mss_sw_ts, mss_lvl, mss_brk_ts = "13:33", 27050.0, "13:35"
        bb_ts, bb_lo, bb_hi = "13:33", 27050.0, 27078.0
        fvg_ts, fvg_lo, fvg_hi = "13:35", 27032.75, 27055.75
        eq_px = 27039.0
        entry, stop, be_px, tp_px = 27040.0, 27084.0, 26996.0, 26952.0
        fill_ts, tp_ts = "13:37", "13:47"

    parts = svg_header(1440, 1180, t["title"], t["sub"], badge=(t["badge"], GREEN, "#edfbf3"))
    px0, px1 = 36.0, 1280.0

    # ---- Panel 1: M15 Context ----
    parts.append(f'<text x="36" y="96" font-size="13.5" font-weight="800" fill="{INK}">{esc(t["p1"])}</text>')
    m15_y0, m15_y1 = 112.0, 464.0
    p15_vals = [b[2] for b in m15] + [b[3] for b in m15] + [dol_px]
    lo15, hi15 = min(p15_vals), max(p15_vals)
    sp15 = max(hi15 - lo15, 40.0)
    y15_lo, y15_hi = lo15 - sp15 * 0.10, hi15 + sp15 * 0.12
    cx15, py15, bw15 = draw_panel_frame(parts, m15, px0, m15_y0, px1, m15_y1, y15_lo, y15_hi, is_win=False, date_fmt="dhm", right_pad_bars=2.0)
    parts.append(f'<line x1="{px0:.1f}" y1="{py15(dol_px):.1f}" x2="{px1:.1f}" y2="{py15(dol_px):.1f}" stroke="{PURPLE}" stroke-width="1.6" stroke-dasharray="6,4"/>')
    if open00 is not None:
        parts.append(f'<line x1="{px0:.1f}" y1="{py15(open00):.1f}" x2="{px1:.1f}" y2="{py15(open00):.1f}" stroke="{AMBER}" stroke-width="1.2" stroke-dasharray="4,3"/>')
    draw_candles(parts, m15, cx15, py15, bw15)
    # Orange zoom box matching M1 span
    m1_start, m1_end = m1[0][0][:16], m1[-1][0][:16]
    z_idxs = [i for i, b in enumerate(m15) if m1_start[:13] <= b[0][:13] and b[0][:16] >= m1_start[:14] + "00" and b[0][:16] <= m1_end]
    if not z_idxs:
        z_idxs = [len(m15) - 6, len(m15) - 2]
    zi0, zi1 = max(0, min(z_idxs) - 1), min(len(m15) - 1, max(z_idxs))
    zhi = max(b[2] for b in m15[zi0 : zi1 + 1])
    zlo = min(b[3] for b in m15[zi0 : zi1 + 1])
    zx0, zx1 = cx15(zi0) - bw15 / 2 - 5, cx15(zi1) + bw15 / 2 + 5
    zy0, zy1 = py15(zhi) - 7, py15(zlo) + 7
    parts.append(f'<rect x="{zx0:.1f}" y="{zy0:.1f}" width="{zx1 - zx0:.1f}" height="{zy1 - zy0:.1f}" rx="5" fill="{ORANGE}" fill-opacity="0.06" stroke="{ORANGE}" stroke-width="1.6" stroke-dasharray="5,3"/>')
    draw_pill(parts, (zx0 + zx1) / 2.0, zy1 + 15.0, t["zoom"], stroke=ORANGE, fill="#fff7ed", font_size=9.5, h=19)
    r15 = [{"y": py15(dol_px), "label": f"DOL {dol_px:,.2f}", "fill": PURPLE}]
    if open00 is not None:
        r15.append({"y": py15(open00), "label": f"00:00 {open00:,.2f}", "fill": AMBER})
    draw_rail_tags(parts, r15, px1, m15_y0, m15_y1)

    # ---- Panel 2: M1 ICT 2022 Execution ----
    parts.append(f'<text x="36" y="514" font-size="13.5" font-weight="800" fill="{INK}">{esc(t["p2"])}</text>')
    m1_y0, m1_y1 = 530.0, 1068.0
    p1_vals = [b[2] for b in m1] + [b[3] for b in m1] + [entry, stop, tp_px]
    lo1, hi1 = min(p1_vals), max(p1_vals)
    sp1 = max(hi1 - lo1, 35.0)
    y1_lo, y1_hi = lo1 - sp1 * 0.13, hi1 + sp1 * 0.13
    cx1, py1, bw1 = draw_panel_frame(parts, m1, px0, m1_y0, px1, m1_y1, y1_lo, y1_hi, is_win=False, date_fmt="hm", right_pad_bars=2.5)

    def idx_of(hm: str) -> int:
        return next(i for i, b in enumerate(m1) if b[0][11:16] == hm)

    i_swp = idx_of(swp_ts)
    i_mss_sw = idx_of(mss_sw_ts)
    i_mss_brk = idx_of(mss_brk_ts)
    i_bb = idx_of(bb_ts)
    i_fvg = idx_of(fvg_ts)
    i_fill = idx_of(fill_ts)
    i_tp = idx_of(tp_ts)

    # 1. Breaker Block box (amber) + FVG box (cyan) -> Unicorn overlap
    parts.append(
        f'<rect x="{cx1(i_bb) - bw1 / 2:.1f}" y="{py1(bb_hi):.1f}" width="{cx1(i_fill + 1.5) - (cx1(i_bb) - bw1 / 2):.1f}" '
        f'height="{max(6.0, py1(bb_lo) - py1(bb_hi)):.1f}" fill="#f59e0b" fill-opacity="0.16" stroke="{AMBER}" stroke-width="1.1" stroke-dasharray="4,3"/>'
    )
    parts.append(
        f'<rect x="{cx1(i_fvg) - bw1 / 2:.1f}" y="{py1(fvg_hi):.1f}" width="{cx1(i_fill + 2.0) - (cx1(i_fvg) - bw1 / 2):.1f}" '
        f'height="{max(6.0, py1(fvg_lo) - py1(fvg_hi)):.1f}" fill="#06b6d4" fill-opacity="0.22" stroke="{TEAL}" stroke-width="1.2"/>'
    )
    # 50% MSS Equilibrium line
    parts.append(f'<line x1="{cx1(i_swp):.1f}" y1="{py1(eq_px):.1f}" x2="{cx1(i_fill + 2.0):.1f}" y2="{py1(eq_px):.1f}" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="3,3"/>')
    parts.append(f'<text x="{cx1(i_swp) + 4:.1f}" y="{py1(eq_px) - 5:.1f}" font-size="9.0" font-weight="700" fill="{MUTED}">{esc(t["eq"])}</text>')

    # 2. RR Position Box from fill to tp
    rx_s, rx_e = cx1(i_fill), cx1(min(len(m1) - 1, i_tp + 1.5))
    ye, ys, yt, yb = py1(entry), py1(stop), py1(tp_px), py1(be_px)
    parts.append(f'<rect x="{rx_s:.1f}" y="{min(ye, ys):.1f}" width="{rx_e - rx_s:.1f}" height="{abs(ys - ye):.1f}" fill="#ef4444" fill-opacity="0.13"/>')
    parts.append(f'<rect x="{rx_s:.1f}" y="{min(ye, yt):.1f}" width="{rx_e - rx_s:.1f}" height="{abs(yt - ye):.1f}" fill="#22c55e" fill-opacity="0.13"/>')
    parts.append(f'<line x1="{rx_s:.1f}" y1="{ye:.1f}" x2="{px1:.1f}" y2="{ye:.1f}" stroke="{INK}" stroke-width="1.35"/>')
    parts.append(f'<line x1="{rx_s:.1f}" y1="{ys:.1f}" x2="{px1:.1f}" y2="{ys:.1f}" stroke="{RED}" stroke-width="1.35" stroke-dasharray="4,3"/>')
    parts.append(f'<line x1="{rx_s:.1f}" y1="{yb:.1f}" x2="{px1:.1f}" y2="{yb:.1f}" stroke="{AMBER}" stroke-width="1.2" stroke-dasharray="3,3"/>')
    parts.append(f'<line x1="{rx_s:.1f}" y1="{yt:.1f}" x2="{px1:.1f}" y2="{yt:.1f}" stroke="{GREEN}" stroke-width="1.45" stroke-dasharray="4,3"/>')

    # 3. Candles on top
    draw_candles(parts, m1, cx1, py1, bw1)

    # 4. Structural annotations (Sweep, MSS, Unicorn, Fill, +2R)
    if open00 is not None:
        parts.append(f'<line x1="{px0:.1f}" y1="{py1(open00):.1f}" x2="{cx1(i_swp + 2):.1f}" y2="{py1(open00):.1f}" stroke="{PURPLE}" stroke-width="1.3" stroke-dasharray="5,4"/>')
    else:
        # 13:27 high swept at 13:30
        i_prev_h = idx_of("13:27")
        parts.append(f'<line x1="{cx1(i_prev_h):.1f}" y1="{py1(27077.5):.1f}" x2="{cx1(i_swp + 1):.1f}" y2="{py1(27077.5):.1f}" stroke="{PURPLE}" stroke-width="1.3" stroke-dasharray="5,4"/>')

    # Sweep marker
    sy_off = 22.0 if is_bull else -22.0
    parts.append(f'<circle cx="{cx1(i_swp):.1f}" cy="{py1(swp_px):.1f}" r="4.5" fill="{PURPLE}" stroke="#ffffff" stroke-width="1.5"/>')
    draw_pill(parts, cx1(i_swp), py1(swp_px) + sy_off, t["swp"], stroke=PURPLE, fill="#f5f3ff", font_size=9.5, h=20)

    # MSS line
    mss_col = GREEN if is_bull else RED
    parts.append(f'<line x1="{cx1(i_mss_sw):.1f}" y1="{py1(mss_lvl):.1f}" x2="{cx1(i_mss_brk + 0.8):.1f}" y2="{py1(mss_lvl):.1f}" stroke="{mss_col}" stroke-width="1.6" stroke-dasharray="5,3"/>')
    if is_bull:
        parts.append(f'<text x="{cx1(i_mss_sw) - 2:.1f}" y="{py1(mss_lvl) - 8:.1f}" font-size="9.8" font-weight="800" fill="{mss_col}" text-anchor="start">{esc(t["mss"])}</text>')
    else:
        parts.append(f'<text x="{cx1(i_mss_sw) + 2:.1f}" y="{py1(mss_lvl) + 14:.1f}" font-size="9.8" font-weight="800" fill="{mss_col}" text-anchor="end">{esc(t["mss"])}</text>')

    # Unicorn label
    uni_y = py1(fvg_hi) - 34.0 if is_bull else py1(fvg_lo) + 22.0
    draw_pill(parts, cx1(i_fvg) + (8.0 if is_bull else -24.0), uni_y, t["uni"], stroke=TEAL, fill="#ecfeff", font_size=9.4, h=20)

    # Fill & +2R dots
    parts.append(f'<circle cx="{cx1(i_fill):.1f}" cy="{ye:.1f}" r="4.8" fill="{INK}" stroke="#ffffff" stroke-width="1.5"/>')
    parts.append(f'<circle cx="{cx1(i_tp):.1f}" cy="{yt:.1f}" r="5.0" fill="{GREEN}" stroke="#ffffff" stroke-width="1.5"/>')
    draw_pill(parts, cx1(i_tp), yt + (-20.0 if is_bull else 20.0), t["tp_lbl"], stroke=GREEN, fill="#edfbf3", font_size=9.8, h=21)

    draw_rail_tags(
        parts,
        [
            {"y": ye, "label": t["entry"], "fill": INK},
            {"y": ys, "label": t["stop"], "fill": RED},
            {"y": yb, "label": t["be"], "fill": AMBER},
            {"y": yt, "label": t["target"], "fill": GREEN},
        ],
        px1, m1_y0, m1_y1,
    )

    parts.append(f'<line x1="36" y1="1102" x2="1404" y2="1102" stroke="{DIVIDER}" stroke-width="1.25"/>')
    draw_footer(parts, 36, 1404, 1118, t["foot"], tone="green")
    parts.append("</svg>")
    return "\n".join(parts)


def rasterize_one(svg_path: Path, png_path: Path, w: int, h: int) -> None:
    html_path = svg_path.with_suffix(".html")
    html_path.write_text(
        f'<!DOCTYPE html><html><head><meta charset="utf-8">'
        f'<style>*{{margin:0;padding:0;}}html,body{{width:{w}px;height:{h}px;overflow:hidden;background:#fffdee;}}</style>'
        f'</head><body>{svg_path.read_text(encoding="utf-8")}</body></html>',
        encoding="utf-8",
    )
    png_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_profile = tempfile.mkdtemp(prefix="agy_chrome_")
    try:
        res = subprocess.run(
            [
                CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--no-first-run", "--no-default-browser-check",
                f"--user-data-dir={tmp_profile}",
                "--force-device-scale-factor=1", f"--window-size={w},{h}",
                f"--screenshot={png_path}", html_path.as_uri(),
            ],
            capture_output=True, text=True, check=False, timeout=30,
        )
        if res.returncode != 0 or not png_path.exists():
            raise RuntimeError(f"Chrome failed for {png_path}: {res.stderr}")
    finally:
        shutil.rmtree(tmp_profile, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", type=Path, required=True)
    ap.add_argument("--skip-chrome", action="store_true")
    args = ap.parse_args()

    bars = json.loads(args.bars.read_text(encoding="utf-8"))
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)

    jobs: list[tuple[Path, Path, int, int]] = []
    for loc, out_dir in LOCALE_DIRS.items():
        for name, svg_txt, w, h, subdir in [
            ("g40_contexto_real_nq", render_g40(bars, loc), 1680, 740, ""),
            ("g41_contexto_real_win", render_g41(bars, loc), 1680, 740, ""),
            ("ict22_01_bull_nq", render_ict22(bars, "ict22_01_bull_nq", loc), 1440, 1180, "mnq"),
            ("ict22_02_bear_nq", render_ict22(bars, "ict22_02_bear_nq", loc), 1440, 1180, "mnq"),
        ]:
            sp = SCRATCH_DIR / f"{loc}__{name}.svg"
            sp.write_text(svg_txt, encoding="utf-8")
            dp = (out_dir / subdir / f"{name}.png") if subdir else (out_dir / f"{name}.png")
            jobs.append((sp, dp, w, h))

    print(f"Generated {len(jobs)} walkthrough SVGs cleanly in {SCRATCH_DIR}")
    if args.skip_chrome:
        return 0

    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(rasterize_one, s, d, w, h) for s, d, w, h in jobs]
        for f in as_completed(futs):
            f.result()
    print(f"Rasterized all {len(jobs)} walkthrough PNGs cleanly!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
