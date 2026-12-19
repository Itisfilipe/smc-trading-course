#!/usr/bin/env python3
"""Shared SVG rendering engine & programmatic SMC structure validator for handbook schematics.

Enforces everywhere:
  - Continuous, realistic OHLC candles (#37f09c bull, #1a1c26 bear, #000000 wicks) on #fffdee canvas.
  - Strict 3-candle fractal pivots with ZERO shared candles between consecutive swings.
  - Minimum 3 (target 4-5) isolated pullback candles with opposite-color candles for every structural leg.
  - Strict body-close validation for BOS (and LTF CHoCH), plus strict 3-candle FVG gap checks.
  - Canonical red/green Fibonacci (0-0.5 red, 0.5-1.0 green with 0.62, 0.705, 0.79, 1 ticks).
"""
from __future__ import annotations

import html
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable, Sequence

ROOT = Path(__file__).resolve().parent.parent
LOCALE_DIRS = {
    "pt-br": ROOT / "assets/img",
    "en-us": ROOT / "assets/img/en-us",
    "es-latam": ROOT / "assets/img/es-latam",
}

# Canonical palette (matches real-chart engine & handbook theme)
BG = "#fffdee"
GRID = "#ece7d5"
BULL = "#37f09c"
BEAR = "#1a1c26"
WICK = "#000000"
INK = "#171a21"
MUTED = "#57606a"
DIVIDER = "#1e293b"

GREEN = "#15803d"
GREEN_SOFT = "#22c55e"
RED = "#c62828"
RED_BRIGHT = "#dc2626"
PURPLE = "#6d28d9"
BLUE = "#1d4ed8"
TEAL = "#00838f"
ORANGE = "#c2410c"
AMBER = "#b45309"

# Standard candle tuple: (open, high, low, close)
Candle = tuple[float, float, float, float]


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


# ============================================================================
# Deterministic realistic continuous-OHLC builder
# ============================================================================
class SeriesBuilder:
    """Build realistic continuous OHLC candle sequences with exact swing highs/lows."""

    def __init__(self, start_price: float):
        self.candles: list[Candle] = []
        self.last_close = float(start_price)

    @property
    def n(self) -> int:
        return len(self.candles)

    def bar(
        self,
        close: float,
        *,
        open_p: float | None = None,
        hi_pad: float = 1.2,
        lo_pad: float = 1.2,
        hi: float | None = None,
        lo: float | None = None,
    ) -> int:
        o = self.last_close if open_p is None else float(open_p)
        c = float(close)
        top = max(o, c)
        bot = min(o, c)
        h = top + hi_pad if hi is None else max(float(hi), top)
        l = bot - lo_pad if lo is None else min(float(lo), bot)
        self.candles.append((o, h, l, c))
        self.last_close = c
        return len(self.candles) - 1

    def raw(self, o: float, h: float, l: float, c: float) -> int:
        assert l <= min(o, c) + 1e-9 and h >= max(o, c) - 1e-9, f"Bad OHLC {(o, h, l, c)}"
        self.candles.append((float(o), float(h), float(l), float(c)))
        self.last_close = float(c)
        return len(self.candles) - 1

    def leg(
        self,
        target_close: float,
        n_bars: int,
        *,
        weights: Sequence[float] | None = None,
        hi_pad: float = 1.2,
        lo_pad: float = 1.2,
        end_hi: float | None = None,
        end_lo: float | None = None,
        jitter_wick: bool = True,
    ) -> list[int]:
        """Append `n_bars` same-direction candles moving smoothly to `target_close`.

        All `n_bars` candles move strictly in the target direction so pullbacks have
        unmistakable opposite-color candles and clean monotonic progression.
        """
        assert n_bars >= 1
        start = self.last_close
        delta = float(target_close) - start
        if weights is None:
            # Slightly varied body sizes for organic look (never uniform rectangles)
            presets = {
                1: [1.0],
                2: [0.46, 0.54],
                3: [0.30, 0.42, 0.28],
                4: [0.22, 0.30, 0.27, 0.21],
                5: [0.18, 0.24, 0.22, 0.20, 0.16],
                6: [0.15, 0.20, 0.18, 0.17, 0.16, 0.14],
            }
            w = presets.get(n_bars, [1.0 / n_bars] * n_bars)
        else:
            assert len(weights) == n_bars
            tot = sum(weights)
            w = [x / tot for x in weights]

        idxs: list[int] = []
        acc = start
        for k, wk in enumerate(w):
            acc += delta * wk
            is_last = k == n_bars - 1
            c = float(target_close) if is_last else acc
            hp = hi_pad * (1.15 if (jitter_wick and k % 2 == 0) else 0.85)
            lp = lo_pad * (0.85 if (jitter_wick and k % 2 == 0) else 1.15)
            idx = self.bar(
                c,
                hi_pad=hp,
                lo_pad=lp,
                hi=end_hi if is_last else None,
                lo=end_lo if is_last else None,
            )
            idxs.append(idx)
        return idxs

    def build(self) -> list[Candle]:
        return list(self.candles)


