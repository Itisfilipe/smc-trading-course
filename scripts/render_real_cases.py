#!/usr/bin/env python3
"""Render all 23 real historical multi-panel SMC/ICT trade charts across 3 locales (pt-br, en-us, es-latam).

Usage:
  python scripts/render_real_cases.py \
      --manifest /path/to/manifest_23.json \
      --win-data /path/to/WIN_1m.pkl \
      --win-hist /path/to/win_m1.parquet \
      --nq-data /path/to/NQ_1m.pkl \
      --nq-ext /path/to/NQ_1m_ext.pkl \
      --out-dir assets/img \
      --ledger-out /tmp/verified_ledger.json
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.patheffects as pe
import numpy as np
import pandas as pd

# Handbook visual palette (exact match to TradingView Color Guide #kit-tradingview)
BG_FIG = "#fffdee"
BG_AX = "#fffdee"
INK = "#11131a"
MUTED = "#525866"
GRID = "#ece7d5"
BULL_BODY = "#37f09c"
BEAR_BODY = "#1a1c26"
WICK_COL = "#000000"
PROFIT = "#0f7a49"
LOSS = "#d62839"
BULL = "#0f7a49"
BEAR = "#f23645"
CYAN = "#00bcd4"
CYAN_DARK = "#00838f"
NAVY = "#00838f"
OB_FILL = "#000000"
OB_EDGE = "#808080"
AMBER = "#ff9800"
AMBER_DARK = "#c66900"
PURPLE = "#673ab7"
TEAL = "#00838f"
HALO = [pe.withStroke(linewidth=3.0, foreground=BG_AX)]

AGG = {"Open": "first", "High": "max", "Low": "min", "Close": "last"}
TZ_SP = "America/Sao_Paulo"
TZ_NY = "America/New_York"

LOCALES = {
    "pt-br": {
        "subdir": "",
        "h4": "H4 · Viés e DOL",
        "m15_ctx": "M15 · Contexto, Estrutura e Zona",
        "m1_exec": "M1 · Execução e Gestão",
        "entry": "Entrada",
        "stop": "Stop",
        "target": "Alvo",
        "be": "BE",
        "dol": "DOL",
        "disc": "Desconto (>0.50)",
        "prem": "Prêmio (>0.50)",
        "eq": "Equilíbrio 50%",
        "ote": "OTE (0.618–0.786)",
        "fpfvg": "FPFVG",
        "ifvg": "iFVG",
        "choch": "CHoCH",
        "bos": "BOS",
        "prior_bos": "BOS prévio",
        "ob": "OB",
        "bos_ob": "BOS OB",
        "choch_ob": "CHoCH OB",
        "cancel": "CANCELADA (Alvo atingido antes)",
        "veto": "VETO (Não operar)",
        "chop": "TRAVA DE CHOP (2ª travessia)",
        "win": "GAIN",
        "loss": "STOP",
        "be_out": "BREAKEVEN (0R)",
        "fill": "Fill",
        "exit": "Saída",
        "sweep": "Sweep",
        "reentry": "Reentrada CHoCH OB",
        "sniper1": "Sniper (−1R)",
        "barrier": "Barreira <1R",
        "bpr": "BPR",
        "breaker": "Breaker / Unicorn",
        "news_fvg": "FVG Notícia 08:30",
        "cont_fvg": "FVG Continuação",
        "wall_x": "Teto X (AM)",
        "wall_y": "Piso Y (AM)",
        "g32_title": "Alinhamento Top-Down Real (NQ · CME · ET) — H4 → M15 → M1 (+3R)",
        "pb1_titles": {
            "pb1_01_risk_short": "WIN Caso 1 · Entrada de Risco (Venda em Prêmio M15) · +3R",
            "pb1_02_risk_long": "WIN Caso 2 · Entrada de Risco (Compra em Desconto M15) · +3R",
            "pb1_03_risk_mt50": "WIN Caso 3 · OB Grande Refinado no 50% MT (Desconto M15) · +3R",
            "pb1_04_sniper_win": "WIN Caso 4 · Entrada Sniper no BOS OB (Desconto M15) · +3R",
            "pb1_05_sniper_reentry": "WIN Caso 5 · Sniper (−1R) → Reentrada no CHoCH OB Intacto (+3R · +2R Líq.)",
            "pb1_06_sniper_cancel": "WIN Caso 6 · Entrada Sniper Cancelada (Alvo Atingido Antes do Fill)",
            "pb1_07_confirm_win": "WIN Caso 7 · Confirmação Contra-M15 no Extremo (Fib 0.133) · +3R",
            "pb1_08_confirm_be": "WIN Caso 8 · Confirmação Contra-M15 Protegida no BE (+1,33R → 0R)",
            "pb1_09_risk_loss": "WIN Caso 9 · Entrada de Risco Válida Estopada no Plano (−1R)",
            "pb1_10_veto_skip": "WIN Caso 10 · Veto de Localização (Compra em Prêmio M15 · Fib 0.256)",
        },
        "pb2_titles": {
            "pb2_01_t1_long": "NQ Caso 1 · Tipo 1 (iFVG) Compra NY AM · +2R (DOL: PDH 3,47R)",
            "pb2_02_t1_short": "NQ Caso 2 · Tipo 1 (iFVG) Venda NY AM · +2R (DOL: Pre-NY SSL 2,37R)",
            "pb2_03_t2_long": "NQ Caso 3 · Tipo 2 (Rejeição FPFVG) Compra NY AM · +2R",
            "pb2_04_t2_short": "NQ Caso 4 · Tipo 2 (Rejeição FPFVG) Venda NY AM · +2R",
            "pb2_05_cont_fvg": "NQ Caso 5 · FVG de Continuação Pós-BOS (Compra NY AM) · +2R",
            "pb2_06_bpr": "NQ Caso 6 · Reteste de BPR Confirmado (Compra NY AM) · +2R",
            "pb2_07_breaker": "NQ Caso 7 · Breaker / Unicorn de Continuação (Venda NY AM) · +2R",
            "pb2_08_t1_loss": "NQ Caso 8 · Tipo 1 (Sweep Asia High + iFVG) Estopado no Plano (−1R)",
            "pb2_09_pm_be": "NQ Caso 9 · Tipo 2 na Sessão NY PM Protegido no BE (+1R → 0R)",
            "pb2_10_news": "NQ Caso 10 · Pós-Notícia 08:30 (FVG de Impulso) · +2R",
            "pb2_11_veto_barrier": "NQ Caso 11 · Filtro Pré-1R: Barreira 15m a 0,60R (Veto / Skip)",
            "pb2_12_chop": "NQ Caso 12 · Sessão Sem Trade: Chop e Trava na 2ª Travessia do FPFVG",
        },
    },
    "en-us": {
        "subdir": "en-us",
        "h4": "H4 · Bias & Untouched DOL",
        "m15_ctx": "M15 · Context, Structure & Zone",
        "m1_exec": "M1 · Execution & Management",
        "entry": "Entry",
        "stop": "Stop",
        "target": "Target",
        "be": "BE",
        "dol": "DOL",
        "disc": "Discount (>0.50)",
        "prem": "Premium (>0.50)",
        "eq": "50% Equilibrium",
        "ote": "OTE (0.618–0.786)",
        "fpfvg": "FPFVG",
        "ifvg": "iFVG",
        "choch": "CHoCH",
        "bos": "BOS",
        "prior_bos": "Prior BOS",
        "ob": "OB",
        "bos_ob": "BOS OB",
        "choch_ob": "CHoCH OB",
        "cancel": "CANCELED (Target hit first)",
        "veto": "HARD VETO (Skip)",
        "chop": "CHOP LOCKOUT (2nd traversal)",
        "win": "WIN",
        "loss": "STOP",
        "be_out": "BREAKEVEN (0R)",
        "fill": "Fill",
        "exit": "Exit",
        "sweep": "Sweep",
        "reentry": "Reserve CHoCH OB",
        "sniper1": "Sniper (−1R)",
        "barrier": "Barrier <1R",
        "bpr": "BPR",
        "breaker": "Breaker / Unicorn",
        "news_fvg": "08:30 News FVG",
        "cont_fvg": "Continuation FVG",
        "wall_x": "AM High Wall (X)",
        "wall_y": "AM Low Wall (Y)",
        "g32_title": "Real Top-Down Alignment (NQ · CME · ET) — H4 → M15 → M1 (+3R)",
        "pb1_titles": {
            "pb1_01_risk_short": "WIN Case 1 · Risk Entry Short in M15 Premium · +3R",
            "pb1_02_risk_long": "WIN Case 2 · Risk Entry Long in M15 Discount · +3R",
            "pb1_03_risk_mt50": "WIN Case 3 · Oversized OB Refined to 50% MT (M15 Discount) · +3R",
            "pb1_04_sniper_win": "WIN Case 4 · Executed Sniper Entry at BOS OB (M15 Discount) · +3R",
            "pb1_05_sniper_reentry": "WIN Case 5 · Sniper (−1R) → Reserve CHoCH OB Re-Entry (+3R · +2R Net)",
            "pb1_06_sniper_cancel": "WIN Case 6 · Sniper Entry Canceled (Target Hit Before Fill)",
            "pb1_07_confirm_win": "WIN Case 7 · Counter-M15 Confirmation at Extreme (Fib 0.133) · +3R",
            "pb1_08_confirm_be": "WIN Case 8 · Counter-M15 Confirmation Saved at BE (+1.33R → 0R)",
            "pb1_09_risk_loss": "WIN Case 9 · Compliant Risk Entry Stopped Within Plan (−1R)",
            "pb1_10_veto_skip": "WIN Case 10 · Location Hard Veto (Long in M15 Premium · Fib 0.256)",
        },
        "pb2_titles": {
            "pb2_01_t1_long": "NQ Case 1 · NY AM Type 1 (iFVG) Long · +2R (DOL: PDH 3.47R)",
            "pb2_02_t1_short": "NQ Case 2 · NY AM Type 1 (iFVG) Short · +2R (DOL: Pre-NY SSL 2.37R)",
            "pb2_03_t2_long": "NQ Case 3 · NY AM Type 2 (FPFVG Rejection) Long · +2R",
            "pb2_04_t2_short": "NQ Case 4 · NY AM Type 2 (FPFVG Rejection) Short · +2R",
            "pb2_05_cont_fvg": "NQ Case 5 · Post-BOS Continuation FVG Long (NY AM) · +2R",
            "pb2_06_bpr": "NQ Case 6 · Confirmed BPR Retest Long (NY AM) · +2R",
            "pb2_07_breaker": "NQ Case 7 · Continuation Breaker / Unicorn Short (NY AM) · +2R",
            "pb2_08_t1_loss": "NQ Case 8 · Compliant Type 1 (Asia High Sweep + iFVG) Stopped (−1R)",
            "pb2_09_pm_be": "NQ Case 9 · NY PM Type 2 Rejection Saved at BE (+1R → 0R)",
            "pb2_10_news": "NQ Case 10 · Post-News 08:30 FVG Long · +2R",
            "pb2_11_veto_barrier": "NQ Case 11 · Pre-1R Path Filter: 15m Barrier at 0.60R (Skip)",
            "pb2_12_chop": "NQ Case 12 · Red-Light No-Trade Session: 2nd FPFVG Traversal Lockout",
        },
    },
    "es-latam": {
        "subdir": "es-latam",
        "h4": "H4 · Sesgo y DOL Intacto",
        "m15_ctx": "M15 · Contexto, Estructura y Zona",
        "m1_exec": "M1 · Ejecución y Gestión",
        "entry": "Entrada",
        "stop": "Stop",
        "target": "Objetivo",
        "be": "BE",
        "dol": "DOL",
        "disc": "Descuento (>0.50)",
        "prem": "Premium (>0.50)",
        "eq": "Equilibrio 50%",
        "ote": "OTE (0.618–0.786)",
        "fpfvg": "FPFVG",
        "ifvg": "iFVG",
        "choch": "CHoCH",
        "bos": "BOS",
        "prior_bos": "BOS previo",
        "ob": "OB",
        "bos_ob": "BOS OB",
        "choch_ob": "CHoCH OB",
        "cancel": "CANCELADA (Objetivo tocado antes)",
        "veto": "VETO (No operar)",
        "chop": "BLOQUEO CHOP (2ª travesía)",
        "win": "GANANCIA",
        "loss": "STOP",
        "be_out": "BREAKEVEN (0R)",
        "fill": "Fill",
        "exit": "Salida",
        "sweep": "Sweep",
        "reentry": "Reentrada CHoCH OB",
        "sniper1": "Sniper (−1R)",
        "barrier": "Barrera <1R",
        "bpr": "BPR",
        "breaker": "Breaker / Unicorn",
        "news_fvg": "FVG Noticia 08:30",
        "cont_fvg": "FVG Continuación",
        "wall_x": "Techo X (AM)",
        "wall_y": "Piso Y (AM)",
        "g32_title": "Alineación Top-Down Real (NQ · CME · ET) — H4 → M15 → M1 (+3R)",
        "pb1_titles": {
            "pb1_01_risk_short": "WIN Caso 1 · Entrada de Riesgo (Venta en Premium M15) · +3R",
            "pb1_02_risk_long": "WIN Caso 2 · Entrada de Riesgo (Compra en Descuento M15) · +3R",
            "pb1_03_risk_mt50": "WIN Caso 3 · OB Grande Refinado al 50% MT (Descuento M15) · +3R",
            "pb1_04_sniper_win": "WIN Caso 4 · Entrada Sniper en BOS OB (Descuento M15) · +3R",
            "pb1_05_sniper_reentry": "WIN Caso 5 · Sniper (−1R) → Reentrada en CHoCH OB Intacto (+3R · +2R Neto)",
            "pb1_06_sniper_cancel": "WIN Caso 6 · Entrada Sniper Cancelada (Objetivo Tocado Antes del Fill)",
            "pb1_07_confirm_win": "WIN Caso 7 · Confirmación Contra-M15 en el Extremo (Fib 0.133) · +3R",
            "pb1_08_confirm_be": "WIN Caso 8 · Confirmación Contra-M15 Protegida en BE (+1,33R → 0R)",
            "pb1_09_risk_loss": "WIN Caso 9 · Entrada de Riesgo Válida en Stop del Plan (−1R)",
            "pb1_10_veto_skip": "WIN Caso 10 · Veto de Ubicación (Compra en Premium M15 · Fib 0.256)",
        },
        "pb2_titles": {
            "pb2_01_t1_long": "NQ Caso 1 · Tipo 1 (iFVG) Compra NY AM · +2R (DOL: PDH 3,47R)",
            "pb2_02_t1_short": "NQ Caso 2 · Tipo 1 (iFVG) Venta NY AM · +2R (DOL: Pre-NY SSL 2,37R)",
            "pb2_03_t2_long": "NQ Caso 3 · Tipo 2 (Rechazo FPFVG) Compra NY AM · +2R",
            "pb2_04_t2_short": "NQ Caso 4 · Tipo 2 (Rechazo FPFVG) Venta NY AM · +2R",
            "pb2_05_cont_fvg": "NQ Caso 5 · FVG de Continuación Post-BOS (Compra NY AM) · +2R",
            "pb2_06_bpr": "NQ Caso 6 · Retest de BPR Confirmado (Compra NY AM) · +2R",
            "pb2_07_breaker": "NQ Caso 7 · Breaker / Unicorn de Continuación (Venta NY AM) · +2R",
            "pb2_08_t1_loss": "NQ Caso 8 · Tipo 1 (Sweep Asia High + iFVG) en Stop del Plan (−1R)",
            "pb2_09_pm_be": "NQ Caso 9 · Tipo 2 en Sesión NY PM Protegido en BE (+1R → 0R)",
            "pb2_10_news": "NQ Caso 10 · Post-Noticia 08:30 (FVG de Impulso) · +2R",
            "pb2_11_veto_barrier": "NQ Caso 11 · Filtro Pre-1R: Barrera 15m a 0,60R (Veto / Skip)",
            "pb2_12_chop": "NQ Caso 12 · Sesión Sin Trade: Chop y Bloqueo en 2ª Travesía del FPFVG",
        },
    },
}


def load_win(win_pkl: Path, win_hist: Path) -> pd.DataFrame:
    df_new = pd.read_pickle(win_pkl)[["Open", "High", "Low", "Close", "Contract"]].copy()
    pq = pd.read_parquet(win_hist)
    ts_col = "timestamp" if "timestamp" in pq.columns else pq.columns[0]
    pq[ts_col] = pd.to_datetime(pq[ts_col], utc=True).dt.tz_convert(TZ_SP)
    pq = pq.set_index(ts_col).sort_index()
    ren = {c: c.lower().capitalize() for c in pq.columns if c.lower() in ("open", "high", "low", "close")}
    pq = pq.rename(columns=ren)[["Open", "High", "Low", "Close"]].copy()
    pq["Contract"] = "WIN"
    df = pd.concat([pq.loc["2020-10-15":"2026-05-31"], df_new]).sort_index()
    return df[~df.index.duplicated(keep="last")]


def load_nq(nq_pkl: Path, nq_ext: Path | None) -> pd.DataFrame:
    db = pd.read_pickle(nq_pkl)[["Open", "High", "Low", "Close"]]
    if nq_ext and nq_ext.exists():
        yh = pd.read_pickle(nq_ext)[["Open", "High", "Low", "Close"]]
        df = pd.concat([db, yh.loc[db.index[-1] + pd.Timedelta(minutes=1):]]).dropna()
    else:
        df = db.dropna()
    return df[~df.index.duplicated()].sort_index()


def draw_candles(ax, df: pd.DataFrame, width: float = 0.62) -> None:
    o, h, l, c = df["Open"].values, df["High"].values, df["Low"].values, df["Close"].values
    n = len(df)
    xs = np.arange(n)
    up = c >= o
    # Wicks (pure black per Color Guide)
    ax.vlines(xs, l, h, color=WICK_COL, linewidth=0.95, zorder=2)
    # Bodies (#37f09c bullish mint green, #1a1c26 bearish charcoal, #000000 border)
    mins = np.minimum(o, c)
    heights = np.maximum(np.abs(c - o), (h.max() - l.min()) * 0.0014)
    ax.bar(xs[up], heights[up], bottom=mins[up], width=width, color=BULL_BODY, edgecolor=WICK_COL, linewidth=0.65, zorder=3)
    ax.bar(xs[~up], heights[~up], bottom=mins[~up], width=width, color=BEAR_BODY, edgecolor=WICK_COL, linewidth=0.65, zorder=3)


def style_ax(ax, df: pd.DataFrame, title: str, date_fmt: str = "%H:%M") -> None:
    ax.set_facecolor(BG_AX)
    ax.grid(True, axis="y", color=GRID, linestyle="-", linewidth=0.6, alpha=0.85, zorder=0)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["right"].set_color("#c8c2aa")
    ax.spines["bottom"].set_color("#c8c2aa")
    ax.yaxis.tick_right()
    ax.yaxis.set_label_position("right")
    ax.tick_params(colors=MUTED, labelsize=8.5)
    n = len(df)
    if n > 0:
        step = max(1, n // 8)
        ticks = list(range(0, n, step))
        labels = [df.index[i].strftime(date_fmt) for i in ticks]
        ax.set_xticks(ticks)
        ax.set_xticklabels(labels, fontsize=8.5, color=MUTED)
        ax.set_xlim(-1.2, n + max(7, int(n * 0.15)))
    ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color=INK, pad=6)


def idx_near(df: pd.DataFrame, ts_str: str) -> int:
    ts = pd.Timestamp(ts_str)
    if df.index.tz is not None:
        ts = ts.tz_convert(df.index.tz) if ts.tz is not None else ts.tz_localize(df.index.tz)
    return int(df.index.get_indexer([ts], method="nearest")[0])


def slice_study_window(day_df: pd.DataFrame, anchor_ts_str: str, pre_bars: int = 38, post_bars: int = 24, setup_start_ts: str | None = None, exit_ts: str | None = None) -> tuple[pd.DataFrame, float]:
    """Slice M1 window so anchor (entry/trigger) sits in [0.55, 0.65] (Study Mode safe) while never clipping setup or exit."""
    pos = idx_near(day_df, anchor_ts_str)
    need_pre = pre_bars
    need_post = post_bars
    if setup_start_ts is not None:
        pos_s = idx_near(day_df, setup_start_ts)
        need_pre = max(need_pre, max(0, pos - pos_s) + 5)
    if exit_ts is not None:
        pos_e = idx_near(day_df, exit_ts)
        need_post = max(need_post, max(0, pos_e - pos) + 5)
    # Balance pre/post so anchor_x / (pre + post) stays in [0.56, 0.64]
    pre_b = max(need_pre, int(round(need_post * 1.48)))
    post_b = max(need_post, int(round(pre_b * 0.60)))
    start = max(0, pos - pre_b)
    end = min(len(day_df), pos + post_b + 1)
    sub = day_df.iloc[start:end]
    anchor_x = pos - start
    x_frac = anchor_x / max(1, len(sub) - 1)
    return sub, round(x_frac, 3)


def add_trade_box(ax, x0: int, x1: int, entry: float, stop: float, target: float, be_px: float | None, L: dict, label_prefix: str = "") -> None:
    w = max(1, x1 - x0)
    # Profit rectangle
    p_lo, p_hi = min(entry, target), max(entry, target)
    ax.add_patch(patches.Rectangle((x0, p_lo), w, p_hi - p_lo, facecolor=BULL, alpha=0.13, edgecolor="none", zorder=1))
    # Risk rectangle
    r_lo, r_hi = min(entry, stop), max(entry, stop)
    ax.add_patch(patches.Rectangle((x0, r_lo), w, r_hi - r_lo, facecolor=BEAR, alpha=0.14, edgecolor="none", zorder=1))
    # Horizontal lines
    ax.hlines(entry, x0, x1, color=INK, linewidth=1.2, zorder=4)
    ax.hlines(stop, x0, x1, color=BEAR, linewidth=1.2, linestyle="--", zorder=4)
    ax.hlines(target, x0, x1, color=BULL, linewidth=1.2, linestyle="--", zorder=4)
    if be_px is not None:
        ax.hlines(be_px, x0, x1, color=AMBER, linewidth=1.0, linestyle=":", zorder=4)
        ax.text(x1 + 0.3, be_px, f"{L['be']} {be_px:,.2f}".rstrip("0").rstrip("."), fontsize=7.8, color=AMBER, va="center", fontweight="bold", path_effects=HALO, zorder=6)
    ax.text(x1 + 0.3, entry, f"{label_prefix}{L['entry']} {entry:,.2f}".rstrip("0").rstrip("."), fontsize=8.0, color=INK, va="center", fontweight="bold", path_effects=HALO, zorder=6)
    ax.text(x1 + 0.3, stop, f"{L['stop']} {stop:,.2f}".rstrip("0").rstrip("."), fontsize=8.0, color=BEAR, va="center", fontweight="bold", path_effects=HALO, zorder=6)
    ax.text(x1 + 0.3, target, f"{L['target']} {target:,.2f}".rstrip("0").rstrip("."), fontsize=8.0, color=BULL, va="center", fontweight="bold", path_effects=HALO, zorder=6)


def fmt_px(v: float, is_win: bool) -> str:
    return f"{v:,.0f}" if is_win else f"{v:,.2f}"


def render_g32(df_nq: pd.DataFrame, rec: dict, out_dir: Path, ledger: dict) -> None:
    day = rec["date"]
    is_long = rec["direction"] == "long"
    t_fill = pd.Timestamp(rec["filled_ts"]).tz_convert(TZ_NY)
    t_tp = pd.Timestamp(rec["tp_ts"]).tz_convert(TZ_NY)

    # H4 context (~42 bars ending after tp/DOL)
    h4 = df_nq.loc[t_fill - pd.Timedelta(days=12):t_tp + pd.Timedelta(hours=12)].resample("4h", label="left", closed="left").agg(AGG).dropna().tail(42)
    # M15 context covering leg + tap + outcome
    leg_start_ts = rec["m15_lo_ts"] if is_long else rec["m15_hi_ts"]
    m15 = df_nq.loc[pd.Timestamp(leg_start_ts).tz_convert(TZ_NY) - pd.Timedelta(hours=4):t_tp + pd.Timedelta(hours=3)].resample("15min", label="left", closed="left").agg(AGG).dropna()
    # M1 window (Study Mode aligned ~60%, never clipping setup or TP)
    m1_day = df_nq.loc[t_fill - pd.Timedelta(hours=2):t_tp + pd.Timedelta(hours=1)]
    m1, x_frac = slice_study_window(m1_day, rec["filled_ts"], pre_bars=36, post_bars=24, setup_start_ts=rec["choch_sw_ts"], exit_ts=rec["tp_ts"])

    ledger["g32"] = {"file": "g32_mtf_real_nq.png", "date": day, "direction": rec["direction"], "entry_x_frac": x_frac, "entry": rec["entry"], "stop": rec["stop"], "risk": rec["risk"], "tp": rec["tp_px"], "dol": rec["dol_lvl"]}

    for loc_key, L in LOCALES.items():
        fig, (ax4, ax15, ax1) = plt.subplots(3, 1, figsize=(14.4, 12.6), dpi=100, gridspec_kw={"height_ratios": [1.0, 1.1, 1.45]})
        fig.patch.set_facecolor(BG_FIG)
        fig.suptitle(f"{L['g32_title']}  ·  {day}", fontsize=13, fontweight="bold", color=INK, y=0.985)

        # Panel 1: H4 (Purple #673ab7 for H4 / Macro DOL per Color Guide)
        draw_candles(ax4, h4)
        style_ax(ax4, h4, L["h4"], "%m-%d %H:%M")
        x_dol = idx_near(h4, rec["dol_ts"])
        dol_tag = "BSL" if is_long else "SSL"
        ax4.hlines(rec["dol_lvl"], x_dol, len(h4) + 1.5, color=PURPLE, linestyle="--", linewidth=1.4, zorder=4)
        ax4.text(len(h4) + 0.2, rec["dol_lvl"], f"H4 {L['dol']} ({dol_tag}) {rec['dol_lvl']:,.2f}", fontsize=8.5, color=PURPLE, fontweight="bold", va="center", path_effects=HALO, zorder=6)
        x_now4 = idx_near(h4, rec["filled_ts"])
        ax4.axvline(x_now4, color=AMBER_DARK, linestyle=":", linewidth=1.1, alpha=0.8)

        # Panel 2: M15 (Aqua/Cyan #00bcd4 for M15 FVG per Color Guide)
        draw_candles(ax15, m15)
        f_fib = rec.get("fvg15_fib")
        fib_note = f" · Fib {f_fib[0]:.2f}–{f_fib[1]:.2f}" if f_fib else ""
        style_ax(ax15, m15, f"{L['m15_ctx']} · OTE FVG ({rec['fvg15_bot']:,.2f}–{rec['fvg15_top']:,.2f}{fib_note})", "%m-%d %H:%M")
        x_f15 = idx_near(m15, rec["fvg15_ts"])
        ax15.add_patch(patches.Rectangle((x_f15, rec["fvg15_bot"]), len(m15) - x_f15 + 1.2, rec["fvg15_top"] - rec["fvg15_bot"], facecolor=CYAN, alpha=0.14, edgecolor=CYAN, linewidth=1.0, zorder=1))
        ax15.text(x_f15 + 0.5, rec["fvg15_top"] + 3, f"M15 OTE FVG ({rec['fvg15_bot']:,.2f}–{rec['fvg15_top']:,.2f})", fontsize=8.5, color=CYAN_DARK, fontweight="bold", path_effects=HALO, zorder=6)
        rng = rec["m15_hi"] - rec["m15_lo"]
        if is_long:
            ote_lo, ote_hi = rec["m15_hi"] - 0.786 * rng, rec["m15_hi"] - 0.618 * rng
        else:
            ote_lo, ote_hi = rec["m15_lo"] + 0.618 * rng, rec["m15_lo"] + 0.786 * rng
        ax15.axhspan(ote_lo, ote_hi, color=AMBER, alpha=0.09, zorder=0)
        ax15.text(1, ote_hi + 2, L["ote"], fontsize=8.0, color=AMBER_DARK, fontweight="bold", path_effects=HALO, zorder=5)

        # Panel 3: M1
        draw_candles(ax1, m1)
        style_ax(ax1, m1, f"{L['m1_exec']} · Risk {rec['risk']:.2f} pts · BE +1.33R ({rec['be_px']:,.2f}) · +3R ({rec['tp_px']:,.2f})", "%H:%M")
        ax1.axhspan(rec["fvg15_bot"], rec["fvg15_top"], color=CYAN, alpha=0.11, zorder=0)
        x_sw = idx_near(m1, rec["choch_sw_ts"])
        x_ch = idx_near(m1, rec["choch_ts"])
        ch_col = PROFIT if is_long else LOSS
        ax1.hlines(rec["choch_lvl"], x_sw, x_ch + 2, color=ch_col, linewidth=1.3, linestyle="--", zorder=4)
        ax1.text(x_ch + 0.4, rec["choch_lvl"] + (2 if is_long else -3), f"M1 {L['choch']} ({rec['choch_ts'][11:16]})", fontsize=8.5, color=ch_col, fontweight="bold", path_effects=HALO, zorder=6)
        x_f1 = idx_near(m1, rec["fvg1_ts"])
        x_fill = idx_near(m1, rec["filled_ts"])
        x_tp = idx_near(m1, rec["tp_ts"])
        ax1.add_patch(patches.Rectangle((x_f1 - 0.4, rec["fvg1_bot"]), max(5, x_fill - x_f1 + 3), rec["fvg1_top"] - rec["fvg1_bot"], facecolor=OB_FILL, alpha=0.10, edgecolor=OB_EDGE, linewidth=0.9, zorder=1))
        add_trade_box(ax1, x_fill, max(x_tp + 2, x_fill + 6), rec["entry"], rec["stop"], rec["tp_px"], rec["be_px"], L)
        ax1.scatter([x_fill], [rec["entry"]], color=INK, s=42, zorder=7)
        ax1.scatter([x_tp], [rec["tp_px"]], color=BULL, s=50, marker="D", zorder=7)

        plt.tight_layout(rect=[0, 0, 1, 0.965])
        dest = (out_dir / L["subdir"] / "g32_mtf_real_nq.png") if L["subdir"] else (out_dir / "g32_mtf_real_nq.png")
        dest.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(dest, dpi=100, facecolor=BG_FIG)
        plt.close(fig)


def render_pb1_case(df_win: pd.DataFrame, case_id: str, rec: dict, out_dir: Path, ledger: dict) -> None:
    day = rec["day"]
    is_long = rec["dir"] == "long"
    leg = rec["m15_leg"]
    # Choose anchor timestamp for Study Mode ~60%
    if rec["type"] == "sniper_reentry":
        anchor_ts = rec["reentry"]["res"]["fill_ts"]
        post_bars = 26
        pre_bars = 40
    elif rec["res"]["outcome"] == "cancel":
        anchor_ts = rec["bos2"]
        post_bars = 24
        pre_bars = 38
    else:
        anchor_ts = rec["res"].get("fill_ts") or rec["choch"]
        post_bars = 24
        pre_bars = 38

    # Build M15 panel (~42 bars ending after exit so morning-open trades have rich prior-day context)
    t_exit_str = rec["reentry"]["res"]["exit_ts"] if rec["type"] == "sniper_reentry" else (rec["res"].get("exit_ts") or rec["res"].get("cancel_ts") or anchor_ts)
    t_exit = pd.Timestamp(t_exit_str).tz_convert(TZ_SP)

    m15_raw = df_win.loc[t_exit - pd.Timedelta(days=4):t_exit + pd.Timedelta(hours=1)]
    m15 = m15_raw.resample("15min", label="left", closed="left").agg(AGG).dropna()
    m15 = m15[m15["High"] > m15["Low"]].tail(42)

    today = df_win.loc[f"{day} 09:00":f"{day} 17:50"]
    setup_start = min(rec["prior_bos"], rec["prot"], (rec.get("choch_ob") or rec.get("ob"))[0])
    m1, x_frac = slice_study_window(today, anchor_ts, pre_bars=34, post_bars=22, setup_start_ts=setup_start, exit_ts=t_exit_str)

    be_px = round((rec["entry"] + 1.33 * rec["risk"] if is_long else rec["entry"] - 1.33 * rec["risk"]) / 5.0) * 5.0

    ledger[case_id] = {
        "file": f"win/{case_id}.png", "day": day, "contract": rec["contract"], "dir": rec["dir"],
        "type": rec["type"], "fib": rec["fib"], "entry": rec["entry"], "stop": rec["stop"],
        "risk": rec["risk"], "target": rec["target"], "be_px": be_px, "outcome": rec["res"]["outcome"],
        "entry_x_frac": x_frac,
    }
    if rec["type"] == "sniper_reentry":
        ledger[case_id]["reentry"] = rec["reentry"]

    for loc_key, L in LOCALES.items():
        fig, (ax15, ax1) = plt.subplots(2, 1, figsize=(14.0, 11.8), dpi=100, gridspec_kw={"height_ratios": [0.95, 1.45]})
        fig.patch.set_facecolor(BG_FIG)
        title = L["pb1_titles"][case_id]
        fig.suptitle(f"{title}  ·  {rec['contract']} ({day} · BRT)", fontsize=12.8, fontweight="bold", color=INK, y=0.985)

        # Panel 1: M15 Context + Fib 0 / 50% / 1
        draw_candles(ax15, m15)
        zone_lbl = f"Fib {rec['fib']:.3f} · M15 {leg['dir'].upper()} ({leg['orig_px']:,.0f} → {leg['ext_px']:,.0f})"
        style_ax(ax15, m15, f"{L['m15_ctx']} · {zone_lbl}", "%d/%m %H:%M")
        # Draw Fib 0, 50%, 1 lines
        eq = leg["eq"]
        ax15.axhline(leg["orig_px"], color=MUTED, linestyle=":", linewidth=0.9)
        ax15.axhline(leg["ext_px"], color=NAVY, linestyle="-.", linewidth=1.2)
        ax15.axhline(eq, color=AMBER, linestyle="--", linewidth=1.2)
        # Shade valid zone (Discount for bull, Premium for bear)
        z_lo, z_hi = min(leg["orig_px"], eq), max(leg["orig_px"], eq)
        ax15.axhspan(z_lo, z_hi, color=BULL if leg["dir"] == "bull" else BEAR, alpha=0.07, zorder=0)
        ax15.text(1, eq, f" {L['eq']} ({eq:,.0f})", fontsize=8.2, color=AMBER, fontweight="bold", va="bottom", path_effects=HALO, zorder=6)
        ax15.text(1, leg["ext_px"], f" M15 DOL / Fib 0 ({leg['ext_px']:,.0f})", fontsize=8.2, color=NAVY, fontweight="bold", va="bottom" if leg["dir"] == "bull" else "top", path_effects=HALO, zorder=6)
        # Shade M15 POI if present
        if leg.get("poi"):
            p_ts, p_lo, p_hi = leg["poi"]
            xp15 = idx_near(m15, p_ts)
            ax15.add_patch(patches.Rectangle((xp15 - 0.4, p_lo), len(m15) - xp15 + 1.5, p_hi - p_lo, facecolor=NAVY, alpha=0.11, edgecolor=NAVY, linewidth=0.8, zorder=1))
        # Mark M15 BOS & current M1 location
        x_m15_now = idx_near(m15, anchor_ts)
        ax15.scatter([x_m15_now], [rec["entry"]], color=PURPLE, s=55, zorder=7)
        ax15.axvline(x_m15_now, color=PURPLE, linestyle=":", linewidth=1.0, alpha=0.7)

        # Panel 2: M1 Execution
        draw_candles(ax1, m1)
        sub_m1 = f"{L['m1_exec']} · Risk {rec['risk']:.0f} pts · BE +1.33R ({be_px:,.0f}) · Target +3R ({rec['target']:,.0f})"
        if rec["type"] == "risk_mt50":
            sub_m1 = f"{L['m1_exec']} · Edge R:R {rec['edge_rr']}R (<3R) → 50% MT R:R {rec['mt_rr']}R (Risk {rec['risk']:.0f} pts)"
        elif rec["type"] == "veto_loc":
            sub_m1 = f"{L['m1_exec']} · {L['veto']} — Fib {rec['fib']:.3f} (< 0.50)"
        elif rec["type"] == "sniper_reentry":
            re = rec["reentry"]
            sub_m1 = f"{L['m1_exec']} · {L['sniper1']} ({rec['risk']:.0f} pts) → {L['reentry']} (+3R · {re['risk']:.0f} pts) = +2R Net"
        style_ax(ax1, m1, sub_m1, "%H:%M")

        # Mark Prior BOS, CHoCH, and (if present) M1 BOS
        x_pb = idx_near(m1, rec["prior_bos"])
        if 0 <= x_pb < len(m1):
            pb_lvl = float(today.loc[pd.Timestamp(rec["prior_bos"]).tz_convert(TZ_SP), "Close"])
            ax1.text(x_pb, pb_lvl, f" {L['prior_bos']}", fontsize=7.6, color=MUTED, fontweight="bold", va="top" if is_long else "bottom", path_effects=HALO, zorder=5)
        x_prot = idx_near(m1, rec["prot"])
        x_ch = idx_near(m1, rec["choch"])
        ch_lvl = float(today.loc[pd.Timestamp(rec["prot"]).tz_convert(TZ_SP), "High" if is_long else "Low"])
        if 0 <= x_prot < len(m1) and 0 <= x_ch < len(m1):
            ax1.hlines(ch_lvl, x_prot, x_ch + 2, color=BULL if is_long else BEAR, linewidth=1.3, linestyle="--", zorder=4)
            ax1.text(x_ch + 0.4, ch_lvl, f" {L['choch']} ({rec['choch'][11:16]})", fontsize=8.3, color=BULL if is_long else BEAR, fontweight="bold", va="bottom" if is_long else "top", path_effects=HALO, zorder=6)
        if "bos2" in rec:
            x_b2 = idx_near(m1, rec["bos2"])
            if 0 <= x_b2 < len(m1):
                b2_px = float(today.loc[pd.Timestamp(rec["bos2"]).tz_convert(TZ_SP), "Close"])
                ax1.scatter([x_b2], [b2_px], color=TEAL, s=30, zorder=6)
                ax1.text(x_b2 + 0.3, b2_px, f" M1 {L['bos']} ({rec['bos2'][11:16]})", fontsize=7.9, color=TEAL, fontweight="bold", va="bottom" if is_long else "top", path_effects=HALO, zorder=6)

        # Mark OB box (Gray/Black per Color Guide: #000000 10% fill, #808080 border)
        ob_tuple = rec.get("choch_ob") or rec.get("ob")
        ob_ts, ob_lo, ob_hi = ob_tuple
        x_ob = idx_near(m1, ob_ts)
        ax1.add_patch(patches.Rectangle((x_ob - 0.4, ob_lo), max(6, len(m1) - x_ob), ob_hi - ob_lo, facecolor=OB_FILL, alpha=0.10, edgecolor=OB_EDGE, linewidth=0.95, zorder=1))
        ax1.text(x_ob, ob_hi if is_long else ob_lo, f" {L['choch_ob'] if 'bos_ob' in rec else L['ob']} ({ob_lo:,.0f}–{ob_hi:,.0f})", fontsize=8.0, color=INK, fontweight="bold", va="bottom" if is_long else "top", path_effects=HALO, zorder=6)

        # If Sniper, also mark BOS OB
        if "bos_ob" in rec:
            b_ts, b_lo, b_hi = rec["bos_ob"]
            x_bo = idx_near(m1, b_ts)
            ax1.add_patch(patches.Rectangle((x_bo - 0.4, b_lo), max(5, len(m1) - x_bo - 2), b_hi - b_lo, facecolor=OB_FILL, alpha=0.10, edgecolor=OB_EDGE, linewidth=0.95, zorder=1))
            ax1.text(x_bo, b_hi if is_long else b_lo, f" {L['bos_ob']} ({b_lo:,.0f}–{b_hi:,.0f})", fontsize=8.0, color=MUTED, fontweight="bold", va="bottom" if is_long else "top", path_effects=HALO, zorder=6)

        # Trade box(es)
        if rec["type"] == "sniper_reentry":
            x_f1 = idx_near(m1, rec["res"]["fill_ts"])
            x_e1 = idx_near(m1, rec["res"]["exit_ts"])
            add_trade_box(ax1, x_f1, max(x_e1 + 1, x_f1 + 4), rec["entry"], rec["stop"], rec["target"], None, L, label_prefix="S1 ")
            re = rec["reentry"]
            x_f2 = idx_near(m1, re["res"]["fill_ts"])
            x_e2 = idx_near(m1, re["res"]["exit_ts"])
            re_be = round((re["entry"] + 1.33 * re["risk"] if is_long else re["entry"] - 1.33 * re["risk"]) / 5.0) * 5.0
            add_trade_box(ax1, x_f2, max(x_e2 + 2, x_f2 + 6), re["entry"], re["stop"], re["target"], re_be, L, label_prefix="R2 ")
            ax1.scatter([x_f1, x_f2], [rec["entry"], re["entry"]], color=INK, s=40, zorder=7)
            ax1.scatter([x_e1], [rec["stop"]], color=BEAR, s=46, marker="x", zorder=7)
            ax1.scatter([x_e2], [re["target"]], color=BULL, s=50, marker="D", zorder=7)
        elif rec["res"]["outcome"] == "cancel":
            x_b2 = idx_near(m1, rec["bos2"])
            x_cn = idx_near(m1, rec["res"]["cancel_ts"])
            add_trade_box(ax1, x_b2, max(x_cn + 2, x_b2 + 6), rec["entry"], rec["stop"], rec["target"], be_px, L)
            ax1.scatter([x_cn], [rec["target"]], color=AMBER, s=55, marker="s", zorder=7)
            ax1.text(x_cn, rec["target"], f"  {L['cancel']}", fontsize=8.5, color=AMBER, fontweight="bold", va="bottom", path_effects=HALO, zorder=7)
        else:
            x_f = idx_near(m1, rec["res"]["fill_ts"])
            x_e = idx_near(m1, rec["res"]["exit_ts"])
            add_trade_box(ax1, x_f, max(x_e + 2, x_f + 6), rec["entry"], rec["stop"], rec["target"], be_px, L)
            ax1.scatter([x_f], [rec["entry"]], color=INK, s=42, zorder=7)
            if rec["res"]["outcome"] == "win":
                ax1.scatter([x_e], [rec["target"]], color=BULL, s=50, marker="D", zorder=7)
            elif rec["res"]["outcome"] == "be":
                ax1.scatter([x_e], [rec["entry"]], color=AMBER, s=50, marker="o", zorder=7)
            else:
                ax1.scatter([x_e], [rec["stop"]], color=BEAR, s=50, marker="x", zorder=7)
            if rec["type"] == "veto_loc":
                ax1.text(x_f, rec["stop"], f"  {L['veto']} (Fib {rec['fib']:.3f})", fontsize=9.0, color=BEAR, fontweight="bold", va="top", path_effects=HALO, zorder=7)

        plt.tight_layout(rect=[0, 0, 1, 0.962])
        dest = (out_dir / L["subdir"] / "win" / f"{case_id}.png") if L["subdir"] else (out_dir / "win" / f"{case_id}.png")
        dest.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(dest, dpi=100, facecolor=BG_FIG)
        plt.close(fig)


def render_pb2_case(df_nq: pd.DataFrame, case_id: str, rec: dict, out_dir: Path, ledger: dict) -> None:
    day = rec["day"]
    is_chop = case_id == "pb2_12_chop"
    is_long = rec["dir"] == "long"
    t_trig = pd.Timestamp(rec["ts"]).tz_convert(TZ_NY)

    # M15 context: 24h prior up to trigger + 2h
    m15 = df_nq.loc[t_trig - pd.Timedelta(hours=24):t_trig + pd.Timedelta(hours=2)].resample("15min", label="left", closed="left").agg(AGG).dropna().tail(54)

    # M1 day window
    day_m1 = df_nq.loc[f"{day} 08:00":f"{day} 15:30"]
    if is_chop:
        m1 = df_nq.loc[f"{day} 09:20":f"{day} 10:55"]
        x_frac = round(idx_near(m1, rec["ts"]) / max(1, len(m1) - 1), 3)
    else:
        t_ex_str = rec["res"]["exit_ts"]
        setup_s = None
        if "fpfvg" in rec:
            setup_s = rec["fpfvg"]["c2"]
        elif "fvg1" in rec:
            setup_s = rec["fvg1"]["c2"]
        elif "bb" in rec:
            setup_s = rec["bb"]["ts"]
        elif "news_fvg" in rec:
            setup_s = rec["news_fvg"]["c2"]
        elif "cont_fvg" in rec:
            setup_s = rec["cont_fvg"]["c2"]
        m1, x_frac = slice_study_window(day_m1, rec["ts"], pre_bars=34, post_bars=22, setup_start_ts=setup_s, exit_ts=t_ex_str)

    ledger[case_id] = {
        "file": f"mnq/{case_id}.png", "day": day, "dir": rec["dir"], "setup": rec["setup"],
        "ts": rec["ts"], "entry_x_frac": x_frac,
    }
    if not is_chop:
        ledger[case_id].update({
            "entry": rec["entry"], "stop": rec["stop"], "risk": rec["risk"],
            "one_r": rec["res"]["one_r"], "two_r": rec["res"]["two_r"],
            "dol": rec["dol"], "outcome": rec["res"]["outcome"], "bar_r": rec["bar_r"],
        })

    for loc_key, L in LOCALES.items():
        fig, (ax15, ax1) = plt.subplots(2, 1, figsize=(14.0, 11.8), dpi=100, gridspec_kw={"height_ratios": [0.92, 1.48]})
        fig.patch.set_facecolor(BG_FIG)
        title = L["pb2_titles"][case_id]
        fig.suptitle(f"{title}  ·  CME NQ/MNQ ({day} · ET)", fontsize=12.6, fontweight="bold", color=INK, y=0.985)

        # Panel 1: M15 Context (Opens + DOL + Active 15m FVG if barrier)
        draw_candles(ax15, m15)
        if is_chop:
            style_ax(ax15, m15, f"{L['m15_ctx']} · Opens 00:00 ({rec['opens']['00:00']:,.2f}) / 08:30 ({rec['opens']['08:30']:,.2f}) / 09:30 ({rec['opens']['09:30']:,.2f})", "%m-%d %H:%M")
        else:
            dol_name, dol_px, dol_r = rec["dol"]
            style_ax(ax15, m15, f"{L['m15_ctx']} · {L['dol']}: {dol_name} {dol_px:,.2f} ({dol_r:.2f}R)", "%m-%d %H:%M")
            ax15.axhline(dol_px, color=NAVY, linestyle="-.", linewidth=1.3, zorder=4)
            ax15.text(1, dol_px, f" {L['dol']}: {dol_name} ({dol_px:,.2f} · {dol_r:.2f}R)", fontsize=8.3, color=NAVY, fontweight="bold", va="bottom" if is_long else "top", path_effects=HALO, zorder=6)

        # Plot Opens on M15
        for oname, opx in rec["opens"].items():
            ax15.axhline(opx, color=AMBER if oname == "00:00" else MUTED, linestyle=":", linewidth=0.9, alpha=0.85)
        x_now15 = idx_near(m15, rec["ts"])
        ax15.axvline(x_now15, color=PURPLE, linestyle=":", linewidth=1.0, alpha=0.75)

        # Panel 2: M1 Execution
        draw_candles(ax1, m1)
        if is_chop:
            style_ax(ax1, m1, f"{L['m1_exec']} · {L['chop']} ({rec['ts'][11:16]} ET) · 5 Traversals", "%H:%M")
            # Draw FPFVG
            fp = rec["fpfvg"]
            x_fp = idx_near(m1, fp["c2"])
            ax1.add_patch(patches.Rectangle((x_fp, fp["lo"]), len(m1) - x_fp + 1, fp["hi"] - fp["lo"], facecolor=BEAR, alpha=0.16, edgecolor=BEAR, linewidth=1.0, zorder=1))
            ax1.text(x_fp + 0.5, fp["hi"] + 3, f"{L['fpfvg']} ({fp['lo']:,.2f}–{fp['hi']:,.2f})", fontsize=8.3, color=BEAR, fontweight="bold", path_effects=HALO, zorder=6)
            # X and Y walls
            ax1.axhline(rec["wall_x"], color=NAVY, linestyle="--", linewidth=1.1)
            ax1.text(1, rec["wall_x"], f" {L['wall_x']} ({rec['wall_x']:,.2f})", fontsize=8.2, color=NAVY, fontweight="bold", va="bottom", path_effects=HALO, zorder=6)
            ax1.axhline(rec["wall_y"], color=NAVY, linestyle="--", linewidth=1.1)
            ax1.text(1, rec["wall_y"], f" {L['wall_y']} ({rec['wall_y']:,.2f})", fontsize=8.2, color=NAVY, fontweight="bold", va="top", path_effects=HALO, zorder=6)
            # Mark traversals
            for ti, (tts, tdir, tpx) in enumerate(rec["traversals"], 1):
                xt = idx_near(m1, tts)
                if 0 <= xt < len(m1):
                    col = BEAR if ti == 2 else AMBER
                    ax1.scatter([xt], [tpx], color=col, s=48, zorder=7)
                    lbl = f" #{ti} {L['chop']}" if ti == 2 else f" #{ti}"
                    ax1.text(xt, tpx + (6 if tdir == "up" else -10), lbl, fontsize=8.0, color=col, fontweight="bold", path_effects=HALO, zorder=7)
        else:
            sub_m1 = f"{L['m1_exec']} · Risk {rec['risk']:.2f} pts · BE +1R ({rec['res']['one_r']:,.2f}) · Target +2R ({rec['res']['two_r']:,.2f})"
            if case_id == "pb2_11_veto_barrier":
                sub_m1 = f"{L['m1_exec']} · {L['veto']} — {L['barrier']} (0.60R < 1.00R)"
            style_ax(ax1, m1, sub_m1, "%H:%M")

            # Draw Opens within M1 y-range
            ymin, ymax = float(m1["Low"].min()), float(m1["High"].max())
            pad = (ymax - ymin) * 0.25
            for oname, opx in rec["opens"].items():
                if ymin - pad <= opx <= ymax + pad:
                    ax1.axhline(opx, color=AMBER if oname == "00:00" else MUTED, linestyle=":", linewidth=0.95, alpha=0.85)
                    ax1.text(0.5, opx, f" {oname} ({opx:,.2f})", fontsize=7.6, color=AMBER if oname == "00:00" else MUTED, va="bottom", path_effects=HALO, zorder=5)

            # Draw specific zone (FPFVG #f23645 / Cont FVG #00bcd4 / BPR #673ab7 / Breaker #ff9800 / News FVG #00bcd4)
            if "fpfvg" in rec:
                fp = rec["fpfvg"]
                xfp = idx_near(m1, fp["c2"])
                ax1.add_patch(patches.Rectangle((xfp, fp["lo"]), max(6, len(m1) - xfp), fp["hi"] - fp["lo"], facecolor=BEAR, alpha=0.12, edgecolor=BEAR, linewidth=0.95, zorder=1))
                ax1.hlines((fp["lo"] + fp["hi"]) / 2.0, xfp, max(xfp + 6, len(m1)), color=BEAR, linewidth=0.7, linestyle=":", zorder=2)
                ax1.text(xfp + 0.3, fp["hi"] + 1.5, f"{L['fpfvg']} ({fp['lo']:,.2f}–{fp['hi']:,.2f})", fontsize=8.0, color=BEAR, fontweight="bold", path_effects=HALO, zorder=6)
            if "cont_fvg" in rec:
                cf = rec["cont_fvg"]
                xcf = idx_near(m1, cf["c2"])
                ax1.add_patch(patches.Rectangle((xcf, cf["lo"]), max(6, len(m1) - xcf), cf["hi"] - cf["lo"], facecolor=CYAN, alpha=0.14, edgecolor=CYAN, linewidth=0.95, zorder=1))
                ax1.text(xcf + 0.3, cf["hi"] + 1.5, f"{L['cont_fvg']} ({cf['lo']:,.2f}–{cf['hi']:,.2f})", fontsize=8.0, color=CYAN_DARK, fontweight="bold", path_effects=HALO, zorder=6)
                ax1.axhline(rec["bos_lvl"], color=PROFIT if is_long else LOSS, linestyle="--", linewidth=1.0)
                ax1.text(max(1, xcf - 6), rec["bos_lvl"], f" {L['bos']} ({rec['bos_lvl']:,.2f})", fontsize=8.0, color=PROFIT if is_long else LOSS, fontweight="bold", va="bottom", path_effects=HALO, zorder=6)
            if "bpr" in rec:
                bpr = rec["bpr"]
                f1, f2 = rec["fvg1"], rec["fvg2"]
                x1f, x2f = idx_near(m1, f1["c2"]), idx_near(m1, f2["c2"])
                ax1.add_patch(patches.Rectangle((x1f, f1["lo"]), max(6, len(m1) - x1f), f1["hi"] - f1["lo"], facecolor=CYAN, alpha=0.10, edgecolor=CYAN, linestyle="--", linewidth=0.75, zorder=1))
                ax1.add_patch(patches.Rectangle((x2f, f2["lo"]), max(6, len(m1) - x2f), f2["hi"] - f2["lo"], facecolor=CYAN, alpha=0.10, edgecolor=CYAN, linestyle="--", linewidth=0.75, zorder=1))
                ax1.add_patch(patches.Rectangle((x1f, bpr["lo"]), max(6, len(m1) - x1f), bpr["hi"] - bpr["lo"], facecolor=PURPLE, alpha=0.18, edgecolor=PURPLE, linewidth=1.2, zorder=2))
                ax1.text(x1f + 0.3, bpr["hi"] + 1.5, f"{L['bpr']} ({bpr['lo']:,.2f}–{bpr['hi']:,.2f})", fontsize=8.2, color=PURPLE, fontweight="bold", path_effects=HALO, zorder=6)
            if "bb" in rec:
                bb = rec["bb"]
                xbb = idx_near(m1, bb["ts"])
                ax1.add_patch(patches.Rectangle((xbb, bb["lo"]), max(6, len(m1) - xbb), bb["hi"] - bb["lo"], facecolor=AMBER, alpha=0.16, edgecolor=AMBER, linewidth=1.0, zorder=1))
                if "fvg" in rec:
                    uf = rec["fvg"]
                    xuf = idx_near(m1, uf["c2"])
                    ax1.add_patch(patches.Rectangle((xuf, uf["lo"]), max(6, len(m1) - xuf), uf["hi"] - uf["lo"], facecolor=CYAN, alpha=0.14, edgecolor=CYAN, linestyle="--", linewidth=0.85, zorder=1))
                if "sweep" in rec:
                    xsb = idx_near(m1, rec["sweep"]["b_ts"])
                    ax1.scatter([xsb], [rec["sweep"]["b_px"]], color=PURPLE, s=42, zorder=7)
                    ax1.text(xsb, rec["sweep"]["b_px"], f" {L['sweep']}", fontsize=7.8, color=PURPLE, fontweight="bold", va="bottom" if not is_long else "top", path_effects=HALO, zorder=7)
                ax1.text(xbb + 0.3, bb["hi"] + 1.5, f"{L['breaker']} ({bb['lo']:,.2f}–{bb['hi']:,.2f})", fontsize=8.2, color=AMBER_DARK, fontweight="bold", path_effects=HALO, zorder=6)
            if "news_fvg" in rec:
                nf = rec["news_fvg"]
                xnf = idx_near(m1, nf["c2"])
                ax1.add_patch(patches.Rectangle((xnf, nf["lo"]), max(6, len(m1) - xnf), nf["hi"] - nf["lo"], facecolor=CYAN, alpha=0.14, edgecolor=CYAN, linewidth=1.0, zorder=1))
                ax1.text(xnf + 0.3, nf["hi"] + 1.5, f"{L['news_fvg']} ({nf['lo']:,.2f}–{nf['hi']:,.2f})", fontsize=8.2, color=CYAN_DARK, fontweight="bold", path_effects=HALO, zorder=6)
            if "swept" in rec:
                sname, spx, _ = rec["swept"]
                ax1.axhline(spx, color=PURPLE, linestyle="-.", linewidth=1.1)
                ax1.text(1, spx, f" {L['sweep']}: {sname} ({spx:,.2f})", fontsize=8.0, color=PURPLE, fontweight="bold", va="bottom", path_effects=HALO, zorder=6)
            if case_id == "pb2_11_veto_barrier":
                bar_px = rec["entry"] + rec["bar_r"] * rec["risk"]
                ax1.axhline(bar_px, color=BEAR, linestyle="-.", linewidth=1.4, zorder=5)
                ax1.text(1, bar_px, f" {L['barrier']} (15m FVG @ 0.60R · {bar_px:,.2f})", fontsize=8.4, color=BEAR, fontweight="bold", va="bottom", path_effects=HALO, zorder=6)

            # Trade box
            xt = idx_near(m1, rec["ts"])
            xe = idx_near(m1, rec["res"]["exit_ts"])
            add_trade_box(ax1, xt, max(xe + 2, xt + 6), rec["entry"], rec["stop"], rec["res"]["two_r"], rec["res"]["one_r"], L)
            ax1.scatter([xt], [rec["entry"]], color=INK, s=42, zorder=7)
            if rec["res"]["outcome"] == "win":
                ax1.scatter([xe], [rec["res"]["two_r"]], color=BULL, s=50, marker="D", zorder=7)
            elif rec["res"]["outcome"] == "be":
                ax1.scatter([xe], [rec["entry"]], color=AMBER, s=50, marker="o", zorder=7)
            else:
                ax1.scatter([xe], [rec["stop"]], color=BEAR, s=50, marker="x", zorder=7)

        plt.tight_layout(rect=[0, 0, 1, 0.962])
        dest = (out_dir / L["subdir"] / "mnq" / f"{case_id}.png") if L["subdir"] else (out_dir / "mnq" / f"{case_id}.png")
        dest.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(dest, dpi=100, facecolor=BG_FIG)
        plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description="Render 23 real historical multi-panel trade charts across 3 locales.")
    ap.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parent / "case_manifest.json")
    ap.add_argument("--win-data", type=Path, required=True)
    ap.add_argument("--win-hist", type=Path, required=True)
    ap.add_argument("--nq-data", type=Path, required=True)
    ap.add_argument("--nq-ext", type=Path, default=None)
    ap.add_argument("--out-dir", type=Path, default=Path("assets/img"))
    ap.add_argument("--ledger-out", type=Path, required=True)
    args = ap.parse_args()

    manifest = json.loads(args.manifest.read_text())
    print("Loading WIN & NQ datasets...")
    df_win = load_win(args.win_data, args.win_hist)
    df_nq = load_nq(args.nq_data, args.nq_ext)

    ledger: dict[str, Any] = {}
    print("Rendering g32 (H4 -> M15 -> M1)...")
    render_g32(df_nq, manifest["g32"], args.out_dir, ledger)

    print("Rendering 10 Playbook 1 (WIN) cases x 3 locales...")
    for cid, rec in manifest["pb1"].items():
        render_pb1_case(df_win, cid, rec, args.out_dir, ledger)

    print("Rendering 12 Playbook 2 (NQ/MNQ) cases x 3 locales...")
    for cid, rec in manifest["pb2"].items():
        render_pb2_case(df_nq, cid, rec, args.out_dir, ledger)

    args.ledger_out.parent.mkdir(parents=True, exist_ok=True)
    args.ledger_out.write_text(json.dumps(ledger, indent=2, default=str))
    print(f"Done! Rendered 23 x 3 = 69 PNGs. Ledger -> {args.ledger_out}")


if __name__ == "__main__":
    main()
