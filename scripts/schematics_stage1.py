#!/usr/bin/env python3
"""Stage 1 Foundations schematics (12 diagrams x 3 locales = 36 SVGs).

Every market-structure swing/pullback is programmatically verified to have
>= 3-4 completely isolated opposite-color candles with zero shared pivot bars.
"""
from __future__ import annotations

from typing import Callable

from schematics_engine import (
    AMBER,
    BLUE,
    GREEN,
    INK,
    MUTED,
    ORANGE,
    PURPLE,
    RED,
    RED_BRIGHT,
    TEAL,
    Candle,
    Panel,
    SVGDoc,
    SeriesBuilder,
    validate_break,
    validate_fvg,
    validate_swings,
)


# ============================================================================
# 1. f01_estrutura (1440x620)
# ============================================================================
F01_TEXT = {
    "pt-br": {
        "title": "Swings e Tendência: Topos/Fundos Ascendentes × Descendentes",
        "sub": "A base da leitura estrutural — acompanhe pullbacks válidos (≥ 3–4 velas isoladas) e rompimentos de corpo (BOS)",
        "p1": "1. Tendência de Alta · HH (topos) e HL (fundos) ascendentes",
        "p2": "2. Tendência de Baixa · LH (topos) e LL (fundos) descendentes",
        "f1": "Na alta, cada BOS de corpo acima do topo anterior (H → HH) confirma a tendência e eleva o piso protegido (HL).",
        "f2": "Na baixa, cada BOS de corpo abaixo do fundo anterior (L → LL) confirma a tendência e rebaixa o teto protegido (LH).",
    },
    "en-us": {
        "title": "Swings & Trend: Rising vs. Falling Market Structure",
        "sub": "The backbone of structure — track valid isolated pullbacks (≥ 3–4 candles) and body-close continuations (BOS)",
        "p1": "1. Uptrend · Rising HH (Higher Highs) & HL (Higher Lows)",
        "p2": "2. Downtrend · Falling LH (Lower Highs) & LL (Lower Lows)",
        "f1": "In an uptrend, each body-close BOS above the prior high (H → HH) confirms continuation and raises the protected floor (HL).",
        "f2": "In a downtrend, each body-close BOS below the prior low (L → LL) confirms continuation and lowers the protected ceiling (LH).",
    },
    "es-latam": {
        "title": "Swings y Tendencia: Máximos/Mínimos Ascendentes × Descendentes",
        "sub": "La base estructural — sigue retrocesos válidos (≥ 3–4 velas aisladas) y rupturas con cuerpo (BOS)",
        "p1": "1. Tendencia Alcista · HH (máximos) y HL (mínimos) ascendentes",
        "p2": "2. Tendencia Bajista · LH (máximos) y LL (mínimos) descendentes",
        "f1": "En tendencia alcista, cada BOS con cuerpo sobre el máximo previo (H → HH) confirma continuidad y sube el piso protegido (HL).",
        "f2": "En tendencia bajista, cada BOS con cuerpo bajo el mínimo previo (L → LL) confirma continuidad y baja el techo protegido (LH).",
    },
}