# ============================================================================
# Programmatic SMC Structure Validator
# ============================================================================
def validate_ohlc(candles: Sequence[Candle], name: str) -> None:
    for i, (o, h, l, c) in enumerate(candles):
        if l > min(o, c) + 1e-6 or h < max(o, c) - 1e-6:
            raise AssertionError(f"[{name}] bar {i} invalid OHLC: {(o, h, l, c)}")


def validate_swings(
    candles: Sequence[Candle],
    swings: Sequence[tuple[int, str]],
    *,
    name: str,
    min_gap: int = 3,
    min_opp_candles: int = 3,
    check_isolation: bool = True,
) -> None:
    """Assert every swing is a valid 3-bar fractal and consecutive swings are strictly isolated.

    swings: list of (bar_index, 'H' or 'L') in chronological order.
    - 'H': high[i] > high[i-1] and high[i] > high[i+1]
    - 'L': low[i] < low[i-1] and low[i] < low[i+1]
    - Consecutive swings: i_next - i_prev >= min_gap (default 3 => disjoint 3-bar windows!)
    - Opposite-color pullback count: between i_prev+1..i_next (inclusive), at least min_opp_candles
      candles of the travel direction (bear for H->L, bull for L->H).
    """
    validate_ohlc(candles, name)
    n = len(candles)
    for idx, kind in swings:
        if not (1 <= idx <= n - 2):
            raise AssertionError(f"[{name}] swing {kind}@{idx} cannot form 3-bar fractal (n={n})")
        if kind == "H":
            if not (candles[idx][1] > candles[idx - 1][1] and candles[idx][1] > candles[idx + 1][1]):
                raise AssertionError(
                    f"[{name}] swing H@{idx} not strict 3-bar high: "
                    f"{candles[idx-1][1]:.2f}, {candles[idx][1]:.2f}, {candles[idx+1][1]:.2f}"
                )
        elif kind == "L":
            if not (candles[idx][2] < candles[idx - 1][2] and candles[idx][2] < candles[idx + 1][2]):
                raise AssertionError(
                    f"[{name}] swing L@{idx} not strict 3-bar low: "
                    f"{candles[idx-1][2]:.2f}, {candles[idx][2]:.2f}, {candles[idx+1][2]:.2f}"
                )
        else:
            raise AssertionError(f"[{name}] unknown swing kind {kind}")

    if not check_isolation:
        return

    for (i1, k1), (i2, k2) in zip(swings, swings[1:]):
        if i2 - i1 < min_gap:
            raise AssertionError(
                f"[{name}] swings {k1}@{i1} -> {k2}@{i2} share candles or too close "
                f"(gap={i2 - i1} < {min_gap})"
            )
        if k1 != k2:
            # Count travel candles strictly after i1 up to i2 inclusive
            travel = candles[i1 + 1 : i2 + 1]
            if k1 == "H" and k2 == "L":
                opp = sum(1 for o, _, _, c in travel if c < o)
            else:
                opp = sum(1 for o, _, _, c in travel if c > o)
            if opp < min_opp_candles:
                raise AssertionError(
                    f"[{name}] pullback {k1}@{i1} -> {k2}@{i2} has only {opp} opposite-color bars "
                    f"(min {min_opp_candles})"
                )


