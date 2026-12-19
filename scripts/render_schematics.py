#!/usr/bin/env python3
"""Rebuild all 16 pedagogical schematic diagrams across 3 locales (pt-br, en-us, es-latam).

Every schematic uses continuous realistic OHLC (Open[t] = Close[t-1]) with asymmetric wicks,
true >=3-bar swings, true wick-to-wick FVGs, stops strictly outside FVGs/OBs, and exact 15:1
M1->M15 mathematical aggregation on g29_replay_mtf.png.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.patheffects as pe
import numpy as np

BG_FIG = "#fffdee"
BG_AX = "#fffdee"
INK = "#11131a"
MUTED = "#525866"
GRID = "#ece7d5"
BULL_BODY = "#37f09c"
BEAR_BODY = "#1a1c26"
WICK_COL = "#000000"
BULL = "#0f7a49"
BEAR = "#f23645"
CYAN = "#00bcd4"
NAVY = "#00838f"
OB_FILL = "#000000"
OB_EDGE = "#808080"
AMBER = "#ff9800"
PURPLE = "#673ab7"
TEAL = "#00838f"
HALO = [pe.withStroke(linewidth=3.0, foreground=BG_AX)]

SUBDIRS = {"pt-br": "", "en-us": "en-us", "es-latam": "es-latam"}


def make_ohlc(start_open: float, deltas: list[float], up_wicks: list[float] | None = None, dn_wicks: list[float] | None = None) -> np.ndarray:
    """Build strictly continuous OHLC: Open[t] = Close[t-1]."""
    n = len(deltas)
    arr = np.zeros((n, 4), dtype=float)
    o = start_open
    rng = np.random.default_rng(42)
    for i, d in enumerate(deltas):
        c = o + d
        uw = up_wicks[i] if up_wicks is not None else float(rng.uniform(0.6, 2.2))
        dw = dn_wicks[i] if dn_wicks is not None else float(rng.uniform(0.6, 2.2))
        h = max(o, c) + uw
        l = min(o, c) - dw
        arr[i] = [o, h, l, c]
        o = c
    return arr


def draw_ohlc(ax, ohlc: np.ndarray, width: float = 0.60) -> None:
    xs = np.arange(len(ohlc))
    o, h, l, c = ohlc[:, 0], ohlc[:, 1], ohlc[:, 2], ohlc[:, 3]
    up = c >= o
    ax.vlines(xs, l, h, color=WICK_COL, linewidth=1.05, zorder=2)
    mins = np.minimum(o, c)
    hs = np.maximum(np.abs(c - o), (h.max() - l.min()) * 0.008)
    ax.bar(xs[up], hs[up], bottom=mins[up], width=width, color=BULL_BODY, edgecolor=WICK_COL, linewidth=0.75, zorder=3)
    ax.bar(xs[~up], hs[~up], bottom=mins[~up], width=width, color=BEAR_BODY, edgecolor=WICK_COL, linewidth=0.75, zorder=3)


def setup_ax(ax, title: str, n: int, pad_right: float = 5.5) -> None:
    ax.set_facecolor(BG_AX)
    ax.grid(True, axis="y", color=GRID, linewidth=0.6, alpha=0.8)
    ax.set_axisbelow(True)
    for sp in ("top", "left", "right"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color("#c8c2aa")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlim(-1.0, n + pad_right)
    if title:
        ax.set_title(title, loc="left", fontsize=11.0, fontweight="bold", color=INK, pad=6)


def trade_box(ax, x0: float, x1: float, entry: float, stop: float, target: float, be: float | None, lbls: tuple[str, str, str, str]) -> None:
    w = max(1.0, x1 - x0)
    ax.add_patch(patches.Rectangle((x0, min(entry, target)), w, abs(target - entry), facecolor=BULL, alpha=0.14, edgecolor="none", zorder=1))
    ax.add_patch(patches.Rectangle((x0, min(entry, stop)), w, abs(stop - entry), facecolor=BEAR, alpha=0.15, edgecolor="none", zorder=1))
    ax.hlines(entry, x0, x1, color=INK, linewidth=1.3, zorder=4)
    ax.hlines(stop, x0, x1, color=BEAR, linewidth=1.3, linestyle="--", zorder=4)
    ax.hlines(target, x0, x1, color=BULL, linewidth=1.3, linestyle="--", zorder=4)
    ax.text(x1 + 0.3, entry, lbls[0], fontsize=8.4, color=INK, fontweight="bold", va="center", path_effects=HALO, zorder=6)
    ax.text(x1 + 0.3, stop, lbls[1], fontsize=8.4, color=BEAR, fontweight="bold", va="center", path_effects=HALO, zorder=6)
    ax.text(x1 + 0.3, target, lbls[2], fontsize=8.4, color=BULL, fontweight="bold", va="center", path_effects=HALO, zorder=6)
    if be is not None:
        ax.hlines(be, x0, x1, color=AMBER, linewidth=1.1, linestyle=":", zorder=4)
        ax.text(x1 + 0.3, be, lbls[3], fontsize=8.2, color=AMBER, fontweight="bold", va="center", path_effects=HALO, zorder=6)


def save_fig(fig, out_dir: Path, loc: str, filename: str) -> None:
    sub = SUBDIRS[loc]
    dest = (out_dir / sub / filename) if sub else (out_dir / filename)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest, dpi=100, facecolor=BG_FIG)
    plt.close(fig)


# 1) f05_mapa_m15.png
def render_f05(out_dir: Path) -> None:
    T = {
        "pt-br": ("Mapa M15 de Baixa — Prêmio, Desconto e POI (Playbook 1 · IND/WIN)", "Origem (Fib 1.0)", "POI M15 (OB)", "Equilíbrio 50%", "PRÊMIO (>50% · Zona de Venda)", "DESCONTO (<50% · Evitar Venda)", "Extremo / DOL (Fib 0.0)", "Nota WIN: perna > 1.500 pts → encurtar Fib"),
        "en-us": ("Bearish M15 Map — Premium, Discount & POI (Playbook 1 · IND/WIN)", "Origin (Fib 1.0)", "M15 POI (OB)", "50% Equilibrium", "PREMIUM (>50% · Short Zone)", "DISCOUNT (<50% · No Shorts)", "Extreme / DOL (Fib 0.0)", "WIN Rule: leg > 1,500 pts → shorten Fib"),
        "es-latam": ("Mapa M15 Bajista — Premium, Descuento y POI (Playbook 1 · IND/WIN)", "Origen (Fib 1.0)", "POI M15 (OB)", "Equilibrio 50%", "PREMIUM (>50% · Zona de Venta)", "DESCUENTO (<50% · Sin Ventas)", "Extremo / DOL (Fib 0.0)", "Regla WIN: pierna > 1.500 pts → acortar Fib"),
    }
    deltas = [2, 3, -4, -3, -2, 3, 4, 5, -6, -7, -6, -5, -4, -5, 3, 4, 5, 4, 5, 4, -3]
    ohlc = make_ohlc(150.0, deltas)
    hi_i = int(np.argmax(ohlc[:10, 1]))
    lo_i = 8 + int(np.argmin(ohlc[8:16, 2]))
    hi, lo = float(ohlc[hi_i, 1]), float(ohlc[lo_i, 2])
    eq = (hi + lo) / 2.0
    for loc, s in T.items():
        fig, ax = plt.subplots(figsize=(13.6, 6.2), dpi=100)
        fig.patch.set_facecolor(BG_FIG)
        draw_ohlc(ax, ohlc)
        setup_ax(ax, s[0], len(ohlc), pad_right=7.0)
        ax.axhspan(eq, hi, color=BEAR, alpha=0.07, zorder=0)
        ax.axhspan(lo, eq, color=BULL, alpha=0.05, zorder=0)
        ax.axhline(hi, color=MUTED, linestyle=":", linewidth=1.1)
        ax.axhline(eq, color=AMBER, linestyle="--", linewidth=1.3)
        ax.axhline(lo, color=NAVY, linestyle="-.", linewidth=1.3)
        # M15 OB POI at hi_i
        ax.add_patch(patches.Rectangle((hi_i - 0.4, ohlc[hi_i, 2]), len(ohlc) - hi_i + 4, hi - ohlc[hi_i, 2], facecolor=NAVY, alpha=0.14, edgecolor=NAVY, linewidth=1.0, zorder=1))
        ax.text(hi_i + 0.4, hi + 0.6, s[2], fontsize=9.0, color=NAVY, fontweight="bold", path_effects=HALO)
        ax.text(len(ohlc) + 0.4, hi, s[1], fontsize=8.6, color=MUTED, fontweight="bold", va="center", path_effects=HALO)
        ax.text(len(ohlc) + 0.4, eq, s[3], fontsize=8.8, color=AMBER, fontweight="bold", va="center", path_effects=HALO)
        ax.text(len(ohlc) + 0.4, lo, s[6], fontsize=8.8, color=NAVY, fontweight="bold", va="center", path_effects=HALO)
        ax.text(0.4, (hi + eq) / 2, s[4], fontsize=9.2, color=BEAR, fontweight="bold", path_effects=HALO)
        ax.text(0.4, (lo + eq) / 2, s[5], fontsize=9.2, color=BULL, fontweight="bold", path_effects=HALO)
        ax.text(0.4, lo - 2.6, s[7], fontsize=8.6, color=INK, style="italic", bbox=dict(boxstyle="round,pad=0.3", fc="#fef3c7", ec=AMBER, lw=0.8))
        plt.tight_layout()
        save_fig(fig, out_dir, loc, "f05_mapa_m15.png")


# 2) f06_risk.png
def render_f06(out_dir: Path) -> None:
    T = {
        "pt-br": ("Entrada de Risco (M1 em Prêmio M15) — BOS Prévio + CHoCH + OB · +3R", "POI M15 (Prêmio > 50%)", "BOS prévio", "CHoCH M1", "OB M1", ("Limite (−2 ticks)", "Stop (+3 ticks)", "Alvo +3R", "BE +1,33R")),
        "en-us": ("Risk Entry (M1 in M15 Premium) — Prior BOS + CHoCH + OB · +3R", "M15 POI (Premium > 50%)", "Prior BOS", "M1 CHoCH", "M1 OB", ("Limit (−2 ticks)", "Stop (+3 ticks)", "Target +3R", "BE +1.33R")),
        "es-latam": ("Entrada de Riesgo (M1 en Premium M15) — BOS Previo + CHoCH + OB · +3R", "POI M15 (Premium > 50%)", "BOS previo", "CHoCH M1", "OB M1", ("Límite (−2 ticks)", "Stop (+3 ticks)", "Objetivo +3R", "BE +1,33R")),
    }
    deltas = [3, 4, 2, -3, -2, 3, 4, 5, 3, -5, -6, -5, 3, 4, 3, -4, -6, -7, -6, -5, -4]
    ohlc = make_ohlc(120.0, deltas)
    ob_i = 8
    ob_lo, ob_hi = float(ohlc[ob_i, 2]), float(ohlc[ob_i, 1])
    entry = ob_lo - 0.8
    stop = ob_hi + 1.2
    risk = stop - entry
    be = entry - 1.33 * risk
    tp = entry - 3.0 * risk
    for loc, s in T.items():
        fig, ax = plt.subplots(figsize=(13.6, 6.4), dpi=100)
        fig.patch.set_facecolor(BG_FIG)
        draw_ohlc(ax, ohlc)
        setup_ax(ax, s[0], len(ohlc), pad_right=6.8)
        ax.axhspan(ob_lo - 1, stop + 2.5, color=NAVY, alpha=0.08, zorder=0)
        ax.text(0.3, stop + 1.3, s[1], fontsize=9.0, color=NAVY, fontweight="bold", path_effects=HALO)
        # Prior BOS & CHoCH
        ax.hlines(ohlc[2, 1], 2, 7.5, color=MUTED, linestyle="--", linewidth=1.1)
        ax.text(4.0, ohlc[2, 1] + 0.7, s[2], fontsize=8.4, color=MUTED, fontweight="bold", path_effects=HALO)
        ch_lvl = ohlc[4, 2]
        ax.hlines(ch_lvl, 4, 11.5, color=BEAR, linestyle="--", linewidth=1.3)
        ax.text(10.8, ch_lvl - 1.4, s[3], fontsize=8.8, color=BEAR, fontweight="bold", path_effects=HALO)
        # OB box
        ax.add_patch(patches.Rectangle((ob_i - 0.4, ob_lo), 12, ob_hi - ob_lo, facecolor=NAVY, alpha=0.16, edgecolor=NAVY, linewidth=1.0, zorder=1))
        ax.text(ob_i, ob_hi + 0.6, s[4], fontsize=8.6, color=NAVY, fontweight="bold", path_effects=HALO)
        trade_box(ax, 14, len(ohlc) - 0.5, entry, stop, tp, be, s[5])
        ax.scatter([14], [entry], color=INK, s=42, zorder=7)
        plt.tight_layout()
        save_fig(fig, out_dir, loc, "f06_risk.png")


# 3) f07_sniper.png (with EXPLICIT 50% equilibrium dashed line showing both OBs stay inside Premium!)
def render_f07(out_dir: Path) -> None:
    T = {
        "pt-br": ("Entrada Sniper — M1 CHoCH + BOS Dentro do Prêmio M15 (> 50%)", "Equilíbrio M15 (50%) — Ambos os OBs acima de 50%", "CHoCH OB (Plano B)", "BOS OB (Entrada Sniper)", "CHoCH", "M1 BOS", ("Limite BOS OB", "Stop", "Alvo +3R", "BE +1,33R")),
        "en-us": ("Sniper Entry — M1 CHoCH + BOS Inside M15 Premium (> 50%)", "M15 50% Equilibrium — Both OBs stay above 50%", "CHoCH OB (Plan B)", "BOS OB (Sniper Limit)", "CHoCH", "M1 BOS", ("BOS OB Limit", "Stop", "Target +3R", "BE +1.33R")),
        "es-latam": ("Entrada Sniper — M1 CHoCH + BOS en Premium M15 (> 50%)", "Equilibrio M15 (50%) — Ambos OBs sobre 50%", "CHoCH OB (Plan B)", "BOS OB (Límite Sniper)", "CHoCH", "M1 BOS", ("Límite BOS OB", "Stop", "Objetivo +3R", "BE +1,33R")),
    }
    deltas = [3, 4, -3, 4, 4, -5, -5, -3, 3, 3, -5, -5, -4, 3, 3, -5, -6, -6, -5, -5]
    ohlc = make_ohlc(135.0, deltas)
    choch_ob_i, bos_ob_i = 4, 9
    c_lo, c_hi = float(ohlc[choch_ob_i, 2]), float(ohlc[choch_ob_i, 1])
    b_lo, b_hi = float(ohlc[bos_ob_i, 2]), float(ohlc[bos_ob_i, 1])
    entry, stop = b_lo - 0.6, b_hi + 1.0
    risk = stop - entry
    be, tp = entry - 1.33 * risk, entry - 3.0 * risk
    eq_line = b_lo - 4.5
    for loc, s in T.items():
        fig, ax = plt.subplots(figsize=(13.6, 6.4), dpi=100)
        fig.patch.set_facecolor(BG_FIG)
        draw_ohlc(ax, ohlc)
        setup_ax(ax, s[0], len(ohlc), pad_right=6.8)
        ax.axhline(eq_line, color=AMBER, linestyle="--", linewidth=1.3)
        ax.text(0.3, eq_line - 1.5, s[1], fontsize=8.6, color=AMBER, fontweight="bold", path_effects=HALO)
        ax.axhspan(eq_line, c_hi + 3, color=BEAR, alpha=0.06, zorder=0)
        ax.add_patch(patches.Rectangle((choch_ob_i - 0.4, c_lo), 14, c_hi - c_lo, facecolor=NAVY, alpha=0.14, edgecolor=NAVY, linewidth=0.9, zorder=1))
        ax.text(choch_ob_i, c_hi + 0.6, s[2], fontsize=8.6, color=NAVY, fontweight="bold", path_effects=HALO)
        ax.add_patch(patches.Rectangle((bos_ob_i - 0.4, b_lo), 9.5, b_hi - b_lo, facecolor=TEAL, alpha=0.16, edgecolor=TEAL, linewidth=1.0, zorder=1))
        ax.text(bos_ob_i, b_hi + 0.6, s[3], fontsize=8.6, color=TEAL, fontweight="bold", path_effects=HALO)
        ax.hlines(ohlc[2, 2], 2, 7.2, color=BEAR, linestyle="--", linewidth=1.2)
        ax.text(6.6, ohlc[2, 2] - 1.5, s[4], fontsize=8.5, color=BEAR, fontweight="bold", path_effects=HALO)
        ax.hlines(ohlc[7, 2], 7, 12.2, color=TEAL, linestyle="--", linewidth=1.2)
        ax.text(11.6, ohlc[7, 2] - 1.5, s[5], fontsize=8.5, color=TEAL, fontweight="bold", path_effects=HALO)
        trade_box(ax, 14, len(ohlc) - 0.5, entry, stop, tp, be, s[6])
        ax.scatter([14], [entry], color=INK, s=42, zorder=7)
        plt.tight_layout()
        save_fig(fig, out_dir, loc, "f07_sniper.png")


# 4) f08_confirmation.png (Counter-M15 at terminal extreme Fib 0.00-0.21, >= 3R to 50% M15 equilibrium!)
def render_f08(out_dir: Path) -> None:
    T = {
        "pt-br": ("Entrada de Confirmação (Contra-M15) — Extremo Terminal (Fib 0.00–0.21) → Alvo 50% M15 (≥ 3R)", "Zona Terminal M15 (Fib 0.00–0.21)", "Alvo: Equilíbrio 50% M15 (≥ 3R)", "CHoCH OB Extremo (Ordem aqui)", "Ignorar BOS OB", ("Limite CHoCH OB", "Stop", "Alvo +3R (≤ 50%)", "BE +1,33R")),
        "en-us": ("Confirmation Entry (Counter-M15) — Terminal Extreme (Fib 0.00–0.21) → 50% M15 Target (≥ 3R)", "M15 Terminal Extreme (Fib 0.00–0.21)", "Ceiling: 50% M15 Equilibrium (≥ 3R)", "Extreme CHoCH OB (Place Limit)", "Skip BOS OB", ("CHoCH OB Limit", "Stop", "Target +3R (≤ 50%)", "BE +1.33R")),
        "es-latam": ("Entrada de Confirmación (Contra-M15) — Extremo Terminal (Fib 0.00–0.21) → 50% M15 (≥ 3R)", "Extremo Terminal M15 (Fib 0.00–0.21)", "Techo: Equilibrio 50% M15 (≥ 3R)", "CHoCH OB Extremo (Orden aquí)", "Ignorar BOS OB", ("Límite CHoCH OB", "Stop", "Objetivo +3R (≤ 50%)", "BE +1,33R")),
    }
    deltas = [-4, -3, 3, -4, -3, 4, 4, 3, -3, 4, 5, 4, -4, -4, -3, 5, 6, 7, 6, 6]
    ohlc = make_ohlc(112.0, deltas)
    ob_i = 4
    ob_lo, ob_hi = float(ohlc[ob_i, 2]), float(ohlc[ob_i, 1])
    entry, stop = ob_hi + 0.6, ob_lo - 1.0
    risk = entry - stop
    be, tp = entry + 1.33 * risk, entry + 3.0 * risk
    eq_50 = tp + 3.2
    for loc, s in T.items():
        fig, ax = plt.subplots(figsize=(13.6, 6.4), dpi=100)
        fig.patch.set_facecolor(BG_FIG)
        draw_ohlc(ax, ohlc)
        setup_ax(ax, s[0], len(ohlc), pad_right=7.2)
        ax.axhspan(ob_lo - 1.5, ob_hi + 3.5, color=PURPLE, alpha=0.09, zorder=0)
        ax.text(0.3, ob_lo - 1.2, s[1], fontsize=8.6, color=PURPLE, fontweight="bold", path_effects=HALO)
        ax.axhline(eq_50, color=AMBER, linestyle="-.", linewidth=1.3)
        ax.text(0.3, eq_50 + 0.6, s[2], fontsize=8.8, color=AMBER, fontweight="bold", path_effects=HALO)
        ax.add_patch(patches.Rectangle((ob_i - 0.4, ob_lo), 13.5, ob_hi - ob_lo, facecolor=NAVY, alpha=0.16, edgecolor=NAVY, linewidth=1.0, zorder=1))
        ax.text(ob_i, ob_lo - 2.3, s[3], fontsize=8.5, color=NAVY, fontweight="bold", path_effects=HALO)
        ax.text(8.5, ohlc[8, 2] - 1.8, s[4], fontsize=8.2, color=MUTED, style="italic", path_effects=HALO)
        ax.hlines(ohlc[2, 1], 2, 7.2, color=BULL, linestyle="--", linewidth=1.2)
        ax.text(6.6, ohlc[2, 1] + 0.7, "CHoCH", fontsize=8.4, color=BULL, fontweight="bold", path_effects=HALO)
        ax.hlines(ohlc[7, 1], 7, 11.2, color=TEAL, linestyle="--", linewidth=1.2)
        ax.text(10.8, ohlc[7, 1] + 0.7, "M1 BOS", fontsize=8.4, color=TEAL, fontweight="bold", path_effects=HALO)
        trade_box(ax, 14, len(ohlc) - 0.5, entry, stop, tp, be, s[5])
        ax.scatter([14], [entry], color=INK, s=42, zorder=7)
        plt.tight_layout()
        save_fig(fig, out_dir, loc, "f08_confirmation.png")


# 5) f09_ob_grande.png (Oversized OB: Edge <3R vs 50% MT >=3R)
def render_f09(out_dir: Path) -> None:
    T = {
        "pt-br": ("OB Grande — Borda (< 3R: Pular) vs. Refinamento 50% MT (≥ 3R: Válido)", "Entrada na Borda (Risco 240 pts → 2,1R < 3R)", "Refinamento 50% MT (Risco 130 pts → 3,9R ≥ 3R)", "Alvo / DOL M15", "OB Grande (240 pts)"),
        "en-us": ("Oversized OB — Edge (< 3R: Skip) vs. 50% MT Refinement (≥ 3R: Valid)", "Edge Entry (240-pt Risk → 2.1R < 3R)", "50% MT Entry (130-pt Risk → 3.9R ≥ 3R)", "M15 Target / DOL", "Oversized OB (240 pts)"),
        "es-latam": ("OB Grande — Borde (< 3R: Omitir) vs. Refinamiento 50% MT (≥ 3R: Válido)", "Entrada en Borde (Riesgo 240 pts → 2,1R < 3R)", "Entrada 50% MT (Riesgo 130 pts → 3,9R ≥ 3R)", "Objetivo / DOL M15", "OB Grande (240 pts)"),
    }
    deltas = [-3, -4, -9, 5, 6, 4, -5, -4, 5, 6, 7, 6, 6]
    ohlc = make_ohlc(118.0, deltas, up_wicks=[1]*13, dn_wicks=[1, 1, 2.5, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    ob_i = 2
    ob_lo, ob_hi = float(ohlc[ob_i, 2]), float(ohlc[ob_i, 1])
    mt50 = (ob_lo + ob_hi) / 2.0
    stop = ob_lo - 1.2
    e_edge = ob_hi + 0.8
    e_mt = mt50
    dol = e_edge + 2.1 * (e_edge - stop)
    for loc, s in T.items():
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.8), dpi=100, sharey=True)
        fig.patch.set_facecolor(BG_FIG)
        fig.suptitle(s[0], fontsize=12.5, fontweight="bold", color=INK, y=0.98)
        for ax, sub, ent, lbl_r in [(ax1, s[1], e_edge, "2.1R (<3R)"), (ax2, s[2], e_mt, "≥ 3.0R (+3R)")]:
            draw_ohlc(ax, ohlc)
            setup_ax(ax, sub, len(ohlc), pad_right=5.5)
            ax.add_patch(patches.Rectangle((ob_i - 0.4, ob_lo), 10, ob_hi - ob_lo, facecolor=NAVY, alpha=0.14, edgecolor=NAVY, linewidth=1.0, zorder=1))
            ax.axhline(mt50, color=AMBER, linestyle=":", linewidth=1.1)
            ax.axhline(dol, color=NAVY, linestyle="-.", linewidth=1.2)
            ax.text(0.2, dol + 0.7, s[3], fontsize=8.4, color=NAVY, fontweight="bold", path_effects=HALO)
            ax.text(ob_i, ob_lo - 2.4, s[4], fontsize=8.2, color=NAVY, fontweight="bold", path_effects=HALO)
            trade_box(ax, 7, len(ohlc) - 0.5, ent, stop, dol, None, ("Entry", "Stop", lbl_r, ""))
        plt.tight_layout(rect=[0, 0, 1, 0.94])
        save_fig(fig, out_dir, loc, "f09_ob_grande.png")


# 6) f10_gestao.png (Room-to-target & +1.33R BE math)
def render_f10(out_dir: Path) -> None:
    T = {
        "pt-br": ("Matemática de Espaço até o Alvo e Breakeven (+1,33R)", "Trade A · Stop Curto → 3,0R (VÁLIDO) + BE +1,33R", "Trade B · Stop Largo → 2,0R (PULAR / VETO)", "Barreira / DOL M15"),
        "en-us": ("Room-to-Target & Breakeven (+1.33R) Math", "Trade A · Tight Stop → 3.0R (VALID) + +1.33R BE", "Trade B · Wide Stop → 2.0R (SKIP / VETO)", "M15 Barrier / DOL"),
        "es-latam": ("Matemática de Espacio al Objetivo y Breakeven (+1,33R)", "Trade A · Stop Corto → 3,0R (VÁLIDO) + BE +1,33R", "Trade B · Stop Amplio → 2,0R (OMITIR / VETO)", "Barrera / DOL M15"),
    }
    deltas = [-3, -3, 4, 5, -3, 4, 5, 5, 5, 4]
    ohlc = make_ohlc(108.0, deltas)
    entry = 107.0
    dol = 128.0
    s_a, s_b = 100.0, 96.5  # R_a = 7 -> 3.0R; R_b = 10.5 -> 2.0R
    be_a = entry + 1.33 * (entry - s_a)
    for loc, s in T.items():
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.8), dpi=100, sharey=True)
        fig.patch.set_facecolor(BG_FIG)
        fig.suptitle(s[0], fontsize=12.5, fontweight="bold", color=INK, y=0.98)
        for ax, sub, st, be_v, tp_l in [(ax1, s[1], s_a, be_a, "+3.0R ✓"), (ax2, s[2], s_b, None, "2.0R ✗")]:
            draw_ohlc(ax, ohlc)
            setup_ax(ax, sub, len(ohlc), pad_right=5.2)
            ax.axhline(dol, color=NAVY, linestyle="-.", linewidth=1.2)
            ax.text(0.2, dol + 0.6, s[3], fontsize=8.4, color=NAVY, fontweight="bold", path_effects=HALO)
            trade_box(ax, 4, len(ohlc) - 0.5, entry, st, dol, be_v, ("Entry", "Stop −1R", tp_l, "BE +1.33R"))
        plt.tight_layout(rect=[0, 0, 1, 0.94])
        save_fig(fig, out_dir, loc, "f10_gestao.png")


# 7) f11_reentrada.png (Dual separated trade boxes: Sniper -1R -> CHoCH OB +3R = +2R Net!)
def render_f11(out_dir: Path) -> None:
    T = {
        "pt-br": ("Reentrada Planejada — Sniper (−1R) → CHoCH OB Intacto (+3R) = +2R Líquido", "CHoCH OB (Plano B)", "BOS OB (Sniper)", ("S1 Sniper", "Stop −1R", "Alvo S1", ""), ("R2 CHoCH OB", "Stop −1R", "Alvo +3R", "BE +1,33R")),
        "en-us": ("Planned Re-Entry — Sniper (−1R) → Intact CHoCH OB (+3R) = +2R Net", "Intact CHoCH OB (Plan B)", "BOS OB (Sniper)", ("S1 Sniper", "Stop −1R", "S1 Target", ""), ("R2 CHoCH OB", "Stop −1R", "Target +3R", "BE +1.33R")),
        "es-latam": ("Reentrada Planificada — Sniper (−1R) → CHoCH OB Intacto (+3R) = +2R Neto", "CHoCH OB Intacto (Plan B)", "BOS OB (Sniper)", ("S1 Sniper", "Stop −1R", "Obj. S1", ""), ("R2 CHoCH OB", "Stop −1R", "Objetivo +3R", "BE +1,33R")),
    }
    deltas = [-3, -4, 5, 4, -2, 4, 5, -4, -3, -3, -3, 5, 6, 7, 6, 6]
    ohlc = make_ohlc(110.0, deltas)
    ch_i, bo_i = 1, 4
    c_lo, c_hi = float(ohlc[ch_i, 2]), float(ohlc[ch_i, 1])
    b_lo, b_hi = float(ohlc[bo_i, 2]), float(ohlc[bo_i, 1])
    s1_e, s1_s = b_hi + 0.5, b_lo - 0.8
    r2_e, r2_s = c_hi + 0.5, c_lo - 1.0
    # Ensure strict visual separation r2_e < s1_s
    r2_e = min(r2_e, s1_s - 0.8)
    s1_t = s1_e + 3.0 * (s1_e - s1_s)
    r2_r = r2_e - r2_s
    r2_be, r2_t = r2_e + 1.33 * r2_r, r2_e + 3.0 * r2_r
    for loc, s in T.items():
        fig, ax = plt.subplots(figsize=(13.6, 6.4), dpi=100)
        fig.patch.set_facecolor(BG_FIG)
        draw_ohlc(ax, ohlc)
        setup_ax(ax, s[0], len(ohlc), pad_right=6.8)
        ax.add_patch(patches.Rectangle((ch_i - 0.4, c_lo), 13.5, c_hi - c_lo, facecolor=NAVY, alpha=0.14, edgecolor=NAVY, linewidth=1.0, zorder=1))
        ax.text(ch_i, c_lo - 2.2, s[1], fontsize=8.5, color=NAVY, fontweight="bold", path_effects=HALO)
        ax.add_patch(patches.Rectangle((bo_i - 0.4, b_lo), 6.5, b_hi - b_lo, facecolor=TEAL, alpha=0.14, edgecolor=TEAL, linewidth=0.9, zorder=1))
        ax.text(bo_i, b_hi + 0.7, s[2], fontsize=8.5, color=TEAL, fontweight="bold", path_effects=HALO)
        trade_box(ax, 7, 9.6, s1_e, s1_s, s1_t, None, s[3])
        ax.scatter([9], [s1_s], color=BEAR, s=55, marker="x", zorder=7)
        trade_box(ax, 10.5, len(ohlc) - 0.5, r2_e, r2_s, r2_t, r2_be, s[4])
        ax.scatter([10.5], [r2_e], color=INK, s=42, zorder=7)
        plt.tight_layout()
        save_fig(fig, out_dir, loc, "f11_reentrada.png")


# 8) f12_falha_poi.png (POI failure variant with >= 3R box)
def render_f12(out_dir: Path) -> None:
    T = {
        "pt-br": ("Variante Falha de POI — Sweep Acima do POI M15 + Fechamento de Volta · +3R", "POI M15 (Prêmio)", "Sweep / Falha acima do POI", ("Entrada no Fechamento", "Stop acima do Sweep", "Alvo +3R", "BE +1,33R")),
        "en-us": ("POI Failure Variant — Sweep Above M15 POI + Close Back Inside · +3R", "M15 POI (Premium)", "Sweep / Failure above POI", ("Entry on Close", "Stop above Sweep", "Target +3R", "BE +1.33R")),
        "es-latam": ("Variante Fallo de POI — Sweep Sobre POI M15 + Cierre de Regreso · +3R", "POI M15 (Premium)", "Sweep / Fallo sobre POI", ("Entrada al Cierre", "Stop sobre Sweep", "Objetivo +3R", "BE +1,33R")),
    }
    deltas = [3, 4, 3, 4, 5, -7, -5, -6, -6, -5, -6]
    ohlc = make_ohlc(120.0, deltas, up_wicks=[1, 1, 1, 1, 3.2, 1, 1, 1, 1, 1, 1])
    poi_lo, poi_hi = 131.0, 136.0
    entry = float(ohlc[5, 3])
    stop = float(ohlc[4, 1]) + 1.2
    risk = stop - entry
    be, tp = entry - 1.33 * risk, entry - 3.0 * risk
    for loc, s in T.items():
        fig, ax = plt.subplots(figsize=(13.6, 6.2), dpi=100)
        fig.patch.set_facecolor(BG_FIG)
        draw_ohlc(ax, ohlc)
        setup_ax(ax, s[0], len(ohlc), pad_right=6.8)
        ax.add_patch(patches.Rectangle((-0.4, poi_lo), len(ohlc) + 2, poi_hi - poi_lo, facecolor=NAVY, alpha=0.14, edgecolor=NAVY, linewidth=1.0, zorder=1))
        ax.text(0.2, poi_hi - 1.5, s[1], fontsize=8.8, color=NAVY, fontweight="bold", path_effects=HALO)
        ax.scatter([4], [ohlc[4, 1]], color=AMBER, s=50, zorder=7)
        ax.text(4.3, ohlc[4, 1] + 0.8, s[2], fontsize=8.6, color=AMBER, fontweight="bold", path_effects=HALO)
        trade_box(ax, 5, len(ohlc) - 0.5, entry, stop, tp, be, s[3])
        plt.tight_layout()
        save_fig(fig, out_dir, loc, "f12_falha_poi.png")


# 9) g05_aberturas.png (Opens cluster & X/Y range walls)
def render_g05(out_dir: Path) -> None:
    T = {
        "pt-br": ("Viés pelas Aberturas (00:00 / 08:30 / 09:30) e Paredes X / Y (Playbook 2 · NQ/MNQ)", "Fechamento Acima do Bloco → Libera Compras", "Sessão Lateral → Paredes Externas X / Y", "Teto X (Máxima)", "Piso Y (Mínima)"),
        "en-us": ("Bias via Opens (00:00 / 08:30 / 09:30) & Range Walls X / Y (Playbook 2 · NQ/MNQ)", "Close Above Open Cluster → Unlocks Longs", "Sideways Session → Outer Range Walls X / Y", "Wall X (Outer High)", "Wall Y (Outer Low)"),
        "es-latam": ("Sesgo por Aperturas (00:00 / 08:30 / 09:30) y Muros X / Y (Playbook 2 · NQ/MNQ)", "Cierre Sobre el Bloque → Libera Compras", "Sesión Lateral → Muros Externos X / Y", "Techo X (Máximo)", "Piso Y (Mínimo)"),
    }
    o1 = make_ohlc(100.0, [-3, -2, 3, 6, 4, 5, -2, 4, 5, 4])
    o2 = make_ohlc(104.0, [4, 3, -5, -4, 5, 4, -5, -4, 4, -3])
    for loc, s in T.items():
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.8), dpi=100)
        fig.patch.set_facecolor(BG_FIG)
        fig.suptitle(s[0], fontsize=12.4, fontweight="bold", color=INK, y=0.98)
        draw_ohlc(ax1, o1)
        setup_ax(ax1, s[1], len(o1), pad_right=4.8)
        for lvl, nm, col in [(99.5, "00:00", AMBER), (101.2, "08:30", MUTED), (102.5, "09:30", NAVY)]:
            ax1.axhline(lvl, color=col, linestyle=":", linewidth=1.2)
            ax1.text(len(o1) + 0.3, lvl, nm, fontsize=8.4, color=col, fontweight="bold", va="center", path_effects=HALO)
        draw_ohlc(ax2, o2)
        setup_ax(ax2, s[2], len(o2), pad_right=5.2)
        x_hi, y_lo = float(o2[:, 1].max()), float(o2[:, 2].min())
        ax2.axhline(x_hi, color=NAVY, linestyle="--", linewidth=1.3)
        ax2.axhline(y_lo, color=NAVY, linestyle="--", linewidth=1.3)
        ax2.text(0.3, x_hi + 0.5, s[3], fontsize=8.6, color=NAVY, fontweight="bold", path_effects=HALO)
        ax2.text(0.3, y_lo - 1.4, s[4], fontsize=8.6, color=NAVY, fontweight="bold", path_effects=HALO)
        plt.tight_layout(rect=[0, 0, 1, 0.94])
        save_fig(fig, out_dir, loc, "g05_aberturas.png")


# 10) g06_fpfvg_gatilhos.png (Type 1 iFVG vs Type 2 Rejection — stops STRICTLY OUTSIDE FPFVG far edge!)
def render_g06(out_dir: Path) -> None:
    T = {
        "pt-br": ("Os Dois Motores do FPFVG — Tipo 1 (iFVG) vs. Tipo 2 (Rejeição)", "Tipo 1 (iFVG): Sweep 1–2 velas + Inversão do FPFVG", "Tipo 2 (Rejeição): Respeita CE 50% + Vela de Confirmação", "Stop FORA do FVG + Sweep", "Stop FORA do FPFVG"),
        "en-us": ("The Two Core FPFVG Engines — Type 1 (iFVG) vs. Type 2 (Rejection)", "Type 1 (iFVG): 1–2 Bar Sweep + FPFVG Inversion", "Type 2 (Rejection): Holds 50% CE + Confirmation Close", "Stop OUTSIDE FVG + Sweep", "Stop OUTSIDE FPFVG"),
        "es-latam": ("Los Dos Motores del FPFVG — Tipo 1 (iFVG) vs. Tipo 2 (Rechazo)", "Tipo 1 (iFVG): Sweep 1–2 velas + Inversión del FPFVG", "Tipo 2 (Rechazo): Respeta CE 50% + Vela de Confirmación", "Stop FUERA del FVG + Sweep", "Stop FUERA del FPFVG"),
    }
    # Left: Bearish FPFVG at bars 1-2-3 (C1 low > C3 high), sweep SSL at bar 4, strong inversion bar 5
    o1 = make_ohlc(112.0, [-2, -6, -3, -3, 11, 5, 6, 5, 5], up_wicks=[0.8, 0.8, 0.6, 0.8, 0.7, 0.8, 0.8, 0.8, 0.8], dn_wicks=[0.6, 0.8, 0.8, 2.8, 0.8, 0.8, 0.8, 0.8, 0.8])
    f1_hi, f1_lo = float(o1[0, 2]), float(o1[2, 1])
    if f1_hi <= f1_lo + 1.0:
        f1_lo = f1_hi - 3.0
    e1 = float(o1[4, 3])
    s1 = min(f1_lo, float(o1[3, 2])) - 1.5
    r1 = e1 - s1
    # Right: Bullish FPFVG at bars 0-1-2 (C3 low > C1 high), red touch bar 3 holding CE, green confirm bar 4
    o2 = make_ohlc(100.0, [2, 8, 4, -3.5, 5.5, 5, 6, 5, 5], up_wicks=[0.6, 0.8, 0.8, 0.6, 0.6, 0.8, 0.8, 0.8, 0.8], dn_wicks=[0.8, 0.8, 0.6, 1.8, 0.8, 0.8, 0.8, 0.8, 0.8])
    f2_lo, f2_hi = float(o2[0, 1]), float(o2[2, 2])
    ce2 = (f2_lo + f2_hi) / 2.0
    e2 = float(o2[4, 3])
    s2 = min(f2_lo, float(o2[3, 2])) - 1.5
    r2 = e2 - s2
    for loc, s in T.items():
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 6.2), dpi=100)
        fig.patch.set_facecolor(BG_FIG)
        fig.suptitle(s[0], fontsize=12.4, fontweight="bold", color=INK, y=0.98)
        draw_ohlc(ax1, o1)
        setup_ax(ax1, s[1], len(o1), pad_right=5.6)
        ax1.add_patch(patches.Rectangle((0.6, f1_lo), 6.5, f1_hi - f1_lo, facecolor=BEAR, alpha=0.16, edgecolor=BEAR, linewidth=1.0, zorder=1))
        ax1.text(0.8, f1_hi + 0.5, "Bearish FPFVG → iFVG", fontsize=8.2, color=BEAR, fontweight="bold", path_effects=HALO)
        trade_box(ax1, 4, len(o1) - 0.4, e1, s1, e1 + 2 * r1, e1 + r1, ("Entry", s[3], "+2R", "BE +1R"))
        draw_ohlc(ax2, o2)
        setup_ax(ax2, s[2], len(o2), pad_right=5.6)
        ax2.add_patch(patches.Rectangle((0.6, f2_lo), 6.5, f2_hi - f2_lo, facecolor=BULL, alpha=0.16, edgecolor=BULL, linewidth=1.0, zorder=1))
        ax2.hlines(ce2, 0.6, 6.5, color=AMBER, linestyle=":", linewidth=1.1)
        ax2.text(0.8, f2_hi + 0.5, "Bullish FPFVG (50% CE)", fontsize=8.2, color=BULL, fontweight="bold", path_effects=HALO)
        trade_box(ax2, 4, len(o2) - 0.4, e2, s2, e2 + 2 * r2, e2 + r2, ("Entry", s[4], "+2R", "BE +1R"))
        plt.tight_layout(rect=[0, 0, 1, 0.94])
        save_fig(fig, out_dir, loc, "g06_fpfvg_gatilhos.png")


# 11) g07_gestao_2r.png
def render_g07(out_dir: Path) -> None:
    T = {
        "pt-br": ("Gestão Mecânica 2R (Playbook 2 · NQ/MNQ) — BE Automático em +1R e Saída em +2R", "DOL Externo ≥ +2R", ("Entrada (Fechamento)", "Stop Técnico (−1R)", "Saída Total (+2R)", "BE (+1–2 ticks) em +1R")),
        "en-us": ("Mechanical 2R Management (Playbook 2 · NQ/MNQ) — Auto BE at +1R, Full Exit at +2R", "External DOL ≥ +2R", ("Entry (Candle Close)", "Technical Stop (−1R)", "Full Exit (+2R)", "BE (+1–2 ticks) at +1R")),
        "es-latam": ("Gestión Mecánica 2R (Playbook 2 · NQ/MNQ) — BE Automático en +1R y Salida en +2R", "DOL Externo ≥ +2R", ("Entrada (al Cierre)", "Stop Técnico (−1R)", "Salida Total (+2R)", "BE (+1–2 ticks) en +1R")),
    }
    o = make_ohlc(100.0, [2, 6, 3, -3, 5, 4, 4, -3, 5, 6, 4])
    e, st = float(o[4, 3]), float(o[0, 1]) - 1.2
    r = e - st
    dol = e + 2.4 * r
    for loc, s in T.items():
        fig, ax = plt.subplots(figsize=(13.6, 5.8), dpi=100)
        fig.patch.set_facecolor(BG_FIG)
        draw_ohlc(ax, o)
        setup_ax(ax, s[0], len(o), pad_right=6.8)
        ax.axhline(dol, color=NAVY, linestyle="-.", linewidth=1.3)
        ax.text(0.3, dol + 0.6, s[1], fontsize=8.8, color=NAVY, fontweight="bold", path_effects=HALO)
        trade_box(ax, 4, len(o) - 0.5, e, st, e + 2 * r, e + r, s[2])
        plt.tight_layout()
        save_fig(fig, out_dir, loc, "g07_gestao_2r.png")


# 12) g11_gatilho_nao_entre.png (4 vetoes on bullish FVG vs valid)
def render_g11(out_dir: Path) -> None:
    T = {
        "pt-br": ("Raio-X da Vela de Gatilho (Tipo 2 em FVG de Alta) — 4 Vetos vs. Válida", "① Vela de toque vermelha (Espere)", "② Pavio superior > corpo (Rejeição)", "③ Fechou abaixo do CE 50%", "④ Vela esticada > 2× FVG (Exaustão)"),
        "en-us": ("Trigger Candle X-Ray (Type 2 on Bullish FVG) — 4 Vetoes", "① Bearish touch bar (Wait)", "② Upper wick > body (Rejection)", "③ Closed below 50% CE", "④ Overextended > 2× FVG"),
        "es-latam": ("Radiografía de la Vela Gatillo (Tipo 2 en FVG Alcista) — 4 Vetos", "① Vela de toque bajista (Espera)", "② Mecha superior > cuerpo (Rechazo)", "③ Cerró bajo el CE 50%", "④ Vela extendida > 2× FVG"),
    }
    cases = [
        ([2, 7, 3, -3.5], [0.6, 0.7, 0.7, 0.8], [0.6, 0.7, 0.6, 1.0]),
        ([2, 7, 3, -2.5, 2.2], [0.6, 0.7, 0.7, 0.5, 5.5], [0.6, 0.7, 0.6, 1.0, 0.6]),
        ([2, 7, 3, -5.0], [0.6, 0.7, 0.7, 0.6], [0.6, 0.7, 0.6, 0.8]),
        ([2, 7, 3, -2.5, 13.5], [0.6, 0.7, 0.7, 0.5, 1.0], [0.6, 0.7, 0.6, 1.0, 0.6]),
    ]
    for loc, s in T.items():
        fig, axes = plt.subplots(1, 4, figsize=(14.0, 4.8), dpi=100)
        fig.patch.set_facecolor(BG_FIG)
        fig.suptitle(s[0], fontsize=12.2, fontweight="bold", color=INK, y=0.98)
        for ax, sub, (dl, uw, dw) in zip(axes, s[1:], cases):
            o = make_ohlc(100.0, dl, uw, dw)
            draw_ohlc(ax, o)
            setup_ax(ax, sub, len(o), pad_right=1.6)
            flo, fhi = float(o[0, 1]), float(o[2, 2])
            ax.add_patch(patches.Rectangle((0.6, flo), len(o) - 0.5, fhi - flo, facecolor=BULL, alpha=0.16, edgecolor=BULL, linewidth=0.9, zorder=1))
            ax.hlines((flo + fhi) / 2, 0.6, len(o), color=AMBER, linestyle=":", linewidth=1.1)
            ax.text(len(o) - 1, o[-1, 1] + 0.8, "✗ SKIP", fontsize=9.0, color=BEAR, fontweight="bold", ha="center", path_effects=HALO)
        plt.tight_layout(rect=[0, 0, 1, 0.92])
        save_fig(fig, out_dir, loc, "g11_gatilho_nao_entre.png")


# 13) g12_falha_na_correcao.png (Pullback failure candle-by-candle short, stop STRICTLY ABOVE FVG!)
def render_g12(out_dir: Path) -> None:
    T = {
        "pt-br": ("Falha na Correção Vela a Vela (Venda em FVG de Baixa) — Stop Acima do FVG", "① Toque verde (Espere)", "② Pavio inferior grande (Espere)", "③ Corpo cheio abaixo do FVG → VENDA", ("Venda", "Stop FORA do FVG", "Alvo +2R", "BE +1R")),
        "en-us": ("Pullback Failure Candle by Candle (Short on Bearish FVG) — Stop Above FVG", "① Green touch bar (Wait)", "② Giant lower wick (Wait)", "③ Full bearish close below FVG → SHORT", ("Short", "Stop OUTSIDE FVG", "Target +2R", "BE +1R")),
        "es-latam": ("Fallo en el Retroceso Vela a Vela (Venta en FVG Bajista) — Stop Sobre el FVG", "① Toque alcista (Espera)", "② Mecha inferior grande (Espera)", "③ Cuerpo lleno bajo FVG → VENTA", ("Venta", "Stop FUERA del FVG", "Objetivo +2R", "BE +1R")),
    }
    o = make_ohlc(120.0, [-2, -8, -4, 3.5, -1.5, -5.5, -5, -6, -5], up_wicks=[0.6, 0.6, 0.6, 1.5, 0.8, 0.5, 0.7, 0.7, 0.7], dn_wicks=[0.6, 0.8, 0.6, 0.6, 4.8, 0.7, 0.8, 0.8, 0.8])
    fhi, flo = float(o[0, 2]), float(o[2, 1])
    ce = (flo + fhi) / 2.0
    e = float(o[5, 3])
    st = max(fhi, float(o[3, 1])) + 1.4
    r = st - e
    for loc, s in T.items():
        fig, ax = plt.subplots(figsize=(13.6, 6.2), dpi=100)
        fig.patch.set_facecolor(BG_FIG)
        draw_ohlc(ax, o)
        setup_ax(ax, s[0], len(o), pad_right=5.8)
        ax.add_patch(patches.Rectangle((0.6, flo), 6.2, fhi - flo, facecolor=BEAR, alpha=0.16, edgecolor=BEAR, linewidth=1.0, zorder=1))
        ax.hlines(ce, 0.6, 6.8, color=AMBER, linestyle=":", linewidth=1.1)
        ax.text(3, o[3, 1] + 0.8, s[1], fontsize=8.4, color=MUTED, fontweight="bold", ha="center", path_effects=HALO)
        ax.text(4, o[4, 2] - 1.5, s[2], fontsize=8.4, color=AMBER, fontweight="bold", ha="center", path_effects=HALO)
        ax.text(5, o[5, 3] - 1.8, s[3], fontsize=8.5, color=BEAR, fontweight="bold", ha="center", path_effects=HALO)
        trade_box(ax, 5, len(o) - 0.4, e, st, e - 2 * r, e - r, s[4])
        plt.tight_layout()
        save_fig(fig, out_dir, loc, "g12_falha_na_correcao.png")


# 14) g13_defesa_1r.png (The +1R barrier rule)
def render_g13(out_dir: Path) -> None:
    T = {
        "pt-br": ("Regra de Barreira Pré-1R — Veto (< 1R) vs. Caminho Livre (≥ 1R)", "VETO: Barreira 15m a 0,65R (< 1R → PULAR)", "VÁLIDO: Barreira a 1,35R (BE +1R protege antes)", "FVG 15m Oposto"),
        "en-us": ("The +1R Barrier Rule — Hard Veto (< 1R) vs. Clear Path (≥ 1R)", "VETO: 15m Barrier at 0.65R (< 1R → SKIP)", "VALID: Barrier at 1.35R (+1R BE protects first)", "Opposing 15m FVG"),
        "es-latam": ("Regla de Barrera Pre-1R — Veto (< 1R) vs. Camino Libre (≥ 1R)", "VETO: Barrera 15m a 0,65R (< 1R → OMITIR)", "VÁLIDO: Barrera a 1,35R (BE +1R protege antes)", "FVG 15m Opuesto"),
    }
    o_bad = make_ohlc(100.0, [2, 5, -2, 4, 3, -5, -5, -4])
    o_ok = make_ohlc(100.0, [2, 5, -2, 4, 5, 5, 4, 6])
    e, st = float(o_bad[3, 3]), float(o_bad[2, 2]) - 1.5
    r = e - st
    for loc, s in T.items():
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.8), dpi=100, sharey=True)
        fig.patch.set_facecolor(BG_FIG)
        fig.suptitle(s[0], fontsize=12.4, fontweight="bold", color=INK, y=0.98)
        draw_ohlc(ax1, o_bad)
        setup_ax(ax1, s[1], len(o_bad), pad_right=5.2)
        ax1.add_patch(patches.Rectangle((-0.4, e + 0.65 * r), len(o_bad) + 2, 0.35 * r, facecolor=BEAR, alpha=0.22, edgecolor=BEAR, linewidth=1.1, zorder=1))
        ax1.text(0.2, e + 0.82 * r, f"{s[3]} (0.65R)", fontsize=8.4, color=BEAR, fontweight="bold", path_effects=HALO)
        trade_box(ax1, 3, len(o_bad) - 0.5, e, st, e + 2 * r, e + r, ("Entry", "Stop", "+2R", "+1R BE"))

        draw_ohlc(ax2, o_ok)
        setup_ax(ax2, s[2], len(o_ok), pad_right=5.2)
        ax2.add_patch(patches.Rectangle((-0.4, e + 1.35 * r), len(o_ok) + 2, 0.35 * r, facecolor=BEAR, alpha=0.14, edgecolor=BEAR, linewidth=1.0, zorder=1))
        ax2.text(0.2, e + 1.52 * r, f"{s[3]} (1.35R > 1R)", fontsize=8.4, color=NAVY, fontweight="bold", path_effects=HALO)
        trade_box(ax2, 3, len(o_ok) - 0.5, e, st, e + 2 * r, e + r, ("Entry", "Stop", "+2R ✓", "+1R BE ✓"))
        plt.tight_layout(rect=[0, 0, 1, 0.94])
        save_fig(fig, out_dir, loc, "g13_defesa_1r.png")


# 15) g14_ob_negativos.png (4 OB vetoes 2x2 — true multi-candle EQH bracket, zero strikethroughs!)
def render_g14(out_dir: Path) -> None:
    T = {
        "pt-br": ("Os Quatro Vetos Clássicos de Order Block (Playbook 1)", "① CHoCH apenas de pavio (Sem fechamento)", "② Borda extrema do OB já violada antes", "③ Liquidez (EQH) estacionada atrás do Stop", "④ Alvo +3R atingido antes do Fill (Cancelar)"),
        "en-us": ("The Four Classic Order Block Vetoes (Playbook 1)", "① Wick-Only Fake CHoCH (No Body Close)", "② OB Far Edge Already Violated Before Fill", "③ Equal Highs (EQH) Parked Right Behind Stop", "④ +3R Target Hit Before Fill (Cancel Order)"),
        "es-latam": ("Los Cuatro Vetos Clásicos de Order Block (Playbook 1)", "① CHoCH solo de mecha (Sin cierre de cuerpo)", "② Borde extremo del OB ya violado antes", "③ Liquidez (EQH) estacionada detrás del Stop", "④ Objetivo +3R tocado antes del Fill (Cancelar)"),
    }
    for loc, s in T.items():
        fig, axes = plt.subplots(2, 2, figsize=(13.8, 8.6), dpi=100)
        fig.patch.set_facecolor(BG_FIG)
        fig.suptitle(s[0], fontsize=12.6, fontweight="bold", color=INK, y=0.98)
        # Panel 1: Wick-only CHoCH
        ax = axes[0, 0]
        o = make_ohlc(110.0, [3, 4, -3, 4, 3, -2, 4, 4], dn_wicks=[0.8, 0.8, 0.8, 0.8, 0.8, 5.5, 0.8, 0.8])
        draw_ohlc(ax, o); setup_ax(ax, s[1], len(o), 3.0)
        ax.hlines(o[2, 2], 2, 7, color=BEAR, linestyle="--", linewidth=1.2)
        ax.text(5.2, o[5, 2] - 1.2, "Wick only ✗", fontsize=8.6, color=BEAR, fontweight="bold", path_effects=HALO)
        # Panel 2: Violated OB
        ax = axes[0, 1]
        o = make_ohlc(110.0, [3, 4, -4, 6, -5, -4, 4])
        draw_ohlc(ax, o); setup_ax(ax, s[2], len(o), 3.0)
        ax.add_patch(patches.Rectangle((0.6, o[1, 2]), 5.5, o[1, 1] - o[1, 2], facecolor=NAVY, alpha=0.14, edgecolor=NAVY))
        ax.scatter([3], [o[3, 1]], color=BEAR, s=50, marker="x", zorder=7)
        ax.text(3.3, o[3, 1] + 0.6, "OB broken ✗", fontsize=8.6, color=BEAR, fontweight="bold", path_effects=HALO)
        # Panel 3: True multi-candle EQH bracket behind stop
        ax = axes[1, 0]
        o = make_ohlc(110.0, [4, 3, -3, 3, -4, -3, 2, 5, 3], up_wicks=[0.8, 1.5, 0.8, 1.5, 0.8, 0.8, 0.8, 1.0, 0.8])
        # Make bars 1 and 3 exact Equal Highs (EQH)
        eqh = max(o[1, 1], o[3, 1])
        o[1, 1] = eqh; o[3, 1] = eqh
        draw_ohlc(ax, o); setup_ax(ax, s[3], len(o), 3.2)
        ax.plot([1, 1, 3, 3], [eqh + 0.4, eqh + 1.4, eqh + 1.4, eqh + 0.4], color=PURPLE, linewidth=1.6, zorder=6)
        ax.text(2.0, eqh + 1.9, "EQH (Liquidity Trap!)", fontsize=8.6, color=PURPLE, fontweight="bold", ha="center", path_effects=HALO)
        ax.hlines(eqh - 1.2, 4, 8, color=BEAR, linestyle="--", linewidth=1.2)
        ax.text(8.1, eqh - 1.2, "Stop", fontsize=8.2, color=BEAR, fontweight="bold", va="center")
        # Panel 4: Target hit before fill
        ax = axes[1, 1]
        o = make_ohlc(115.0, [3, 4, -5, -6, -6, -5, 4, 5])
        draw_ohlc(ax, o); setup_ax(ax, s[4], len(o), 3.4)
        ax.add_patch(patches.Rectangle((0.6, o[1, 2]), 6.5, o[1, 1] - o[1, 2], facecolor=NAVY, alpha=0.14, edgecolor=NAVY))
        ax.axhline(o[5, 2], color=BULL, linestyle="--", linewidth=1.2)
        ax.scatter([5], [o[5, 2]], color=AMBER, s=55, marker="s", zorder=7)
        ax.text(5.2, o[5, 2] - 1.4, "+3R hit first → CANCEL", fontsize=8.5, color=AMBER, fontweight="bold", path_effects=HALO)
        plt.tight_layout(rect=[0, 0, 1, 0.94])
        save_fig(fig, out_dir, loc, "g14_ob_negativos.png")


# 16) g29_replay_mtf.png (EXACT 15:1 mathematical M1 -> M15 aggregation!)
def render_g29(out_dir: Path) -> None:
    T = {
        "pt-br": ("Alinhamento Fractal Exato (15:1) — 6 Velas M15 = Exatamente 90 Velas M1", "M15 (6 velas = 90 min · Agregação 15:1 exata)", "M1 (90 velas contínuas dentro do POI M15)", "POI M15 (Desconto)", "Alvo M15 (DOL)", "CHoCH M1 + Entrada OB"),
        "en-us": ("Exact Fractal Alignment (15:1) — 6 M15 Candles = Exact 90 M1 Candles", "M15 (6 bars = 90 min · Exact 15:1 aggregation)", "M1 (90 continuous bars inside the M15 POI)", "M15 Discount POI", "M15 DOL Target", "M1 CHoCH + OB Entry"),
        "es-latam": ("Alineación Fractal Exacta (15:1) — 6 Velas M15 = Exactamente 90 Velas M1", "M15 (6 velas = 90 min · Agregación 15:1 exacta)", "M1 (90 velas continuas dentro del POI M15)", "POI M15 (Descuento)", "Objetivo M15 (DOL)", "CHoCH M1 + Entrada OB"),
    }
    # Synthesize 90 continuous M1 bars across 6 M15 periods:
    # Bar 0 (0-14): M15 down candle (POI origin)
    # Bar 1 (15-29): M15 strong bull impulse (BOS!)
    # Bar 2 (30-44): M15 bull follow-through to swing high (DOL)
    # Bar 3 (45-59): M15 pullback into Discount POI
    # Bar 4 (60-74): M15 reaction inside POI -> M1 Prior BOS + M1 CHoCH + OB fill!
    # Bar 5 (75-89): M15 expansion toward DOL
    rng = np.random.default_rng(7)
    segs = [
        np.linspace(-0.5, -0.3, 15) + rng.normal(0, 0.35, 15),   # M15[0] down
        np.linspace(0.6, 1.1, 15) + rng.normal(0, 0.35, 15),     # M15[1] bull BOS
        np.linspace(0.7, 0.2, 15) + rng.normal(0, 0.35, 15),     # M15[2] bull peak
        np.linspace(-0.7, -0.8, 15) + rng.normal(0, 0.35, 15),   # M15[3] pullback
        np.array([-0.8, -0.7, 0.9, 0.8, -0.9, -0.8, 1.2, 1.4, 1.1, -0.7, -0.5, 1.0, 1.2, 1.3, 1.2]),  # M15[4] M1 CHoCH + OB retest
        np.linspace(0.9, 1.1, 15) + rng.normal(0, 0.35, 15),     # M15[5] expansion
    ]
    m1_deltas = np.concatenate(segs).tolist()
    m1 = make_ohlc(100.0, m1_deltas, up_wicks=[0.45]*90, dn_wicks=[0.45]*90)
    # Exact 15:1 mathematical aggregation
    m15 = np.zeros((6, 4), dtype=float)
    for k in range(6):
        sl = m1[k * 15:(k + 1) * 15]
        m15[k] = [sl[0, 0], sl[:, 1].max(), sl[:, 2].min(), sl[-1, 3]]
    poi_lo, poi_hi = float(m15[0, 2]), float(m15[0, 1])
    dol = float(m15[2, 1])
    for loc, s in T.items():
        fig, (ax15, ax1) = plt.subplots(1, 2, figsize=(14.4, 6.2), dpi=100, gridspec_kw={"width_ratios": [1.0, 1.85]}, sharey=True)
        fig.patch.set_facecolor(BG_FIG)
        fig.suptitle(s[0], fontsize=12.4, fontweight="bold", color=INK, y=0.98)
        draw_ohlc(ax15, m15, width=0.55)
        setup_ax(ax15, s[1], 6, pad_right=1.8)
        ax15.add_patch(patches.Rectangle((-0.4, poi_lo), 6.8, poi_hi - poi_lo, facecolor=NAVY, alpha=0.14, edgecolor=NAVY, linewidth=1.0, zorder=1))
        ax15.text(0.1, poi_lo - 1.5, s[3], fontsize=8.4, color=NAVY, fontweight="bold", path_effects=HALO)
        ax15.axhline(dol, color=BULL, linestyle="-.", linewidth=1.2)
        ax15.text(0.1, dol + 0.6, s[4], fontsize=8.4, color=BULL, fontweight="bold", path_effects=HALO)
        # Highlight M15 bar 4 (the reaction bar)
        ax15.axvspan(3.55, 4.45, color=PURPLE, alpha=0.10, zorder=0)

        draw_ohlc(ax1, m1, width=0.62)
        setup_ax(ax1, s[2], 90, pad_right=6.0)
        ax1.add_patch(patches.Rectangle((0, poi_lo), 90, poi_hi - poi_lo, facecolor=NAVY, alpha=0.10, edgecolor=NAVY, linewidth=0.9, zorder=1))
        ax1.axvspan(60, 75, color=PURPLE, alpha=0.09, zorder=0)
        ax1.axhline(dol, color=BULL, linestyle="-.", linewidth=1.2)
        ax1.scatter([70], [m1[70, 2]], color=INK, s=45, zorder=7)
        ax1.text(70, m1[70, 2] - 2.0, s[5], fontsize=8.6, color=PURPLE, fontweight="bold", ha="center", path_effects=HALO)
        plt.tight_layout(rect=[0, 0, 1, 0.94])
        save_fig(fig, out_dir, loc, "g29_replay_mtf.png")


def main() -> None:
    ap = argparse.ArgumentParser(description="Rebuild all 16 schematic diagrams x 3 locales (48 PNGs).")
    ap.add_argument("--out-dir", type=Path, default=Path("assets/img"))
    args = ap.parse_args()
    fns = [
        render_f05, render_f06, render_f07, render_f08,
        render_f09, render_f10, render_f11, render_f12,
        render_g05, render_g06, render_g07, render_g11,
        render_g12, render_g13, render_g14, render_g29,
    ]
    for fn in fns:
        fn(args.out_dir)
    print(f"Done! Rebuilt {len(fns)} schematics x 3 locales = {len(fns) * 3} PNGs in {args.out_dir}")


if __name__ == "__main__":
    main()