def build_f01(loc: str) -> str:
    t = F01_TEXT[loc]
    doc = SVGDoc(1440, 620, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1: Uptrend — L -> H(4) -> 4-bar PB HL(8) -> BOS(11) -> HH(13) -> 4-bar PB HL(17) -> BOS(20) -> HH(22)
    b1 = SeriesBuilder(12.0)
    b1.leg(48.0, 5, end_hi=50.5)             # 0..4 (H at 4 = 50.5)
    b1.leg(28.0, 4, end_lo=25.5)             # 5..8 (4 bear PB bars -> HL at 8 = 25.5)
    b1.leg(70.0, 5, end_hi=73.0)             # 9..13 (BOS around 11, HH at 13 = 73.0)
    b1.leg(49.0, 4, end_lo=46.5)             # 14..17 (4 bear PB bars -> HL at 17 = 46.5)
    b1.leg(90.0, 5, end_hi=93.0)             # 18..22 (BOS around 20, HH at 22 = 93.0)
    c1 = b1.build()
    bos1 = next(i for i in range(9, 14) if c1[i][3] > c1[4][1])
    bos2 = next(i for i in range(18, 23) if c1[i][3] > c1[13][1])
    validate_swings(c1, [(4, "H"), (8, "L"), (13, "H"), (17, "L")], name="f01_p1", min_gap=4, min_opp_candles=4)
    validate_break(c1, 4, bos1, "bull", name="f01_p1", label="BOS1")
    validate_break(c1, 13, bos2, "bull", name="f01_p1", label="BOS2")

    p1 = Panel(36, 128, 696, 514, len(c1), 4, 100)
    doc.grid(p1)
    doc.candles(p1, c1)
    doc.struct_line(p1, 4, bos1 + 0.6, c1[4][1], "BOS", color=GREEN, above=True)
    doc.struct_line(p1, 13, bos2 + 0.6, c1[13][1], "BOS", color=GREEN, above=True)
    doc.text(p1.cx(0), p1.py(c1[0][2]) + 15, "L", color=MUTED, size=11, weight=800, anchor="middle")
    doc.text(p1.cx(4), p1.py(c1[4][1]) - 9, "H", color=INK, size=11, weight=800, anchor="middle")
    doc.text(p1.cx(8), p1.py(c1[8][2]) + 15, "HL", color=GREEN, size=11, weight=800, anchor="middle")
    doc.text(p1.cx(13), p1.py(c1[13][1]) - 9, "HH", color=GREEN, size=11, weight=800, anchor="middle")
    doc.text(p1.cx(17), p1.py(c1[17][2]) + 15, "HL", color=GREEN, size=11, weight=800, anchor="middle")
    doc.text(p1.cx(22), p1.py(c1[22][1]) - 9, "HH", color=GREEN, size=11, weight=800, anchor="middle")

    # Panel 2: Downtrend — H -> L(4) -> 4-bar PB LH(8) -> BOS(11) -> LL(13) -> 4-bar PB LH(17) -> BOS(20) -> LL(22)
    b2 = SeriesBuilder(88.0)
    b2.leg(52.0, 5, end_lo=49.5)             # 0..4 (L at 4 = 49.5)
    b2.leg(72.0, 4, end_hi=74.5)             # 5..8 (4 bull PB bars -> LH at 8 = 74.5)
    b2.leg(30.0, 5, end_lo=27.0)             # 9..13 (LL at 13 = 27.0)
    b2.leg(51.0, 4, end_hi=53.5)             # 14..17 (4 bull PB bars -> LH at 17 = 53.5)
    b2.leg(11.0, 5, end_lo=8.0)              # 18..22 (LL at 22 = 8.0)
    c2 = b2.build()
    dbos1 = next(i for i in range(9, 14) if c2[i][3] < c2[4][2])
    dbos2 = next(i for i in range(18, 23) if c2[i][3] < c2[13][2])
    validate_swings(c2, [(4, "L"), (8, "H"), (13, "L"), (17, "H")], name="f01_p2", min_gap=4, min_opp_candles=4)
    validate_break(c2, 4, dbos1, "bear", name="f01_p2", label="BOS1")
    validate_break(c2, 13, dbos2, "bear", name="f01_p2", label="BOS2")

    p2 = Panel(746, 128, 1404, 514, len(c2), 0, 96)
    doc.grid(p2)
    doc.candles(p2, c2)
    doc.struct_line(p2, 4, dbos1 + 0.6, c2[4][2], "BOS", color=RED, above=False)
    doc.struct_line(p2, 13, dbos2 + 0.6, c2[13][2], "BOS", color=RED, above=False)
    doc.text(p2.cx(0), p2.py(c2[0][1]) - 9, "H", color=MUTED, size=11, weight=800, anchor="middle")
    doc.text(p2.cx(4), p2.py(c2[4][2]) + 15, "L", color=INK, size=11, weight=800, anchor="middle")
    doc.text(p2.cx(8), p2.py(c2[8][1]) - 9, "LH", color=RED, size=11, weight=800, anchor="middle")
    doc.text(p2.cx(13), p2.py(c2[13][2]) + 15, "LL", color=RED, size=11, weight=800, anchor="middle")
    doc.text(p2.cx(17), p2.py(c2[17][1]) - 9, "LH", color=RED, size=11, weight=800, anchor="middle")
    doc.text(p2.cx(22), p2.py(c2[22][2]) + 15, "LL", color=RED, size=11, weight=800, anchor="middle")

    doc.baseline(36, 696, 536)
    doc.baseline(746, 1404, 536)
    doc.footer_box(36, 696, 554, t["f1"], tone="green")
    doc.footer_box(746, 1404, 554, t["f2"], tone="red")
    return doc.to_svg()


# ============================================================================
# 2. g15_choch_sem_bos (1800x680) — All 3 post-CHoCH paths (Reversal, Congestion, Failed)
# ============================================================================
G15_TEXT = {
    "pt-br": {
        "title": "O Que Acontece Depois de um CHoCH: os 3 Caminhos",
        "sub": "Um CHoCH não confirma reversão — ele abre uma potencial congestão (range). Só um novo BOS de corpo confirma a nova tendência",
        "p1": "1. Reversão Confirmada (CHoCH → Pullback → BOS)",
        "p2": "2. Congestão / Range (CHoCHs alternados sem BOS)",
        "p3": "3. CHoCH Falho (Sweep → retoma tendência antiga)",
        "orig": "HH (origem)",
        "orig_ok": "Origem respeitada",
        "c1": "① CHoCH ↓",
        "c2": "② Pullback → LH",
        "c3": "③ Novo BOS (confirma)",
        "f1_lbl": "Fundo 1",
        "rng_box": "CONGESTÃO / RANGE (SEM BOS)",
        "rng_c1": "① CHoCH ↓",
        "rng_c2": "② CHoCH ↑",
        "rng_c3": "③ CHoCH ↓",
        "rng_warn": "Sem BOS = Range (não opere continuação)",
        "fail_c1": "① CHoCH (só sweep)",
        "fail_c2": "② Rompe origem → CHoCH falhou",
        "never_bos": "Nunca fechou abaixo (sem BOS)",
        "foot1": "Virada só confirma no ③ novo BOS abaixo do Fundo 1 após pullback (LH).",
        "foot2": "CHoCHs alternados sem BOS = range; virar a mão cedo demais gera stops.",
        "foot3": "Sem BOS abaixo do Fundo 1, romper HH prova que o CHoCH foi só sweep.",
    },
    "en-us": {
        "title": "What Happens After a CHoCH: The 3 Outcomes",
        "sub": "A CHoCH does not confirm a reversal — it opens a potential range (congestion). Only a new body-close BOS confirms the new trend",
        "p1": "1. Confirmed Reversal (CHoCH → Pullback → BOS)",
        "p2": "2. Congestion / Range (Alternating CHoCHs, No BOS)",
        "p3": "3. Failed CHoCH (Sweep → Old Trend Resumes)",
        "orig": "HH (origin)",
        "orig_ok": "Origin respected",
        "c1": "① CHoCH ↓",
        "c2": "② Pullback → LH",
        "c3": "③ New BOS (confirms)",
        "f1_lbl": "Low 1",
        "rng_box": "CONGESTION / RANGE (NO BOS)",
        "rng_c1": "① CHoCH ↓",
        "rng_c2": "② CHoCH ↑",
        "rng_c3": "③ CHoCH ↓",
        "rng_warn": "No BOS = Range (do not trade continuation)",
        "fail_c1": "① CHoCH (just sweep)",
        "fail_c2": "② Breaks origin → CHoCH failed",
        "never_bos": "Never closed below (no BOS)",
        "foot1": "Reversal only confirms on ③ new BOS below Low 1 after a valid LH pullback.",
        "foot2": "Alternating CHoCHs with no BOS = range; flipping early gets you chopped.",
        "foot3": "With no BOS below Low 1, clearing HH proves the CHoCH was just a sweep.",
    },
    "es-latam": {
        "title": "Qué Pasa Después de un CHoCH: los 3 Caminos",
        "sub": "Un CHoCH no confirma reversión — abre una potencial congestión (rango). Solo un nuevo BOS de cuerpo confirma la nueva tendencia",
        "p1": "1. Reversión Confirmada (CHoCH → Retroceso → BOS)",
        "p2": "2. Congestión / Rango (CHoCHs alternados sin BOS)",
        "p3": "3. CHoCH Fallido (Sweep → retoma tendencia previa)",
        "orig": "HH (origen)",
        "orig_ok": "Origen respetado",
        "c1": "① CHoCH ↓",
        "c2": "② Retroceso → LH",
        "c3": "③ Nuevo BOS (confirma)",
        "f1_lbl": "Mínimo 1",
        "rng_box": "CONGESTIÓN / RANGO (SIN BOS)",
        "rng_c1": "① CHoCH ↓",
        "rng_c2": "② CHoCH ↑",
        "rng_c3": "③ CHoCH ↓",
        "rng_warn": "Sin BOS = Rango (no operes continuación)",
        "fail_c1": "① CHoCH (solo sweep)",
        "fail_c2": "② Rompe origen → CHoCH falló",
        "never_bos": "Nunca cerró debajo (sin BOS)",
        "foot1": "El giro solo se confirma en ③ nuevo BOS bajo Mínimo 1 tras retroceso LH.",
        "foot2": "CHoCHs alternados sin BOS = rango; cambiar de lado antes te tritura.",
        "foot3": "Sin BOS bajo Mínimo 1, romper HH prueba que el CHoCH fue solo un sweep.",
    },
}


def build_g15(loc: str) -> str:
    t = G15_TEXT[loc]
    doc = SVGDoc(1800, 680, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(629, 98, t["p2"])
    doc.panel_header(1222, 98, t["p3"])

    # ---- Panel 1: Confirmed Reversal (CHoCH -> Pullback LH -> New BOS) ----
    b1 = SeriesBuilder(30.0)
    b1.leg(58.0, 3, end_hi=60.5)             # 0..2 (H at 2)
    b1.leg(43.0, 4, end_lo=41.0)             # 3..6 (4 bear PB -> HL at 6 = 41.0)
    b1.leg(81.0, 4, end_hi=83.5)             # 7..10 (HH origin at 10 = 83.5)
    b1.leg(27.0, 5, end_lo=24.5)             # 11..15 (CHoCH below HL=41.0, Low1 at 15 = 24.5)
    b1.leg(54.0, 4, end_hi=56.5)             # 16..19 (4 bull PB -> LH at 19 = 56.5 < HH)
    b1.leg(9.0, 5, end_lo=6.5)               # 20..24 (BOS below Low1=24.5!)
    c1 = b1.build()
    ch1 = next(i for i in range(11, 16) if c1[i][3] < c1[6][2])
    bs1 = next(i for i in range(20, 25) if c1[i][3] < c1[15][2])
    validate_swings(c1, [(2, "H"), (6, "L"), (10, "H"), (15, "L"), (19, "H")], name="g15_p1", min_gap=4, min_opp_candles=4)
    validate_break(c1, 6, ch1, "bear", name="g15_p1", label="CHoCH")
    validate_break(c1, 15, bs1, "bear", name="g15_p1", label="BOS")

    p1 = Panel(36, 128, 578, 554, len(c1), 0, 98)
    doc.grid(p1)
    doc.candles(p1, c1)
    doc.hline(p1.cx(10), p1.cx(24), p1.py(c1[10][1]), color=MUTED, sw=1.2, dash="4,4")
    doc.text(p1.cx(10), p1.py(c1[10][1]) - 9, t["orig"], color=INK, size=10.2, weight=800, anchor="middle")
    doc.text(p1.cx(24), p1.py(c1[10][1]) - 7, t["orig_ok"], color=MUTED, size=9.8, weight=700, anchor="end")
    doc.text(p1.cx(6), p1.py(c1[6][2]) + 14, "HL", color=INK, size=10.2, weight=800, anchor="middle")
    doc.hline(p1.cx(6), p1.cx(ch1 + 0.5), p1.py(c1[6][2]), color=RED, sw=1.55, dash="5,4")
    doc.pill(p1.cx(9.8), p1.py(c1[6][2]) + 22, t["c1"], stroke=RED, fill="#fff7f7", font_size=10.0, h=21)
    doc.callout(p1.cx(19), p1.py(c1[19][1]) - 28, p1.cx(19), p1.py(c1[19][1]) - 3, t["c2"], stroke=ORANGE, fill="#fff7ed", font_size=10.0)
    doc.text(p1.cx(15) - 4, p1.py(c1[15][2]) + 14, t["f1_lbl"], color=INK, size=10.0, weight=800, anchor="end")
    doc.hline(p1.cx(15), p1.cx(bs1 + 0.6), p1.py(c1[15][2]), color=BLUE, sw=1.55, dash="5,4")
    doc.pill(p1.cx(19.2), p1.py(c1[15][2]) + 22, t["c3"], stroke=BLUE, fill="#eff6ff", font_size=10.0, h=21)

    # ---- Panel 2: Congestion / Range (Alternating CHoCHs without BOS) ----
    # H(2) -> 3-bar HL(5, 48) -> HH(8, 84) -> CHoCH down to L1(12, 27)
    # -> bounce H1(15, 62) -> dip L2(18, 41) -> CHoCH up breaking H1(62) to H2(21, 74 < HH 84)
    # -> CHoCH down breaking L2(41) to L3(24, 33 > L1 27) -> bounce mid-range(26, 52)
    b2 = SeriesBuilder(36.0)
    b2.leg(60.0, 3, end_hi=62.5)             # 0..2 -> H at 2
    b2.leg(49.5, 3, end_lo=47.5)             # 3..5 -> HL at 5 = 47.5
    b2.leg(81.5, 3, end_hi=84.0)             # 6..8 -> HH origin at 8 = 84.0
    b2.leg(29.0, 4, end_lo=26.5)             # 9..12 -> CHoCH ↓ below HL(47.5), L1 at 12 = 26.5
    b2.leg(59.5, 3, end_hi=62.0)             # 13..15 -> H1 at 15 = 62.0
    b2.leg(43.0, 3, end_lo=40.5)             # 16..18 -> L2 at 18 = 40.5 (never breaks L1=26.5)
    b2.leg(72.0, 3, end_hi=74.5)             # 19..21 -> CHoCH ↑ above H1(62.0), H2=74.5 < HH(84)
    b2.leg(35.0, 3, end_lo=32.5)             # 22..24 -> CHoCH ↓ below L2(40.5), L3=32.5 > L1(26.5)
    b2.leg(53.0, 2, end_hi=55.5)             # 25..26 -> back inside range!
    c2 = b2.build()
    ch2_1 = next(i for i in range(9, 13) if c2[i][3] < c2[5][2])
    ch2_2 = next(i for i in range(19, 22) if c2[i][3] > c2[15][1])
    ch2_3 = next(i for i in range(22, 25) if c2[i][3] < c2[18][2])
    validate_swings(c2, [(2, "H"), (5, "L"), (8, "H"), (12, "L"), (15, "H"), (18, "L"), (21, "H"), (24, "L")], name="g15_p2", min_gap=3, min_opp_candles=3)
    validate_break(c2, 5, ch2_1, "bear", name="g15_p2", label="CHoCH1")
    validate_break(c2, 15, ch2_2, "bull", name="g15_p2", label="CHoCH2")
    validate_break(c2, 18, ch2_3, "bear", name="g15_p2", label="CHoCH3")

    p2 = Panel(629, 128, 1171, 554, len(c2), 0, 100)
    doc.grid(p2)
    # Shaded congestion range box between HH(84) and L1(26.5) starting from CHoCH
    doc.zone(
        p2.cx(11.3), p2.py(84.0), p2.cx(26.4), p2.py(26.5),
        fill="#f59e0b", fill_opacity=0.10, stroke=AMBER, stroke_w=1.2, dash="5,4", midline=False,
    )
    doc.text(p2.cx(18.8), p2.py(84.0) - 7, t["rng_box"], color=AMBER, size=9.8, weight=800, anchor="middle")
    doc.candles(p2, c2)
    doc.text(p2.cx(8), p2.py(c2[8][1]) - 9, t["orig"], color=INK, size=10.2, weight=800, anchor="middle")
    doc.text(p2.cx(5), p2.py(c2[5][2]) + 14, "HL", color=INK, size=10.2, weight=800, anchor="middle")
    # 3 alternating CHoCH lines
    doc.struct_line(p2, 5, ch2_1 + 0.5, c2[5][2], t["rng_c1"], color=RED, above=False, font_size=9.8)
    doc.struct_line(p2, 15, ch2_2 + 0.5, c2[15][1], t["rng_c2"], color=GREEN, above=True, font_size=9.8)
    doc.struct_line(p2, 18, ch2_3 + 0.5, c2[18][2], t["rng_c3"], color=RED, above=False, font_size=9.8)
    doc.text(p2.cx(12), p2.py(c2[12][2]) + 14, t["f1_lbl"], color=MUTED, size=9.8, weight=700, anchor="middle")
    doc.pill(p2.cx(18.8), p2.py(11.0), t["rng_warn"], stroke=AMBER, fill="#fff7ed", font_size=10.0, h=22)

    # ---- Panel 3: Failed CHoCH (Sweep -> Origin HH Broken -> Old Trend Resumes) ----
    b3 = SeriesBuilder(30.0)
    b3.leg(58.0, 3, end_hi=60.5)             # 0..2 (H at 2)
    b3.leg(43.0, 4, end_lo=41.0)             # 3..6 (4 bear PB -> HL at 6)
    b3.leg(76.0, 4, end_hi=78.5)             # 7..10 (HH origin at 10 = 78.5)
    b3.leg(27.0, 5, end_lo=24.5)             # 11..15 (CHoCH below HL -> Low1 at 15 = 24.5)
    b3.leg(53.0, 3, end_hi=55.5)             # 16..18 (initial bounce)
    b3.leg(40.0, 2, end_lo=38.0)             # 19..20 (higher low, NEVER breaks Low1=24.5)
    b3.leg(92.0, 4, end_hi=94.5)             # 21..24 (breaks HH=78.5 -> CHoCH failed!)
    c3 = b3.build()
    ch3 = next(i for i in range(11, 16) if c3[i][3] < c3[6][2])
    fail3 = next(i for i in range(21, 25) if c3[i][3] > c3[10][1])
    validate_swings(c3, [(2, "H"), (6, "L"), (10, "H"), (15, "L")], name="g15_p3", min_gap=4, min_opp_candles=4)
    validate_break(c3, 6, ch3, "bear", name="g15_p3", label="CHoCH")
    validate_break(c3, 10, fail3, "bull", name="g15_p3", label="FailBreak")

    p3 = Panel(1222, 128, 1764, 554, len(c3), 0, 102)
    doc.grid(p3)
    doc.candles(p3, c3)
    doc.text(p3.cx(6), p3.py(c3[6][2]) + 14, "HL", color=INK, size=10.2, weight=800, anchor="middle")
    doc.hline(p3.cx(6), p3.cx(ch3 + 0.5), p3.py(c3[6][2]), color=RED, sw=1.55, dash="5,4")
    doc.pill(p3.cx(10.0), p3.py(c3[6][2]) + 22, t["fail_c1"], stroke=RED, fill="#fff7f7", font_size=10.0, h=21)
    doc.text(p3.cx(10), p3.py(c3[10][1]) - 9, t["orig"], color=INK, size=10.2, weight=800, anchor="middle")
    doc.hline(p3.cx(10), p3.cx(fail3 + 0.6), p3.py(c3[10][1]), color=GREEN, sw=1.6, dash="5,4")
    doc.pill(p3.cx(17.4), p3.py(c3[10][1]) - 22, t["fail_c2"], stroke=GREEN, fill="#edfbf3", font_size=10.0, h=21)
    doc.hline(p3.cx(15), p3.cx(24), p3.py(c3[15][2]), color=MUTED, sw=1.2, dash="4,4")
    doc.text(p3.cx(19.5), p3.py(c3[15][2]) + 14, t["never_bos"], color=MUTED, size=9.8, weight=700, anchor="middle")

    doc.baseline(36, 578, 574)
    doc.baseline(629, 1171, 574)
    doc.baseline(1222, 1764, 574)
    doc.footer_box(36, 578, 594, t["foot1"], tone="blue")
    doc.footer_box(629, 1171, 594, t["foot2"], tone="amber")
    doc.footer_box(1222, 1764, 594, t["foot3"], tone="green")
    return doc.to_svg()


# ============================================================================
# 3. g31_estrutura_completa (2200x920)
# ============================================================================
G31_TEXT = {
    "pt-br": {
        "title": "Mapa Completo de Estrutura de Mercado: BOS, Fake BOS, Sweep, CHoCH e Congestão",
        "sub": "Todos os cenários em sequência contínua — cada pivô válido construído com pullbacks isolados (≥ 3–4 velas sem vela compartilhada)",
        "z1": "TENDÊNCIA DE ALTA (BOS atualiza HL protegido)",
        "z2": "CONGESTÃO · Múltiplos CHoCHs sem BOS (fique fora!)",
        "z3": "BAIXA CONFIRMADA (BOS)",
        "hl1": "HL1 protegido",
        "hl2": "HL2 protegido",
        "hl3": "HL3 protegido",
        "bos2": "BOS válido (2ª vela)",
        "fake": "Fake BOS (sobe régua)",
        "bos_real": "BOS real (> pavio)",
        "sweep": "Fake BOS = Sweep (BSL)",
        "no_upd": "HL3 não sobe!",
        "ch1": "1º CHoCH ↘ (só pavio)",
        "ch2": "2º CHoCH ↗ (falhou)",
        "ch3": "3º CHoCH ↘ (corpo)",
        "orig_ok": "origem respeitada",
        "new_lh": "Novo LH protegido",
        "bos_dn": "BOS ↘ (confirma!)",
        "cards": [
            ("1", GREEN, "BOS Real + HL Protegido", "Pullback isolado (4 velas) + corpo acima de H0 → HL1 vira piso protegido."),
            ("2", GREEN, "Pavio + 2ª Vela Confirma", "1ª vela só fura com pavio; a vela seguinte fecha corpo acima → BOS válido."),
            ("3", ORANGE, "Fake BOS Sobe a Régua", "2 velas falham sem fechar além → próximo BOS exige fechar acima da ponta do pavio."),
            ("4", PURPLE, "Fake BOS = Sweep (BSL)", "Varre o topo sem fechar corpo → sem BOS real, o HL protegido não sobe."),
            ("5", RED, "1º CHoCH (Até Só Pavio)", "Pavio fura HL protegido → alerta inicial, mas sem BOS ainda não vira tendência."),
            ("6", AMBER, "Congestão (CHoCHs Alternados)", "Sem BOS, rompe origem e volta a cair → range / chop (fique fora)."),
            ("7", BLUE, "Pullback (LH) Isolado", "Recuo válido (4 velas) respeitando o topo da congestão antes de romper."),
            ("8", RED, "BOS Escolhe Lado", "Corpo fecha abaixo de L2 → baixa confirmada e novo LH protegido travado."),
        ],
    },
    "en-us": {
        "title": "Complete Market Structure Map: BOS, Fake BOS, Sweep, CHoCH & Chop",
        "sub": "Every structural edge case in one continuous sequence — every valid swing built with isolated ≥ 3–4 bar pullbacks",
        "z1": "UPTREND (BOS updates protected HL)",
        "z2": "CONGESTION · Alternating CHoCHs without BOS (stay out!)",
        "z3": "CONFIRMED DOWNTREND (BOS)",
        "hl1": "Protected HL1",
        "hl2": "Protected HL2",
        "hl3": "Protected HL3",
        "bos2": "Valid BOS (2nd bar)",
        "fake": "Fake BOS (raises bar)",
        "bos_real": "Real BOS (> wick)",
        "sweep": "Fake BOS = Sweep (BSL)",
        "no_upd": "HL3 stays put!",
        "ch1": "1st CHoCH ↘ (wick)",
        "ch2": "2nd CHoCH ↗ (failed)",
        "ch3": "3rd CHoCH ↘ (body)",
        "orig_ok": "origin respected",
        "new_lh": "New protected LH",
        "bos_dn": "BOS ↘ (confirms!)",
        "cards": [
            ("1", GREEN, "Real BOS + Protected HL", "Isolated 4-bar pullback + body close above H0 → HL1 becomes protected floor."),
            ("2", GREEN, "Wick + 2nd Bar Confirms", "1st bar pierces with wick; immediate next bar closes above → valid BOS."),
            ("3", ORANGE, "Fake BOS Raises the Bar", "2 bars fail to close beyond → next real BOS must close above the wick tip."),
            ("4", PURPLE, "Fake BOS = BSL Sweep", "Sweeps the high with no body close → without BOS, protected HL never moves."),
            ("5", RED, "1st CHoCH (Wick Alert)", "Wick pierces protected HL → early alert, but no trend flip without a BOS."),
            ("6", AMBER, "Congestion (Chop)", "No BOS, breaks origin and drops again → alternating CHoCHs = stay out."),
            ("7", BLUE, "Isolated LH Pullback", "Clean 4-bar pullback respecting congestion high before breaking lower."),
            ("8", RED, "BOS Picks Direction", "Body closes below L2 → downtrend confirmed and new protected LH locked."),
        ],
    },
    "es-latam": {
        "title": "Mapa Completo de Estructura de Mercado: BOS, Fake BOS, Sweep, CHoCH y Rango",
        "sub": "Todos los escenarios en secuencia continua — cada pivote válido construido con retrocesos aislados (≥ 3–4 velas)",
        "z1": "TENDENCIA ALCISTA (BOS actualiza HL protegido)",
        "z2": "CONGESTIÓN · Múltiples CHoCHs sin BOS (¡fuera!)",
        "z3": "BAJISTA CONFIRMADA (BOS)",
        "hl1": "HL1 protegido",
        "hl2": "HL2 protegido",
        "hl3": "HL3 protegido",
        "bos2": "BOS válido (2ª vela)",
        "fake": "Fake BOS (sube regla)",
        "bos_real": "BOS real (> mecha)",
        "sweep": "Fake BOS = Sweep (BSL)",
        "no_upd": "¡HL3 no sube!",
        "ch1": "1º CHoCH ↘ (mecha)",
        "ch2": "2º CHoCH ↗ (falló)",
        "ch3": "3º CHoCH ↘ (cuerpo)",
        "orig_ok": "origen respetado",
        "new_lh": "Nuevo LH protegido",
        "bos_dn": "BOS ↘ (¡confirma!)",
        "cards": [
            ("1", GREEN, "BOS Real + HL Protegido", "Retroceso aislado (4 velas) + cuerpo sobre H0 → HL1 pasa a piso protegido."),
            ("2", GREEN, "Mecha + 2ª Vela Confirma", "1ª vela solo perfora con mecha; la siguiente cierra encima → BOS válido."),
            ("3", ORANGE, "Fake BOS Sube la Regla", "2 velas fallan sin cerrar más allá → próximo BOS exige cerrar sobre la mecha."),
            ("4", PURPLE, "Fake BOS = Sweep (BSL)", "Barre el máximo sin cierre real → sin BOS, el HL protegido no sube."),
            ("5", RED, "1º CHoCH (Solo Mecha)", "Mecha perfora el HL protegido → alerta inicial, aún sin giro confirmado."),
            ("6", AMBER, "Congestión (Rango/Chop)", "Sin BOS, rompe el origen y vuelve a caer → CHoCHs alternados = quedar fuera."),
            ("7", BLUE, "Retroceso LH Aislado", "Retroceso limpio (4 velas) respetando el techo del rango antes de romper."),
            ("8", RED, "BOS Elige Dirección", "Cuerpo cierra debajo de L2 → tendencia bajista confirmada y LH protegido."),
        ],
    },
}


def build_g31(loc: str) -> str:
    t = G31_TEXT[loc]
    doc = SVGDoc(2200, 920, t["title"], t["sub"])

    # Build continuous 52-bar masterpiece with ZERO shared pivot bars on every valid swing!
    b = SeriesBuilder(12.0)
    # 0..2: initial rise to H0 (idx 2, hi=38.0)
    b.leg(36.0, 3, end_hi=38.0)
    # 3..6: 4-bar isolated pullback to HL1 (idx 6, lo=20.0)
    b.leg(22.0, 4, end_lo=20.0)
    # 7..10: rally breaking H0(38.0) -> BOS real at idx 9, HH1 at idx 10 (hi=56.0)
    b.leg(54.0, 4, end_hi=56.0)
    # 11..14: 4-bar isolated pullback to HL2 (idx 14, lo=38.0)
    b.leg(40.0, 4, end_lo=38.0)
    # 15..18: rally to HH1(56.0): idx 16 pierces with wick only (57.5, close 54.5), idx 17 closes above 56.0 (2nd bar BOS!), idx 18 HH2 (hi=69.0)
    b.bar(49.0, hi_pad=1.2, lo_pad=1.2)          # 15 bull
    b.bar(54.5, hi=57.8, lo_pad=1.0)             # 16 bull wick pierces 56.0, close 54.5
    b.bar(61.5, hi=63.0, lo_pad=1.0)             # 17 bull body closes cleanly > 56.0 (BOS 2ª vela!)
    b.bar(67.0, hi=69.0, lo_pad=1.0)             # 18 HH2 (hi=69.0)
    # 19..22: 4-bar isolated pullback to HL3 (idx 22, lo=52.0)
    b.leg(54.0, 4, end_lo=52.0)
    # 23..29: Fake BOS (2 bars fail to close > 69.0, raising bar to wick 74.0) -> small dip -> Real BOS (> 74.0) -> Sweep (wick 86.5, no body close!)
    b.bar(63.0, hi_pad=1.0, lo_pad=1.0)          # 23 bull
    b.bar(67.5, hi=74.0, lo_pad=1.0)             # 24 Fake BOS bar 1 (wick 74.0 > 69.0, body closes 67.5)
    b.bar(65.5, hi=72.0, lo_pad=1.0)             # 25 Fake BOS bar 2 (fails again! New BOS bar = 74.0)
    b.bar(61.0, hi_pad=1.0, lo_pad=1.2)          # 26 dip
    b.bar(70.0, hi_pad=1.0, lo_pad=1.0)          # 27 bull
    b.bar(78.0, hi=80.0, lo_pad=1.0)             # 28 Real BOS (> 74.0! High=80.0)
    b.bar(76.0, hi=85.5, lo_pad=1.0)             # 29 Fake BOS = Sweep of 80.0 (wick 85.5, closes bear 76.0 -> HL3 stays protected!)
    # 30..33: Drop piercing HL3 (52.0) with WICK ONLY at idx 33 (1st CHoCH wick -> L1 at 33, lo=47.5)
    b.bar(69.0, hi_pad=1.0, lo_pad=1.0)          # 30 bear
    b.bar(61.0, hi_pad=1.0, lo_pad=1.0)          # 31 bear
    b.bar(55.0, hi_pad=1.0, lo_pad=1.0)          # 32 bear
    b.bar(53.2, hi_pad=1.0, lo=47.5)             # 33 bear WICK pierces HL3(52.0) down to 47.5 -> L1!
    # 34..37: 4-bar rally breaking origin 85.5 (2nd CHoCH failed! idx 37 hi=91.5)
    b.leg(89.5, 4, end_hi=91.5)                  # 34..37 (breaks 85.5 -> 2nd CHoCH!)
    # 38..42: 5-bar sharp dump breaking L1(47.5) with BODY (3rd CHoCH body -> L2 at idx 42, lo=32.0)
    b.leg(34.5, 5, end_lo=32.0)                  # 38..42 (L2 at 42 = 32.0)
    # 43..46: 4-bar isolated pullback forming LH (idx 46, hi=60.0 < origin 91.5)
    b.leg(58.0, 4, end_hi=60.0)                  # 43..46 (4 bull PB bars -> LH at 46 = 60.0)
    # 47..51: 5-bar breakdown closing below L2(32.0) -> BOS confirms downtrend -> LL(51)
    b.leg(11.0, 5, end_lo=8.5)                   # 47..51 (BOS at ~49, LL at 51 = 8.5)

    c = b.build()
    bos1 = next(i for i in range(7, 11) if c[i][3] > c[2][1])
    ch3 = next(i for i in range(38, 43) if c[i][3] < c[33][2])
    bos_dn = next(i for i in range(47, 52) if c[i][3] < c[42][2])

    # Validate EVERY single core structural swing for strict isolation!
    validate_swings(
        c,
        [(2, "H"), (6, "L"), (10, "H"), (14, "L"), (18, "H"), (22, "L"), (29, "H"), (33, "L"), (37, "H"), (42, "L"), (46, "H")],
        name="g31",
        min_gap=4,
        min_opp_candles=3,
    )
    validate_break(c, 2, bos1, "bull", name="g31", label="BOS1")
    validate_break(c, 10, 17, "bull", name="g31", label="BOS2_2ndbar")
    validate_break(c, 24, 28, "bull", name="g31", label="BOS_real_over_wick")
    validate_break(c, 22, 33, "bear", name="g31", require_body=False, label="CHoCH1_wick")
    validate_break(c, 29, 37, "bull", name="g31", label="CHoCH2_up")
    validate_break(c, 33, ch3, "bear", name="g31", label="CHoCH3_body")
    validate_break(c, 42, bos_dn, "bear", name="g31", label="BOS_dn_confirm")

    p = Panel(44, 134, 2156, 706, len(c), 2, 102, pad_left=20, pad_right=20)

    # Background regime zones
    x_z2_start = p.cx(32.5)
    x_z3_start = p.cx(42.5)
    doc.add(f'<rect x="{p.x1:.1f}" y="106" width="{x_z2_start - p.x1:.1f}" height="608" fill="#22c55e" fill-opacity="0.045"/>')
    doc.add(f'<rect x="{x_z2_start:.1f}" y="106" width="{x_z3_start - x_z2_start:.1f}" height="608" fill="#f59e0b" fill-opacity="0.085"/>')
    doc.add(f'<rect x="{x_z3_start:.1f}" y="106" width="{p.x2 - x_z3_start:.1f}" height="608" fill="#ef4444" fill-opacity="0.055"/>')
    doc.add(f'<line x1="{x_z2_start:.1f}" y1="106" x2="{x_z2_start:.1f}" y2="714" stroke="#d97706" stroke-width="1.2" stroke-dasharray="5,4" stroke-opacity="0.5"/>')
    doc.add(f'<line x1="{x_z3_start:.1f}" y1="106" x2="{x_z3_start:.1f}" y2="714" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="5,4" stroke-opacity="0.45"/>')

    doc.text(p.x1 + 14, 124, t["z1"], color=GREEN, size=12, weight=800)
    doc.text((x_z2_start + x_z3_start) / 2, 124, t["z2"], color=AMBER, size=12, weight=800, anchor="middle")
    doc.text(p.x2 - 14, 124, t["z3"], color=RED, size=12, weight=800, anchor="end")

    doc.grid(p, n_lines=6)
    doc.candles(p, c, wick_w=1.5, stroke_w=1.2)

    # 1. BOS1 + HL1
    doc.text(p.cx(2), p.py(c[2][1]) - 9, "H0", color=MUTED, size=11, weight=800, anchor="middle")
    doc.struct_line(p, 2, bos1 + 0.5, c[2][1], "BOS", color=GREEN, above=True)
    doc.badge(p.cx(bos1), p.py(c[bos1][1]) - 22, "1", bg=GREEN)
    doc.hline(p.cx(6), p.cx(12), p.py(c[6][2]), color=RED, sw=1.3, dash="4,3")
    doc.text(p.cx(6), p.py(c[6][2]) + 15, t["hl1"], color=RED, size=10.5, weight=800, anchor="middle")

    # 2. BOS2 (2nd bar) + HL2
    doc.struct_line(p, 10, 17.5, c[10][1], t["bos2"], color=GREEN, above=True)
    doc.badge(p.cx(17), p.py(c[17][1]) - 22, "2", bg=GREEN)
    doc.hline(p.cx(14), p.cx(19), p.py(c[14][2]), color=RED, sw=1.3, dash="4,3")
    doc.text(p.cx(14), p.py(c[14][2]) + 15, t["hl2"], color=RED, size=10.5, weight=800, anchor="middle")

    # 3. Fake BOS raises bar + Real BOS > wick + HL3
    doc.hline(p.cx(18), p.cx(25.5), p.py(c[18][1]), color=MUTED, sw=1.3, dash="4,4")
    doc.hline(p.cx(24), p.cx(28.5), p.py(c[24][1]), color=ORANGE, sw=1.5, dash="5,4")
    doc.text(p.cx(24), p.py(c[24][1]) - 28, t["fake"], color=ORANGE, size=10.5, weight=800, anchor="middle")
    doc.badge(p.cx(24), p.py(c[24][1]) - 48, "3", bg=ORANGE)
    doc.text(p.cx(26.8), p.py(c[28][1]) - 10, t["bos_real"], color=GREEN, size=10.5, weight=800, anchor="middle")

    # 4. Sweep (Fake BOS) + HL3 stays protected
    doc.hline(p.cx(28), p.cx(29.8), p.py(c[28][1]), color=PURPLE, sw=1.4, dash="4,3")
    doc.text(p.cx(29), p.py(c[29][1]) - 12, t["sweep"], color=PURPLE, size=10.5, weight=800, anchor="middle")
    doc.badge(p.cx(29), p.py(c[29][1]) - 34, "4", bg=PURPLE)
    doc.text(p.cx(26), p.py(c[26][2]) + 15, t["no_upd"], color=MUTED, size=10, weight=700, anchor="middle")

    # 5. HL3 line extended to 1st CHoCH (wick at 33)
    doc.hline(p.cx(22), p.cx(33.5), p.py(c[22][2]), color=RED, sw=1.55, dash="5,4")
    doc.text(p.cx(22), p.py(c[22][2]) + 15, t["hl3"], color=RED, size=10.5, weight=800, anchor="middle")
    doc.text(p.cx(30.5), p.py(c[22][2]) - 7, t["ch1"], color=RED, size=10.5, weight=800, anchor="middle")
    doc.badge(p.cx(33), p.py(c[33][2]) + 22, "5", bg=RED)
    doc.text(p.cx(34.2), p.py(c[33][2]) + 14, "L1", color=MUTED, size=10.5, weight=800, anchor="start")

    # 6. 2nd CHoCH up (breaks 29) + 3rd CHoCH body (breaks L1)
    doc.hline(p.cx(29), p.cx(37.5), p.py(c[29][1]), color=AMBER, sw=1.45, dash="5,4")
    doc.text(p.cx(33.5), p.py(c[29][1]) - 7, t["ch2"], color=AMBER, size=10.5, weight=800, anchor="middle")
    doc.badge(p.cx(37), p.py(c[37][1]) - 22, "6", bg=AMBER)
    doc.hline(p.cx(33), p.cx(ch3 + 0.5), p.py(c[33][2]), color=RED, sw=1.55, dash="5,4")
    doc.text(p.cx(37.5), p.py(c[33][2]) + 14, t["ch3"], color=RED, size=10.5, weight=800, anchor="middle")
    doc.text(p.cx(42), p.py(c[42][2]) + 16, "L2", color=MUTED, size=10.5, weight=800, anchor="middle")

    # Origin respected line from 37 -> right
    doc.hline(p.cx(37), p.cx(50), p.py(c[37][1]), color=MUTED, sw=1.2, dash="4,4")
    doc.text(p.cx(46), p.py(c[37][1]) - 7, t["orig_ok"], color=MUTED, size=10.5, weight=700, anchor="middle")

    # 7. Pullback LH (46) + 8. BOS down (bos_dn)
    doc.hline(p.cx(45.5), p.cx(51.4), p.py(c[46][1]), color=BLUE, sw=1.5, dash="5,4")
    doc.text(p.cx(48.8), p.py(c[46][1]) - 7, t["new_lh"], color=BLUE, size=10.8, weight=800, anchor="middle")
    doc.badge(p.cx(46), p.py(c[46][1]) - 24, "7", bg=BLUE)

    doc.hline(p.cx(42), p.cx(bos_dn + 0.8), p.py(c[42][2]), color=RED, sw=1.65, dash="5,4")
    doc.text(p.cx(45.2), p.py(c[42][2]) + 15, t["bos_dn"], color=RED, size=10.8, weight=800, anchor="middle")
    doc.badge(p.cx(bos_dn), p.py(c[bos_dn][2]) + 22, "8", bg=RED)
    doc.text(p.cx(51), p.py(c[51][2]) + 15, "LL", color=RED, size=11, weight=800, anchor="middle")

    # Bottom 8-card legend box (2 rows x 4 cols)
    doc.add('<rect x="44" y="734" width="2112" height="160" rx="10" fill="#ffffff" stroke="#d8d1be" stroke-width="1.2"/>')
    col_w = 2112 / 4.0
    for idx, (num, col, hd, desc) in enumerate(t["cards"]):
        row, col_i = divmod(idx, 4)
        bx = 44 + col_i * col_w + 26
        by = 768 + row * 72
        doc.badge(bx, by + 6, num, bg=col, r=12)
        doc.text(bx + 22, by + 2, hd, color=INK, size=12.5, weight=800)
        doc.text(bx + 22, by + 22, desc, color=MUTED, size=11.5, weight=500)

    return doc.to_svg()


# ============================================================================
# 4. f04_liquidez (1440x660) — FIXES +1.33R -> +1,5R / +1.5R + 4-bar swings!
# ============================================================================
F04_TEXT = {
    "pt-br": {
        "title": "Liquidez (BSL / SSL) e Armadilha de Stop Antes do Order Block Real",
        "sub": "Nunca deixe seu stop na frente de topos/fundos iguais — espere a varredura e use o OB protegido acima",
        "p1": "1. Onde ficam os stops · EQH (BSL) e EQL (SSL)",
        "p2": "2. Liquidez atrás do stop · OB inferior stopado → OB real",
        "eqh": "Topos iguais (EQH · BSL)",
        "eql": "Fundos iguais (EQL · SSL)",
        "sweep": "Varredura da BSL",
        "ob_real": "OB real (acima da liquidez)",
        "ob_bad": "OB inferior (stopado!)",
        "entry": "Entrada",
        "stop": "Stop -1R",
        "be": "+1,5R → BE",
        "tp": "Alvo +3R",
        "f1": "Acima de topos iguais acumulam stops de venda (BSL); abaixo de fundos iguais, stops de compra (SSL).",
        "f2": "O OB inferior tinha EQH intactos logo atrás do stop: o preço limpa os stops, ativa o OB real acima e entrega +3R.",
    },
    "en-us": {
        "title": "Liquidity (BSL / SSL) & the Stop Trap Before the Real Order Block",
        "sub": "Never park your stop in front of equal highs/lows — let the sweep happen and use the protected OB behind it",
        "p1": "1. Where Stops Rest · EQH (BSL) & EQL (SSL)",
        "p2": "2. Liquidity Behind Stop · Lower OB Stopped → Real OB",
        "eqh": "Equal Highs (EQH · BSL)",
        "eql": "Equal Lows (EQL · SSL)",
        "sweep": "BSL Sweep",
        "ob_real": "Real OB (above liquidity)",
        "ob_bad": "Lower OB (stopped!)",
        "entry": "Entry",
        "stop": "Stop -1R",
        "be": "+1.5R → BE",
        "tp": "Target +3R",
        "f1": "Buy-side stops cluster above equal highs (BSL); sell-side stops rest below equal lows (SSL).",
        "f2": "The lower OB sat right in front of intact EQH: price sweeps those stops, taps the real OB above, and delivers +3R.",
    },
    "es-latam": {
        "title": "Liquidez (BSL / SSL) y Trampa de Stop Antes del Order Block Real",
        "sub": "Nunca pongas tu stop delante de máximos/mínimos iguales — espera el barrido y usa el OB protegido detrás",
        "p1": "1. Dónde descansan los stops · EQH (BSL) y EQL (SSL)",
        "p2": "2. Liquidez detrás del stop · OB inferior stopado → OB real",
        "eqh": "Máximos iguales (EQH · BSL)",
        "eql": "Mínimos iguales (EQL · SSL)",
        "sweep": "Barrido de BSL",
        "ob_real": "OB real (sobre la liquidez)",
        "ob_bad": "OB inferior (¡stopado!)",
        "entry": "Entrada",
        "stop": "Stop -1R",
        "be": "+1,5R → BE",
        "tp": "Objetivo +3R",
        "f1": "Sobre máximos iguales se acumulan stops compradores (BSL); debajo de mínimos iguales, stops vendedores (SSL).",
        "f2": "El OB inferior tenía EQH intactos justo detrás del stop: el precio barre esos stops, activa el OB real arriba y entrega +3R.",
    },
}


def build_f04(loc: str) -> str:
    t = F04_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1: EQH (hi=67.0 at idx 3, 11) + EQL (lo=24.0 at idx 15, 19? make 4-bar swings!)
    b1 = SeriesBuilder(28.0)
    b1.leg(65.0, 4, end_hi=67.0)             # 0..3 -> EQH1 at 3 = 67.0
    b1.leg(44.0, 4, end_lo=42.0)             # 4..7 -> 4 bear PB bars
    b1.leg(65.0, 4, end_hi=67.0)             # 8..11 -> EQH2 at 11 = 67.0
    b1.leg(26.0, 4, end_lo=24.0)             # 12..15 -> EQL1 at 15 = 24.0
    b1.leg(43.0, 3, end_hi=45.0)             # 16..18 -> bounce
    b1.leg(26.0, 3, end_lo=24.0)             # 19..21 -> EQL2 at 21 = 24.0
    b1.leg(65.0, 3, end_hi=67.2)             # 22..24 -> rally up to EQH
    b1.bar(63.0, hi=85.5, lo_pad=1.0)        # 25 -> Sweep of BSL! Long upper wick to 85.5, closes bear below 67
    b1.leg(12.0, 3, end_lo=9.5)              # 26..28 -> dump sweeping EQL too!
    c1 = b1.build()
    validate_swings(c1, [(3, "H"), (7, "L"), (11, "H"), (15, "L"), (18, "H"), (21, "L")], name="f04_p1", min_gap=3, min_opp_candles=3)

    p1 = Panel(36, 130, 696, 548, len(c1), 4, 98)
    doc.grid(p1)
    doc.candles(p1, c1)
    doc.hline(p1.cx(3), p1.cx(26.5), p1.py(67.0), color=PURPLE, sw=1.55, dash="5,4")
    doc.text(p1.cx(9.5), p1.py(67.0) - 8, t["eqh"], color=PURPLE, size=10.5, weight=800, anchor="middle")
    doc.callout(p1.cx(21.5), p1.py(91.5), p1.cx(25), p1.py(85.5), t["sweep"], stroke=PURPLE, fill="#f5f3ff", font_size=10.2)
    doc.hline(p1.cx(15), p1.cx(27.5), p1.py(24.0), color=RED, sw=1.5, dash="5,4")
    doc.text(p1.cx(18.5), p1.py(24.0) + 15, t["eql"], color=RED, size=10.5, weight=800, anchor="middle")

    # Panel 2: Real OB at top (idx 3, 79..87), drop to L(7), 4-bar PB to EQH1(11, 66), 3-bar dip(14), 3-bar to EQH2(17, 66) -> iBOS down to 20 -> rally stops lower OB, taps Real OB (24), dumps to +3R!
    b2 = SeriesBuilder(48.0)
    b2.leg(85.5, 4, end_hi=87.5)             # 0..3 -> Real OB bull candle at idx 3 (open~76, hi=87.5)
    b2.leg(47.0, 4, end_lo=45.0)             # 4..7 -> L at 7 = 45.0
    b2.leg(64.5, 4, end_hi=66.5)             # 8..11 -> EQH1 at 11 = 66.5
    b2.leg(51.0, 3, end_lo=49.0)             # 12..14 -> dip
    b2.leg(64.5, 3, end_hi=66.5)             # 15..17 -> EQH2 at 17 = 66.5 (lower OB candle!)
    b2.leg(35.0, 4, end_lo=33.0)             # 18..21 -> iBOS below 45.0!
    b2.leg(79.5, 4, end_hi=82.5)             # 22..25 -> blows through lower OB & EQH(66.5), taps Real OB (78.5..87.5) at idx 25!
    b2.leg(18.0, 4, end_lo=15.5)             # 26..29 -> delivers +1.5R BE and +3R target!
    c2 = b2.build()
    ibos = next(i for i in range(18, 22) if c2[i][3] < c2[7][2])
    validate_swings(c2, [(3, "H"), (7, "L"), (11, "H"), (14, "L"), (17, "H"), (21, "L")], name="f04_p2", min_gap=3, min_opp_candles=3)
    validate_break(c2, 7, ibos, "bear", name="f04_p2", label="iBOS")

    p2 = Panel(746, 130, 1316, 548, len(c2), 10, 98)
    doc.grid(p2)
    # Real OB box (idx 3 -> idx 25)
    ob_bot, ob_top = c2[3][0], c2[3][1]
    doc.ob_box(p2, 3, 25.2, ob_bot, ob_top)
    doc.text(p2.cx(3.2), p2.py(ob_top) - 7, t["ob_real"], color=INK, size=10.5, weight=800)
    # Lower trap OB (idx 17 -> idx 23)
    doc.ob_box(p2, 17, 23.2, c2[17][0], c2[17][1], fill="#f59e0b", stroke=ORANGE, fill_opacity=0.22, dashed=True, midline=False)
    # RR box from entry at ob_bot (stop = ob_top + 4, risk R = stop - entry)
    p_entry = ob_bot
    p_stop = ob_top + 3.5
    R = p_stop - p_entry
    p_be = p_entry - 1.5 * R
    p_tp = p_entry - 3.0 * R
    doc.rr_box(
        p2, 25.0, 29.0, p_entry, p_stop, p_tp,
        p_be=p_be, lbl_entry=t["entry"], lbl_stop=t["stop"], lbl_be=t["be"], lbl_target=t["tp"],
    )
    doc.candles(p2, c2)
    # EQH line & iBOS
    doc.hline(p2.cx(11), p2.cx(23.5), p2.py(66.5), color=PURPLE, sw=1.45, dash="5,4")
    doc.text(p2.cx(14), p2.py(66.5) - 7, "EQH (BSL)", color=PURPLE, size=10, weight=800, anchor="middle")
    doc.struct_line(p2, 7, ibos + 0.5, c2[7][2], "iBOS", color=MUTED, above=False)
    # Callout for stopped lower OB
    doc.callout(p2.cx(13.5), p2.py(23.0), p2.cx(23.2), p2.py(62.0), t["ob_bad"], stroke=RED, fill="#fff7f7", font_size=10.2)
    doc.dot(p2.cx(25), p2.py(p_entry), color=RED)

    doc.baseline(36, 696, 574)
    doc.baseline(746, 1404, 574)
    doc.footer_box(36, 696, 594, t["f1"], tone="purple")
    doc.footer_box(746, 1404, 594, t["f2"], tone="red")
    return doc.to_svg()


# ============================================================================
# 5. g16_strong_weak_liquidez (1440x660)
# ============================================================================
G16_TEXT = {
    "pt-br": {
        "title": "Liquidez Estrutural: Topo Forte × Topo Fraco e Armadilha de Range",
        "sub": "Swings isolados (≥ 4 velas) — o extremo que gera BOS fica protegido; o extremo que falha vira alvo (BSL/SSL)",
        "p1": "1. Topo Forte (protegido) × Topo Fraco (vira BSL)",
        "p2": "2. Armadilha de Range · Varre SSL e entrega na BSL",
        "strong": "Topo FORTE (gerou BOS real)",
        "weak": "Topo FRACO → vira alvo (BSL)",
        "fail_low": "Falhou em romper o fundo",
        "sweep_ssl": "① Varre SSL e fecha dentro",
        "deliv_bsl": "② Entrega na BSL oposta",
        "f1": "O Topo Forte quebrou o fundo anterior (BOS real); o Topo Fraco falhou em romper e virou combustível (BSL).",
        "f2": "Num range lateral, o preço costuma varrer um lado (SSL) para carregar ordens antes de entregar na BSL oposta.",
    },
    "en-us": {
        "title": "Structural Liquidity: Strong vs. Weak High & Range Trap",
        "sub": "Isolated swings (≥ 4 bars) — the extreme that creates a BOS stays protected; the one that fails turns into liquidity",
        "p1": "1. Strong High (Protected) vs. Weak High (Becomes BSL)",
        "p2": "2. Range Trap · Sweeps SSL Then Delivers to BSL",
        "strong": "STRONG High (created real BOS)",
        "weak": "WEAK High → becomes target (BSL)",
        "fail_low": "Failed to break the low",
        "sweep_ssl": "① Sweeps SSL & closes inside",
        "deliv_bsl": "② Delivers to opposing BSL",
        "f1": "The Strong High broke the prior low (real BOS); the Weak High failed to break lower and became fuel (BSL).",
        "f2": "Inside a range, price often sweeps one side (SSL) to load orders before expanding cleanly to the opposing BSL.",
    },
    "es-latam": {
        "title": "Liquidez Estructural: Máximo Fuerte × Débil y Trampa de Rango",
        "sub": "Swings aislados (≥ 4 velas) — el extremo que genera BOS queda protegido; el que falla se vuelve liquidez",
        "p1": "1. Máximo Fuerte (protegido) × Máximo Débil (vuelve BSL)",
        "p2": "2. Trampa de Rango · Barre SSL y entrega en la BSL",
        "strong": "Máximo FUERTE (generó BOS real)",
        "weak": "Máximo DÉBIL → objetivo (BSL)",
        "fail_low": "Falló en romper el mínimo",
        "sweep_ssl": "① Barre SSL y cierra dentro",
        "deliv_bsl": "② Entrega en la BSL opuesta",
        "f1": "El Máximo Fuerte rompió el mínimo previo (BOS real); el Máximo Débil falló en romper y se volvió combustible (BSL).",
        "f2": "En un rango lateral, el precio suele barrer un lado (SSL) para cargar órdenes antes de entregar en la BSL opuesta.",
    },
}


def build_g16(loc: str) -> str:
    t = G16_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1: Drop to L(3) -> 4-bar PB Strong High(7) -> 4-bar BOS to LL(11) -> 4-bar PB Weak High(15) -> 4-bar fail above LL(19) -> 4-bar rally sweeps Weak High(23)
    b1 = SeriesBuilder(70.0)
    b1.leg(42.0, 4, end_lo=40.0)             # 0..3 (L at 3 = 40.0)
    b1.leg(77.0, 4, end_hi=80.0)             # 4..7 (Strong High at 7 = 80.0)
    b1.leg(18.0, 4, end_lo=15.0)             # 8..11 (BOS below 40 -> LL at 11 = 15.0)
    b1.leg(51.0, 4, end_hi=53.5)             # 12..15 (Weak High at 15 = 53.5)
    b1.leg(28.0, 4, end_lo=26.0)             # 16..19 (Fails to break LL=15.0! HL at 19 = 26.0)
    b1.leg(68.0, 4, end_hi=70.5)             # 20..23 (Sweeps Weak High=53.5, stays below Strong High=80.0)
    c1 = b1.build()
    bos1 = next(i for i in range(8, 12) if c1[i][3] < c1[3][2])
    validate_swings(c1, [(3, "L"), (7, "H"), (11, "L"), (15, "H"), (19, "L")], name="g16_p1", min_gap=4, min_opp_candles=4)
    validate_break(c1, 3, bos1, "bear", name="g16_p1", label="BOS")

    p1 = Panel(36, 130, 696, 548, len(c1), 6, 98)
    doc.grid(p1)
    doc.candles(p1, c1)
    doc.struct_line(p1, 3, bos1 + 0.6, c1[3][2], "BOS", color=RED, above=False)
    doc.hline(p1.cx(7), p1.cx(23.5), p1.py(c1[7][1]), color=GREEN, sw=1.5, dash="5,4")
    doc.pill(p1.cx(12), p1.py(91.5), t["strong"], stroke=GREEN, fill="#edfbf3", font_size=10.5)
    doc.hline(p1.cx(15), p1.cx(23.5), p1.py(c1[15][1]), color=PURPLE, sw=1.5, dash="5,4")
    doc.callout(p1.cx(17.5), p1.py(71.5), p1.cx(15), p1.py(c1[15][1]), t["weak"], stroke=ORANGE, fill="#fff7ed", font_size=10.2)
    doc.hline(p1.cx(11), p1.cx(20.5), p1.py(c1[11][2]), color=MUTED, sw=1.25, dash="4,4")
    doc.text(p1.cx(16.5), p1.py(c1[11][2]) + 15, t["fail_low"], color=MUTED, size=10, weight=700, anchor="middle")

    # Panel 2: Range EQH(3, 11) + SSL(7) -> Sweep SSL(15) -> Deliver to BSL(21..23)
    b2 = SeriesBuilder(24.0)
    b2.leg(68.0, 4, end_hi=70.5)             # 0..3 -> BSL1 at 3 = 70.5
    b2.leg(36.0, 4, end_lo=33.5)             # 4..7 -> SSL at 7 = 33.5
    b2.leg(68.0, 4, end_hi=70.5)             # 8..11 -> EQH at 11 = 70.5
    b2.leg(37.5, 3, end_lo=35.5)             # 12..14 -> drop toward SSL
    b2.bar(39.0, hi_pad=1.2, lo=18.5)        # 15 -> Sweep SSL (wick 18.5, closes bull inside range at 39.0!)
    b2.leg(90.0, 6, end_hi=93.0)             # 16..21 -> strong expansion through BSL (70.5)
    c2 = b2.build()
    validate_swings(c2, [(3, "H"), (7, "L"), (11, "H"), (15, "L")], name="g16_p2", min_gap=4, min_opp_candles=3)

    p2 = Panel(746, 130, 1404, 548, len(c2), 8, 102)
    doc.grid(p2)
    doc.candles(p2, c2)
    doc.hline(p2.cx(3), p2.cx(20.5), p2.py(70.5), color=PURPLE, sw=1.55, dash="5,4")
    doc.text(p2.cx(6.5), p2.py(70.5) - 8, "BSL (EQH)", color=PURPLE, size=10.5, weight=800, anchor="middle")
    doc.hline(p2.cx(7), p2.cx(16.5), p2.py(33.5), color=PURPLE, sw=1.55, dash="5,4")
    doc.text(p2.cx(7.2), p2.py(33.5) + 14, "SSL", color=PURPLE, size=10.5, weight=800, anchor="start")
    doc.badge(p2.cx(15), p2.py(13.0), "1", bg=PURPLE)
    doc.pill(p2.cx(9.5), p2.py(13.0), t["sweep_ssl"], stroke=PURPLE, fill="#f5f3ff", font_size=10.2)
    doc.badge(p2.cx(20), p2.py(c2[20][1]) - 18, "2", bg=GREEN)
    doc.pill(p2.cx(14.0), p2.py(94.0), t["deliv_bsl"], stroke=GREEN, fill="#edfbf3", font_size=10.2)

    doc.baseline(36, 696, 574)
    doc.baseline(746, 1404, 574)
    doc.footer_box(36, 696, 594, t["f1"], tone="amber")
    doc.footer_box(746, 1404, 594, t["f2"], tone="purple")
    return doc.to_svg()


# ============================================================================
# 6. g04_sweep (1440x660)
# ============================================================================
G04_TEXT = {
    "pt-br": {
        "title": "Varredura (Sweep) × Rompimento Real (Liquidity Run)",
        "sub": "Mesmo nível de liquidez (BSL) após pullback isolado — o fechamento da vela e a reação separam reversão de continuidade",
        "p1": "1. Sweep (Varredura) · Pavio fura e fecha dentro",
        "p2": "2. Rompimento Real (Run) · Corpo fecha e sustenta fora",
        "s1": "① Pavio varre BSL e fecha abaixo",
        "s2": "② Deslocamento confirma reversão",
        "r1": "① Corpo fecha firme acima da BSL",
        "r2": "② Reteste segura acima → Run",
        "f1": "Não opere o sweep sem deslocamento (②): a vela forte confirma a reversão.",
        "f2": "Com corpo fechado fora e reteste segurando acima, o fluxo corre (Run).",
    },
    "en-us": {
        "title": "Liquidity Sweep vs. Real Breakout (Liquidity Run)",
        "sub": "Same BSL level after a clean isolated pullback — candle close and follow-through separate reversal from continuation",
        "p1": "1. Sweep · Wick Pierces & Closes Back Inside",
        "p2": "2. Real Breakout (Run) · Body Closes & Holds Above",
        "s1": "① Wick sweeps BSL & closes below",
        "s2": "② Displacement confirms reversal",
        "r1": "① Strong body closes above BSL",
        "r2": "② Retest holds above → Run",
        "f1": "Never fade a sweep without displacement (②): the impulsive close confirms the reversal.",
        "f2": "With a firm body close outside and a retest holding above, order flow continues (Run).",
    },
    "es-latam": {
        "title": "Barrido (Sweep) × Ruptura Real (Liquidity Run)",
        "sub": "Mismo nivel de liquidez (BSL) tras retroceso aislado — el cierre y la reacción separan reversión de continuidad",
        "p1": "1. Sweep (Barrido) · Mecha perfora y cierra dentro",
        "p2": "2. Ruptura Real (Run) · Cuerpo cierra y sostiene fuera",
        "s1": "① Mecha barre BSL y cierra debajo",
        "s2": "② Desplazamiento confirma giro",
        "r1": "① Cuerpo cierra firme sobre BSL",
        "r2": "② Retest sostiene encima → Run",
        "f1": "No operes el sweep sin desplazamiento (②): la vela fuerte confirma el giro.",
        "f2": "Con cuerpo cerrado fuera y retest sosteniendo encima, el flujo continúa (Run).",
    },
}


def build_g04(loc: str) -> str:
    t = G04_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1: Rise to BSL(3, hi=60.0) -> 4-bar isolated PB(7, lo=34.0) -> 3-bar rise(10) -> Sweep bar(11, hi=84.5, close 54.0) -> 4-bar displacement dump(15)
    b1 = SeriesBuilder(28.0)
    b1.leg(57.5, 4, end_hi=60.0)             # 0..3 -> BSL at 3 = 60.0
    b1.leg(36.0, 4, end_lo=34.0)             # 4..7 -> 4 bear PB bars!
    b1.leg(57.0, 3, end_hi=59.0)             # 8..10 -> approach BSL
    b1.bar(53.5, hi=84.5, lo_pad=1.2)        # 11 -> Sweep! Long wick 84.5 > 60.0, closes bear below 60.0
    b1.leg(12.0, 4, end_lo=9.5)              # 12..15 -> displacement reversal
    c1 = b1.build()
    validate_swings(c1, [(3, "H"), (7, "L"), (11, "H")], name="g04_p1", min_gap=4, min_opp_candles=3)

    p1 = Panel(36, 130, 696, 548, len(c1), 4, 98)
    doc.grid(p1)
    doc.candles(p1, c1)
    doc.hline(p1.cx(3), p1.cx(15.2), p1.py(60.0), color=PURPLE, sw=1.55, dash="5,4")
    doc.text(p1.cx(15.2), p1.py(60.0) - 7, "BSL", color=PURPLE, size=10.5, weight=800, anchor="end")
    doc.badge(p1.cx(11), p1.py(91.0), "1", bg=PURPLE)
    doc.callout(p1.cx(5.2), p1.py(91.0), p1.cx(10.3), p1.py(91.0), t["s1"], stroke=RED, fill="#fff7f7", font_size=10.2)
    doc.badge(p1.cx(12.2), p1.py(28.0), "2", bg=RED)
    doc.callout(p1.cx(6.8), p1.py(18.0), p1.cx(11.7), p1.py(26.5), t["s2"], stroke=RED, fill="#fff7f7", font_size=10.2)

    # Panel 2: Same BSL(3, hi=60.0) -> 4-bar PB(7) -> approach(10) -> strong body close above 60.0(11) -> 2-bar retest holding above 60.0(12..13) -> Run(14..16)
    b2 = SeriesBuilder(28.0)
    b2.leg(57.5, 4, end_hi=60.0)             # 0..3 -> BSL at 3 = 60.0
    b2.leg(36.0, 4, end_lo=34.0)             # 4..7 -> 4 bear PB bars!
    b2.leg(56.5, 3, end_hi=58.5)             # 8..10 -> approach
    b2.bar(73.0, hi=75.5, lo_pad=1.2)        # 11 -> Strong body close ABOVE 60.0!
    b2.bar(67.0, hi_pad=1.0, lo=63.0)        # 12 -> bear retest holds cleanly above 60.0
    b2.bar(63.5, hi_pad=1.0, lo=60.8)        # 13 -> bear retest holds above 60.0!
    b2.leg(91.0, 3, end_hi=94.0)             # 14..16 -> Run higher!
    c2 = b2.build()
    validate_swings(c2, [(3, "H"), (7, "L")], name="g04_p2", min_gap=4, min_opp_candles=4)
    validate_break(c2, 3, 11, "bull", name="g04_p2", label="RunBreak")

    p2 = Panel(746, 130, 1404, 548, len(c2), 14, 102)
    doc.grid(p2)
    doc.candles(p2, c2)
    doc.hline(p2.cx(3), p2.cx(16.2), p2.py(60.0), color=PURPLE, sw=1.55, dash="5,4")
    doc.text(p2.cx(16.2), p2.py(60.0) + 14, "BSL", color=PURPLE, size=10.5, weight=800, anchor="end")
    doc.badge(p2.cx(11), p2.py(84.0), "1", bg=GREEN)
    doc.callout(p2.cx(5.2), p2.py(84.0), p2.cx(10.3), p2.py(84.0), t["r1"], stroke=GREEN, fill="#edfbf3", font_size=10.2)
    doc.badge(p2.cx(13), p2.py(46.0), "2", bg=BLUE)
    doc.callout(p2.cx(12.2), p2.py(28.0), p2.cx(13), p2.py(59.0), t["r2"], stroke=BLUE, fill="#eff6ff", font_size=10.2)

    doc.baseline(36, 696, 574)
    doc.baseline(746, 1404, 574)
    doc.footer_box(36, 696, 594, t["f1"], tone="red")
    doc.footer_box(746, 1404, 594, t["f2"], tone="green")
    return doc.to_svg()


# ============================================================================
# 7. g09_premium_discount (1440x680) — NOW SHOWS PRIOR 4-BAR PB + BOS LEG!
# ============================================================================
G09_TEXT = {
    "pt-br": {
        "title": "Premium, Discount e OTE (62%–79%) na Perna do BOS",
        "sub": "Meça sempre da origem ao fim da perna do último BOS (0 na ponta final) — compre no Discount verde e venda no Premium verde",
        "p1": "1. Perna de Alta (pós-BOS) · Compre no Discount / OTE",
        "p2": "2. Perna de Baixa (pós-BOS) · Venda no Premium / OTE",
        "prem": "Premium (caro)",
        "disc": "Discount (barato)",
        "f1": "Abaixo de 50% (Discount verde) e especialmente na OTE (62%–79%, centro 70,5%), a compra oferece melhor R:R.",
        "f2": "Acima de 50% (Premium verde) e especialmente na OTE (62%–79%, centro 70,5%), a venda oferece melhor R:R.",
    },
    "en-us": {
        "title": "Premium, Discount & OTE (62%–79%) on the BOS Leg",
        "sub": "Always pull from origin to end of the latest BOS leg (0 at the end) — buy in green Discount and sell in green Premium",
        "p1": "1. Bullish BOS Leg · Buy in Discount / OTE",
        "p2": "2. Bearish BOS Leg · Sell in Premium / OTE",
        "prem": "Premium (expensive)",
        "disc": "Discount (cheap)",
        "f1": "Below 50% (green Discount) and especially inside OTE (62%–79%, sweet spot 70.5%), longs deliver superior R:R.",
        "f2": "Above 50% (green Premium) and especially inside OTE (62%–79%, sweet spot 70.5%), shorts deliver superior R:R.",
    },
    "es-latam": {
        "title": "Premium, Discount y OTE (62%–79%) en la Pierna del BOS",
        "sub": "Traza del origen al fin de la pierna del último BOS (0 al final) — compra en Discount verde y vende en Premium verde",
        "p1": "1. Pierna Alcista (post-BOS) · Compra en Discount / OTE",
        "p2": "2. Pierna Bajista (post-BOS) · Venta en Premium / OTE",
        "prem": "Premium (caro)",
        "disc": "Discount (barato)",
        "f1": "Debajo del 50% (Discount verde) y en especial en la OTE (62%–79%, centro 70,5%), la compra ofrece mejor R:R.",
        "f2": "Encima del 50% (Premium verde) y en especial en la OTE (62%–79%, centro 70,5%), la venta ofrece mejor R:R.",
    },
}


def build_g09(loc: str) -> str:
    t = G09_TEXT[loc]
    doc = SVGDoc(1440, 680, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1: H(2, hi=48) -> 4-bar PB HL(6, lo=16 = Fib 1.0) -> 5-bar BOS leg to HH(11, hi=86 = Fib 0.0) -> 5-bar pullback into OTE 0.705 (~36.6) at idx 16 -> 4-bar expansion(20)
    b1 = SeriesBuilder(22.0)
    b1.leg(46.0, 3, end_hi=48.0)             # 0..2 -> H at 2 = 48.0
    b1.leg(18.5, 4, end_lo=16.0)             # 3..6 -> 4 bear PB -> HL at 6 = 16.0 (Fib 1.0!)
    b1.leg(83.5, 5, end_hi=86.0)             # 7..11 -> BOS above 48, HH at 11 = 86.0 (Fib 0.0!)
    # OTE 0.705 = 86 - 0.705 * (86 - 16) = 86 - 49.35 = 36.65
    b1.leg(39.0, 5, end_lo=36.6)             # 12..16 -> 5 bear PB bars into exact 0.705 OTE!
    b1.leg(93.0, 4, end_hi=96.0)             # 17..20 -> expansion breaking HH!
    c1 = b1.build()
    bos1 = next(i for i in range(7, 12) if c1[i][3] > c1[2][1])
    validate_swings(c1, [(2, "H"), (6, "L"), (11, "H"), (16, "L")], name="g09_p1", min_gap=4, min_opp_candles=4)
    validate_break(c1, 2, bos1, "bull", name="g09_p1", label="BOS")

    p1 = Panel(36, 130, 660, 566, len(c1), 8, 102)
    doc.grid(p1)
    doc.fibo(p1, p1.cx(6) - 6, p1.cx(20) + 12, p_zero=86.0, p_one=16.0, prem_lbl=t["prem"], disc_lbl=t["disc"])
    doc.candles(p1, c1)
    doc.struct_line(p1, 2, bos1 + 0.5, c1[2][1], "BOS", color=GREEN, above=True)
    doc.dot(p1.cx(16), p1.py(36.65), color=GREEN, r=5.0)

    # Panel 2: L(2, lo=52) -> 4-bar PB LH(6, hi=84 = Fib 1.0) -> 5-bar BOS leg to LL(11, lo=14 = Fib 0.0) -> 5-bar pullback into OTE 0.705 (14 + 0.705*70 = 63.35) at idx 16 -> 4-bar dump(20)
    b2 = SeriesBuilder(78.0)
    b2.leg(54.0, 3, end_lo=52.0)             # 0..2 -> L at 2 = 52.0
    b2.leg(81.5, 4, end_hi=84.0)             # 3..6 -> 4 bull PB -> LH at 6 = 84.0 (Fib 1.0!)
    b2.leg(16.5, 5, end_lo=14.0)             # 7..11 -> BOS below 52, LL at 11 = 14.0 (Fib 0.0!)
    b2.leg(61.0, 5, end_hi=63.4)             # 12..16 -> 5 bull PB bars into exact 0.705 OTE!
    b2.leg(7.0, 4, end_lo=4.5)               # 17..20 -> expansion breaking LL!
    c2 = b2.build()
    bos2 = next(i for i in range(7, 12) if c2[i][3] < c2[2][2])
    validate_swings(c2, [(2, "L"), (6, "H"), (11, "L"), (16, "H")], name="g09_p2", min_gap=4, min_opp_candles=4)
    validate_break(c2, 2, bos2, "bear", name="g09_p2", label="BOS")

    p2 = Panel(746, 130, 1368, 566, len(c2), 0, 94)
    doc.grid(p2)
    doc.fibo(p2, p2.cx(6) - 6, p2.cx(20) + 12, p_zero=14.0, p_one=84.0, prem_lbl=t["prem"], disc_lbl=t["disc"])
    doc.candles(p2, c2)
    doc.struct_line(p2, 2, bos2 + 0.5, c2[2][2], "BOS", color=RED, above=False)
    doc.dot(p2.cx(16), p2.py(63.35), color=RED, r=5.0)

    doc.baseline(36, 696, 592)
    doc.baseline(746, 1404, 592)
    doc.footer_box(36, 696, 612, t["f1"], tone="green")
    doc.footer_box(746, 1404, 612, t["f2"], tone="red")
    return doc.to_svg()


# ============================================================================
# 8. f03_order_block (1440x660)
# ============================================================================
F03_TEXT = {
    "pt-br": {
        "title": "OB Operacional (Playbook 1): Reversão (Qualquer Cor) × Continuação (Cor Oposta)",
        "sub": "A regra de marcação muda conforme a posição do bloco na perna — nunca aplique “sempre cor oposta” na extremidade",
        "p1": "1. Na Reversão (Extremidade) · Última vela de qualquer cor",
        "p2": "2. Na Continuação (Meio da Perna) · Cor oposta obrigatória",
        "c1": "Vela do extremo é VERDE — vale!",
        "c2": "Obrigatório: última vela de COR OPOSTA",
        "entry": "Entrada",
        "f1": "Na reversão (CHoCH), marque o último candle do extremo — de qualquer cor.",
        "f2": "Na continuação (BOS no meio da perna), o OB precisa ser a última vela de cor oposta.",
    },
    "en-us": {
        "title": "Operational OB (Playbook 1): Reversal (Any Color) vs. Continuation (Opposite Color)",
        "sub": "Marking rules depend on leg position — never force “opposite color only” at a reversal extreme",
        "p1": "1. At a Reversal Extreme · Last Candle of Any Color",
        "p2": "2. Mid-Leg Continuation (BOS) · Opposite Color Mandatory",
        "c1": "Extreme candle is GREEN — valid!",
        "c2": "Mandatory: last OPPOSITE-COLOR candle",
        "entry": "Entry",
        "f1": "At a reversal extreme (CHoCH), mark the extreme candle itself — regardless of its color.",
        "f2": "In mid-leg continuation (BOS), the OB must be the last opposite-color candle before expansion.",
    },
    "es-latam": {
        "title": "OB Operativo (Playbook 1): Reversión (Cualquier Color) × Continuación (Color Opuesto)",
        "sub": "La regla cambia según la posición en la pierna — nunca apliques “solo color opuesto” en el extremo",
        "p1": "1. En Reversión (Extremo) · Última vela de cualquier color",
        "p2": "2. En Continuación (Media Pierna) · Color opuesto obligatorio",
        "c1": "La vela extrema es VERDE — ¡vale!",
        "c2": "Obligatorio: última vela de COLOR OPUESTO",
        "entry": "Entrada",
        "f1": "En reversión (CHoCH), marca el último candle del extremo — de cualquier color.",
        "f2": "En continuación (BOS en media pierna), el OB debe ser la última vela de color opuesto.",
    },
}


def build_f03(loc: str) -> str:
    t = F03_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1: Drop to L(2) -> 4-bar PB LH(6, hi=60) -> 4-bar drop to extreme GREEN candle at idx 10 (lo=14, open=19, close=31)! -> CHoCH breaking LH(13) -> 4-bar PB to OB(18) -> rally(21)
    b1 = SeriesBuilder(82.0)
    b1.leg(44.0, 3, end_lo=42.0)             # 0..2 -> L at 2 = 42.0
    b1.leg(58.0, 4, end_hi=60.0)             # 3..6 -> 4 bull PB -> LH at 6 = 60.0
    b1.leg(24.0, 3, end_lo=22.0)             # 7..9 -> bearish break below L
    b1.raw(21.0, 32.0, 14.0, 30.5)           # 10 -> EXTREME CANDLE IS GREEN! (lo=14.0 lowest low, bull body 21..30.5)
    b1.leg(74.0, 4, end_hi=76.5)             # 11..14 -> CHoCH body close above LH(60.0)!
    b1.leg(34.0, 4, end_lo=31.0)             # 15..18 -> 4 bear PB bars tapping top of green extreme OB (32.0)!
    b1.leg(90.0, 4, end_hi=93.0)             # 19..22 -> strong rally
    c1 = b1.build()
    ch1 = next(i for i in range(11, 15) if c1[i][3] > c1[6][1])
    validate_swings(c1, [(2, "L"), (6, "H"), (10, "L"), (14, "H"), (18, "L")], name="f03_p1", min_gap=4, min_opp_candles=3)
    validate_break(c1, 6, ch1, "bull", name="f03_p1", label="CHoCH")

    p1 = Panel(36, 130, 696, 548, len(c1), 4, 98)
    doc.grid(p1)
    ob1_bot, ob1_top = c1[10][2], c1[10][1]
    doc.ob_box(p1, 10, 18.5, ob1_bot, ob1_top)
    doc.candles(p1, c1)
    doc.text(p1.cx(6), p1.py(c1[6][1]) - 8, "LH", color=MUTED, size=10.5, weight=800, anchor="middle")
    doc.struct_line(p1, 6, ch1 + 0.5, c1[6][1], "CHoCH", color=GREEN, above=True)
    doc.callout(p1.cx(4.5), p1.py(12.0), p1.cx(9.6), p1.py(18.0), t["c1"], stroke=BLUE, fill="#eff6ff", font_size=10.2)
    doc.dot(p1.cx(18), p1.py(ob1_top), color=GREEN)
    doc.text(p1.cx(18.4), p1.py(ob1_top) + 14, t["entry"], color=GREEN, size=10.2, weight=800)

    # Panel 2: Uptrend H(3, hi=54) -> 4-bar bear PB HL(7, lo=30, last bear candle!) -> 4-bar BOS leg to HH(11, hi=78) -> 4-bar PB to BOS OB(15) -> rally(19)
    b2 = SeriesBuilder(12.0)
    b2.leg(52.0, 4, end_hi=54.0)             # 0..3 -> H at 3 = 54.0
    b2.leg(33.0, 4, end_lo=30.0)             # 4..7 -> 4 bear PB bars -> last opposite-color candle at idx 7 (HL=30.0)
    b2.leg(76.0, 4, end_hi=78.5)             # 8..11 -> BOS above 54.0! HH at 11
    b2.leg(42.5, 4, end_lo=39.5)             # 12..15 -> 4 bear PB bars tapping top of BOS OB (idx 7 high~41.0)
    b2.leg(91.0, 4, end_hi=94.0)             # 16..19 -> continuation rally
    c2 = b2.build()
    bos2 = next(i for i in range(8, 12) if c2[i][3] > c2[3][1])
    validate_swings(c2, [(3, "H"), (7, "L"), (11, "H"), (15, "L")], name="f03_p2", min_gap=4, min_opp_candles=4)
    validate_break(c2, 3, bos2, "bull", name="f03_p2", label="BOS")

    p2 = Panel(746, 130, 1404, 548, len(c2), 6, 98)
    doc.grid(p2)
    ob2_bot, ob2_top = c2[7][2], c2[7][1]
    doc.ob_box(p2, 7, 15.6, ob2_bot, ob2_top)
    doc.candles(p2, c2)
    doc.struct_line(p2, 3, bos2 + 0.5, c2[3][1], "BOS", color=GREEN, above=True)
    doc.callout(p2.cx(8.2), p2.py(15.0), p2.cx(7), p2.py(ob2_bot), t["c2"], stroke=ORANGE, fill="#fff7ed", font_size=10.2)
    doc.dot(p2.cx(15), p2.py(ob2_top), color=GREEN)
    doc.text(p2.cx(15.4), p2.py(ob2_top) + 14, t["entry"], color=GREEN, size=10.2, weight=800)

    doc.baseline(36, 696, 574)
    doc.baseline(746, 1404, 574)
    doc.footer_box(36, 696, 594, t["f1"], tone="blue")
    doc.footer_box(746, 1404, 594, t["f2"], tone="amber")
    return doc.to_svg()


# ============================================================================
# 9. g08_poi_relevante (1440x620) — FIXES 1-BAR LH -> 4-BAR ISOLATED LH!
# ============================================================================
G08_TEXT = {
    "pt-br": {
        "title": "POI Relevante (3 Ingredientes) × POI Fraco",
        "sub": "Não marque toda vela ou gap do gráfico — priorize zonas que nasceram com sweep, deslocamento e quebra de swing válido",
        "p1": "1. POI Forte · Sweep + Deslocamento (FVG) + Quebra (CHoCH)",
        "p2": "2. POI Fraco · Sem sweep, sem deslocamento e sem quebra",
        "s1": "Sweep de SSL",
        "s2": "Deslocamento + FVG",
        "s3": "Quebra (CHoCH)",
        "poi_fvg": "POI (FVG)",
        "no_brk": "Topo (LH) não rompido",
        "ssl_ok": "SSL intacta (não varreu)",
        "weak_tag": "✗ Sem energia → furado fácil",
        "f1": "Quando os 3 ingredientes se juntam, o reteste na zona (FVG/OB) tende a segurar com força.",
        "f2": "Sem varrer liquidez nem quebrar estrutura, a zona fraca vira apenas liquidez no caminho da queda.",
    },
    "en-us": {
        "title": "High-Probability POI (3 Ingredients) vs. Weak POI",
        "sub": "Don't mark every random candle or gap — prioritize zones born from a sweep, displacement, and a real swing break",
        "p1": "1. Strong POI · Sweep + Displacement (FVG) + CHoCH",
        "p2": "2. Weak POI · No Sweep, No Displacement, No Break",
        "s1": "SSL Sweep",
        "s2": "Displacement + FVG",
        "s3": "Structure Break (CHoCH)",
        "poi_fvg": "POI (FVG)",
        "no_brk": "LH never broken",
        "ssl_ok": "SSL intact (never swept)",
        "weak_tag": "✗ No energy → cut straight through",
        "f1": "When all 3 ingredients align, the first retest of the zone (FVG/OB) tends to hold cleanly.",
        "f2": "Without a liquidity sweep or structure break, a weak zone becomes fuel on the way lower.",
    },
    "es-latam": {
        "title": "POI Relevante (3 Ingredientes) × POI Débil",
        "sub": "No marques cualquier vela o gap — prioriza zonas nacidas con sweep, desplazamiento y ruptura de swing válido",
        "p1": "1. POI Fuerte · Sweep + Desplazamiento (FVG) + CHoCH",
        "p2": "2. POI Débil · Sin sweep, sin desplazamiento ni ruptura",
        "s1": "Sweep de SSL",
        "s2": "Desplazamiento + FVG",
        "s3": "Ruptura (CHoCH)",
        "poi_fvg": "POI (FVG)",
        "no_brk": "Máximo (LH) no roto",
        "ssl_ok": "SSL intacta (no barrió)",
        "weak_tag": "✗ Sin energía → perforado fácil",
        "f1": "Cuando se juntan los 3 ingredientes, el retest en la zona (FVG/OB) suele defender con fuerza.",
        "f2": "Sin barrer liquidez ni romper estructura, la zona débil se vuelve liquidez en el camino a la baja.",
    },
}


def build_g08(loc: str) -> str:
    t = G08_TEXT[loc]
    doc = SVGDoc(1440, 620, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1: Drop to SSL(2, lo=28) -> 4-bar isolated PB to LH(6, hi=54) -> 4-bar drop sweeping SSL at idx 10 (lo=16) -> 3-bar displacement creating FVG(11..13) & CHoCH > 54 -> 3-bar retest into FVG(16) -> rally(19)
    b1 = SeriesBuilder(64.0)
    b1.leg(30.5, 3, end_lo=28.0)             # 0..2 -> SSL at 2 = 28.0
    b1.leg(51.5, 4, end_hi=54.0)             # 3..6 -> 4 bull PB bars -> isolated LH at 6 = 54.0!
    b1.leg(31.0, 3, end_lo=29.0)             # 7..9 -> descent back toward SSL
    b1.raw(31.0, 35.0, 17.0, 23.0)           # 10 -> bear candle SWEEPS SSL (lo=17 < 28)
    b1.raw(23.0, 60.5, 22.0, 58.0)           # 11 -> huge displacement bull bar! Breaks LH(54.0) = CHoCH!
    b1.raw(58.0, 74.5, 50.0, 71.0)           # 12 -> candle 3 of FVG: low=50.0 > high[10]=35.0 -> clean FVG (35..50)!
    b1.leg(44.0, 3, end_lo=41.5)             # 13..15 -> 3 bear retest bars tapping FVG (35..50)
    b1.leg(89.0, 4, end_hi=92.0)             # 16..19 -> strong rally from POI!
    c1 = b1.build()
    fvg_bot, fvg_top = validate_fvg(c1, 11, "bull", name="g08_p1")
    validate_swings(c1, [(2, "L"), (6, "H"), (10, "L"), (12, "H")], name="g08_p1", min_gap=2, min_opp_candles=2, check_isolation=False)
    validate_swings(c1, [(2, "L"), (6, "H"), (10, "L")], name="g08_p1_core", min_gap=4, min_opp_candles=4)
    validate_break(c1, 6, 11, "bull", name="g08_p1", label="CHoCH")

    p1 = Panel(36, 128, 696, 514, len(c1), 6, 98)
    doc.grid(p1)
    doc.fvg_box(p1, 10.5, 16.2, fvg_bot, fvg_top)
    doc.candles(p1, c1)
    doc.hline(p1.cx(2), p1.cx(11.3), p1.py(28.0), color=PURPLE, sw=1.45, dash="5,4")
    doc.text(p1.cx(5), p1.py(28.0) + 14, "SSL", color=PURPLE, size=10.2, weight=800, anchor="middle")
    doc.badge(p1.cx(10), p1.py(11.0), "1", bg=PURPLE)
    doc.text(p1.cx(10.8), p1.py(11.0) + 3.5, t["s1"], color=PURPLE, size=10.5, weight=800)

    doc.hline(p1.cx(6), p1.cx(12.2), p1.py(54.0), color=GREEN, sw=1.5, dash="5,4")
    doc.badge(p1.cx(11), p1.py(74.0), "2", bg=TEAL)
    doc.text(p1.cx(11), p1.py(82.5), t["s2"], color=TEAL, size=10.5, weight=800, anchor="middle")
    doc.badge(p1.cx(12), p1.py(89.5), "3", bg=GREEN)
    doc.text(p1.cx(12.8), p1.py(89.5) + 3.5, t["s3"], color=GREEN, size=10.5, weight=800)
    doc.text(p1.cx(12.8), p1.py((fvg_bot + fvg_top) / 2) + 3, t["poi_fvg"], color=TEAL, size=10, weight=800, anchor="middle")

    # Panel 2: Drop to SSL(2, lo=28) -> 4-bar PB to LH(6, hi=60) -> 4-bar drift stopping ABOVE SSL(10, lo=34) -> weak bounce failing below LH(14, hi=52) -> crash through SSL(15..19)!
    b2 = SeriesBuilder(68.0)
    b2.leg(30.5, 3, end_lo=28.0)             # 0..2 -> SSL at 2 = 28.0
    b2.leg(57.5, 4, end_hi=60.0)             # 3..6 -> 4 bull PB bars -> LH at 6 = 60.0
    b2.leg(37.0, 4, end_lo=35.0)             # 7..10 -> NEVER sweeps SSL(28)! Weak OB at 10
    b2.leg(50.5, 4, end_hi=52.5)             # 11..14 -> feeble bounce, fails below LH(60.0)!
    b2.leg(10.0, 5, end_lo=7.5)              # 15..19 -> slices straight through weak OB & SSL!
    c2 = b2.build()
    validate_swings(c2, [(2, "L"), (6, "H"), (10, "L"), (14, "H")], name="g08_p2", min_gap=4, min_opp_candles=4)

    p2 = Panel(746, 128, 1404, 514, len(c2), 4, 96)
    doc.grid(p2)
    doc.ob_box(p2, 10, 16.5, c2[10][2], c2[10][0], dashed=True)
    doc.candles(p2, c2)
    doc.hline(p2.cx(6), p2.cx(16), p2.py(60.0), color=MUTED, sw=1.4, dash="4,4")
    doc.text(p2.cx(11), p2.py(60.0) - 8, t["no_brk"], color=MUTED, size=10.2, weight=800, anchor="middle")
    doc.hline(p2.cx(2), p2.cx(17), p2.py(28.0), color=PURPLE, sw=1.45, dash="5,4")
    doc.text(p2.cx(9), p2.py(28.0) + 14, t["ssl_ok"], color=PURPLE, size=10.2, weight=800, anchor="middle")
    doc.text(p2.cx(17.1), p2.py(c2[10][0] - 2), "OB?", color=MUTED, size=10, weight=800)
    doc.pill(p2.cx(14.5), p2.py(84.0), t["weak_tag"], stroke=RED, fill="#fff7f7", font_size=10.5)

    doc.baseline(36, 696, 536)
    doc.baseline(746, 1404, 536)
    doc.footer_box(36, 696, 554, t["f1"], tone="green")
    doc.footer_box(746, 1404, 554, t["f2"], tone="red")
    return doc.to_svg()


# ============================================================================
# 10. g19_refinamento_ob (1440x660)
# ============================================================================
G19_TEXT = {
    "pt-br": {
        "title": "Refinamento de OB: Esperar a Reação no M1 em Vez de “OB Dentro de OB”",
        "sub": "Mesmo POI de M15 com pullbacks isolados (≥ 4 velas) — o refinamento real nasce da virada confirmada no M1",
        "p1": "1. Errado · Micro-OB escondido no fundo do POI",
        "p2": "2. Certo · M1 faz BOS → CHoCH no POI e revela o OB real",
        "poi": "POI · OB de M15",
        "micro": "Micro-OB (nunca tocado)",
        "miss": "Vira na borda → fica de fora",
        "sell": "Venda no reteste do OB",
        "f1": "Esconder ordem num micro-OB lá no fundo do POI faz você assistir à queda inteira de fora.",
        "f2": "Deixe o M1 formar pullback válido (HL), fazer BOS no POI, confirmar CHoCH e use o OB real da virada.",
    },
    "en-us": {
        "title": "OB Refinement: Wait for M1 Reaction Instead of “OB Inside OB”",
        "sub": "Same M15 POI with isolated swings (≥ 4 bars) — proper refinement comes from the confirmed M1 reversal",
        "p1": "1. Wrong · Micro-OB Buried Deep Inside the POI",
        "p2": "2. Right · M1 Prints BOS → CHoCH at POI & Reveals Real OB",
        "poi": "M15 Supply OB (POI)",
        "micro": "Micro-OB (never tapped)",
        "miss": "Turns at the edge → missed move",
        "sell": "Short on M1 OB retest",
        "f1": "Burying a limit order inside a micro-OB at the back of the POI leaves you watching the whole drop unfold.",
        "f2": "Let M1 build a valid pullback (HL), BOS into the POI, print a real CHoCH, and execute on the reaction OB.",
    },
    "es-latam": {
        "title": "Refinamiento de OB: Esperar Reacción en M1 en Vez de “OB Dentro de OB”",
        "sub": "Mismo POI de M15 con retrocesos aislados (≥ 4 velas) — el refinamiento nace del giro confirmado en M1",
        "p1": "1. Incorrecto · Micro-OB escondido al fondo del POI",
        "p2": "2. Correcto · M1 hace BOS → CHoCH en POI y revela el OB real",
        "poi": "POI · OB de M15",
        "micro": "Micro-OB (nunca tocado)",
        "miss": "Gira en el borde → quedas fuera",
        "sell": "Venta en retest del OB",
        "f1": "Esconder una orden en un micro-OB al fondo del POI te deja viendo toda la caída desde afuera.",
        "f2": "Deja que M1 forme retroceso válido (HL), haga BOS en el POI, confirme CHoCH y usa el OB real del giro.",
    },
}


def build_g19(loc: str) -> str:
    t = G19_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Identical 24-bar realistic M1 price path in both panels!
    # Rise to H(4, hi=56) -> 4-bar PB HL(8, lo=38) -> 4-bar BOS into M15 POI (71..92) peaking at HH(12, hi=80.5) -> 4-bar CHoCH drop breaking HL(38) to Low(16, lo=28) -> 4-bar retest to M1 OB(20, hi=70) -> 4-bar drop(24)
    b = SeriesBuilder(12.0)
    b.leg(54.0, 5, end_hi=56.0)              # 0..4 -> H at 4 = 56.0
    b.leg(40.0, 4, end_lo=38.0)              # 5..8 -> 4 bear PB -> HL at 8 = 38.0
    b.leg(78.5, 4, end_hi=80.5)              # 9..12 -> BOS above 56! Taps M15 POI (71..92), HH at 12 (green OB candle: ~69..80.5)
    b.leg(30.5, 4, end_lo=28.0)              # 13..16 -> CHoCH body closes below HL(38.0)!
    b.leg(68.0, 4, end_hi=70.5)              # 17..20 -> 4 bull PB bars tapping M1 OB bottom (69.0)!
    b.leg(14.0, 4, end_lo=11.5)              # 21..24 -> full expansion down!
    c = b.build()
    bos = next(i for i in range(9, 13) if c[i][3] > c[4][1])
    ch = next(i for i in range(13, 17) if c[i][3] < c[8][2])
    validate_swings(c, [(4, "H"), (8, "L"), (12, "H"), (16, "L"), (20, "H")], name="g19", min_gap=4, min_opp_candles=4)
    validate_break(c, 4, bos, "bull", name="g19", label="BOS")
    validate_break(c, 8, ch, "bear", name="g19", label="CHoCH")

    # Panel 1 (Wrong)
    p1 = Panel(36, 130, 696, 548, len(c), 4, 100)
    doc.grid(p1)
    doc.zone(p1.x1, p1.py(94), p1.x2, p1.py(71), fill="#c5beab", fill_opacity=0.32, stroke="#7c7767")
    doc.zone(p1.x1 + 6, p1.py(93), p1.x2 - 6, p1.py(86), fill="#ef4444", fill_opacity=0.14, stroke=RED, dash="4,3", midline=False)
    doc.text(p1.x1 + 10, p1.py(73.5), t["poi"], color=INK, size=10.5, weight=800)
    doc.text(p1.x2 - 12, p1.py(88.5), t["micro"], color=RED, size=10, weight=800, anchor="end")
    doc.candles(p1, c)
    doc.callout(p1.cx(18.5), p1.py(81.5), p1.cx(12), p1.py(80.5), t["miss"], stroke=RED, fill="#fff7f7", font_size=10.2, dot=True)

    # Panel 2 (Right)
    p2 = Panel(746, 130, 1404, 548, len(c), 4, 100)
    doc.grid(p2)
    doc.zone(p2.x1, p2.py(94), p2.x2, p2.py(71), fill="#c5beab", fill_opacity=0.32, stroke="#7c7767")
    doc.text(p2.x1 + 10, p2.py(73.5), t["poi"], color=INK, size=10.5, weight=800)
    ob_bot, ob_top = c[12][0], c[12][1]
    doc.ob_box(p2, 12, 20.6, ob_bot, ob_top)
    doc.candles(p2, c)
    doc.struct_line(p2, 4, bos + 0.5, c[4][1], "BOS", color=GREEN, above=True)
    doc.text(p2.cx(8), p2.py(c[8][2]) + 14, "HL", color=INK, size=10.2, weight=800, anchor="middle")
    doc.struct_line(p2, 8, ch + 0.5, c[8][2], "CHoCH", color=RED, above=False)
    doc.text(p2.cx(21.2), p2.py((ob_bot + ob_top) / 2) + 3, "OB M1", color=INK, size=10, weight=800)
    doc.callout(p2.cx(18.5), p2.py(91.0), p2.cx(20), p2.py(ob_bot), t["sell"], stroke=GREEN, fill="#edfbf3", font_size=10.2, dot=True)

    doc.baseline(36, 696, 574)
    doc.baseline(746, 1404, 574)
    doc.footer_box(36, 696, 594, t["f1"], tone="red")
    doc.footer_box(746, 1404, 594, t["f2"], tone="green")
    return doc.to_svg()


# ============================================================================
# 11. g29_replay_mtf (1440x640) — M15 BOS + Fibo + M1 4-bar LH + BOS + CHoCH!
# ============================================================================
G29_TEXT = {
    "pt-br": {
        "title": "Alinhamento Multi-Timeframe (MTF): Contexto no HTF + Gatilho no LTF",
        "sub": "O mesmo movimento visto em duas escalas · M15 define onde procurar (Discount), M1 confirma com pullback isolado + CHoCH",
        "p1": "1. HTF (M15) · BOS de Alta, Discount (Fibo) e POI",
        "p2": "2. LTF (M1) · Zoom dentro do POI de M15",
        "target": "Alvo · Máxima HTF (BSL)",
        "prem": "Premium (caro)",
        "disc": "Discount (barato)",
        "ob15": "OB M15",
        "zoom": "Zoom M1 →",
        "poi_band": "Faixa do POI de M15",
        "entry": "Entrada alinhada ao M15",
        "choch": "CHoCH de alta (M1)",
        "ob1": "OB M1",
        "stop": "Stop",
        "f1": "M15 confirma alta (BOS) e recua ao POI no Discount verde (> 50% Fibo): o plano procura apenas compras.",
        "f2": "Dentro do POI, o M1 faz pullback válido (4 velas → LH) + BOS → CHoCH e entra no OB curto a favor do M15.",
    },
    "en-us": {
        "title": "Multi-Timeframe Alignment (MTF): HTF Context + LTF Trigger",
        "sub": "Same move across two scales · M15 defines where to look (Discount), M1 confirms with isolated swings + CHoCH",
        "p1": "1. HTF (M15) · Bullish BOS, Discount (Fib) & POI",
        "p2": "2. LTF (M1) · Zoom Inside the M15 POI",
        "target": "Target · HTF High (BSL)",
        "prem": "Premium (expensive)",
        "disc": "Discount (cheap)",
        "ob15": "M15 OB",
        "zoom": "Zoom M1 →",
        "poi_band": "M15 POI Zone",
        "entry": "Entry aligned with M15",
        "choch": "Bullish CHoCH (M1)",
        "ob1": "M1 OB",
        "stop": "Stop",
        "f1": "M15 confirms bullish BOS and pulls back to Discount (> 50% Fib): you only hunt long setups.",
        "f2": "Inside the POI, M1 builds a valid 4-bar pullback (LH) + BOS → CHoCH and enters on the tight M1 OB.",
    },
    "es-latam": {
        "title": "Alineación Multi-Timeframe (MTF): Contexto HTF + Gatillo LTF",
        "sub": "El mismo movimiento en dos escalas · M15 define dónde buscar (Discount), M1 confirma con estructura válida + CHoCH",
        "p1": "1. HTF (M15) · BOS Alcista, Discount (Fibo) y POI",
        "p2": "2. LTF (M1) · Zoom dentro del POI de M15",
        "target": "Objetivo · Máximo HTF (BSL)",
        "prem": "Premium (caro)",
        "disc": "Discount (barato)",
        "ob15": "OB M15",
        "zoom": "Zoom M1 →",
        "poi_band": "Zona del POI de M15",
        "entry": "Entrada alineada a M15",
        "choch": "CHoCH alcista (M1)",
        "ob1": "OB M1",
        "stop": "Stop",
        "f1": "M15 confirma BOS alcista y retrocede al POI en Discount verde (> 50% Fibo): el plan busca solo compras.",
        "f2": "Dentro del POI, M1 forma retroceso válido (4 velas → LH) + BOS → CHoCH y entra en el OB corto a favor de M15.",
    },
}


def build_g29(loc: str) -> str:
    t = G29_TEXT[loc]
    doc = SVGDoc(1440, 640, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1 (M15): H(2, hi=46) -> 4-bar PB HL(6, lo=16 = Fib 1.0, OB M15!) -> 5-bar BOS leg to HH(11, hi=86 = Fib 0.0) -> 5-bar pullback into Discount OB (16, lo=24) -> 4-bar rally to BSL(20)
    b1 = SeriesBuilder(22.0)
    b1.leg(44.0, 3, end_hi=46.0)             # 0..2 -> H at 2
    b1.leg(18.5, 4, end_lo=16.0)             # 3..6 -> 4 bear PB -> HL at 6 = 16.0 (OB M15 candle!)
    b1.leg(83.5, 5, end_hi=86.0)             # 7..11 -> BOS above 46 -> HH at 11 = 86.0
    b1.leg(26.5, 5, end_lo=22.5)             # 12..16 -> 5 bear PB bars into OB M15 (16..27) inside Discount!
    b1.leg(91.0, 4, end_hi=94.0)             # 17..20 -> rally taking HTF BSL!
    c1 = b1.build()
    bos15 = next(i for i in range(7, 12) if c1[i][3] > c1[2][1])
    validate_swings(c1, [(2, "H"), (6, "L"), (11, "H"), (16, "L")], name="g29_p1", min_gap=4, min_opp_candles=4)
    validate_break(c1, 2, bos15, "bull", name="g29_p1", label="BOS_M15")

    p1 = Panel(36, 128, 660, 534, len(c1), 8, 102)
    doc.grid(p1)
    doc.fibo(p1, p1.cx(6) - 6, p1.cx(20) + 10, p_zero=86.0, p_one=16.0, prem_lbl=t["prem"], disc_lbl=t["disc"])
    doc.ob_box(p1, 6, 16.8, 16.0, 28.0)
    doc.text(p1.cx(11), p1.py(21.5), t["ob15"], color=INK, size=10, weight=800, anchor="middle")
    doc.candles(p1, c1)
    doc.struct_line(p1, 2, bos15 + 0.5, c1[2][1], "BOS", color=GREEN, above=True)
    doc.hline(p1.cx(11), p1.cx(20.5), p1.py(86.0), color=PURPLE, sw=1.45, dash="")
    doc.text(p1.cx(15.5), p1.py(86.0) - 9, t["target"], color=PURPLE, size=10.5, weight=800, anchor="middle")
    # Orange dashed zoom box on bar 16
    zx1, zx2 = p1.cx(15.3), p1.cx(16.7)
    doc.add(f'<rect x="{zx1:.1f}" y="{p1.py(34):.1f}" width="{zx2 - zx1:.1f}" height="{p1.py(13) - p1.py(34):.1f}" rx="5" fill="none" stroke="{ORANGE}" stroke-width="1.6" stroke-dasharray="4,3"/>')
    doc.text((zx1 + zx2) / 2, p1.py(11) + 12, t["zoom"], color=ORANGE, size=10, weight=800, anchor="middle")

    # Connector arrow between panels
    doc.hline(706, 734, 330, color=ORANGE, sw=2.0, dash="4,3")
    doc.add('<polygon points="736,330 728,325 728,335" fill="#c2410c"/>')

    # Panel 2 (M1 zoom): Drop to L(3, lo=44) -> 4-bar PB to LH(7, hi=60) -> 4-bar BOS into M15 POI (lo=18 at idx 11, M1 OB!) -> 4-bar CHoCH breaking LH(60) to HH(15, hi=74) -> 4-bar PB to M1 OB(19, lo=27) -> 4-bar rally(23)
    b2 = SeriesBuilder(84.0)
    b2.leg(46.0, 4, end_lo=44.0)             # 0..3 -> L at 3 = 44.0
    b2.leg(58.0, 4, end_hi=60.0)             # 4..7 -> 4 bull PB -> isolated LH at 7 = 60.0!
    b2.leg(21.0, 4, end_lo=18.5)             # 8..11 -> BOS below 44 into M15 POI (10..34), LL/OB at 11 (18.5..30)
    b2.leg(72.0, 4, end_hi=74.5)             # 12..15 -> CHoCH body close above LH(60.0)!
    b2.leg(31.5, 4, end_lo=28.5)             # 16..19 -> 4 bear PB tapping M1 OB top (30.5)!
    b2.leg(86.0, 4, end_hi=89.0)             # 20..23 -> rally aligned with M15!
    c2 = b2.build()
    bos1 = next(i for i in range(8, 12) if c2[i][3] < c2[3][2])
    ch1 = next(i for i in range(12, 16) if c2[i][3] > c2[7][1])
    validate_swings(c2, [(3, "L"), (7, "H"), (11, "L"), (15, "H"), (19, "L")], name="g29_p2", min_gap=4, min_opp_candles=4)
    validate_break(c2, 3, bos1, "bear", name="g29_p2", label="BOS_M1")
    validate_break(c2, 7, ch1, "bull", name="g29_p2", label="CHoCH_M1")

    p2 = Panel(746, 128, 1404, 534, len(c2), 6, 98)
    doc.grid(p2)
    doc.zone(p2.x1, p2.py(34.0), p2.x2, p2.py(10.0), fill="#c5beab", fill_opacity=0.25, stroke="#8a8474", midline=False)
    doc.text(p2.x1 + 10, p2.py(12.5), t["poi_band"], color=MUTED, size=10, weight=800)
    ob_bot, ob_top = c2[11][2], c2[11][0]
    doc.ob_box(p2, 11, 19.6, ob_bot, ob_top)
    doc.candles(p2, c2)
    doc.struct_line(p2, 3, bos1 + 0.5, c2[3][2], "BOS", color=MUTED, above=False)
    doc.text(p2.cx(7), p2.py(c2[7][1]) - 8, "LH", color=MUTED, size=10.2, weight=800, anchor="middle")
    doc.struct_line(p2, 7, ch1 + 0.5, c2[7][1], t["choch"], color=GREEN, above=True)
    doc.text(p2.cx(20.4), p2.py((ob_bot + ob_top) / 2) + 3, t["ob1"], color=INK, size=10, weight=800)
    doc.hline(p2.cx(17.5), p2.cx(22.0), p2.py(ob_bot - 3.5), color=RED, sw=1.4, dash="")
    doc.text(p2.cx(17.0), p2.py(ob_bot - 3.5) + 3.5, t["stop"], color=RED, size=10, weight=800, anchor="end")
    doc.callout(p2.cx(19.0), p2.py(91.0), p2.cx(19), p2.py(ob_top), t["entry"], stroke=GREEN, fill="#edfbf3", font_size=10.2, dot=True)

    doc.baseline(36, 696, 556)
    doc.baseline(746, 1404, 556)
    doc.footer_box(36, 696, 576, t["f1"], tone="blue")
    doc.footer_box(746, 1404, 576, t["f2"], tone="green")
    return doc.to_svg()


# ============================================================================
# 12. g36_posicionamento_htf_ltf (1440x680) — THE EXACT UPLOADED DIAGRAM!
# ============================================================================
G36_TEXT = {
    "pt-br": {
        "title": "Posicionamento de Mercado e Narrativa HTF ↔ LTF",
        "sub": "Por que um CHoCH rompido no HTF costuma gerar pullback mais fundo — com pullbacks isolados (≥ 4 velas) nos dois tempos",
        "p1": "1. Tempo Maior (HTF · M15 / H1) — Pós-CHoCH e Pressão Residual",
        "p2": "2. Tempo Menor (LTF · M1 / M5) — Zoom dentro da Correção",
        "lh": "LH protegido",
        "bos_dn": "BOS baixa",
        "choch_up": "CHoCH de alta (limpa BSL)",
        "bos_up": "BOS de alta confirma",
        "htf_ob": "POI / OB de Discount HTF",
        "res": "Pressão vendedora residual → pullback mais fundo",
        "err": "✗ Erro: comprar no caro pós-CHoCH",
        "bsl": "Alvo BSL HTF",
        "eq": "0.5 · Equilíbrio HTF",
        "ch_ltf": "CHoCH LTF",
        "play_a": "A · Venda tática no LTF (opcional)",
        "play_a_sub": "Alvo curto: 50% / Discount HTF",
        "play_b": "B · Compra principal no Discount HTF",
        "play_b_sub": "CHoCH LTF no POI → Alvo BSL HTF",
        "f1": "CHoCH contra a tendência limpa liquidez mas encontra força residual: espere o Discount verde (0.5–1.0).",
        "f2": "Não compre no vermelho (Premium): espere o Discount com CHoCH válido (B) — ou opere a volta tática até 50% (A).",
    },
    "en-us": {
        "title": "Market Positioning & HTF ↔ LTF Narrative",
        "sub": "Why a freshly broken HTF CHoCH often triggers a deeper pullback — built with isolated ≥ 4-bar swings on both scales",
        "p1": "1. Higher Timeframe (HTF · M15 / H1) — Post-CHoCH & Residual Pressure",
        "p2": "2. Lower Timeframe (LTF · M1 / M5) — Zoom Inside the Pullback Leg",
        "lh": "Protected LH",
        "bos_dn": "Bearish BOS",
        "choch_up": "Bullish CHoCH (sweeps BSL)",
        "bos_up": "Bullish BOS confirms",
        "htf_ob": "HTF Discount POI / OB",
        "res": "Residual selling pressure → deeper pullback",
        "err": "✗ Trap: chasing longs in Premium",
        "bsl": "HTF BSL Target",
        "eq": "0.5 · HTF Equilibrium",
        "ch_ltf": "LTF CHoCH",
        "play_a": "A · Tactical LTF short (optional)",
        "play_a_sub": "Capped target: 50% / HTF Discount",
        "play_b": "B · Primary long in HTF Discount",
        "play_b_sub": "LTF CHoCH at POI → Target HTF BSL",
        "f1": "A counter-trend CHoCH sweeps stops while prior selling pressure lingers: wait for green Discount (0.5–1.0).",
        "f2": "Don't chase red Premium: wait for a valid LTF CHoCH in Discount (B) — or cap tactical pullback shorts at 50% (A).",
    },
    "es-latam": {
        "title": "Posicionamiento de Mercado y Narrativa HTF ↔ LTF",
        "sub": "Por qué un CHoCH roto en HTF suele generar un retroceso más profundo — con swings aislados (≥ 4 velas) en ambos marcos",
        "p1": "1. Marco Mayor (HTF · M15 / H1) — Post-CHoCH y Presión Residual",
        "p2": "2. Marco Menor (LTF · M1 / M5) — Zoom dentro de la Corrección",
        "lh": "LH protegido",
        "bos_dn": "BOS bajista",
        "choch_up": "CHoCH alcista (barre BSL)",
        "bos_up": "BOS alcista confirma",
        "htf_ob": "POI / OB de Discount HTF",
        "res": "Presión vendedora residual → retroceso profundo",
        "err": "✗ Trampa: comprar caro post-CHoCH",
        "bsl": "Objetivo BSL HTF",
        "eq": "0.5 · Equilibrio HTF",
        "ch_ltf": "CHoCH LTF",
        "play_a": "A · Venta táctica en LTF (opcional)",
        "play_a_sub": "Objetivo corto: 50% / Discount HTF",
        "play_b": "B · Compra principal en Discount HTF",
        "play_b_sub": "CHoCH LTF en POI → Objetivo BSL HTF",
        "f1": "Un CHoCH contra tendencia barre liquidez pero encuentra fuerza residual: espera el Discount verde (0.5–1.0).",
        "f2": "No compres en Premium rojo: espera un CHoCH válido en Discount (B) — u opera la vuelta táctica al 50% (A).",
    },
}


def build_g36(loc: str) -> str:
    t = G36_TEXT[loc]
    doc = SVGDoc(1440, 680, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1 (HTF): Drop to L(2, lo=44) -> 4-bar PB to LH protegido(6, hi=66) -> 4-bar Bearish BOS to LL(10, lo=16 = Fib 1.0 & Discount OB!)
    # -> 5-bar Bullish CHoCH breaking LH(66) to HH(15, hi=84 = Fib 0.0) -> 5-bar deep pullback into Discount/OTE(20, lo=27) -> 4-bar Bullish BOS above 84(24)!
    b1 = SeriesBuilder(84.0)
    b1.leg(46.0, 3, end_lo=44.0)             # 0..2 -> L at 2 = 44.0
    b1.leg(64.0, 4, end_hi=66.0)             # 3..6 -> 4 bull PB bars -> isolated LH protegido at 6 = 66.0!
    b1.leg(18.5, 4, end_lo=16.0)             # 7..10 -> Bearish BOS below 44 -> LL at 10 = 16.0 (Fib 1.0 + HTF Discount OB!)
    b1.leg(81.5, 5, end_hi=84.0)             # 11..15 -> Bullish CHoCH closing above LH(66.0)! High = 84.0 (Fib 0.0!)
    b1.leg(29.0, 5, end_lo=26.5)             # 16..20 -> 5 bear pullback bars deep into Discount/OTE (0.79 = 30.3)!
    b1.leg(92.0, 4, end_hi=95.0)             # 21..24 -> Bullish BOS above 84.0 confirming uptrend!
    c1 = b1.build()
    bos_dn = next(i for i in range(7, 11) if c1[i][3] < c1[2][2])
    ch_up = next(i for i in range(11, 16) if c1[i][3] > c1[6][1])
    bos_up = next(i for i in range(21, 25) if c1[i][3] > c1[15][1])
    validate_swings(c1, [(2, "L"), (6, "H"), (10, "L"), (15, "H"), (20, "L")], name="g36_p1", min_gap=4, min_opp_candles=4)
    validate_break(c1, 2, bos_dn, "bear", name="g36_p1", label="BOS_dn")
    validate_break(c1, 6, ch_up, "bull", name="g36_p1", label="CHoCH_up")
    validate_break(c1, 15, bos_up, "bull", name="g36_p1", label="BOS_up")

    p1 = Panel(36, 130, 660, 566, len(c1), 4, 102)
    doc.grid(p1)
    doc.fibo(p1, p1.cx(10) - 6, p1.cx(24) + 10, p_zero=84.0, p_one=16.0)
    # HTF Discount OB
    doc.ob_box(p1, 10, 21.2, 16.0, 28.5)
    doc.text(p1.cx(15.6), p1.py(11.5), t["htf_ob"], color=INK, size=10, weight=800, anchor="middle")
    doc.text(p1.cx(15.6), p1.py(6.5), t["res"], color=RED, size=10, weight=800, anchor="middle")
    # Orange dashed zoom box on pullback leg (bars 15..20)
    zx1, zx2 = p1.cx(14.5), p1.cx(20.6)
    doc.add(f'<rect x="{zx1:.1f}" y="{p1.py(86.5):.1f}" width="{zx2 - zx1:.1f}" height="{p1.py(15.0) - p1.py(86.5):.1f}" rx="6" fill="none" stroke="{ORANGE}" stroke-width="1.55" stroke-dasharray="4,3"/>')
    doc.candles(p1, c1)
    doc.struct_line(p1, 2, bos_dn + 0.5, c1[2][2], t["bos_dn"], color=MUTED, above=False)
    doc.text(p1.cx(6), p1.py(c1[6][1]) - 8, t["lh"], color=PURPLE, size=10, weight=800, anchor="middle")
    doc.hline(p1.cx(6), p1.cx(ch_up + 0.6), p1.py(c1[6][1]), color=PURPLE, sw=1.55, dash="5,4")
    doc.text(p1.cx(12.2), p1.py(89.5), t["choch_up"], color=PURPLE, size=10.5, weight=800, anchor="middle")
    doc.text(p1.cx(22.2), p1.py(97.5), t["bos_up"], color=GREEN, size=10.2, weight=800, anchor="middle")

    # Curved dashed arrow inside HTF showing residual pressure pull down (sleek arrowhead)
    doc.add(
        f'<path d="M {p1.cx(15.6):.1f} {p1.py(80):.1f} Q {p1.cx(18.7):.1f} {p1.py(62):.1f} {p1.cx(19.9):.1f} {p1.py(37):.1f}" '
        f'fill="none" stroke="{RED}" stroke-width="1.7" stroke-dasharray="4,3"/>'
    )
    doc.add(f'<polygon points="{p1.cx(20.0):.1f},{p1.py(34.5):.1f} {p1.cx(19.65):.1f},{p1.py(38.8):.1f} {p1.cx(20.35):.1f},{p1.py(38.5):.1f}" fill="{RED}"/>')

    # Panel 2 (LTF Zoom inside the pullback leg) — ZERO shortcuts, REAL 4-bar isolated swings for BOTH LTF CHoCHs!
    # 0..2: LTF rally to H(2, hi=79)
    # 3..6: 4-bar isolated bear PB to HL(6, lo=65)
    # 7..9: 3-bar LTF rally to HTF top HH(9, hi=85.5 — RED X trap: buying Premium!)
    # 10..12: 3-bar LTF drop breaking HL(65) with BODY -> BEARISH CHoCH LTF! (idx 12 lo=58)
    # 13..15: 3-bar pullback to LTF supply OB(15, hi=77) -> Trade A tactical short!
    # 16..18: 3-bar drop to 50% / Discount L1(18, lo=38) -> Trade A target hit!
    # 19..22: 4-bar isolated bull PB to LH(22, hi=52)
    # 23..25: 3-bar drop into HTF Discount POI (lo=21 at idx 25, inside POI 14..28)
    # 26..29: 4-bar rally breaking LH(52) with BODY -> BULLISH CHoCH LTF! (HH at 29 hi=62)
    # 30..32: 3-bar pullback tapping LTF Demand OB at idx 32 (lo=28) -> Trade B primary long!
    # 33..37: 5-bar rally delivering straight to HTF BSL target (85.5 -> 91)!
    b2 = SeriesBuilder(55.0)
    b2.leg(77.0, 3, end_hi=79.0)             # 0..2 -> H at 2 = 79.0
    b2.leg(67.0, 4, end_lo=65.0)             # 3..6 -> 4 bear PB -> isolated HL at 6 = 65.0!
    b2.leg(83.5, 3, end_hi=85.5)             # 7..9 -> HH at 9 = 85.5 (HTF BSL high — trap!)
    b2.leg(59.5, 3, end_lo=57.5)             # 10..12 -> Bearish CHoCH LTF (body < 65.0!)
    b2.leg(75.5, 3, end_hi=77.5)             # 13..15 -> Retest to LTF supply -> Entry A!
    b2.leg(39.5, 3, end_lo=37.5)             # 16..18 -> Tactical short delivers to 50%/Discount (L1=37.5)!
    b2.leg(50.5, 4, end_hi=52.5)             # 19..22 -> 4 bull PB -> isolated LH at 22 = 52.5!
    b2.leg(23.5, 3, end_lo=21.0)             # 23..25 -> Taps deep inside HTF Discount POI (14..28)!
    b2.leg(60.5, 4, end_hi=62.5)             # 26..29 -> Bullish CHoCH LTF (body > 52.5!)
    b2.leg(31.0, 3, end_lo=28.5)             # 30..32 -> Retest into LTF demand -> Entry B!
    b2.leg(89.5, 5, end_hi=92.0)             # 33..37 -> Primary long delivers to HTF BSL (85.5)!
    c2 = b2.build()

    ltf_ch_dn = next(i for i in range(10, 13) if c2[i][3] < c2[6][2])
    ltf_ch_up = next(i for i in range(26, 30) if c2[i][3] > c2[22][1])
    validate_swings(
        c2,
        [(2, "H"), (6, "L"), (9, "H"), (12, "L"), (15, "H"), (18, "L"), (22, "H"), (25, "L"), (29, "H"), (32, "L")],
        name="g36_p2",
        min_gap=3,
        min_opp_candles=3,
    )
    validate_swings(c2, [(2, "H"), (6, "L")], name="g36_p2_hl", min_gap=4, min_opp_candles=4)
    validate_swings(c2, [(18, "L"), (22, "H")], name="g36_p2_lh", min_gap=4, min_opp_candles=4)
    validate_break(c2, 6, ltf_ch_dn, "bear", name="g36_p2", label="CHoCH_LTF_dn")
    validate_break(c2, 22, ltf_ch_up, "bull", name="g36_p2", label="CHoCH_LTF_up")

    p2 = Panel(746, 130, 1404, 566, len(c2), 4, 102, pad_left=14, pad_right=14)
    doc.grid(p2)
    # Subtle HTF Premium (50..85.5 red) & Discount (28..50 green) + HTF Discount POI (14..28)
    doc.add(f'<rect x="{p2.x1:.1f}" y="{p2.py(85.5):.1f}" width="{p2.x2 - p2.x1:.1f}" height="{p2.py(50.0) - p2.py(85.5):.1f}" fill="#ef4444" fill-opacity="0.06"/>')
    doc.add(f'<rect x="{p2.x1:.1f}" y="{p2.py(50.0):.1f}" width="{p2.x2 - p2.x1:.1f}" height="{p2.py(28.0) - p2.py(50.0):.1f}" fill="#22c55e" fill-opacity="0.075"/>')
    doc.zone(p2.x1, p2.py(28.0), p2.x2, p2.py(14.0), fill="#c5beab", fill_opacity=0.38, stroke="#7c7767", midline=False)
    doc.text(p2.x1 + 10, p2.py(16.8), t["htf_ob"], color=INK, size=10, weight=800)

    # Shaded Trade A box (bars 15..18, 77.5 -> 38.0) & Trade B box (bars 32..37, 29.0 -> 85.5)
    doc.add(f'<rect x="{p2.cx(15):.1f}" y="{p2.py(77.5):.1f}" width="{p2.cx(18.4) - p2.cx(15):.1f}" height="{p2.py(38.0) - p2.py(77.5):.1f}" fill="#ef4444" fill-opacity="0.09" stroke="{RED}" stroke-width="1" stroke-dasharray="3,3" stroke-opacity="0.45"/>')
    doc.add(f'<rect x="{p2.cx(32):.1f}" y="{p2.py(85.5):.1f}" width="{p2.cx(37.2) - p2.cx(32):.1f}" height="{p2.py(29.0) - p2.py(85.5):.1f}" fill="#22c55e" fill-opacity="0.10" stroke="{GREEN}" stroke-width="1" stroke-dasharray="3,3" stroke-opacity="0.45"/>')

    # Reference horizontals: HTF BSL (85.5) & 0.5 Equilibrium (50.0)
    doc.hline(p2.x1, p2.x2, p2.py(85.5), color=GREEN, sw=1.4, dash="5,4")
    doc.text(p2.cx(31.5), p2.py(85.5) - 7, t["bsl"], color=GREEN, size=10.2, weight=800, anchor="end")
    doc.hline(p2.x1, p2.x2, p2.py(50.0), color=RED_BRIGHT, sw=1.35, dash="5,4")
    doc.text(p2.cx(11.5), p2.py(50.0) - 6, t["eq"], color=RED_BRIGHT, size=10, weight=800, anchor="end")

    doc.candles(p2, c2, wick_w=1.2, stroke_w=1.0)

    # Bearish CHoCH LTF (breaking HL at 6)
    doc.struct_line(p2, 6, ltf_ch_dn + 0.5, c2[6][2], t["ch_ltf"], color=PURPLE, above=False, font_size=10.0)
    doc.text(p2.cx(5.3), p2.py(c2[6][2]) + 12, "HL", color=MUTED, size=9.5, weight=800, anchor="end")
    # Red X trap at bar 9
    doc.badge(p2.cx(9), p2.py(85.5), "×", bg=RED, r=8.5)
    doc.callout(p2.cx(15.5), p2.py(96.5), p2.cx(9.5), p2.py(87.2), t["err"], stroke=RED, fill="#fff7f7", font_size=10.2)
    # Trade A entry dot & labels
    doc.dot(p2.cx(15), p2.py(77.5), color=RED, r=4.2)
    doc.text(p2.cx(19.4), p2.py(75.5), t["play_a"], color=RED, size=10.2, weight=800)
    doc.text(p2.cx(19.4), p2.py(69.5), t["play_a_sub"], color=MUTED, size=9.8, weight=700)

    # Bullish CHoCH LTF (breaking LH at 22)
    doc.struct_line(p2, 22, ltf_ch_up + 0.5, c2[22][1], t["ch_ltf"], color=PURPLE, above=True, font_size=10.0)
    doc.text(p2.cx(21.3), p2.py(c2[22][1]) - 6, "LH", color=MUTED, size=9.5, weight=800, anchor="end")
    # Trade B entry dot & labels below POI
    doc.dot(p2.cx(32), p2.py(28.5), color=GREEN, r=4.2)
    doc.text(p2.cx(30.5), p2.py(9.5), t["play_b"], color=GREEN, size=10.2, weight=800, anchor="middle")
    doc.text(p2.cx(30.5), p2.py(4.5), t["play_b_sub"], color=MUTED, size=9.8, weight=700, anchor="middle")

    doc.baseline(36, 696, 592)
    doc.baseline(746, 1404, 592)
    doc.footer_box(36, 696, 612, t["f1"], tone="blue")
    doc.footer_box(746, 1404, 612, t["f2"], tone="green")
    return doc.to_svg()


# ============================================================================
# 13. g39_eqh_eql_trendline (1800x680) — Smooth vs. Jagged EQH/EQL + Trendline Liquidity
# ============================================================================
G39_TEXT = {
    "pt-br": {
        "title": "Liquidez Fabricada: EQH / EQL (Limpos × Serrilhados) e Linha de Tendência",
        "sub": "Topos/fundos relativamente iguais atraem muito mais quando são limpos e nivelados (“smooth”) do que serrilhados (“jagged”); linhas de tendência empilham stops em diagonal",
        "p1": "1. EQH Limpos (“Smooth”) · Ímã Forte (BSL)",
        "p2": "2. Topos Serrilhados (“Jagged”) · Alvo Mais Fraco",
        "p3": "3. Linha de Tendência (3+ Toques) · Liquidez Diagonal",
        "eqh_lbl": "BSL · EQH Limpos (Smooth)",
        "stops_pool": "$$$ Stops concentrados",
        "sweep_bsl": "Varredura da BSL",
        "jag_lbl": "Serrilhado (Jagged): stops dispersos",
        "jag_weak": "Sem teto nivelado → atração fraca",
        "tl_lbl": "LTA “perfeita” (3+ toques)",
        "tl_ssl": "$$$ SSL acumulada abaixo da LTA",
        "tl_sweep": "Deslocamento varre todos os stops",
        "foot1": "Quanto mais limpos e nivelados (“smooth”) os topos/fundos, mais forte é o DOL.",
        "foot2": "Topos/fundos irregulares e serrilhados (“jagged”) espalham stops e atraem menos.",
        "foot3": "Linhas de tendência com 3+ toques não são suporte: concentram stops esperando varredura.",
    },
    "en-us": {
        "title": "Engineered Liquidity: Smooth vs. Jagged EQH / EQL & Trendlines",
        "sub": "Relatively equal highs/lows are far stronger liquidity magnets when clean and smooth rather than jagged; clean trendlines stack stops diagonally",
        "p1": "1. Smooth EQH · High-Quality Magnet (BSL)",
        "p2": "2. Jagged Highs · Scattered & Weaker Draw",
        "p3": "3. Clean Trendline (3+ Touches) · Diagonal Liquidity",
        "eqh_lbl": "BSL · Smooth Relatively Equal Highs",
        "stops_pool": "$$$ Tight stop pool",
        "sweep_bsl": "BSL swept cleanly",
        "jag_lbl": "Jagged / uneven highs: scattered stops",
        "jag_weak": "No clean shelf → weaker draw on liquidity",
        "tl_lbl": "“Textbook” trendline (3+ touches)",
        "tl_ssl": "$$$ Stacked SSL under trendline",
        "tl_sweep": "Displacement wipes all stops",
        "foot1": "Clean, smooth relatively equal highs/lows pack stops tightly — prime DOL target.",
        "foot2": "Jagged, uneven highs/lows scatter stops across levels — a much weaker magnet.",
        "foot3": "Textbook 3+ touch trendlines aren’t support: they engineer a diagonal stop shelf.",
    },
    "es-latam": {
        "title": "Liquidez Fabricada: EQH / EQL (Limpios × Dentados) y Línea de Tendencia",
        "sub": "Los máximos/mínimos relativamente iguales atraen mucho más cuando son limpios y parejos (“smooth”) que irregulares (“jagged”); las líneas de tendencia apilan stops",
        "p1": "1. EQH Limpios (“Smooth”) · Imán Fuerte (BSL)",
        "p2": "2. Máximos Dentados (“Jagged”) · Objetivo Más Débil",
        "p3": "3. Línea de Tendencia (3+ Toques) · Liquidez Diagonal",
        "eqh_lbl": "BSL · EQH Limpios (Smooth)",
        "stops_pool": "$$$ Stops concentrados",
        "sweep_bsl": "Barrida limpia de BSL",
        "jag_lbl": "Dentado (Jagged): stops dispersos",
        "jag_weak": "Sin techo parejo → atracción más débil",
        "tl_lbl": "LTA “perfecta” (3+ toques)",
        "tl_ssl": "$$$ SSL apilada bajo la LTA",
        "tl_sweep": "Desplazamiento barre todos los stops",
        "foot1": "Cuanto más limpios y parejos (“smooth”) sean los extremos, más fuerte es el DOL.",
        "foot2": "Extremos irregulares o dentados (“jagged”) dispersan stops y atraen mucho menos.",
        "foot3": "Las líneas de tendencia con 3+ toques no son soporte: apilan stops para ser barridos.",
    },
}


def build_g39(loc: str) -> str:
    t = G39_TEXT[loc]
    doc = SVGDoc(1800, 680, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(629, 98, t["p2"])
    doc.panel_header(1222, 98, t["p3"])

    # ---- Panel 1: Smooth Relatively Equal Highs (BSL magnet -> clean sweep) ----
    # Three crisp, ultra-smooth highs at 70.0, 70.4, 69.8 with clean 3-4 bar pullbacks -> swept cleanly!
    b1 = SeriesBuilder(30.0)
    b1.leg(67.5, 3, end_hi=70.0)             # 0..2 -> Smooth High 1 = 70.0
    b1.leg(47.0, 4, end_lo=44.5)             # 3..6 -> pullback
    b1.leg(68.0, 4, end_hi=70.4)             # 7..10 -> Smooth High 2 = 70.4
    b1.leg(49.0, 4, end_lo=46.5)             # 11..14 -> pullback
    b1.leg(67.3, 4, end_hi=69.8)             # 15..18 -> Smooth High 3 = 69.8
    b1.leg(54.0, 3, end_lo=51.5)             # 19..21 -> shallow dip before launch
    b1.leg(91.5, 4, end_hi=94.0)             # 22..25 -> energetic run sweeping BSL!
    c1 = b1.build()
    validate_swings(c1, [(2, "H"), (6, "L"), (10, "H"), (14, "L"), (18, "H"), (21, "L")], name="g39_p1", min_gap=3, min_opp_candles=3)

    p1 = Panel(36, 128, 578, 554, len(c1), 15, 102)
    doc.grid(p1)
    # Shaded BSL stop pool band right above the smooth ceiling (70.4..78.5)
    doc.zone(
        p1.cx(1.5), p1.py(79.5), p1.cx(23.6), p1.py(70.4),
        fill=PURPLE, fill_opacity=0.11, stroke=PURPLE, stroke_w=0.9, dash="3,3", midline=False,
    )
    doc.hline(p1.cx(1.5), p1.cx(24.0), p1.py(70.4), color=PURPLE, sw=1.7, dash="5,4")
    doc.text(p1.cx(10.5), p1.py(74.8) + 3, t["stops_pool"], color=PURPLE, size=10.2, weight=800, anchor="middle")
    doc.text(p1.cx(10.5), p1.py(82.0), t["eqh_lbl"], color=PURPLE, size=10.5, weight=800, anchor="middle")
    doc.candles(p1, c1)
    for idx in (2, 10, 18):
        doc.dot(p1.cx(idx), p1.py(c1[idx][1]), color=PURPLE, r=4.0)
    doc.callout(p1.cx(19.2), p1.py(94.5), p1.cx(24.0), p1.py(c1[24][1]), t["sweep_bsl"], stroke=GREEN, fill="#edfbf3", font_size=10.0)

    # ---- Panel 2: Jagged / Uneven Highs (Scattered stops -> weaker draw) ----
    # Staggered, choppy heights: 83.5, 65.0, 74.5, 58.0, 67.5 — no clean equal shelf!
    b2 = SeriesBuilder(32.0)
    b2.leg(80.5, 4, end_hi=83.5)             # 0..3 -> Peak 1 = 83.5 (tall spike)
    b2.leg(47.0, 4, end_lo=44.5)             # 4..7 -> drop
    b2.leg(62.5, 3, end_hi=65.0)             # 8..10 -> Peak 2 = 65.0 (way lower)
    b2.leg(42.0, 3, end_lo=39.5)             # 11..13 -> drop
    b2.leg(72.0, 4, end_hi=74.5)             # 14..17 -> Peak 3 = 74.5 (staggered middle)
    b2.leg(44.0, 3, end_lo=41.5)             # 18..20 -> drop
    b2.leg(56.5, 3, end_hi=59.0)             # 21..23 -> Peak 4 = 59.0 (choppy lower)
    b2.leg(46.0, 2, end_lo=44.0)             # 24..25 -> drifts sideways
    c2 = b2.build()
    validate_swings(c2, [(3, "H"), (7, "L"), (10, "H"), (13, "L"), (17, "H"), (20, "L"), (23, "H")], name="g39_p2", min_gap=3, min_opp_candles=3)

    p2 = Panel(629, 128, 1171, 554, len(c2), 15, 102)
    doc.grid(p2)
    doc.candles(p2, c2)
    # Draw jagged zig-zag connector across the uneven peaks + tiny scattered stop marks
    jagged_pts = [(3, c2[3][1]), (10, c2[10][1]), (17, c2[17][1]), (23, c2[23][1])]
    poly_str = " ".join(f"{p2.cx(i):.1f},{p2.py(pr):.1f}" for i, pr in jagged_pts)
    doc.add(f'<polyline points="{poly_str}" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="4,4"/>')
    for idx, pr in jagged_pts:
        doc.dot(p2.cx(idx), p2.py(pr), color=MUTED, r=3.8)
        doc.text(p2.cx(idx), p2.py(pr) - 9, "$", color=MUTED, size=10.2, weight=700, anchor="middle")
    doc.pill(p2.cx(15.2), p2.py(93.5), t["jag_lbl"], stroke=AMBER, fill="#fff7ed", font_size=10.0, h=22)
    doc.text(p2.cx(15.2), p2.py(23.0), t["jag_weak"], color=MUTED, size=10.2, weight=700, anchor="middle")

    # ---- Panel 3: Trendline Liquidity (3+ Textbook Touches -> Diagonal Stop Sweep) ----
    # Ascending touches along y = 26 + 1.85*i:
    # Touch 1 @ idx 2 (lo=30.0), Touch 2 @ idx 7 (lo=39.2), Touch 3 @ idx 12 (lo=48.5), Touch 4 @ idx 17 (lo=57.8)
    # Then sharp bearish displacement slicing through the trendline & wiping every stop down to 22.0!
    b3 = SeriesBuilder(42.0)
    b3.leg(32.5, 3, end_lo=30.0)             # 0..2 -> Touch 1 = 30.0
    b3.leg(54.0, 3, end_hi=56.5)             # 3..5 -> rally 1
    b3.leg(41.5, 2, end_lo=39.2)             # 6..7 -> Touch 2 = 39.2
    b3.leg(63.5, 3, end_hi=66.0)             # 8..10 -> rally 2
    b3.leg(51.0, 2, end_lo=48.5)             # 11..12 -> Touch 3 = 48.5
    b3.leg(74.0, 3, end_hi=76.5)             # 13..15 -> rally 3
    b3.leg(60.0, 2, end_lo=57.8)             # 16..17 -> Touch 4 = 57.8
    b3.leg(79.5, 2, end_hi=82.0)             # 18..19 -> weak final bounce
    b3.leg(24.0, 5, end_lo=21.0)             # 20..24 -> displacement wiping ALL trendline stops!
    c3 = b3.build()
    validate_swings(c3, [(2, "L"), (5, "H"), (7, "L"), (10, "H"), (12, "L"), (15, "H"), (17, "L"), (19, "H")], name="g39_p3", min_gap=2, min_opp_candles=2)

    p3 = Panel(1222, 128, 1764, 554, len(c3), 12, 98)
    doc.grid(p3)
    # Shaded diagonal SSL stop shelf right below the trendline
    tl_x1, tl_y1 = p3.cx(1.5), p3.py(29.0)
    tl_x2, tl_y2 = p3.cx(20.6), p3.py(64.4)
    band_dy = 28.0
    doc.add(
        f'<polygon points="{tl_x1:.1f},{tl_y1:.1f} {tl_x2:.1f},{tl_y2:.1f} '
        f'{tl_x2:.1f},{tl_y2 + band_dy:.1f} {tl_x1:.1f},{tl_y1 + band_dy:.1f}" '
        f'fill="{PURPLE}" fill-opacity="0.12"/>'
    )
    doc.add(
        f'<line x1="{tl_x1:.1f}" y1="{tl_y1:.1f}" x2="{tl_x2:.1f}" y2="{tl_y2:.1f}" '
        f'stroke="{PURPLE}" stroke-width="1.8" stroke-dasharray="6,4"/>'
    )
    doc.candles(p3, c3)
    for num, idx in enumerate((2, 7, 12, 17), start=1):
        doc.badge(p3.cx(idx), p3.py(c3[idx][2]) + 14, str(num), bg=PURPLE, r=8.5)
    doc.text(p3.cx(9.5), p3.py(88.5), t["tl_lbl"], color=PURPLE, size=10.5, weight=800, anchor="middle")
    doc.text(p3.cx(11.8), p3.py(26.5), t["tl_ssl"], color=PURPLE, size=10.0, weight=800, anchor="middle")
    doc.callout(p3.cx(19.0), p3.py(17.5), p3.cx(23.5), p3.py(c3[23][2]), t["tl_sweep"], stroke=RED, fill="#fff7f7", font_size=10.0)

    doc.baseline(36, 578, 574)
    doc.baseline(629, 1171, 574)
    doc.baseline(1222, 1764, 574)
    doc.footer_box(36, 578, 594, t["foot1"], tone="purple")
    doc.footer_box(629, 1171, 594, t["foot2"], tone="amber")
    doc.footer_box(1222, 1764, 594, t["foot3"], tone="red")
    return doc.to_svg()


STAGE1_BUILDERS: dict[str, Callable[[str], str]] = {
    "f01_estrutura": build_f01,
    "g15_choch_sem_bos": build_g15,
    "g31_estrutura_completa": build_g31,
    "f04_liquidez": build_f04,
    "g16_strong_weak_liquidez": build_g16,
    "g39_eqh_eql_trendline": build_g39,
    "g04_sweep": build_g04,
    "g09_premium_discount": build_g09,
    "f03_order_block": build_f03,
    "g08_poi_relevante": build_g08,
    "g19_refinamento_ob": build_g19,
    "g29_replay_mtf": build_g29,
    "g36_posicionamento_htf_ltf": build_g36,
}