def validate_break(
    candles: Sequence[Candle],
    level_idx: int,
    break_idx: int,
    direction: str,
    *,
    name: str,
    require_body: bool = True,
    label: str = "BOS",
) -> None:
    """Assert BOS / CHoCH breaks the exact swing extreme with body close (or wick if allowed)."""
    assert break_idx > level_idx, f"[{name}] {label} break_idx {break_idx} <= level_idx {level_idx}"
    if direction == "bull":
        lvl = candles[level_idx][1]
        val = candles[break_idx][3] if require_body else candles[break_idx][1]
        if not (val > lvl):
            raise AssertionError(
                f"[{name}] bullish {label} at bar {break_idx} fails: {val:.2f} <= level {lvl:.2f} (@{level_idx})"
            )
    elif direction == "bear":
        lvl = candles[level_idx][2]
        val = candles[break_idx][3] if require_body else candles[break_idx][2]
        if not (val < lvl):
            raise AssertionError(
                f"[{name}] bearish {label} at bar {break_idx} fails: {val:.2f} >= level {lvl:.2f} (@{level_idx})"
            )
    else:
        raise AssertionError(f"[{name}] unknown direction {direction}")


def validate_fvg(
    candles: Sequence[Candle],
    i2: int,
    direction: str,
    *,
    name: str,
) -> tuple[float, float]:
    """Verify strict 3-candle FVG centered at i2 (between i2-1 and i2+1) and return (bot, top)."""
    if direction == "bull":
        bot = candles[i2 - 1][1]
        top = candles[i2 + 1][2]
        if not (top > bot):
            raise AssertionError(f"[{name}] bull FVG@{i2} invalid: low[{i2+1}]={top:.2f} <= high[{i2-1}]={bot:.2f}")
        return bot, top
    elif direction == "bear":
        top = candles[i2 - 1][2]
        bot = candles[i2 + 1][1]
        if not (top > bot):
            raise AssertionError(f"[{name}] bear FVG@{i2} invalid: low[{i2-1}]={top:.2f} <= high[{i2+1}]={bot:.2f}")
        return bot, top
    raise AssertionError(direction)


# ============================================================================
# Shared SVG Canvas & Drawing Primitives
# ============================================================================
class Panel:
    """Coordinate system for a chart panel (single-panel or side-by-side)."""

    def __init__(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        n_bars: int,
        p_min: float = 0.0,
        p_max: float = 100.0,
        *,
        pad_left: float = 18.0,
        pad_right: float = 18.0,
        bw: float | None = None,
    ):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.n_bars = n_bars
        self.p_min = p_min
        self.p_max = p_max
        usable_w = (x2 - x1) - pad_left - pad_right
        self.dx = usable_w / max(n_bars - 1, 1) if n_bars > 1 else usable_w
        self.x_start = x1 + pad_left
        # Auto-size candle body cleanly (~54% of bar spacing, clamped to crisp range)
        self.bw = bw if bw is not None else max(7.5, min(18.0, self.dx * 0.56))

    def cx(self, i: float) -> float:
        return self.x_start + i * self.dx

    def py(self, price: float) -> float:
        frac = (price - self.p_min) / (self.p_max - self.p_min)
        return self.y2 - frac * (self.y2 - self.y1)


class SVGDoc:
    """Clean SVG document builder matching the exact handbook visual identity."""

    def __init__(self, width: int, height: int, title: str, subtitle: str):
        self.w = width
        self.h = height
        self.parts: list[str] = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
            "<style>",
            '  text { font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; }',
            f"  .title {{ font-size: 20px; font-weight: 800; fill: {INK}; }}",
            f"  .sub {{ font-size: 13.5px; fill: {MUTED}; }}",
            f"  .ptitle {{ font-size: 14.5px; font-weight: 800; fill: {INK}; }}",
            f"  .lbl {{ font-size: 11.5px; font-weight: 700; fill: {INK}; }}",
            f"  .lbl-sm {{ font-size: 10.5px; font-weight: 700; }}",
            "  .badge-txt { font-size: 11px; font-weight: 800; fill: #ffffff; text-anchor: middle; dominant-baseline: central; }",
            "  .foot { font-size: 12.5px; fill: #1f2328; font-weight: 500; }",
            "</style>",
            f'<rect width="{width}" height="{height}" fill="{BG}"/>',
            f'<text x="36" y="40" class="title">{esc(title)}</text>',
            f'<text x="36" y="62" class="sub">{esc(subtitle)}</text>',
        ]

    def add(self, s: str) -> None:
        self.parts.append(s)

    def panel_header(self, x: float, y: float, text: str) -> None:
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" class="ptitle">{esc(text)}</text>')

    def grid(self, panel: Panel, n_lines: int = 5) -> None:
        for k in range(n_lines):
            y = panel.y1 + k * (panel.y2 - panel.y1) / max(n_lines - 1, 1)
            self.add(f'<line x1="{panel.x1:.1f}" y1="{y:.1f}" x2="{panel.x2:.1f}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')

    def baseline(self, x1: float, x2: float, y: float) -> None:
        self.add(f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{DIVIDER}" stroke-width="1.3"/>')

    def candles(self, panel: Panel, candles: Sequence[Candle], *, wick_w: float = 1.35, stroke_w: float = 1.15) -> None:
        bw = panel.bw
        for i, (o, h, l, c) in enumerate(candles):
            x = panel.cx(i)
            fill = BULL if c >= o else BEAR
            top = panel.py(max(o, c))
            bot = panel.py(min(o, c))
            self.add(
                f'<line x1="{x:.1f}" y1="{panel.py(h):.1f}" x2="{x:.1f}" y2="{panel.py(l):.1f}" '
                f'stroke="{WICK}" stroke-width="{wick_w}"/>'
            )
            self.add(
                f'<rect x="{x - bw / 2:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{max(bot - top, 2.2):.1f}" '
                f'rx="1.2" fill="{fill}" stroke="{WICK}" stroke-width="{stroke_w}"/>'
            )

    def zone(
        self,
        x1: float,
        y_top: float,
        x2: float,
        y_bot: float,
        *,
        fill: str = "#c5beab",
        fill_opacity: float = 0.40,
        stroke: str = "#7a7566",
        stroke_w: float = 1.0,
        dash: str = "",
        midline: bool = True,
        mid_stroke: str | None = None,
    ) -> None:
        h = max(y_bot - y_top, 1.0)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<rect x="{x1:.1f}" y="{y_top:.1f}" width="{x2 - x1:.1f}" height="{h:.1f}" '
            f'fill="{fill}" fill-opacity="{fill_opacity}" stroke="{stroke}" stroke-width="{stroke_w}"{d}/>'
        )
        if midline:
            ym = (y_top + y_bot) / 2.0
            ms = mid_stroke or stroke
            self.add(
                f'<line x1="{x1:.1f}" y1="{ym:.1f}" x2="{x2:.1f}" y2="{ym:.1f}" '
                f'stroke="{ms}" stroke-width="0.95" stroke-opacity="0.85"/>'
            )

    def ob_box(
        self,
        panel: Panel,
        i_start: float,
        i_end: float,
        p_bot: float,
        p_top: float,
        *,
        dashed: bool = False,
        fill: str = "#c5beab",
        stroke: str = "#7c7767",
        fill_opacity: float = 0.42,
        midline: bool = True,
    ) -> None:
        x1 = panel.cx(i_start) - panel.bw * 0.55
        x2 = panel.cx(i_end) + panel.bw * 0.55
        self.zone(
            x1,
            panel.py(p_top),
            x2,
            panel.py(p_bot),
            fill=fill,
            fill_opacity=fill_opacity,
            stroke=stroke,
            stroke_w=1.05,
            dash="4,3" if dashed else "",
            midline=midline,
        )

    def fvg_box(
        self,
        panel: Panel,
        i_start: float,
        i_end: float,
        p_bot: float,
        p_top: float,
        *,
        dashed: bool = False,
        fill_opacity: float = 0.24,
        midline: bool = True,
    ) -> None:
        x1 = panel.cx(i_start) - panel.bw * 0.45
        x2 = panel.cx(i_end) + panel.bw * 0.55
        self.zone(
            x1,
            panel.py(p_top),
            x2,
            panel.py(p_bot),
            fill="#06b6d4",
            fill_opacity=fill_opacity,
            stroke="#0891b2",
            stroke_w=1.05,
            dash="4,3" if dashed else "",
            midline=midline,
        )

    def hline(
        self,
        x1: float,
        x2: float,
        y: float,
        *,
        color: str = GREEN,
        sw: float = 1.5,
        dash: str = "5,4",
        opacity: float = 1.0,
    ) -> None:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        op = f' stroke-opacity="{opacity}"' if opacity < 1.0 else ""
        self.add(f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="{sw}"{d}{op}/>')

    def struct_line(
        self,
        panel: Panel,
        i1: float,
        i2: float,
        price: float,
        label: str,
        *,
        color: str = GREEN,
        above: bool = True,
        dash: str = "5,4",
        label_x_frac: float = 0.5,
        dy: float = 0.0,
        font_size: float = 10.8,
    ) -> None:
        x1 = panel.cx(i1)
        x2 = panel.cx(i2)
        y = panel.py(price)
        self.hline(x1, x2, y, color=color, sw=1.55, dash=dash)
        if label:
            lx = x1 + (x2 - x1) * label_x_frac
            ly = (y - 6.5) if above else (y + 13.5)
            ly += dy
            self.add(
                f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="{font_size}" font-weight="800" '
                f'fill="{color}" text-anchor="middle">{esc(label)}</text>'
            )

    def text(
        self,
        x: float,
        y: float,
        txt: str,
        *,
        color: str = INK,
        size: float = 11.0,
        weight: int = 700,
        anchor: str = "start",
    ) -> None:
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{esc(txt)}</text>'
        )

    def badge(self, x: float, y: float, label: str, bg: str = PURPLE, r: float = 10.5) -> None:
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{bg}" stroke="#ffffff" stroke-width="1.3"/>')
        self.add(f'<text x="{x:.1f}" y="{y + 0.3:.1f}" class="badge-txt">{esc(label)}</text>')

    def pill(
        self,
        cx: float,
        cy: float,
        txt: str,
        *,
        stroke: str = RED,
        fill: str = "#fff7f7",
        text_color: str | None = None,
        pad_x: float = 11.0,
        h: float = 24.0,
        font_size: float = 11.0,
        min_w: float = 0.0,
        solid: bool = False,
        rx: float = 6.0,
    ) -> tuple[float, float, float, float]:
        """Draw a crisp rounded callout pill centered at (cx, cy). Returns (x1, y1, x2, y2)."""
        est_w = max(min_w, len(txt) * font_size * 0.58 + pad_x * 2)
        x1 = cx - est_w / 2.0
        y1 = cy - h / 2.0
        if solid:
            self.add(f'<rect x="{x1:.1f}" y="{y1:.1f}" width="{est_w:.1f}" height="{h:.1f}" rx="{rx}" fill="{stroke}"/>')
            tc = text_color or "#ffffff"
        else:
            self.add(
                f'<rect x="{x1:.1f}" y="{y1:.1f}" width="{est_w:.1f}" height="{h:.1f}" rx="{rx}" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="1.25"/>'
            )
            tc = text_color or stroke
        self.add(
            f'<text x="{cx:.1f}" y="{cy + 3.8:.1f}" font-size="{font_size}" font-weight="800" '
            f'fill="{tc}" text-anchor="middle">{esc(txt)}</text>'
        )
        return (x1, y1, x1 + est_w, y1 + h)

    def callout(
        self,
        cx: float,
        cy: float,
        tx: float,
        ty: float,
        txt: str,
        *,
        stroke: str = RED,
        fill: str = "#fff7f7",
        text_color: str | None = None,
        font_size: float = 11.0,
        dot: bool = False,
        dot_r: float = 4.2,
    ) -> None:
        x1, y1, x2, y2 = self.pill(cx, cy, txt, stroke=stroke, fill=fill, text_color=text_color, font_size=font_size)
        # Connect leader from closest edge of pill to (tx, ty)
        sx = max(x1 + 8, min(x2 - 8, tx))
        sy = y2 if ty > cy else y1
        self.add(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{stroke}" stroke-width="1.25"/>')
        if dot:
            self.add(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{dot_r}" fill="{stroke}" stroke="#ffffff" stroke-width="1.4"/>')

    def dot(self, x: float, y: float, color: str = GREEN, r: float = 4.5) -> None:
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" stroke="#ffffff" stroke-width="1.5"/>')

    def rr_box(
        self,
        panel: Panel,
        i_start: float,
        i_end: float,
        p_entry: float,
        p_stop: float,
        p_target: float,
        *,
        p_be: float | None = None,
        lbl_entry: str = "Entrada",
        lbl_stop: str = "Stop -1R",
        lbl_target: str = "Alvo +3R",
        lbl_be: str = "+1,5R → BE",
        lbl_x_pad: float = 8.0,
    ) -> None:
        x1 = panel.cx(i_start)
        x2 = panel.cx(i_end)
        ye = panel.py(p_entry)
        ys = panel.py(p_stop)
        yt = panel.py(p_target)
        # Risk shading (red)
        r_top, r_bot = min(ye, ys), max(ye, ys)
        self.add(f'<rect x="{x1:.1f}" y="{r_top:.1f}" width="{x2 - x1:.1f}" height="{r_bot - r_top:.1f}" fill="#ef4444" fill-opacity="0.14"/>')
        # Reward shading (green)
        g_top, g_bot = min(ye, yt), max(ye, yt)
        self.add(f'<rect x="{x1:.1f}" y="{g_top:.1f}" width="{x2 - x1:.1f}" height="{g_bot - g_top:.1f}" fill="#22c55e" fill-opacity="0.14"/>')
        # Lines
        self.hline(x1, x2, ys, color=RED, sw=1.4, dash="")
        self.hline(x1, x2, ye, color=INK, sw=1.5, dash="")
        self.hline(x1, x2, yt, color=GREEN, sw=1.5, dash="")
        lx = x2 + lbl_x_pad
        self.text(lx, ys + 3.5, lbl_stop, color=RED, size=10.5, weight=800)
        self.text(lx, ye + 3.5, lbl_entry, color=INK, size=10.5, weight=800)
        self.text(lx, yt + 3.5, lbl_target, color=GREEN, size=10.5, weight=800)
        if p_be is not None:
            yb = panel.py(p_be)
            self.hline(x1, x2, yb, color=BLUE, sw=1.35, dash="4,3")
            self.text(lx, yb + 3.5, lbl_be, color=BLUE, size=10.5, weight=800)

    def fibo(
        self,
        panel: Panel,
        x1: float,
        x2: float,
        p_zero: float,
        p_one: float,
        *,
        show_ote: bool = True,
        lbl_side: str = "right",
        prem_lbl: str = "",
        disc_lbl: str = "",
        zone_lbl_side: str = "right",
        compact: bool = False,
    ) -> None:
        """Canonical red/green Fibonacci: 0-0.5 red, 0.5-1.0 green with 0.62, 0.705, 0.79, 1 ticks."""
        def p_at(lvl: float) -> float:
            return p_zero + lvl * (p_one - p_zero)

        y0 = panel.py(p_zero)
        y5 = panel.py(p_at(0.5))
        y1 = panel.py(p_one)
        r_top, r_bot = min(y0, y5), max(y0, y5)
        g_top, g_bot = min(y5, y1), max(y5, y1)
        self.add(f'<rect x="{x1:.1f}" y="{r_top:.1f}" width="{x2 - x1:.1f}" height="{r_bot - r_top:.1f}" fill="#ef4444" fill-opacity="0.085"/>')
        self.add(f'<rect x="{x1:.1f}" y="{g_top:.1f}" width="{x2 - x1:.1f}" height="{g_bot - g_top:.1f}" fill="#22c55e" fill-opacity="0.11"/>')
        self.hline(x1, x2, y0, color=RED_BRIGHT, sw=1.35, dash="")
        self.hline(x1, x2, y5, color=RED_BRIGHT, sw=1.35, dash="")
        self.hline(x1, x2, y1, color="#16a34a", sw=1.35, dash="")
        for lvl in (0.62, 0.705, 0.79):
            yl = panel.py(p_at(lvl))
            self.hline(x1, x2, yl, color="#16a34a", sw=1.0, dash="", opacity=0.72)

        lx = (x2 + 6) if lbl_side == "right" else (x1 - 6)
        anc = "start" if lbl_side == "right" else "end"
        fs = 9.5 if compact else 10.5
        self.text(lx, y0 + 3.5, "0", color=RED_BRIGHT, size=fs, weight=800, anchor=anc)
        self.text(lx, y5 + 3.5, "0.5", color=RED_BRIGHT, size=fs, weight=800, anchor=anc)
        self.text(lx, y1 + 3.5, "1", color=GREEN, size=fs, weight=800, anchor=anc)
        if show_ote:
            for lvl, txt in ((0.62, "0.62"), (0.705, "0.705"), (0.79, "0.79")):
                yl = panel.py(p_at(lvl))
                self.text(lx, yl + 3.2, txt, color=GREEN, size=fs, weight=700, anchor=anc)
        # Place 0-side label on the left corner (open space above/below leg start) and
        # 1-side label on the right corner (open space above/below leg end) — zero candle overlap!
        if prem_lbl:
            is_bull = p_zero > p_one
            px = (x1 + 8) if is_bull else (x2 - 8)
            panc = "start" if is_bull else "end"
            col = RED_BRIGHT if is_bull else GREEN
            self.text(px, min(y0, y1) + 15, prem_lbl, color=col, size=10.5, weight=800, anchor=panc)
        if disc_lbl:
            is_bull = p_zero > p_one
            dx = (x2 - 8) if is_bull else (x1 + 8)
            danc = "end" if is_bull else "start"
            col = GREEN if is_bull else RED_BRIGHT
            self.text(dx, max(y0, y1) - 7, disc_lbl, color=col, size=10.5, weight=800, anchor=danc)

    def footer_box(
        self,
        x1: float,
        x2: float,
        y: float,
        txt: str,
        *,
        h: float = 42.0,
        tone: str = "blue",
    ) -> None:
        tones = {
            "blue": ("#eef5ff", "#93c5fd"),
            "green": ("#edfbf3", "#86efac"),
            "red": ("#fef2f2", "#fca5a5"),
            "amber": ("#fff7ed", "#fdba74"),
            "purple": ("#f5f3ff", "#c4b5fd"),
        }
        bg, brd = tones.get(tone, tones["blue"])
        box_w = x2 - x1
        avail = box_w - 30.0
        # Auto-fit font size so half-width footer boxes never touch or overflow borders in any locale
        fs = 12.2
        if len(txt) * 6.45 > avail:
            fs = max(10.0, round(avail / (len(txt) * 0.56), 1))
        self.add(
            f'<rect x="{x1:.1f}" y="{y:.1f}" width="{box_w:.1f}" height="{h:.1f}" '
            f'rx="8" fill="{bg}" stroke="{brd}" stroke-width="1.2"/>'
        )
        self.add(
            f'<text x="{x1 + 14:.1f}" y="{y + h / 2.0 + fs * 0.34:.1f}" '
            f'font-size="{fs:.1f}" font-weight="500" fill="#1f2328">{esc(txt)}</text>'
        )

    def to_svg(self) -> str:
        return "\n".join(self.parts + ["</svg>"])
