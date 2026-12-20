#!/usr/bin/env python3
"""Stage 2 & Stage 3 Intermediate/Advanced schematics (8 diagrams x 3 locales = 24 SVGs).

Every structural swing/pullback is programmatically verified to have >= 4 isolated candles
with zero shared pivot bars, strict body-close BOS/MSS/CHoCH, and strict 3-bar FVG gaps.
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
    Panel,
    SVGDoc,
    SeriesBuilder,
    validate_break,
    validate_fvg,
    validate_swings,
)


# ============================================================================
# 1. g22_breaker_mitigation (1440x620)
# ============================================================================
G22_TEXT = {
    "pt-br": {
        "title": "Breaker Block (BB) × Mitigation Block (MB) em Velas",
        "sub": "Mesma mecânica de inversão em A com swings isolados (≥ 4 velas) — a diferença é se B varreu H (Breaker) ou falhou (Mitigation)",
        "p1": "1. Breaker Block (BB) · B varre H antes de quebrar A",
        "p2": "2. Mitigation Block (MB) · B fica abaixo de H",
        "b_gt": "B > H (sweep)",
        "b_lt": "B < H (falha)",
        "ret_bb": "Reteste no BB",
        "ret_mb": "Reteste no MB",
        "f1": "Com sweep acima de H e quebra forte de A, o bloco em A vira resistência forte (Breaker Block) no retorno.",
        "f2": "Sem conseguir superar H, a quebra de A transforma o bloco em A em Mitigation Block.",
    },
    "en-us": {
        "title": "Breaker Block (BB) vs. Mitigation Block (MB) in Candles",
        "sub": "Same polarity flip at A with isolated ≥ 4-bar swings — the only difference is whether B swept H (Breaker) or failed (Mitigation)",
        "p1": "1. Breaker Block (BB) · B Sweeps H Before Breaking A",
        "p2": "2. Mitigation Block (MB) · B Fails Below H",
        "b_gt": "B > H (sweep)",
        "b_lt": "B < H (failed)",
        "ret_bb": "BB Retest",
        "ret_mb": "MB Retest",
        "f1": "After sweeping H and breaking aggressively below A, the old demand block at A flips into a strong Breaker Block.",
        "f2": "When B fails to sweep H, the breakdown through A turns the block at A into a Mitigation Block.",
    },
    "es-latam": {
        "title": "Breaker Block (BB) × Mitigation Block (MB) en Velas",
        "sub": "Misma inversión en A con swings aislados (≥ 4 velas) — la diferencia es si B barrió H (Breaker) o falló debajo (Mitigation)",
        "p1": "1. Breaker Block (BB) · B barre H antes de romper A",
        "p2": "2. Mitigation Block (MB) · B falla debajo de H",
        "b_gt": "B > H (sweep)",
        "b_lt": "B < H (falla)",
        "ret_bb": "Retest en BB",
        "ret_mb": "Retest en MB",
        "f1": "Con sweep sobre H y ruptura fuerte de A, el bloque en A pasa a resistencia fuerte (Breaker Block) en el retorno.",
        "f2": "Sin lograr superar H, la ruptura de A convierte el bloque en A en un Mitigation Block.",
    },
}


def build_g22(loc: str) -> str:
    t = G22_TEXT[loc]
    doc = SVGDoc(1440, 620, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1 (BB): H(2, 68) -> 4-bar PB to A(6, 48 = OB 48..57) -> 4-bar rally sweeping H to B(10, 84 > 68!)
    # -> 5-bar displacement breaking A to C(15, 22) -> 4-bar retest into BB(19, hi=50) -> 4-bar drop(23)
    b1 = SeriesBuilder(36.0)
    b1.leg(66.0, 3, end_hi=68.0)             # 0..2 -> H at 2 = 68.0
    b1.leg(50.5, 4, end_lo=48.0)             # 3..6 -> 4 bear PB -> A at 6 = 48.0 (BB candle: ~48..56)
    b1.leg(81.5, 4, end_hi=84.0)             # 7..10 -> 4 bull bars sweeping H(68) -> B at 10 = 84.0!
    b1.leg(24.5, 5, end_lo=22.0)             # 11..15 -> breaks A(48) cleanly -> C at 15 = 22.0
    b1.leg(47.0, 4, end_hi=50.5)             # 16..19 -> 4 bull PB tapping BB bottom (~48.0)!
    b1.leg(9.0, 4, end_lo=6.5)               # 20..23 -> bearish expansion from BB!
    c1 = b1.build()
    brk1 = next(i for i in range(11, 16) if c1[i][3] < c1[6][2])
    validate_swings(c1, [(2, "H"), (6, "L"), (10, "H"), (15, "L"), (19, "H")], name="g22_p1", min_gap=4, min_opp_candles=4)
    validate_break(c1, 6, brk1, "bear", name="g22_p1", label="BreakA")

    p1 = Panel(36, 128, 696, 514, len(c1), 2, 98)
    doc.grid(p1)
    bb_bot, bb_top = c1[6][2], c1[6][0]
    doc.ob_box(p1, 6, 19.8, bb_bot, bb_top)
    doc.candles(p1, c1)
    doc.hline(p1.cx(2), p1.cx(10.8), p1.py(c1[2][1]), color=MUTED, sw=1.35, dash="4,4")
    doc.text(p1.cx(2), p1.py(c1[2][1]) - 8, "H", color=INK, size=10.5, weight=800, anchor="middle")
    doc.text(p1.cx(6), p1.py(bb_bot) + 14, "A", color=ORANGE, size=10.5, weight=800, anchor="middle")
    doc.text(p1.cx(10), p1.py(c1[10][1]) - 10, t["b_gt"], color=RED, size=10.5, weight=800, anchor="middle")
    doc.text(p1.cx(15), p1.py(c1[15][2]) + 14, "C", color=INK, size=10.5, weight=800, anchor="middle")
    doc.text(p1.cx(20.4), p1.py((bb_bot + bb_top) / 2) + 3, "BB", color=INK, size=10.5, weight=800)
    doc.callout(p1.cx(18.0), p1.py(78.0), p1.cx(19.0), p1.py(bb_bot), t["ret_bb"], stroke=RED, fill="#fff7f7", font_size=10.2, dot=True)

    # Panel 2 (MB): H(2, 82) -> 4-bar PB to A(6, 50) -> 4-bar weak bounce B(10, 67 < 82!) -> 5-bar break of A to C(15, 22) -> 4-bar retest to MB(19) -> 4-bar drop(23)
    b2 = SeriesBuilder(44.0)
    b2.leg(79.5, 3, end_hi=82.0)             # 0..2 -> H at 2 = 82.0
    b2.leg(52.5, 4, end_lo=50.0)             # 3..6 -> 4 bear PB -> A at 6 = 50.0 (MB candle: ~50..59)
    b2.leg(65.0, 4, end_hi=67.5)             # 7..10 -> 4 bull bars FAILING below H(82) -> B at 10 = 67.5!
    b2.leg(24.5, 5, end_lo=22.0)             # 11..15 -> breaks A(50) -> C at 15 = 22.0
    b2.leg(49.0, 4, end_hi=52.5)             # 16..19 -> 4 bull PB tapping MB bottom (~50.0)!
    b2.leg(9.0, 4, end_lo=6.5)               # 20..23 -> bearish expansion from MB!
    c2 = b2.build()
    brk2 = next(i for i in range(11, 16) if c2[i][3] < c2[6][2])
    validate_swings(c2, [(2, "H"), (6, "L"), (10, "H"), (15, "L"), (19, "H")], name="g22_p2", min_gap=4, min_opp_candles=4)
    validate_break(c2, 6, brk2, "bear", name="g22_p2", label="BreakA")

    p2 = Panel(746, 128, 1404, 514, len(c2), 2, 98)
    doc.grid(p2)
    mb_bot, mb_top = c2[6][2], c2[6][0]
    doc.ob_box(p2, 6, 19.8, mb_bot, mb_top)
    doc.candles(p2, c2)
    doc.hline(p2.cx(2), p2.cx(12.0), p2.py(c2[2][1]), color=MUTED, sw=1.35, dash="4,4")
    doc.text(p2.cx(2), p2.py(c2[2][1]) - 8, "H", color=INK, size=10.5, weight=800, anchor="middle")
    doc.text(p2.cx(6), p2.py(mb_bot) + 14, "A", color=BLUE, size=10.5, weight=800, anchor="middle")
    doc.text(p2.cx(10), p2.py(c2[10][1]) - 10, t["b_lt"], color=BLUE, size=10.5, weight=800, anchor="middle")
    doc.text(p2.cx(15), p2.py(c2[15][2]) + 14, "C", color=INK, size=10.5, weight=800, anchor="middle")
    doc.text(p2.cx(20.4), p2.py((mb_bot + mb_top) / 2) + 3, "MB", color=INK, size=10.5, weight=800)
    doc.callout(p2.cx(18.0), p2.py(78.0), p2.cx(19.0), p2.py(mb_bot), t["ret_mb"], stroke=BLUE, fill="#eff6ff", font_size=10.2, dot=True)

    doc.baseline(36, 696, 536)
    doc.baseline(746, 1404, 536)
    doc.footer_box(36, 696, 554, t["f1"], tone="amber")
    doc.footer_box(746, 1404, 554, t["f2"], tone="blue")
    return doc.to_svg()


# ============================================================================
# 2. g23_flip_propulsion (1440x620)
# ============================================================================
G23_TEXT = {
    "pt-br": {
        "title": "OB Flip (FP) × Propulsion Block (PB)",
        "sub": "Dois blocos de aceleração em tendências fortes — com swings e pullbacks isolados (≥ 4 velas)",
        "p1": "1. OB Flip · Reação à oferta cria novo OB que a rompe",
        "p2": "2. Propulsion Block · Degrau sobre o OB pai gerando BOS",
        "sup": "Oferta anterior",
        "flip_ok": "Fecha acima da oferta → Flip confirmado",
        "flip_lbl": "OB Flip",
        "parent": "OB pai (suporte original)",
        "pb_lbl": "PB · MT 50%",
        "f1": "A reação à oferta cria um novo OB; quando o preço rompe a oferta acima, o 1º reteste no Flip é gatilho.",
        "f2": "O pullback isolado toca o OB pai e dispara BOS: o meio do corpo da última vela contrária (PB · MT) segura o recuo.",
    },
    "en-us": {
        "title": "OB Flip (FP) vs. Propulsion Block (PB)",
        "sub": "Two acceleration blocks used in strong trends — built on isolated ≥ 4-bar pullbacks",
        "p1": "1. OB Flip · Supply Reaction Creates a New OB That Breaks It",
        "p2": "2. Propulsion Block · Launchpad Candle Tapping the Parent OB",
        "sup": "Prior supply OB",
        "flip_ok": "Closes above supply → Flip confirmed",
        "flip_lbl": "OB Flip",
        "parent": "Parent OB (original demand)",
        "pb_lbl": "PB · 50% MT",
        "f1": "Reaction off supply creates a new opposite OB; once price closes above supply, the first retest of the Flip is the trigger.",
        "f2": "An isolated pullback taps the parent OB and launches a BOS: the 50% Mean Threshold of the PB tends to hold the next dip.",
    },
    "es-latam": {
        "title": "OB Flip (FP) × Propulsion Block (PB)",
        "sub": "Dos bloques de aceleración en tendencias fuertes — construidos con retrocesos aislados (≥ 4 velas)",
        "p1": "1. OB Flip · Reacción a oferta crea un nuevo OB que la rompe",
        "p2": "2. Propulsion Block · Escalón sobre el OB padre generando BOS",
        "sup": "Oferta previa",
        "flip_ok": "Cierra sobre oferta → Flip confirmado",
        "flip_lbl": "OB Flip",
        "parent": "OB padre (soporte original)",
        "pb_lbl": "PB · MT 50%",
        "f1": "La reacción en la oferta crea un nuevo OB; cuando el precio rompe la oferta arriba, el 1º retest en el Flip es gatillo.",
        "f2": "El retroceso aislado toca el OB padre y dispara BOS: el 50% (MT) del PB suele defender el siguiente retroceso.",
    },
}


def build_g23(loc: str) -> str:
    t = G23_TEXT[loc]
    doc = SVGDoc(1440, 620, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1 (OB Flip): Supply OB at idx 2 (58..66) -> 4-bar drop to L(6, 24) -> 4-bar bounce tapping supply(10, 60)
    # -> 4-bar reaction dip forming Flip OB at idx 14 (35..44) -> 4-bar rally closing ABOVE supply (66) at idx 18 (hi=80)
    # -> 3-bar retest into Flip OB (21, lo=44) -> 3-bar rally(24)
    b1 = SeriesBuilder(44.0)
    b1.leg(64.0, 3, end_hi=66.5)             # 0..2 -> Prior Supply OB at idx 2 (~57..66.5)
    b1.leg(26.5, 4, end_lo=24.0)             # 3..6 -> 4 bear bars -> L at 6 = 24.0
    b1.leg(58.5, 4, end_hi=61.0)             # 7..10 -> 4 bull bars tapping Supply OB!
    b1.leg(37.5, 4, end_lo=35.0)             # 11..14 -> 4 bear bars reacting off supply -> Flip OB at idx 14 (~35..43.5)!
    b1.leg(77.5, 4, end_hi=80.0)             # 15..18 -> breaks & closes cleanly ABOVE Supply OB (66.5)!
    b1.leg(45.5, 3, end_lo=43.0)             # 19..21 -> retest taps Flip OB top (43.5)!
    b1.leg(91.0, 3, end_hi=94.0)             # 22..24 -> acceleration!
    c1 = b1.build()
    flip_brk = next(i for i in range(15, 19) if c1[i][3] > c1[2][1])
    validate_swings(c1, [(2, "H"), (6, "L"), (10, "H"), (14, "L"), (18, "H"), (21, "L")], name="g23_p1", min_gap=3, min_opp_candles=3)
    validate_break(c1, 2, flip_brk, "bull", name="g23_p1", label="FlipBreak")

    p1 = Panel(36, 128, 696, 514, len(c1), 16, 100)
    doc.grid(p1)
    doc.ob_box(p1, 2, 17.5, c1[2][0], c1[2][1])
    doc.text(p1.cx(2.2), p1.py(c1[2][1]) - 7, t["sup"], color=INK, size=10, weight=800)
    doc.ob_box(p1, 14, 21.6, c1[14][2], c1[14][0])
    doc.text(p1.cx(22.2), p1.py((c1[14][2] + c1[14][0]) / 2) + 3, t["flip_lbl"], color=INK, size=10, weight=800)
    doc.candles(p1, c1)
    doc.callout(p1.cx(12.2), p1.py(91.0), p1.cx(flip_brk), p1.py(c1[flip_brk][1]), t["flip_ok"], stroke=GREEN, fill="#edfbf3", font_size=10.2)
    doc.dot(p1.cx(21), p1.py(c1[14][0]), color=GREEN)

    # Panel 2 (Propulsion Block): Parent OB at idx 2 (16..28) -> 4-bar impulse to H(6, 58)
    # -> 4-bar ISOLATED bear PB tapping Parent OB at idx 10 (lo=25, body=27..38 = PB!)
    # -> 4-bar rally breaking H(58) = BOS to HH(14, 72) -> 4-bar retest into PB MT 50% (~32.5) at idx 18 -> 4-bar rally(22)
    b2 = SeriesBuilder(30.0)
    b2.leg(18.0, 3, end_lo=16.0)             # 0..2 -> Parent OB at idx 2 (~16..28)
    b2.leg(56.0, 4, end_hi=58.0)             # 3..6 -> H at 6 = 58.0
    b2.leg(27.5, 4, end_lo=24.5)             # 7..10 -> 4 bear PB bars! Last bear bar idx 10 taps Parent OB (lo=24.5 < 28) = Propulsion Block!
    b2.leg(70.5, 4, end_hi=73.0)             # 11..14 -> BOS above 58.0! HH at 14
    pb_mt = (b2.candles[10][0] + b2.candles[10][3]) / 2.0
    b2.leg(pb_mt + 2.5, 4, end_lo=pb_mt - 0.5)  # 15..18 -> 4 bear PB tapping PB MT 50%!
    b2.leg(91.0, 4, end_hi=94.0)             # 19..22 -> strong continuation!
    c2 = b2.build()
    bos2 = next(i for i in range(11, 15) if c2[i][3] > c2[6][1])
    validate_swings(c2, [(2, "L"), (6, "H"), (10, "L"), (14, "H"), (18, "L")], name="g23_p2", min_gap=4, min_opp_candles=4)
    validate_break(c2, 6, bos2, "bull", name="g23_p2", label="BOS")

    p2 = Panel(746, 128, 1404, 514, len(c2), 10, 98)
    doc.grid(p2)
    doc.ob_box(p2, 2, 11.2, 16.0, 28.0)
    doc.text(p2.cx(11.8), p2.py(21.0), t["parent"], color=MUTED, size=10, weight=800)
    doc.ob_box(p2, 10, 18.6, c2[10][3], c2[10][0])
    doc.text(p2.cx(19.2), p2.py(pb_mt) + 3.5, t["pb_lbl"], color=INK, size=10, weight=800)
    doc.candles(p2, c2)
    doc.struct_line(p2, 6, bos2 + 0.5, c2[6][1], "BOS", color=GREEN, above=True)
    doc.dot(p2.cx(18), p2.py(pb_mt), color=ORANGE)

    doc.baseline(36, 696, 536)
    doc.baseline(746, 1404, 536)
    doc.footer_box(36, 696, 554, t["f1"], tone="green")
    doc.footer_box(746, 1404, 554, t["f2"], tone="amber")
    return doc.to_svg()


# ============================================================================
# 3. g24_rejection_block (1440x620)
# ============================================================================
G24_TEXT = {
    "pt-br": {
        "title": "Rejection Block (RB): Faixa de Pavios no Extremo",
        "sub": "Quando o preço varre liquidez com pavios longos sem formar OB clássico, marque da borda dos corpos até a ponta",
        "p1": "1. Rejection Block de Baixa · Varredura de BSL no topo",
        "p2": "2. Rejection Block de Alta · Varredura de SSL no fundo",
        "hi_tip": "Ponta do pavio mais alto",
        "body_top": "Borda superior dos corpos",
        "lo_tip": "Ponta do pavio mais baixo",
        "body_bot": "Borda inferior dos corpos",
        "f1": "No retorno à faixa dos pavios superiores (RB), o preço costuma rejeitar antes da máxima extrema.",
        "f2": "No retorno à faixa dos pavios inferiores (RB), o preço costuma defender antes da mínima extrema.",
    },
    "en-us": {
        "title": "Rejection Block (RB): Extreme Wick Liquidity Band",
        "sub": "When price sweeps liquidity with long wicks instead of a clean OB body, mark from the body edge to the wick tip",
        "p1": "1. Bearish Rejection Block · Sweeping BSL at the High",
        "p2": "2. Bullish Rejection Block · Sweeping SSL at the Low",
        "hi_tip": "Highest wick tip",
        "body_top": "Top of candle bodies",
        "lo_tip": "Lowest wick tip",
        "body_bot": "Bottom of candle bodies",
        "f1": "On the return into the upper wick band (RB), price tends to reject before ever reaching the absolute high.",
        "f2": "On the return into the lower wick band (RB), price tends to bounce before ever reaching the absolute low.",
    },
    "es-latam": {
        "title": "Rejection Block (RB): Franja de Mechas en el Extremo",
        "sub": "Cuando el precio barre liquidez con mechas largas sin formar OB clásico, marca del borde de cuerpos hasta la punta",
        "p1": "1. Rejection Block Bajista · Barrido de BSL en el techo",
        "p2": "2. Rejection Block Alcista · Barrido de SSL en el piso",
        "hi_tip": "Punta de la mecha más alta",
        "body_top": "Borde superior de cuerpos",
        "lo_tip": "Punta de la mecha más baja",
        "body_bot": "Borde inferior de cuerpos",
        "f1": "Al volver a la franja de mechas superiores (RB), el precio suele rechazar antes del máximo extremo.",
        "f2": "Al volver a la franja de mechas inferiores (RB), el precio suele defender antes del mínimo extremo.",
    },
}


def build_g24(loc: str) -> str:
    t = G24_TEXT[loc]
    doc = SVGDoc(1440, 620, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1 (Bearish RB): Rise to BSL(2, 63) -> 4-bar bear PB(6, 44) -> 3-bar bull approach + 2 long upper wick sweep bars(9,10: bodies <= 66, wicks 87!)
    # -> 3-bar drop(13, 43) -> 2-bar retest wicking into RB(15, hi=78) -> 4-bar dump(19)
    b1 = SeriesBuilder(30.0)
    b1.leg(61.0, 3, end_hi=63.0)             # 0..2 -> BSL at 2 = 63.0
    b1.leg(46.0, 4, end_lo=44.0)             # 3..6 -> 4 bear PB bars!
    b1.leg(59.0, 2, end_hi=60.5)             # 7..8 -> 2 bull bars approaching BSL
    b1.raw(59.0, 86.0, 57.5, 65.5)           # 9 -> 3rd bull bar = sweep bar 1 (long upper wick to 86.0, body top 65.5)
    b1.raw(65.5, 87.5, 59.0, 60.5)           # 10 -> sweep bar 2 (long upper wick to 87.5, closes bear)
    b1.leg(44.5, 3, end_lo=42.5)             # 11..13 -> rejection move down
    b1.bar(56.0, hi_pad=1.2, lo_pad=1.0)     # 14 -> bounce
    b1.raw(56.0, 77.5, 55.0, 58.0)           # 15 -> wick retests RB midpoint (76.5) & rejects!
    b1.leg(12.0, 4, end_lo=9.5)              # 16..19 -> expansion down
    c1 = b1.build()
    validate_swings(c1, [(2, "H"), (6, "L"), (10, "H")], name="g24_p1", min_gap=4, min_opp_candles=3)

    p1 = Panel(36, 128, 696, 514, len(c1), 4, 98)
    doc.grid(p1)
    doc.ob_box(p1, 9, 15.6, 65.5, 87.5)
    doc.candles(p1, c1)
    doc.hline(p1.cx(2), p1.cx(10.6), p1.py(63.0), color=PURPLE, sw=1.45, dash="5,4")
    doc.text(p1.cx(5.5), p1.py(63.0) - 7, "BSL", color=PURPLE, size=10, weight=800, anchor="middle")
    doc.text(p1.cx(16.2), p1.py(87.5) - 2, t["hi_tip"], color=MUTED, size=9.8, weight=800)
    doc.text(p1.cx(16.2), p1.py(76.5) + 3, "RB", color=INK, size=10.5, weight=800)
    doc.text(p1.cx(16.2), p1.py(65.5) + 10, t["body_top"], color=MUTED, size=9.8, weight=800)
    doc.dot(p1.cx(15), p1.py(76.5), color=RED)

    # Panel 2 (Bullish RB): Mirror!
    b2 = SeriesBuilder(70.0)
    b2.leg(39.0, 3, end_lo=37.0)             # 0..2 -> SSL at 2 = 37.0
    b2.leg(54.0, 4, end_hi=56.0)             # 3..6 -> 4 bull PB bars!
    b2.leg(41.0, 2, end_lo=39.5)             # 7..8 -> 2 bear bars approaching SSL
    b2.raw(41.0, 42.5, 14.0, 34.5)           # 9 -> 3rd bear bar = sweep bar 1 (long lower wick to 14.0)
    b2.raw(34.5, 41.0, 12.5, 39.5)           # 10 -> sweep bar 2 (long lower wick to 12.5, closes bull)
    b2.leg(55.5, 3, end_hi=57.5)             # 11..13 -> rejection move up
    b2.bar(44.0, hi_pad=1.0, lo_pad=1.2)     # 14 -> dip
    b2.raw(44.0, 45.0, 22.5, 42.0)           # 15 -> wick retests RB midpoint (23.5) & defends!
    b2.leg(88.0, 4, end_hi=90.5)             # 16..19 -> expansion up
    c2 = b2.build()
    validate_swings(c2, [(2, "L"), (6, "H"), (10, "L")], name="g24_p2", min_gap=4, min_opp_candles=3)

    p2 = Panel(746, 128, 1404, 514, len(c2), 2, 96)
    doc.grid(p2)
    doc.ob_box(p2, 9, 15.6, 12.5, 34.5)
    doc.candles(p2, c2)
    doc.hline(p2.cx(2), p2.cx(10.6), p2.py(37.0), color=PURPLE, sw=1.45, dash="5,4")
    doc.text(p2.cx(5.5), p2.py(37.0) + 14, "SSL", color=PURPLE, size=10, weight=800, anchor="middle")
    doc.text(p2.cx(16.2), p2.py(34.5) - 6, t["body_bot"], color=MUTED, size=9.8, weight=800)
    doc.text(p2.cx(16.2), p2.py(23.5) + 3, "RB", color=INK, size=10.5, weight=800)
    doc.text(p2.cx(16.2), p2.py(12.5) + 11, t["lo_tip"], color=MUTED, size=9.8, weight=800)
    doc.dot(p2.cx(15), p2.py(23.5), color=GREEN)

    doc.baseline(36, 696, 536)
    doc.baseline(746, 1404, 536)
    doc.footer_box(36, 696, 554, t["f1"], tone="red")
    doc.footer_box(746, 1404, 554, t["f2"], tone="green")
    return doc.to_svg()


# ============================================================================
# 4. g35_ict_2022_model (1440x680) — Playbook 2: ICT 2022 Model (4-bar swing!)
# ============================================================================
G35_TEXT = {
    "pt-br": {
        "title": "Playbook 2 · Modelo ICT 2022 (Sweep + MSS/CHoCH + FVG / Breaker)",
        "sub": "Virada clássica do LTF na direção do HTF dentro de uma Killzone — entrada no FVG (+ BB opcional = Unicorn) no Discount verde",
        "kz": "KILLZONE · Londres ou NY AM",
        "dol": "DOL · Alvo HTF (BSL · ≥ 2R–3R)",
        "ssl": "SSL · Liquidez (Londres / M15)",
        "poi": "POI de HTF (Demanda / FVG / OTE)",
        "bb": "Breaker Block (BB · opcional)",
        "mss": "MSS / CHoCH",
        "uni": "FVG + BB (Unicorn)",
        "s1": "1. Sweep SSL",
        "s2": "2. MSS + FVG",
        "s3": "3. Reteste Discount",
        "s4": "4. Alvo DOL",
        "entry": "Entrada limite (FVG / BB)",
        "be": "BE (+1R)",
        "stop": "Stop (abaixo do sweep)",
        "tp": "Alvo +2R (DOL)",
        "foot": "Regra de ouro do Modelo 2022: Sweep relevante em Killzone + MSS com deslocamento deixando FVG no Discount verde (0.5–1.0 Fib) — com Breaker sobreposto (Unicorn) como confluência máxima.",
    },
    "en-us": {
        "title": "Playbook 2 · ICT 2022 Model (Sweep + MSS/CHoCH + FVG / Breaker)",
        "sub": "Classic LTF reversal aligned with HTF bias inside a Killzone — limit entry at FVG (+ optional BB = Unicorn) in green Discount",
        "kz": "KILLZONE · London or NY AM",
        "dol": "DOL · HTF Target (BSL · ≥ 2R–3R)",
        "ssl": "SSL · Liquidity (London / M15)",
        "poi": "HTF POI (Demand / FVG / OTE)",
        "bb": "Breaker Block (BB · optional)",
        "mss": "MSS / CHoCH",
        "uni": "FVG + BB (Unicorn)",
        "s1": "1. SSL Sweep",
        "s2": "2. MSS + FVG",
        "s3": "3. Discount Retest",
        "s4": "4. DOL Target",
        "entry": "Limit Entry (FVG / BB)",
        "be": "BE (+1R)",
        "stop": "Stop (below sweep)",
        "tp": "Target +2R (DOL)",
        "foot": "ICT 2022 golden rule: meaningful Sweep in Killzone + energetic MSS leaving an FVG in green Discount (0.5–1.0 Fib) — overlapping a Breaker Block (Unicorn) gives peak confluence.",
    },
    "es-latam": {
        "title": "Playbook 2 · Modelo ICT 2022 (Sweep + MSS/CHoCH + FVG / Breaker)",
        "sub": "Giro clásico del LTF en dirección del HTF dentro de una Killzone — entrada en FVG (+ BB opcional = Unicorn) en Discount verde",
        "kz": "KILLZONE · Londres o NY AM",
        "dol": "DOL · Objetivo HTF (BSL · ≥ 2R–3R)",
        "ssl": "SSL · Liquidez (Londres / M15)",
        "poi": "POI de HTF (Demanda / FVG / OTE)",
        "bb": "Breaker Block (BB · opcional)",
        "mss": "MSS / CHoCH",
        "uni": "FVG + BB (Unicorn)",
        "s1": "1. Sweep SSL",
        "s2": "2. MSS + FVG",
        "s3": "3. Retest Discount",
        "s4": "4. Objetivo DOL",
        "entry": "Entrada límite (FVG / BB)",
        "be": "BE (+1R)",
        "stop": "Stop (debajo del sweep)",
        "tp": "Objetivo +2R (DOL)",
        "foot": "Regla de oro del Modelo 2022: Sweep relevante en Killzone + MSS con desplazamiento dejando FVG en Discount verde (0.5–1.0 Fib) — con Breaker superpuesto (Unicorn) como confluencia máxima.",
    },
}


def build_g35(loc: str) -> str:
    t = G35_TEXT[loc]
    doc = SVGDoc(1440, 680, t["title"], t["sub"])

    # 0..3: drop to SSL(3, lo=22.0) -> 4..7: 4-bar ISOLATED bull rally to LH/Breaker(7, hi=42.0, body=34..40.5)
    # -> 8..11: 4-bar bear drop into Killzone sweeping SSL at idx 11 (lo=14.0 inside HTF POI 11..23!)
    # -> 12..15: energetic bullish displacement breaking LH(42.0) = MSS/CHoCH!
    #    idx 12 bull (17->31, hi=32.5)
    #    idx 13 HUGE displacement bull (31->55, breaks 42.0 = MSS!)
    #    idx 14 bull (55->66, lo=44.0 -> clean FVG 32.5..44.0 overlapping BB 34..42!)
    #    idx 15 bull HH = 70.0 (Fib 0.0 = 70.0, Fib 1.0 = 14.0 -> 50% EQ = 42.0 -> FVG 32.5..42 is squarely in green Discount!)
    # -> 16..19: 4-bar bear pullback tapping FVG/BB top in Discount (41.0) at idx 19!
    # -> 20..26: 7-bar expansion hitting BE (+1R = 70.0) and DOL Target (+2R = 88.0)!
    b = SeriesBuilder(54.0)
    b.leg(24.0, 4, end_lo=22.0)              # 0..3 -> SSL at 3 = 22.0
    b.leg(40.5, 4, end_hi=42.0)              # 4..7 -> 4 ISOLATED bull bars -> LH/Breaker at 7 (body ~34..40.5, hi=42.0)!
    b.leg(17.0, 4, end_lo=14.0)              # 8..11 -> 4 bear bars sweeping SSL(22.0) down to 14.0 (Fib 1.0)!
    b.raw(17.0, 32.5, 16.0, 31.0)            # 12 -> candle 1 of FVG (hi=32.5)
    b.raw(31.0, 56.5, 30.0, 54.5)            # 13 -> candle 2 DISPLACEMENT! Body closes 54.5 > 42.0 (MSS / CHoCH!)
    b.raw(54.5, 65.5, 43.0, 64.0)            # 14 -> candle 3 of FVG (lo=43.0 > hi[12]=32.5 -> FVG = 32.5..43.0!)
    b.raw(64.0, 70.0, 62.5, 68.0)            # 15 -> HH = 70.0 (Fib 0.0!)
    b.leg(42.0, 4, end_lo=39.0)              # 16..19 -> 4 bear PB tapping Unicorn (FVG+BB) in green Discount (< 42.0)!
    b.leg(68.0, 3, end_hi=69.5)              # 20..22 -> reaches BE (+1R)!
    b.bar(63.5, hi_pad=1.0, lo_pad=1.0)      # 23 -> small breather
    b.leg(90.0, 4, end_hi=93.0)              # 24..27 -> delivers DOL Target (+2R)!
    c = b.build()
    fvg_bot, fvg_top = validate_fvg(c, 13, "bull", name="g35")
    validate_swings(c, [(3, "L"), (7, "H"), (11, "L"), (15, "H"), (19, "L")], name="g35", min_gap=4, min_opp_candles=4)
    validate_break(c, 7, 13, "bull", name="g35", label="MSS_CHoCH")

    p = Panel(44, 126, 1230, 566, len(c), 4, 102, pad_left=14, pad_right=14)
    # Killzone shaded band (bars 9.5..19.8)
    kz_x1, kz_x2 = p.cx(9.5), p.cx(20.0)
    doc.add(f'<rect x="{kz_x1:.1f}" y="102" width="{kz_x2 - kz_x1:.1f}" height="474" fill="#e5dfd3" fill-opacity="0.34"/>')
    doc.text((kz_x1 + kz_x2) / 2, 118, t["kz"], color=PURPLE, size=10.5, weight=800, anchor="middle")
    doc.grid(p)

    # HTF POI demand box at bottom (11..23)
    doc.zone(p.x1, p.py(23.0), p.cx(15.0), p.py(11.0), fill="#06b6d4", fill_opacity=0.14, stroke=TEAL, midline=False)
    doc.text(p.x1 + 8, p.py(18.5), t["ssl"], color=INK, size=10, weight=800)
    doc.text(p.x1 + 8, p.py(13.2), t["poi"], color=TEAL, size=10, weight=800)

    # Canonical Red/Green Fibonacci from Sweep Low (14.0 = 1.0) to HH (70.0 = 0.0) -> 50% EQ = 42.0!
    doc.fibo(p, p.cx(11.0), p.cx(19.3), p_zero=70.0, p_one=14.0, lbl_side="left", compact=True)

    # Breaker Block (idx 7, ~34..42) + FVG (32.5..43.0) -> Unicorn overlap!
    doc.ob_box(p, 7, 19.6, c[7][0], c[7][1], fill="#f59e0b", stroke=ORANGE, fill_opacity=0.22, dashed=True, midline=False)
    doc.fvg_box(p, 12.6, 19.6, fvg_bot, fvg_top, fill_opacity=0.26, midline=False)
    doc.text(p.cx(16.2), p.py(29.0), t["uni"], color=TEAL, size=10.2, weight=800, anchor="middle")

    # RR Box: Entry = 41.0 (in green Discount < 42!), Stop = 12.0 (below sweep 14.0, R = 29), BE = 70.0 (+1R), Target = 88.0 (DOL ~ +2R)
    p_entry = 41.0
    p_stop = 12.0
    p_be = 66.0
    p_tp = 88.0
    doc.hline(p.x1, p.x2 + 165, p.py(90.5), color=GREEN, sw=1.5, dash="6,4")
    doc.text(p.x1 + 8, p.py(90.5) - 7, t["dol"], color=GREEN, size=10.5, weight=800)
    doc.rr_box(
        p, 19.0, 27.2, p_entry, p_stop, p_tp,
        p_be=p_be, lbl_entry=t["entry"], lbl_stop=t["stop"], lbl_be=t["be"], lbl_target=t["tp"],
    )

    doc.candles(p, c)

    # Structural lines & step pills
    doc.hline(p.cx(3), p.cx(12.2), p.py(22.0), color=INK, sw=1.4, dash="5,4")
    doc.struct_line(p, 7, 13.6, c[7][1], t["mss"], color=PURPLE, above=True)
    doc.callout(p.cx(7.0), p.py(54.0), p.cx(7.0), p.py(c[7][1]) - 1, t["bb"], stroke=ORANGE, fill="#fff7ed", font_size=10.0)

    doc.pill(p.cx(11.0), p.py(6.5), t["s1"], stroke=TEAL, solid=True, rx=12, font_size=10.5)
    doc.pill(p.cx(14.5), p.py(78.0), t["s2"], stroke=PURPLE, solid=True, rx=12, font_size=10.5)
    doc.pill(p.cx(19.0), p.py(6.5), t["s3"], stroke=ORANGE, solid=True, rx=12, font_size=10.5)
    doc.pill(p.cx(26.5), p.py(98.5), t["s4"], stroke=GREEN, solid=True, rx=12, font_size=10.5)
    doc.dot(p.cx(19.0), p.py(p_entry), color=INK, r=5.0)

    doc.baseline(36, 1404, 592)
    doc.footer_box(36, 1404, 612, t["foot"], tone="green")
    return doc.to_svg()


# ============================================================================
# 5. g28_unicorn_ifvg (1440x620)
# ============================================================================
G28_TEXT = {
    "pt-br": {
        "title": "Unicorn (Breaker + FVG) × iFVG (Inversion FVG)",
        "sub": "Confluência de duas zonas sobrepostas após swing isolado (Unicorn) versus inversão de polaridade de um único FVG (iFVG)",
        "p1": "1. Unicorn · Sobreposição de Breaker Block + FVG",
        "p2": "2. iFVG · FVG anterior rompido vira suporte",
        "uni": "Unicorn (BB + FVG)",
        "inv": "Fecha acima do FVG → iFVG",
        "sup": "iFVG (virou suporte)",
        "f1": "Após swing isolado, sweep de SSL e deslocamento, a interseção exata entre Breaker e FVG concentra o reteste.",
        "f2": "Um único FVG de baixa atravessado com corpo fechado passa a defender compras no retorno.",
    },
    "en-us": {
        "title": "Unicorn (Breaker + FVG) vs. iFVG (Inversion FVG)",
        "sub": "Overlap of two confluences after an isolated swing (Unicorn) versus a polarity flip of a single FVG (iFVG)",
        "p1": "1. Unicorn · Breaker Block + FVG Overlap",
        "p2": "2. iFVG · Broken Bearish FVG Flips Into Support",
        "uni": "Unicorn (BB + FVG)",
        "inv": "Closes above FVG → iFVG",
        "sup": "iFVG (now support)",
        "f1": "After an isolated swing, SSL sweep, and displacement, the exact Breaker + FVG overlap marks the prime retest.",
        "f2": "A single bearish FVG closed through with a full body flips polarity and defends longs on retest.",
    },
    "es-latam": {
        "title": "Unicorn (Breaker + FVG) × iFVG (Inversion FVG)",
        "sub": "Confluencia de dos zonas superpuestas tras swing aislado (Unicorn) versus inversión de polaridad de un solo FVG (iFVG)",
        "p1": "1. Unicorn · Superposición de Breaker Block + FVG",
        "p2": "2. iFVG · FVG bajista roto pasa a soporte",
        "uni": "Unicorn (BB + FVG)",
        "inv": "Cierra sobre el FVG → iFVG",
        "sup": "iFVG (ahora soporte)",
        "f1": "Tras swing aislado, sweep de SSL y desplazamiento, la intersección entre Breaker y FVG concentra el retest.",
        "f2": "Un único FVG bajista atravesado con cuerpo cerrado cambia de polaridad y defiende compras en el retest.",
    },
}


def build_g28(loc: str) -> str:
    t = G28_TEXT[loc]
    doc = SVGDoc(1440, 620, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1 (Unicorn): SSL(2, 24) -> 4-bar bull rally to Breaker High(6, 52, body 42..50) -> 4-bar sweep of SSL(10, 15)
    # -> displacement creating FVG(11..13: 39..53) -> 4-bar retest into Unicorn(17, 45) -> 3-bar rally(20)
    b1 = SeriesBuilder(44.0)
    b1.leg(26.0, 3, end_lo=24.0)             # 0..2 -> SSL at 2 = 24.0
    b1.leg(50.0, 4, end_hi=52.0)             # 3..6 -> 4 bull bars -> Breaker candle at idx 6 (~43..52)!
    b1.leg(18.0, 4, end_lo=15.0)             # 7..10 -> 4 bear bars sweeping SSL(24.0)!
    b1.raw(18.0, 38.0, 17.0, 36.5)           # 11 -> FVG bar 1 (hi=38.0)
    b1.raw(36.5, 68.5, 35.5, 67.0)           # 12 -> displacement bar 2!
    b1.raw(67.0, 77.5, 52.0, 75.0)           # 13 -> FVG bar 3 (lo=52.0 > 38.0 -> FVG = 38..52 overlapping BB 43..52!)
    b1.leg(47.0, 4, end_lo=44.5)             # 14..17 -> 4 bear PB tapping Unicorn (43..52)!
    b1.leg(90.0, 3, end_hi=93.0)             # 18..20 -> strong rally!
    c1 = b1.build()
    fb1, ft1 = validate_fvg(c1, 12, "bull", name="g28_p1")
    validate_swings(c1, [(2, "L"), (6, "H"), (10, "L"), (13, "H"), (17, "L")], name="g28_p1", min_gap=3, min_opp_candles=3)
    validate_swings(c1, [(2, "L"), (6, "H"), (10, "L")], name="g28_p1_core", min_gap=4, min_opp_candles=4)

    p1 = Panel(36, 128, 696, 514, len(c1), 8, 98)
    doc.grid(p1)
    doc.ob_box(p1, 6, 17.6, c1[6][0], c1[6][1])
    doc.fvg_box(p1, 11.6, 17.6, fb1, ft1)
    doc.candles(p1, c1)
    doc.hline(p1.cx(2), p1.cx(11.0), p1.py(24.0), color=PURPLE, sw=1.45, dash="5,4")
    doc.text(p1.cx(6.0), p1.py(24.0) + 14, "SSL (sweep)", color=PURPLE, size=10, weight=800, anchor="middle")
    doc.text(p1.cx(18.2), p1.py(47.0) + 3, t["uni"], color=INK, size=10.2, weight=800)
    doc.text(p1.cx(18.2), p1.py(37.0) + 3, "BB", color=MUTED, size=9.8, weight=800)
    doc.dot(p1.cx(17), p1.py(45.5), color=GREEN)

    # Panel 2 (iFVG): Drop leaving clean bearish FVG(3..5: 42..58) -> low(7, 18) -> bull rally closing ABOVE 58 at idx 11 (iFVG!)
    # -> 3-bar retest holding top of iFVG (58) at idx 14 -> 4-bar rally(18)
    b2 = SeriesBuilder(80.0)
    b2.bar(70.0, hi_pad=1.5, lo_pad=1.2)     # 0 bear
    b2.bar(65.0, hi_pad=1.2, lo_pad=1.2)     # 1 bear
    b2.raw(65.0, 67.0, 58.0, 60.0)           # 2 -> FVG bar 1 (lo=58.0)
    b2.raw(60.0, 61.0, 35.0, 37.0)           # 3 -> FVG bar 2 displacement bear!
    b2.raw(37.0, 42.0, 26.0, 28.0)           # 4 -> FVG bar 3 (hi=42.0 < 58.0 -> bear FVG = 42..58!)
    b2.leg(20.0, 2, end_lo=17.5)             # 5..6 -> low
    b2.leg(47.0, 3, end_hi=49.0)             # 7..9 -> approach FVG
    b2.raw(47.0, 69.5, 45.5, 67.5)           # 10 -> closes firmly ABOVE 58.0 -> iFVG confirmed!
    b2.bar(72.0, hi_pad=1.5, lo_pad=1.0)     # 11 -> follow-through
    b2.leg(59.0, 3, end_lo=57.0)             # 12..14 -> 3 bear PB tapping top of iFVG (58.0)!
    b2.leg(90.0, 4, end_hi=93.0)             # 15..18 -> expansion up!
    c2 = b2.build()
    fb2, ft2 = validate_fvg(c2, 3, "bear", name="g28_p2")

    p2 = Panel(746, 128, 1404, 514, len(c2), 10, 98)
    doc.grid(p2)
    doc.fvg_box(p2, 2.6, 10.0, fb2, ft2, dashed=False)
    doc.fvg_box(p2, 10.0, 15.0, fb2, ft2, dashed=True, fill_opacity=0.22)
    doc.candles(p2, c2)
    doc.callout(p2.cx(10.0), p2.py(88.0), p2.cx(10.0), p2.py(69.5), t["inv"], stroke=GREEN, fill="#edfbf3", font_size=10.2)
    doc.text(p2.cx(15.5), p2.py(50.0) + 3, t["sup"], color=TEAL, size=10.2, weight=800)
    doc.dot(p2.cx(14), p2.py(58.0), color=GREEN)

    doc.baseline(36, 696, 536)
    doc.baseline(746, 1404, 536)
    doc.footer_box(36, 696, 554, t["f1"], tone="green")
    doc.footer_box(746, 1404, 554, t["f2"], tone="blue")
    return doc.to_svg()


# ============================================================================
# 6. g25_bpr_fvg_continuacao (1440x640) — Panel 2 FIXES 2-bar PB -> 4-bar PB!
# ============================================================================
G25_TEXT = {
    "pt-br": {
        "title": "BPR (Balanced Price Range) × FVG de Continuação",
        "sub": "Como diferenciar a sobreposição de dois FVGs (BPR) de um novo FVG gerado após pullback isolado (≥ 4 velas) + BOS",
        "p1": "1. BPR · Sobreposição de FVG de baixa + FVG de alta",
        "p2": "2. FVG de Continuação · Pós-IRL preservado + BOS válido",
        "fvg_dn": "FVG baixa",
        "e1": "Entrada 1 · iFVG",
        "e2": "Entrada 2 · Reteste BPR",
        "irl_ok": "IRL respeitado",
        "fvg_c": "FVG cont. (CE)",
        "ent_dn": "Entrada (fecha abaixo)",
        "f1": "O iFVG pode acionar no fechamento da inversão (Playbook 3) ou no reteste; no BPR, espere sempre o reteste na interseção.",
        "f2": "O IRL segura sem inverter, o pullback isolado + BOS cria novo FVG e o 1º reteste gera entrada.",
    },
    "en-us": {
        "title": "Balanced Price Range (BPR) vs. Continuation FVG",
        "sub": "Telling an overlapping two-FVG zone (BPR) apart from a fresh continuation FVG formed after a valid 4-bar pullback + BOS",
        "p1": "1. BPR · Bearish FVG + Bullish FVG Overlap",
        "p2": "2. Continuation FVG · Preserved IRL + Valid BOS",
        "fvg_dn": "Bear FVG",
        "e1": "Entry 1 · iFVG",
        "e2": "Entry 2 · BPR Retest",
        "irl_ok": "IRL respected",
        "fvg_c": "Cont. FVG (CE)",
        "ent_dn": "Entry (closes below)",
        "f1": "An iFVG can trigger on the inversion close (Playbook 3) or on retest; on a BPR, always wait for the overlap retest.",
        "f2": "IRL holds without inverting, the isolated pullback + BOS prints a fresh FVG, and the first retest triggers entry.",
    },
    "es-latam": {
        "title": "BPR (Balanced Price Range) × FVG de Continuación",
        "sub": "Cómo diferenciar el cruce de dos FVGs (BPR) de un nuevo FVG generado tras retroceso aislado (≥ 4 velas) + BOS",
        "p1": "1. BPR · Cruce de FVG bajista + FVG alcista",
        "p2": "2. FVG de Continuación · IRL respetado + BOS válido",
        "fvg_dn": "FVG bajista",
        "e1": "Entrada 1 · iFVG",
        "e2": "Entrada 2 · Retest BPR",
        "irl_ok": "IRL respetado",
        "fvg_c": "FVG cont. (CE)",
        "ent_dn": "Entrada (cierra debajo)",
        "f1": "El iFVG puede operarse al cierre de la inversión (Playbook 3) o en retest; en el BPR, espera siempre el retest del cruce.",
        "f2": "El IRL defiende sin invertirse, el retroceso aislado + BOS crea un nuevo FVG y el 1º retest da gatillo.",
    },
}


def build_g25(loc: str) -> str:
    t = G25_TEXT[loc]
    doc = SVGDoc(1440, 640, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1 (BPR): Bear FVG(2..4: 37..61) -> low(5, 19) -> Bull FVG(6..8: 41..64 -> BPR = 41..61!) -> 4-bar PB to BPR(12, 46) -> rally(16)
    b1 = SeriesBuilder(74.0)
    b1.bar(69.0, hi_pad=1.5, lo_pad=1.0)     # 0
    b1.raw(69.0, 71.0, 61.0, 63.0)           # 1 -> bear FVG bar 1 (lo=61.0)
    b1.raw(63.0, 64.0, 31.0, 33.0)           # 2 -> bear FVG bar 2
    b1.raw(33.0, 37.0, 21.0, 23.0)           # 3 -> bear FVG bar 3 (hi=37.0 -> Bear FVG = 37..61)
    b1.bar(20.0, hi_pad=1.2, lo=18.0)        # 4 -> low
    b1.raw(20.0, 41.0, 19.0, 39.5)           # 5 -> bull FVG bar 1 (hi=41.0)
    b1.raw(39.5, 70.5, 38.5, 69.0)           # 6 -> bull FVG bar 2 (inverts bear FVG -> Entry 1 iFVG!)
    b1.raw(69.0, 80.0, 64.0, 78.0)           # 7 -> bull FVG bar 3 (lo=64.0 -> Bull FVG = 41..64! BPR = 41..61!)
    b1.leg(47.0, 4, end_lo=44.5)             # 8..11 -> 4 bear PB tapping BPR (41..61)!
    b1.bar(68.0, hi_pad=1.5, lo_pad=1.0)     # 12 -> Entry 2 rejection out of BPR!
    b1.leg(91.0, 3, end_hi=94.0)             # 13..15 -> rally!
    c1 = b1.build()
    dn_bot, dn_top = validate_fvg(c1, 2, "bear", name="g25_p1_dn")
    up_bot, up_top = validate_fvg(c1, 6, "bull", name="g25_p1_up")
    validate_swings(c1, [(4, "L"), (7, "H"), (11, "L")], name="g25_p1", min_gap=3, min_opp_candles=3)

    p1 = Panel(36, 128, 696, 534, len(c1), 10, 100)
    doc.grid(p1)
    doc.fvg_box(p1, 1.6, 6.8, dn_bot, dn_top, fill_opacity=0.18)
    doc.fvg_box(p1, 5.6, 12.6, up_bot, up_top, fill_opacity=0.26)
    doc.text(p1.cx(3.8), p1.py(dn_top) - 6, t["fvg_dn"], color=RED, size=9.8, weight=800, anchor="middle")
    doc.text(p1.cx(13.2), p1.py((up_bot + dn_top) / 2) + 3, "BPR", color=TEAL, size=10.5, weight=800)
    doc.candles(p1, c1)
    doc.callout(p1.cx(5.2), p1.py(91.0), p1.cx(6.0), p1.py(70.5), t["e1"], stroke=GREEN, fill="#edfbf3", font_size=10.2)
    doc.callout(p1.cx(10.5), p1.py(23.0), p1.cx(11.8), p1.py(45.0), t["e2"], stroke=BLUE, fill="#eff6ff", font_size=10.2)

    # Panel 2 (Continuation FVG): IRL Bear FVG(1..3: 66..80) -> L(4, 52) -> 4-bar ISOLATED bull PB into IRL FVG(8, hi=74 < 80!)
    # -> Bearish BOS displacement leaving Cont. FVG(10..12: 39..55) -> 3-bar retest into CE(15) -> bear close entry(16) -> drop(18)!
    b2 = SeriesBuilder(90.0)
    b2.raw(90.0, 92.0, 80.0, 82.0)           # 0 -> IRL bar 1 (lo=80.0)
    b2.raw(82.0, 83.0, 58.0, 60.0)           # 1 -> IRL bar 2
    b2.raw(60.0, 66.0, 52.0, 54.0)           # 2 -> IRL bar 3 (hi=66.0 -> IRL FVG = 66..80, L at 2 = 52.0)
    b2.leg(72.5, 4, end_hi=74.5)             # 3..6 -> 4 ISOLATED bull PB tapping IRL FVG (66..80) without closing above! LH at 6!
    b2.bar(63.0, hi_pad=1.0, lo_pad=1.0)     # 7 -> bear start
    b2.raw(63.0, 64.5, 55.0, 57.0)           # 8 -> Cont FVG bar 1 (lo=55.0)
    b2.raw(57.0, 58.0, 34.0, 36.0)           # 9 -> Cont FVG bar 2 -> BOS body close < 52.0!
    b2.raw(36.0, 39.5, 27.0, 29.0)           # 10 -> Cont FVG bar 3 (hi=39.5 -> Cont FVG = 39.5..55.0!)
    b2.leg(47.0, 3, end_hi=49.5)             # 11..13 -> 3 bull retest bars tapping Cont FVG CE (47.25)!
    b2.raw(47.0, 49.0, 32.0, 34.0)           # 14 -> bear close firmly below Cont FVG -> ENTRY!
    b2.leg(11.0, 3, end_lo=8.5)              # 15..17 -> bearish delivery!
    c2 = b2.build()
    irl_b, irl_t = validate_fvg(c2, 1, "bear", name="g25_p2_irl")
    cf_b, cf_t = validate_fvg(c2, 9, "bear", name="g25_p2_cf")
    validate_swings(c2, [(2, "L"), (6, "H"), (10, "L")], name="g25_p2", min_gap=4, min_opp_candles=4)
    validate_break(c2, 2, 9, "bear", name="g25_p2", label="BOS")

    p2 = Panel(746, 128, 1404, 534, len(c2), 4, 98)
    doc.grid(p2)
    doc.fvg_box(p2, 0.6, 7.2, irl_b, irl_t, fill_opacity=0.22)
    doc.fvg_box(p2, 8.6, 14.8, cf_b, cf_t, fill_opacity=0.25)
    doc.text(p2.cx(4.5), p2.py(irl_t) - 7, t["irl_ok"], color=TEAL, size=10, weight=800, anchor="middle")
    doc.text(p2.cx(15.2), p2.py((cf_b + cf_t) / 2) + 3, t["fvg_c"], color=TEAL, size=9.8, weight=800)
    doc.candles(p2, c2)
    doc.struct_line(p2, 2, 9.6, c2[2][2], "BOS", color=RED, above=False)
    doc.callout(p2.cx(8.2), p2.py(18.0), p2.cx(14.0), p2.py(34.0), t["ent_dn"], stroke=RED, fill="#fff7f7", font_size=10.2, dot=True)

    doc.baseline(36, 696, 556)
    doc.baseline(746, 1404, 556)
    doc.footer_box(36, 696, 576, t["f1"], tone="blue")
    doc.footer_box(746, 1404, 576, t["f2"], tone="red")
    return doc.to_svg()


# ============================================================================
# 7. g10_irl_erl (1440x640) — ALL 3 ERL->IRL pullbacks 4 isolated bars!
# ============================================================================
G10_TEXT = {
    "pt-br": {
        "title": "Ciclo Contínuo IRL ↔ ERL (Draw on Liquidity)",
        "sub": "Em tendência saudável, o preço alterna naturalmente entre reequilibrar FVGs internos (IRL) com pullbacks válidos e buscar extremos externos (ERL)",
        "lead": "Entrega contínua do preço: ERL → IRL → ERL → IRL → ERL",
        "pill": "① Rompe ERL 1 → ② Reequilibra IRL 1 → ③ Rompe ERL 2 → ④ IRL 2 → ⑤ ERL 3",
        "irl1": "IRL 1 · FVG (CE 50%)",
        "irl2": "IRL 2 · FVG (CE 50%)",
        "foot": "O preço não precisa reverter para voltar ao IRL: após romper uma ERL, recua em pullback válido ao FVG interno (IRL) para expandir até a próxima ERL.",
    },
    "en-us": {
        "title": "Continuous IRL ↔ ERL Cycle (Draw on Liquidity)",
        "sub": "In a healthy trend, price naturally alternates between rebalancing internal FVGs (IRL) on clean pullbacks and sweeping external highs (ERL)",
        "lead": "Continuous price delivery: ERL → IRL → ERL → IRL → ERL",
        "pill": "① Sweeps ERL 1 → ② Rebalances IRL 1 → ③ Sweeps ERL 2 → ④ IRL 2 → ⑤ ERL 3",
        "irl1": "IRL 1 · FVG (50% CE)",
        "irl2": "IRL 2 · FVG (50% CE)",
        "foot": "Price does not reverse to reach IRL: after taking an ERL high, it pulls back cleanly to an internal FVG (IRL) before expanding to the next ERL.",
    },
    "es-latam": {
        "title": "Ciclo Continuo IRL ↔ ERL (Draw on Liquidity)",
        "sub": "En tendencia sana, el precio alterna naturalmente entre reequilibrar FVGs internos (IRL) en retrocesos válidos y buscar extremos (ERL)",
        "lead": "Entrega continua del precio: ERL → IRL → ERL → IRL → ERL",
        "pill": "① Rompe ERL 1 → ② Reequilibra IRL 1 → ③ Rompe ERL 2 → ④ IRL 2 → ⑤ ERL 3",
        "irl1": "IRL 1 · FVG (CE 50%)",
        "irl2": "IRL 2 · FVG (CE 50%)",
        "foot": "El precio no necesita revertir para volver al IRL: tras romper una ERL, retrocede limpiamente al FVG interno (IRL) para expandir hacia la siguiente ERL.",
    },
}


def build_g10(loc: str) -> str:
    t = G10_TEXT[loc]
    doc = SVGDoc(1440, 640, t["title"], t["sub"])
    doc.panel_header(36, 98, t["lead"])

    # 0..2: rise to ERL1(2, 34) -> 3..6: 4-bar bear PB to HL1(6, 20)
    # -> 7..10: displacement breaking ERL1(34) leaving IRL1 FVG(7..9: 27..45) to ERL2(10, 59)
    # -> 11..14: 4-bar ISOLATED bear PB tapping IRL1 CE(36) at idx 14 (lo=34.5)!
    # -> 15..18: displacement breaking ERL2(59) leaving IRL2 FVG(15..17: 50..68) to ERL3(18, 82)
    # -> 19..22: 4-bar ISOLATED bear PB tapping IRL2 CE(59) at idx 22 (lo=57.5)!
    # -> 23..27: expansion breaking ERL3(82) to 95!
    b = SeriesBuilder(8.0)
    b.leg(32.0, 3, end_hi=34.0)              # 0..2 -> ERL 1 at 2 = 34.0
    b.leg(21.5, 4, end_lo=19.5)              # 3..6 -> 4 bear PB -> HL1 at 6 = 19.5
    b.raw(21.5, 28.0, 20.5, 27.0)            # 7 -> IRL1 bar 1 (hi=28.0)
    b.raw(27.0, 48.0, 26.0, 46.5)            # 8 -> IRL1 bar 2 (breaks ERL1=34.0!)
    b.raw(46.5, 55.5, 44.5, 53.5)            # 9 -> IRL1 bar 3 (lo=44.5 -> IRL1 FVG = 28.0..44.5!)
    b.raw(53.5, 59.5, 52.0, 57.5)            # 10 -> ERL 2 at 10 = 59.5
    b.leg(37.0, 4, end_lo=34.5)              # 11..14 -> 4 bear PB tapping IRL1 CE (36.25)!
    b.raw(37.0, 50.0, 36.0, 49.0)            # 15 -> IRL2 bar 1 (hi=50.0)
    b.raw(49.0, 72.0, 48.0, 70.5)            # 16 -> IRL2 bar 2 (breaks ERL2=59.5!)
    b.raw(70.5, 79.0, 67.5, 77.5)            # 17 -> IRL2 bar 3 (lo=67.5 -> IRL2 FVG = 50.0..67.5!)
    b.raw(77.5, 83.0, 76.0, 81.0)            # 18 -> ERL 3 at 18 = 83.0
    b.leg(60.0, 4, end_lo=57.5)              # 19..22 -> 4 bear PB tapping IRL2 CE (58.75)!
    b.leg(93.5, 5, end_hi=96.0)              # 23..27 -> breaks ERL3(83.0) to new highs!
    c = b.build()
    i1b, i1t = validate_fvg(c, 8, "bull", name="g10_irl1")
    i2b, i2t = validate_fvg(c, 16, "bull", name="g10_irl2")
    validate_swings(c, [(2, "H"), (6, "L"), (10, "H"), (14, "L"), (18, "H"), (22, "L")], name="g10", min_gap=4, min_opp_candles=4)
    validate_break(c, 2, 8, "bull", name="g10", label="ERL1")
    validate_break(c, 10, 16, "bull", name="g10", label="ERL2")
    erl3_brk = next(i for i in range(23, 28) if c[i][3] > c[18][1])
    validate_break(c, 18, erl3_brk, "bull", name="g10", label="ERL3")

    p = Panel(44, 128, 1396, 536, len(c), 4, 104, pad_left=16, pad_right=16)
    doc.grid(p)
    doc.fvg_box(p, 7.6, 15.0, i1b, i1t, fill_opacity=0.24)
    doc.fvg_box(p, 15.6, 23.0, i2b, i2t, fill_opacity=0.24)
    doc.text(p.cx(11.3), p.py(i1b) + 14, t["irl1"], color=TEAL, size=10.2, weight=800, anchor="middle")
    doc.text(p.cx(19.3), p.py(i2b) + 14, t["irl2"], color=TEAL, size=10.2, weight=800, anchor="middle")
    doc.candles(p, c)

    doc.struct_line(p, 2, 8.6, c[2][1], "ERL 1 (BSL)", color=PURPLE, above=True)
    doc.struct_line(p, 10, 16.6, c[10][1], "ERL 2 (BSL)", color=PURPLE, above=True)
    doc.struct_line(p, 18, erl3_brk + 0.6, c[18][1], "ERL 3 (BSL)", color=PURPLE, above=True)

    doc.badge(p.cx(8), p.py(c[8][1]) - 18, "1", bg=PURPLE)
    doc.badge(p.cx(14), p.py(23.0), "2", bg=BLUE)
    doc.badge(p.cx(16), p.py(c[16][1]) - 18, "3", bg=PURPLE)
    doc.badge(p.cx(22), p.py(46.0), "4", bg=BLUE)
    doc.badge(p.cx(erl3_brk), p.py(c[erl3_brk][1]) - 18, "5", bg=GREEN)

    doc.pill(320, 148, t["pill"], stroke=BLUE, fill="#eff6ff", font_size=10.8)

    doc.baseline(36, 1404, 556)
    doc.footer_box(36, 1404, 576, t["foot"], tone="blue")
    return doc.to_svg()


# ============================================================================
# 8. g07_gestao_2r (1440x620) — Mechanical 2R Management (Realistic ~20 bars!)
# ============================================================================
G07_TEXT = {
    "pt-br": {
        "title": "Gestão Mecânica 2R: Stop Fixo, Breakeven em +1R e Alvo Integral",
        "sub": "Execução simples e repetível no Playbook FVG/iFVG — sem parciais e sem sair no dedo antes do alvo",
        "entry": "① Entrada (fechamento)",
        "stop": "Stop técnico (-1R)",
        "be": "② +1R → Stop na entrada (BE)",
        "tp": "③ +2R → Saída integral",
        "ifvg": "iFVG (gatilho)",
        "foot": "① Entra no fechamento da vela gatilho com risco fixo (1R) → ② ao tocar +1R, trava no zero (BE) → ③ encerra tudo em +2R.",
    },
    "en-us": {
        "title": "Mechanical 2R Management: Fixed Stop, +1R Breakeven & Full Target",
        "sub": "Simple, repeatable Playbook 3 execution — no partials and no manual early exits before target",
        "entry": "① Entry (candle close)",
        "stop": "Technical stop (-1R)",
        "be": "② +1R → Move stop to BE",
        "tp": "③ +2R → Full exit",
        "ifvg": "iFVG trigger",
        "foot": "① Enter on the trigger candle close with fixed 1R risk → ② move stop to breakeven at +1R → ③ exit 100% at +2R.",
    },
    "es-latam": {
        "title": "Gestión Mecánica 2R: Stop Fijo, Breakeven en +1R y Salida Total",
        "sub": "Ejecución simple y repetible en Playbook FVG/iFVG — sin parciales y sin cerrar antes del objetivo",
        "entry": "① Entrada (al cierre)",
        "stop": "Stop técnico (-1R)",
        "be": "② +1R → Stop a entrada (BE)",
        "tp": "③ +2R → Salida total",
        "ifvg": "iFVG (gatillo)",
        "foot": "① Entra al cierre de la vela gatillo con riesgo fijo (1R) → ② al tocar +1R, protege en BE → ③ cierra todo en +2R.",
    },
}


def build_g07(loc: str) -> str:
    t = G07_TEXT[loc]
    doc = SVGDoc(1440, 620, t["title"], t["sub"])

    # Realistic 20-bar context: bearish drop leaving FVG(2..4: 26..37) -> sweep low(6, 15) -> bull inversion closing at 42.0 (idx 8 = Entry!)
    # Stop = 14.0 (R = 28), BE = 66.0? Better scale: Entry=40, Stop=16 (R=24), BE=+1R=64, Target=+2R=88!
    b = SeriesBuilder(54.0)
    b.raw(54.0, 56.0, 38.0, 40.0)            # 0 -> bear
    b.raw(40.0, 41.5, 36.0, 37.5)            # 1 -> bear FVG bar 1 (lo=36.0)
    b.raw(37.5, 38.5, 22.0, 24.0)            # 2 -> bear FVG bar 2
    b.raw(24.0, 27.0, 19.0, 21.0)            # 3 -> bear FVG bar 3 (hi=27.0 -> Bear FVG = 27..36)
    b.raw(21.0, 23.0, 16.5, 19.5)            # 4 -> sweep low (16.5 -> technical stop = 16.0!)
    b.bar(28.0, hi_pad=1.2, lo_pad=1.0)      # 5 -> bull
    b.raw(28.0, 42.0, 27.0, 40.0)            # 6 -> TRIGGER CANDLE! Closes firmly above FVG (40.0 > 36.0 -> Entry = 40.0!)
    # Post-entry progression to +1R (64.0) -> brief pullback -> +2R (88.0)!
    b.bar(47.5, hi_pad=1.5, lo_pad=1.5)      # 7
    b.bar(55.5, hi_pad=1.5, lo_pad=1.2)      # 8
    b.bar(63.5, hi=65.0, lo_pad=1.2)         # 9 -> TOUCHES +1R (64.0) -> BE LOCKED!
    b.bar(57.5, hi_pad=1.2, lo_pad=1.5)      # 10 -> natural bear pullback
    b.bar(53.0, hi_pad=1.0, lo_pad=1.5)      # 11 -> holds well above BE
    b.bar(63.0, hi_pad=1.5, lo_pad=1.2)      # 12 -> resumes up
    b.bar(73.5, hi_pad=1.5, lo_pad=1.2)      # 13
    b.bar(82.0, hi_pad=1.5, lo_pad=1.2)      # 14
    b.bar(87.5, hi=89.5, lo_pad=1.2)         # 15 -> HITS +2R (88.0) -> FULL EXIT!
    b.bar(83.0, hi_pad=1.5, lo_pad=1.5)      # 16 -> post-exit candle
    b.bar(79.5, hi_pad=1.2, lo_pad=1.5)      # 17 -> post-exit candle
    c = b.build()
    fb, ft = validate_fvg(c, 2, "bear", name="g07")

    p = Panel(44, 128, 1185, 514, len(c), 10, 98, pad_left=16, pad_right=16)
    doc.grid(p)
    doc.fvg_box(p, 1.6, 6.4, fb, ft, dashed=True, fill_opacity=0.22)
    doc.text(p.cx(3.6), p.py(ft) - 7, t["ifvg"], color=TEAL, size=10, weight=800, anchor="middle")
    doc.rr_box(
        p, 6.4, 17.5, 40.0, 16.0, 88.0,
        p_be=64.0, lbl_entry=t["entry"], lbl_stop=t["stop"], lbl_be=t["be"], lbl_target=t["tp"],
    )
    doc.candles(p, c)
    doc.badge(p.cx(6), p.py(47.0), "1", bg=INK)
    doc.badge(p.cx(9), p.py(71.5), "2", bg=BLUE)
    doc.badge(p.cx(15), p.py(94.5), "3", bg=GREEN)

    doc.baseline(36, 1404, 536)
    doc.footer_box(36, 1404, 554, t["foot"], tone="green")
    return doc.to_svg()


# ============================================================================
# 9. g37_framework_5_passos (1440x660)
# ============================================================================
G37_TEXT = {
    "pt-br": {
        "title": "Arquitetura SMC / ICT em 5 Passos e Motor de Entrega",
        "sub": "A mesma espinha dorsal alimenta qualquer playbook — entenda os 5 níveis para criar e adaptar seus próprios modelos",
        "p1": "1. Os 5 Passos de Decisão (de fora para dentro)",
        "p2": "2. Ciclo Liquidez ↔ Valor Justo · Order Flow Leg × Liquidity Leg",
        "s1": "1. Bias + DOL (Alvo)",
        "s2": "2. Narrativa (POI)",
        "s3": "3. Context Area (POI → DOL)",
        "s4": "4. Gatilho LTF",
        "s5_sl": "5. Stop (invalidação)",
        "s5_be": "5. BE (nova perna)",
        "of_leg": "Order Flow Leg",
        "of_sub": "(deixa desequilíbrio)",
        "of_fva": "Valor Justo (retorna aqui)",
        "of_prot": "Origem protegida",
        "lq_leg": "Liquidity Leg",
        "lq_sub": "(sem desequilíbrio)",
        "lq_swp": "Precisa varrer o fundo",
        "erl": "Busca Liquidez (ERL)",
        "f1": "Ordem obrigatória: ① Bias/DOL → ② Narrativa (POI) → ③ Context Area → ④ Gatilho → ⑤ Stop na invalidação e BE pós-nova perna.",
        "f2": "O mercado só busca liquidez (ERL) ou oferece valor justo (IRL): pernas com desequilíbrio defendem a zona; pernas sem gap varrem o swing.",
    },
    "en-us": {
        "title": "The 5-Step SMC / ICT Architecture & Delivery Engine",
        "sub": "One universal backbone powers every playbook — master these 5 layers to engineer and calibrate your own models",
        "p1": "1. The 5 Decision Layers (Outside-In)",
        "p2": "2. Liquidity ↔ Fair Value Cycle · Order Flow Leg vs. Liquidity Leg",
        "s1": "1. Bias + DOL (Target)",
        "s2": "2. Narrative (POI)",
        "s3": "3. Context Area (POI → DOL)",
        "s4": "4. LTF Entry",
        "s5_sl": "5. Stop (invalidation)",
        "s5_be": "5. BE (new leg)",
        "of_leg": "Order Flow Leg",
        "of_sub": "(leaves imbalance)",
        "of_fva": "Fair Value (retrace here)",
        "of_prot": "Protected origin",
        "lq_leg": "Liquidity Leg",
        "lq_sub": "(no imbalance)",
        "lq_swp": "Must sweep swing low",
        "erl": "Seeking Liquidity (ERL)",
        "f1": "Strict sequence: ① Bias/DOL → ② Narrative (POI) → ③ Context Area → ④ Trigger → ⑤ Stop at invalidation & BE after a new leg.",
        "f2": "Price only seeks liquidity (ERL) or offers fair value (IRL): imbalance legs hold their zone; non-imbalance legs sweep the swing.",
    },
    "es-latam": {
        "title": "Arquitectura SMC / ICT en 5 Pasos y Motor de Entrega",
        "sub": "Una misma columna vertebral impulsa cada playbook — domina estos 5 niveles para diseñar y calibrar tus propios modelos",
        "p1": "1. Los 5 Pasos de Decisión (de afuera hacia adentro)",
        "p2": "2. Ciclo Liquidez ↔ Valor Justo · Order Flow Leg × Liquidity Leg",
        "s1": "1. Bias + DOL (Objetivo)",
        "s2": "2. Narrativa (POI)",
        "s3": "3. Context Area (POI → DOL)",
        "s4": "4. Gatillo LTF",
        "s5_sl": "5. Stop (invalidación)",
        "s5_be": "5. BE (nueva pierna)",
        "of_leg": "Order Flow Leg",
        "of_sub": "(deja desequilibrio)",
        "of_fva": "Valor Justo (retroceso)",
        "of_prot": "Origen protegido",
        "lq_leg": "Liquidity Leg",
        "lq_sub": "(sin desequilibrio)",
        "lq_swp": "Requiere barrer el piso",
        "erl": "Busca Liquidez (ERL)",
        "f1": "Orden obligatorio: ① Bias/DOL → ② Narrativa (POI) → ③ Context Area → ④ Gatillo → ⑤ Stop en invalidación y BE tras nueva pierna.",
        "f2": "El mercado solo busca liquidez (ERL) u ofrece valor justo (IRL): piernas con gap defienden la zona; piernas sin gap barren el swing.",
    },
}


def build_g37(loc: str) -> str:
    t = G37_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1: 5-step architecture (strict >=4-bar isolated swings)
    # H0(2, 86) -> 4-bar drop to L1(6, 20) [POI] -> 4-bar rally to H1(10, 58) -> 4-bar PB to L2(14, 33) [Entry]
    # -> 4-bar break of H1 to H2(18, 72) [BE] -> 4-bar rally sweeping DOL(86) to 91(22)
    b1 = SeriesBuilder(58.0)
    b1.leg(83.5, 3, end_hi=86.0)             # 0..2 -> H0 (DOL) at 2 = 86.0
    b1.leg(22.5, 4, end_lo=20.0)             # 3..6 -> 4 bear bars -> L1 at 6 = 20.0 (POI)
    b1.leg(55.5, 4, end_hi=58.0)             # 7..10 -> 4 bull bars -> H1 at 10 = 58.0
    b1.leg(35.0, 4, end_lo=33.0)             # 11..14 -> 4 bear PB into discount/zone -> L2 at 14 = 33.0
    b1.leg(69.5, 4, end_hi=72.0)             # 15..18 -> 4 bull bars breaking H1(58) -> H2 at 18 = 72.0
    b1.raw(69.5, 70.5, 62.0, 63.5)           # 19 -> brief retest
    b1.bar(74.0, hi_pad=1.5, lo_pad=1.2)     # 20
    b1.bar(83.0, hi_pad=1.5, lo_pad=1.2)     # 21
    b1.bar(90.0, hi=92.5, lo_pad=1.2)        # 22 -> sweeps DOL (86.0)!
    c1 = b1.build()
    bos1 = next(i for i in range(15, 19) if c1[i][3] > c1[10][1])
    validate_swings(c1, [(2, "H"), (6, "L"), (10, "H"), (14, "L")], name="g37_p1", min_gap=4, min_opp_candles=4)
    validate_break(c1, 10, bos1, "bull", name="g37_p1", label="BOS")

    p1 = Panel(36, 128, 696, 540, len(c1), 8, 102)
    doc.grid(p1)
    dol_y = c1[2][1]
    poi_bot, poi_top = c1[6][2], c1[6][2] + 15.0
    # Context Area corridor (POI top to DOL)
    doc.zone(p1.cx(6), p1.py(dol_y), p1.cx(22.4), p1.py(poi_top),
             fill="#dbeafe", fill_opacity=0.38, stroke="none", stroke_w=0, midline=False)
    doc.text(p1.cx(12.8), p1.py(78.5), t["s3"], color=BLUE, size=10.0, weight=800, anchor="middle")
    # Narrative POI box
    doc.ob_box(p1, 5.6, 16.5, poi_bot, poi_top)
    doc.text(p1.cx(9.4), p1.py(poi_bot + 4.8), t["s2"], color=INK, size=9.8, weight=800, anchor="middle")
    doc.candles(p1, c1)
    # DOL target line
    doc.hline(p1.cx(2), p1.cx(22.5), p1.py(dol_y), color=GREEN, sw=1.8, dash="6,4")
    doc.pill(p1.cx(12.5), p1.py(dol_y) - 18, t["s1"], stroke=GREEN, solid=True, font_size=10.0)
    # Trigger marker
    doc.dot(p1.cx(14), p1.py(c1[14][2]), color=ORANGE, r=4.2)
    doc.pill(p1.cx(14.5), p1.py(23.5), t["s4"], stroke=ORANGE, solid=True, font_size=9.5)
    # Stop line below L1 origin
    doc.hline(p1.cx(6.0), p1.cx(22.5), p1.py(15.5), color=RED_BRIGHT, sw=1.5, dash="4,4")
    doc.text(p1.cx(14.5), p1.py(15.5) + 13, t["s5_sl"], color=RED, size=9.5, weight=800, anchor="middle")
    # BOS + BE line
    doc.hline(p1.cx(10), p1.cx(bos1 + 0.6), p1.py(c1[10][1]), color=PURPLE, sw=1.5, dash="5,4")
    doc.pill(p1.cx(19.6), p1.py(47.0), t["s5_be"], stroke=PURPLE, solid=True, font_size=9.5)

    # Panel 2: Order Flow Leg (left half) vs Liquidity Leg (right half)
    # Left (bars 0..9): sharp impulse with clear bull FVG at bar 2 (bars 1,2,3) -> pullback into FVG (bars 5..7) -> expansion (bars 8..9)
    # Right (bars 12..22): overlapping grind up (bars 12..16, NO FVG) -> sweeps swing low 12 at bar 19 -> rally (20..22)
    c2 = [
        # Order Flow Leg (bars 0..9)
        (24.0, 26.5, 20.0, 22.0),  # 0: origin low = 20.0
        (22.0, 32.0, 21.5, 31.0),  # 1: FVG bar 1 (hi=32.0)
        (31.0, 56.0, 30.5, 54.0),  # 2: FVG bar 2 (displacement!)
        (54.0, 62.0, 48.0, 60.0),  # 3: FVG bar 3 (lo=48.0 -> Bull FVG = 32..48!)
        (60.0, 66.0, 58.0, 64.0),  # 4: H1 = 66.0
        (64.0, 64.5, 52.0, 53.5),  # 5: PB 1
        (53.5, 54.5, 42.0, 44.5),  # 6: PB 2 taps into FVG (32..48)!
        (44.5, 55.0, 43.0, 54.0),  # 7: bull reaction off FVG
        (54.0, 72.0, 53.0, 70.5),  # 8: breaks H1 -> ERL
        (70.5, 84.0, 69.0, 82.0),  # 9: delivery to ERL
        # Spacer (bars 10..11 skipped visually via split sub-panels)
    ]
    c2_r = [
        # Liquidity Leg (bars 0..10): overlapping bars, NO FVG, must sweep low!
        (36.0, 38.0, 28.0, 30.0),  # 0: swing low = 28.0
        (30.0, 40.0, 29.0, 38.0),  # 1: overlap
        (38.0, 46.0, 35.0, 43.0),  # 2: overlap (lo=35 < hi[0]=38 -> no gap)
        (43.0, 52.0, 39.0, 49.0),  # 3: overlap (lo=39 < hi[1]=40 -> no gap)
        (49.0, 59.0, 45.0, 56.0),  # 4: overlap (lo=45 < hi[2]=46 -> no gap)
        (56.0, 57.5, 44.0, 45.5),  # 5: PB 1
        (45.5, 46.5, 34.0, 36.0),  # 6: PB 2
        (36.0, 37.0, 23.0, 31.5),  # 7: SWEEPS swing low 28.0 (lo=23.0) and closes back inside!
        (31.5, 52.0, 31.0, 50.0),  # 8: strong reversal off sweep
        (50.0, 69.0, 49.0, 67.5),  # 9: breaks high
        (67.5, 83.0, 66.0, 81.0),  # 10: delivery to ERL
    ]
    fb2, ft2 = validate_fvg(c2, 2, "bull", name="g37_p2_of")
    for k in range(1, 4):
        assert c2_r[k + 1][2] <= c2_r[k - 1][1], f"g37_p2_lq unexpectedly has bull FVG at {k}"

    p2l = Panel(746, 128, 1062, 540, len(c2), 8, 102, pad_left=14, pad_right=14)
    p2r = Panel(1088, 128, 1404, 540, len(c2_r), 8, 102, pad_left=14, pad_right=14)
    doc.grid(p2l)
    doc.grid(p2r)
    doc.add('<line x1="1075" y1="134" x2="1075" y2="536" stroke="#cbd5e1" stroke-width="1.4" stroke-dasharray="4,4"/>')

    # Left sub-panel: Order Flow Leg
    doc.fvg_box(p2l, 1.0, 7.2, fb2, ft2, fill_opacity=0.22)
    doc.candles(p2l, c2)
    doc.pill(p2l.cx(4.5), p2l.py(95.5), t["of_leg"], stroke=BLUE, solid=True, font_size=9.8)
    doc.text(p2l.cx(4.5), p2l.py(88.0), t["of_sub"], color=MUTED, size=9.2, weight=700, anchor="middle")
    doc.text(p2l.cx(4.5), p2l.py(fb2 + 4.0), t["of_fva"], color=BLUE, size=8.8, weight=800, anchor="middle")
    doc.hline(p2l.cx(0), p2l.cx(8.5), p2l.py(20.0), color=GREEN, sw=1.4, dash="4,4")
    doc.text(p2l.cx(4.2), p2l.py(20.0) + 14, t["of_prot"], color=GREEN, size=9.2, weight=800, anchor="middle")
    doc.hline(p2l.cx(4), p2l.cx(9.4), p2l.py(66.0), color=GREEN, sw=1.4, dash="5,4")

    # Right sub-panel: Liquidity Leg
    doc.candles(p2r, c2_r)
    doc.pill(p2r.cx(5.0), p2r.py(95.5), t["lq_leg"], stroke=ORANGE, solid=True, font_size=9.8)
    doc.text(p2r.cx(5.0), p2r.py(88.0), t["lq_sub"], color=MUTED, size=9.2, weight=700, anchor="middle")
    doc.hline(p2r.cx(0), p2r.cx(8.2), p2r.py(28.0), color=RED_BRIGHT, sw=1.5, dash="5,4")
    doc.dot(p2r.cx(7), p2r.py(23.0), color=RED_BRIGHT, r=4.0)
    doc.text(p2r.cx(5.2), p2r.py(15.5), t["lq_swp"], color=RED, size=9.2, weight=800, anchor="middle")
    doc.hline(p2r.cx(4), p2r.cx(10.3), p2r.py(59.0), color=GREEN, sw=1.4, dash="5,4")

    doc.baseline(36, 1404, 560)
    doc.footer_box(36, 696, 578, t["f1"], tone="blue")
    doc.footer_box(746, 1404, 578, t["f2"], tone="green")
    return doc.to_svg()


# ============================================================================
# 10. g38_candle_science_orderflow (1440x660)
# ============================================================================
G38_TEXT = {
    "pt-br": {
        "title": "Ciência de Velas (Fractal) e Qualidade do FVG pela Vela 3",
        "sub": "Uma única vela de HTF resume toda a ação do LTF; e a Vela 3 de cada FVG revela se o preço tende a retestar, falhar ou fugir",
        "p1": "1. Ciência de Velas no POI / Liquidez (Respect × Disrespect)",
        "p2": "2. Os 3 Tipos de FVG pela Vela 3",
        "resp": "Respect (Rejeição)",
        "disr": "Disrespect (Corpo)",
        "htf": "HTF (1 vela)",
        "ltf": "LTF (zoom interno)",
        "poi": "POI / BSL",
        "t1": "A. Reequilíbrio (Ideal)",
        "t1s": "Vela 3 calma → reteste limpo",
        "t2": "B. Rejeição (Fraco)",
        "t2s": "Vela 3 devolve o gap",
        "t3": "C. Breakaway (Fuga)",
        "t3s": "Vela 3 expande → não volta",
        "f1": "Pavio longo rejeitando nível (Respect) = reversão já formada no LTF. Corpo cheio fechando além (Disrespect) = fluxo unilateral de continuação.",
        "f2": "Não trate todo FVG igual: busque entradas no FVG de Reequilíbrio; descarte Rejeição fraca; não espere limite fundo em Breakaway Gap.",
    },
    "en-us": {
        "title": "Fractal Candle Science & Candle-3 FVG Quality",
        "sub": "One HTF candle encapsulates the entire LTF story; and Candle 3 of any FVG tells you whether price will retest, fail, or run away",
        "p1": "1. Candle Science at POI / Liquidity (Respect vs. Disrespect)",
        "p2": "2. The 3 FVG Types by Candle 3",
        "resp": "Respect (Rejection)",
        "disr": "Disrespect (Body Close)",
        "htf": "HTF (1 bar)",
        "ltf": "LTF (inside zoom)",
        "poi": "POI / BSL",
        "t1": "A. Rebalance (Ideal)",
        "t1s": "Calm C3 → clean retest",
        "t2": "B. Rejection (Weak)",
        "t2s": "C3 swallows the gap",
        "t3": "C. Breakaway (Runaway)",
        "t3s": "C3 expands → rarely fills",
        "f1": "Long wick rejecting a level (Respect) = LTF reversal already built inside the wick. Full body close beyond (Disrespect) = one-sided continuation.",
        "f2": "Not all FVGs are equal: trade Rebalance FVGs; skip weak Rejection gaps; stop waiting for deep fills on Breakaway Gaps.",
    },
    "es-latam": {
        "title": "Ciencia de Velas (Fractal) y Calidad del FVG por la Vela 3",
        "sub": "Una sola vela de HTF resume toda la acción del LTF; y la Vela 3 de cada FVG revela si el precio retesteará, fallará o escapará",
        "p1": "1. Ciencia de Velas en POI / Liquidez (Respect × Disrespect)",
        "p2": "2. Los 3 Tipos de FVG según la Vela 3",
        "resp": "Respect (Rechazo)",
        "disr": "Disrespect (Cuerpo)",
        "htf": "HTF (1 vela)",
        "ltf": "LTF (zoom interno)",
        "poi": "POI / BSL",
        "t1": "A. Reequilibrio (Ideal)",
        "t1s": "Vela 3 calma → retest limpio",
        "t2": "B. Rechazo (Débil)",
        "t2s": "Vela 3 devora el gap",
        "t3": "C. Breakaway (Fuga)",
        "t3s": "Vela 3 expande → no vuelve",
        "f1": "Mecha larga rechazando nivel (Respect) = reversión ya formada en LTF. Cuerpo entero cerrando más allá (Disrespect) = flujo unilateral.",
        "f2": "No todos los FVGs son iguales: opera FVGs de Reequilibrio; evita Rechazos débiles; no esperes límite profundo en Breakaway Gaps.",
    },
}


def build_g38(loc: str) -> str:
    t = G38_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1: Top half = Respect (HTF long upper wick -> LTF up then down)
    #          Bottom half = Disrespect (HTF full bull body close -> LTF one-sided up)
    # Actually side-by-side inside Panel 1 (left = Respect, right = Disrespect) looks WAY cleaner!
    p1l = Panel(36, 128, 354, 540, 8, 8, 102, pad_left=18, pad_right=14, bw=14.0)
    p1r = Panel(378, 128, 696, 540, 8, 8, 102, pad_left=18, pad_right=14, bw=14.0)
    doc.grid(p1l)
    doc.grid(p1r)
    doc.add('<line x1="366" y1="134" x2="366" y2="536" stroke="#cbd5e1" stroke-width="1.4" stroke-dasharray="4,4"/>')

    # Respect sub-panel: HTF single bar on left, LTF 5 bars on right
    c_resp_htf = [(52.0, 84.0, 26.0, 32.0)]
    c_resp_ltf = [
        (52.0, 66.0, 50.0, 65.0),
        (65.0, 84.0, 64.0, 80.0),
        (80.0, 82.0, 56.0, 58.0),
        (58.0, 61.0, 41.0, 43.0),
        (43.0, 45.0, 26.0, 32.0),
    ]
    doc.ob_box(p1l, -0.3, 7.4, 68.0, 79.0)
    doc.text(344.0, p1l.py(71.5), t["poi"], color=INK, size=9.0, weight=800, anchor="end")
    p1l_htf = Panel(36, 128, 106, 540, 1, 8, 102, pad_left=35, pad_right=35, bw=24.0)
    p1l_ltf = Panel(150, 128, 350, 540, len(c_resp_ltf), 8, 102, pad_left=16, pad_right=16, bw=15.0)
    doc.candles(p1l_htf, c_resp_htf)
    doc.text(127.0, p1l.py(52.0), "→", color=BLUE, size=20.0, weight=800, anchor="middle")
    doc.candles(p1l_ltf, c_resp_ltf)
    doc.pill(p1l.cx(3.5), p1l.py(95.5), t["resp"], stroke=RED, solid=True, font_size=9.8)
    doc.text(p1l_htf.cx(0), p1l.py(15.0), t["htf"], color=MUTED, size=8.8, weight=700, anchor="middle")
    doc.text(p1l_ltf.cx(2), p1l.py(15.0), t["ltf"], color=MUTED, size=8.8, weight=700, anchor="middle")

    # Disrespect sub-panel: HTF full bull body closing firmly above 63, LTF one-sided bull!
    c_disr_htf = [(26.0, 85.0, 23.0, 82.0)]
    c_disr_ltf = [
        (26.0, 40.0, 23.0, 38.0),
        (38.0, 53.0, 37.0, 52.0),
        (52.0, 64.0, 50.0, 63.0),
        (63.0, 76.0, 62.0, 74.0),
        (74.0, 85.0, 72.0, 82.0),
    ]
    doc.ob_box(p1r, -0.3, 7.4, 52.0, 63.0)
    doc.text(686.0, p1r.py(55.5), t["poi"], color=INK, size=9.0, weight=800, anchor="end")
    p1r_htf = Panel(378, 128, 448, 540, 1, 8, 102, pad_left=35, pad_right=35, bw=24.0)
    p1r_ltf = Panel(492, 128, 692, 540, len(c_disr_ltf), 8, 102, pad_left=16, pad_right=16, bw=15.0)
    doc.candles(p1r_htf, c_disr_htf)
    doc.text(469.0, p1r.py(52.0), "→", color=BLUE, size=20.0, weight=800, anchor="middle")
    doc.candles(p1r_ltf, c_disr_ltf)
    doc.pill(p1r.cx(3.5), p1r.py(95.5), t["disr"], stroke=GREEN, solid=True, font_size=9.8)
    doc.text(p1r_htf.cx(0), p1r.py(15.0), t["htf"], color=MUTED, size=8.8, weight=700, anchor="middle")
    doc.text(p1r_ltf.cx(2), p1r.py(15.0), t["ltf"], color=MUTED, size=8.8, weight=700, anchor="middle")

    # Panel 2: 3 FVG Types by Candle 3 (3 clean mini-columns inside x: 746..1404)
    # A. Rebalance FVG (Ideal): C1(hi=36) + C2(bull 34->64) + small calm C3(lo=56, 58->61) -> C4 taps 48 -> C5 expands 78!
    c_a = [
        (22.0, 36.0, 20.0, 34.0),  # C1 (hi=36)
        (34.0, 64.0, 32.5, 62.0),  # C2 (displacement)
        (62.0, 65.0, 56.0, 59.5),  # C3 (small calm pause! lo=56 -> clean FVG 36..56!)
        (59.5, 60.5, 46.0, 52.0),  # C4 (clean sting into FVG!)
        (52.0, 79.0, 51.0, 77.0),  # C5 (strong continuation!)
    ]
    fa_b, fa_t = validate_fvg(c_a, 1, "bull", name="g38_a")

    # B. Rejection FVG (Weak): C1(hi=36) + C2(bull 34->64) + big bearish C3 snapping back to lo=40 (tiny weak gap 36..40!) -> fails down!
    c_b = [
        (22.0, 36.0, 20.0, 34.0),  # C1 (hi=36)
        (34.0, 64.0, 32.5, 62.0),  # C2 (displacement)
        (62.0, 63.0, 40.5, 43.0),  # C3 (huge bear snapback! leaves tiny gap 36..40.5)
        (43.0, 46.0, 31.0, 33.0),  # C4 (breaks right through gap)
        (33.0, 35.0, 21.0, 23.0),  # C5 (fails)
    ]
    fb_b, fb_t = validate_fvg(c_b, 1, "bull", name="g38_b")

    # C. Breakaway Gap (Runaway): C1(hi=32) + C2(bull 30->58) + strong expanding C3(lo=50, 56->78) -> C4/C5 run to 90 without returning!
    c_c = [
        (18.0, 32.0, 16.0, 30.0),  # C1 (hi=32)
        (30.0, 58.0, 29.0, 56.0),  # C2 (displacement)
        (56.0, 77.0, 50.0, 75.0),  # C3 (strong expansion! lo=50 -> FVG 32..50 never retested!)
        (75.0, 84.0, 71.0, 82.0),  # C4 (runs away)
        (82.0, 91.0, 79.0, 89.0),  # C5 (reaches DOL!)
    ]
    fc_b, fc_t = validate_fvg(c_c, 1, "bull", name="g38_c")

    pa = Panel(746, 128, 954, 540, len(c_a), 8, 104, pad_left=18, pad_right=18, bw=15.0)
    pb = Panel(972, 128, 1180, 540, len(c_b), 8, 104, pad_left=18, pad_right=18, bw=15.0)
    pc = Panel(1198, 128, 1404, 540, len(c_c), 8, 104, pad_left=18, pad_right=18, bw=15.0)
    for px in (pa, pb, pc):
        doc.grid(px)
    doc.add('<line x1="963" y1="134" x2="963" y2="536" stroke="#cbd5e1" stroke-width="1.3" stroke-dasharray="4,4"/>')
    doc.add('<line x1="1189" y1="134" x2="1189" y2="536" stroke="#cbd5e1" stroke-width="1.3" stroke-dasharray="4,4"/>')

    # Draw A
    doc.fvg_box(pa, 0.2, 4.4, fa_b, fa_t, fill_opacity=0.22)
    doc.candles(pa, c_a)
    doc.pill(pa.cx(2.0), pa.py(97.0), t["t1"], stroke=GREEN, solid=True, font_size=9.2)
    doc.text(pa.cx(2.0), pa.py(89.5), t["t1s"], color=MUTED, size=8.8, weight=700, anchor="middle")
    doc.text(pa.cx(2.0), pa.py(c_a[2][1]) - 8, "C3", color=GREEN, size=9.2, weight=800, anchor="middle")

    # Draw B
    doc.fvg_box(pb, 0.2, 4.4, fb_b, fb_t, fill_opacity=0.25)
    doc.candles(pb, c_b)
    doc.pill(pb.cx(2.0), pb.py(97.0), t["t2"], stroke=RED, solid=True, font_size=9.2)
    doc.text(pb.cx(2.0), pb.py(89.5), t["t2s"], color=MUTED, size=8.8, weight=700, anchor="middle")
    doc.text(pb.cx(2.0), pb.py(c_b[2][1]) - 8, "C3", color=RED, size=9.2, weight=800, anchor="middle")

    # Draw C
    doc.fvg_box(pc, 0.2, 4.4, fc_b, fc_t, fill_opacity=0.22)
    doc.candles(pc, c_c)
    doc.pill(pc.cx(2.0), pc.py(97.0), t["t3"], stroke=BLUE, solid=True, font_size=9.2)
    doc.text(pc.cx(2.0), pc.py(89.5), t["t3s"], color=MUTED, size=8.8, weight=700, anchor="middle")
    doc.text(pc.cx(2.0), pc.py(c_c[2][1]) - 8, "C3", color=BLUE, size=9.2, weight=800, anchor="middle")

    doc.baseline(36, 1404, 560)
    doc.footer_box(36, 696, 578, t["f1"], tone="blue")
    doc.footer_box(746, 1404, 578, t["f2"], tone="green")
    return doc.to_svg()


# ============================================================================
# 11. g42_voids_vi_vacuum_nwog (1800x680) — Liquidity Void, VI vs Vacuum Block, NWOG
# ============================================================================
G42_TEXT = {
    "pt-br": {
        "title": "Liquidity Void, Volume Imbalance × Vacuum Block e NWOG",
        "sub": "Diferença visual entre estirão com FVGs empilhados (Void), gap de corpos com pavios (VI), gap vazio sem negociação (Vacuum) e muro semanal (NWOG)",
        "p1": "1. Liquidity Void (FVGs Empilhados)",
        "p2": "2. Volume Imbalance (VI) × Vacuum Block",
        "p3": "3. NWOG (Gap Semanal) como Muro / Ímã",
        "void_lbl": "Liquidity Void (fluxo unilateral)",
        "void_warn": "Não adivinhe topo contra um Void",
        "vi_hdr": "Volume Imbalance (VI)",
        "vi_sub": "Gap entre corpos · pavios se sobrepõem",
        "vac_hdr": "Vacuum Block",
        "vac_sub": "Gap real vazio · sem sobreposição de pavios",
        "fri": "Sex 17:00",
        "sun": "Dom 18:00",
        "nwog": "NWOG aberto (CE 50%)",
        "wall": "Muro pré-1R → bloqueia entrada de frente",
        "f1": "Estirão veloz com vários FVGs empilhados: opere a favor no reequilíbrio, não contra.",
        "f2": "VI tem pavios sobrepostos (só corpos separados); Vacuum Block é vácuo total sem negócio.",
        "f3": "Os 5 últimos NWOGs atraem o preço, mas funcionam como muros se estiverem antes de +1R.",
    },
    "en-us": {
        "title": "Liquidity Void, Volume Imbalance vs. Vacuum Block & NWOG",
        "sub": "Visual distinction between a rapid stacked-FVG run (Void), body gap with overlapping wicks (VI), literal air-pocket gap (Vacuum), and weekly gap (NWOG)",
        "p1": "1. Liquidity Void (Stacked FVGs)",
        "p2": "2. Volume Imbalance (VI) vs. Vacuum Block",
        "p3": "3. NWOG (Weekly Gap) as Wall & Magnet",
        "void_lbl": "Liquidity Void (one-sided run)",
        "void_warn": "Never call a top against a Void",
        "vi_hdr": "Volume Imbalance (VI)",
        "vi_sub": "Body-to-body gap · wicks overlap",
        "vac_hdr": "Vacuum Block",
        "vac_sub": "True air pocket · zero wick overlap",
        "fri": "Fri 17:00",
        "sun": "Sun 18:00",
        "nwog": "Open NWOG (50% CE)",
        "wall": "Pre-1R wall → blocks head-on entries",
        "f1": "Fast one-sided run leaving stacked FVGs: trade rebalances with it, never fade it.",
        "f2": "VI has overlapping wicks (only bodies gapped); a Vacuum Block is an empty air pocket.",
        "f3": "The last 5 NWOGs act as magnets — and brick walls whenever they sit ahead of +1R.",
    },
    "es-latam": {
        "title": "Liquidity Void, Volume Imbalance × Vacuum Block y NWOG",
        "sub": "Diferencia visual entre estirón con FVGs apilados (Void), gap de cuerpos con mechas (VI), gap vacío sin negocio (Vacuum) y muro semanal (NWOG)",
        "p1": "1. Liquidity Void (FVGs Apilados)",
        "p2": "2. Volume Imbalance (VI) × Vacuum Block",
        "p3": "3. NWOG (Gap Semanal) como Muro / Imán",
        "void_lbl": "Liquidity Void (flujo unilateral)",
        "void_warn": "No adivines techo contra un Void",
        "vi_hdr": "Volume Imbalance (VI)",
        "vi_sub": "Gap entre cuerpos · mechas solapadas",
        "vac_hdr": "Vacuum Block",
        "vac_sub": "Gap real vacío · cero solapamiento",
        "fri": "Vie 17:00",
        "sun": "Dom 18:00",
        "nwog": "NWOG abierto (CE 50%)",
        "wall": "Muro pre-1R → frena entradas de frente",
        "f1": "Estirón veloz con varios FVGs apilados: opera a favor en el reequilibrio, no en contra.",
        "f2": "El VI tiene mechas solapadas (solo cuerpos separados); el Vacuum Block es vacío total.",
        "f3": "Los 5 últimos NWOGs atraen el precio, pero actúan como muros si están antes de +1R.",
    },
}


def build_g42(loc: str) -> str:
    t = G42_TEXT[loc]
    doc = SVGDoc(1800, 680, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(629, 98, t["p2"])
    doc.panel_header(1222, 98, t["p3"])

    # ---- Panel 1: Liquidity Void (fast one-sided displacement leaving stacked FVGs) ----
    b1 = SeriesBuilder(22.0)
    b1.bar(25.0, hi_pad=1.5, lo_pad=1.5)       # 0 base
    b1.bar(23.0, hi_pad=1.2, lo_pad=1.5)       # 1 base
    b1.raw(23.0, 26.5, 20.5, 25.5)             # 2 FVG1 bar 1 (hi=26.5)
    b1.raw(25.5, 48.0, 24.5, 46.5)             # 3 displacement 1
    b1.raw(46.5, 58.0, 39.5, 56.5)             # 4 FVG1 bar 3 (lo=39.5 > 26.5 -> FVG1=26.5..39.5!) & FVG2 bar 1 (hi=58.0)
    b1.raw(56.5, 79.0, 55.5, 77.5)             # 5 displacement 2
    b1.raw(77.5, 86.0, 70.0, 84.5)             # 6 FVG2 bar 3 (lo=70.0 > 58.0 -> FVG2=58.0..70.0!)
    b1.bar(82.0, hi_pad=1.8, lo_pad=2.0)       # 7 pause
    b1.bar(88.5, hi_pad=1.8, lo_pad=1.5)       # 8 continuation
    b1.bar(86.0, hi_pad=1.5, lo_pad=2.0)       # 9 pause
    b1.bar(92.0, hi_pad=1.8, lo_pad=1.5)       # 10 high
    c1 = b1.build()
    f1_b, f1_t = validate_fvg(c1, 3, "bull", name="g42_p1_f1")
    f2_b, f2_t = validate_fvg(c1, 5, "bull", name="g42_p1_f2")

    p1 = Panel(36, 128, 578, 554, len(c1), 10, 102)
    doc.grid(p1)
    # Subtle outer Liquidity Void bracket
    doc.zone(
        p1.cx(2.4), p1.py(78.0), p1.cx(6.6), p1.py(26.0),
        fill=BLUE, fill_opacity=0.07, stroke=BLUE, stroke_w=1.1, dash="4,3", midline=False,
    )
    doc.fvg_box(p1, 2.5, 10.2, f1_b, f1_t, fill_opacity=0.22)
    doc.fvg_box(p1, 4.5, 10.2, f2_b, f2_t, fill_opacity=0.22)
    doc.candles(p1, c1)
    doc.text(p1.cx(8.8), p1.py((f1_b + f1_t) / 2.0) + 3.5, "FVG 1", color=TEAL, size=10.2, weight=800, anchor="middle")
    doc.text(p1.cx(8.8), p1.py((f2_b + f2_t) / 2.0) + 3.5, "FVG 2", color=TEAL, size=10.2, weight=800, anchor="middle")
    doc.text(p1.cx(4.5), p1.py(89.0), t["void_lbl"], color=BLUE, size=10.5, weight=800, anchor="middle")
    doc.pill(p1.cx(6.0), p1.py(16.0), t["void_warn"], stroke=RED, fill="#fff7f7", font_size=10.0, h=22)

    # ---- Panel 2: Split VI (left half) vs. Vacuum Block (right half) ----
    # Left mini-panel: Volume Imbalance (Close=46, Next Open=55, WICKS OVERLAP at 51!)
    p2a = Panel(629, 165, 888, 540, 5, 15, 95, pad_left=22, pad_right=22, bw=16.0)
    # Right mini-panel: Vacuum Block (High=44, Next Low=64 -> LITERAL AIR POCKET 44..64!)
    p2b = Panel(912, 165, 1171, 540, 5, 15, 95, pad_left=22, pad_right=22, bw=16.0)
    doc.grid(p2a)
    doc.grid(p2b)
    doc.add('<line x1="900" y1="138" x2="900" y2="550" stroke="#ece7d5" stroke-width="1.4" stroke-dasharray="4,4"/>')

    # VI candles
    c2a = [
        (28.0, 36.0, 26.0, 34.0),
        (34.0, 53.0, 33.0, 46.0),  # close=46, upper wick up to 53!
        (55.0, 69.0, 49.0, 66.0),  # open=55, lower wick down to 49 -> wicks overlap 49..53, bodies gapped 46..55!
        (66.0, 74.0, 51.0, 62.0),  # retest dips into VI
        (62.0, 84.0, 60.0, 81.0),
    ]
    doc.zone(
        p2a.cx(1.0), p2a.py(55.0), p2a.cx(4.2), p2a.py(46.0),
        fill=AMBER, fill_opacity=0.22, stroke=AMBER, stroke_w=1.1, midline=True,
    )
    doc.candles(p2a, c2a)
    doc.pill(758.5, 144.0, t["vi_hdr"], stroke=AMBER, fill="#fff7ed", font_size=10.2, h=22)
    doc.text(758.5, 526.0, t["vi_sub"], color=MUTED, size=9.6, weight=700, anchor="middle")
    doc.text(p2a.cx(3.4), p2a.py(50.5) + 3, "VI", color=AMBER, size=10.2, weight=800, anchor="middle")

    # Vacuum Block candles (news/reopen true price gap — NO trading between 43 and 62!)
    c2b = [
        (28.0, 36.0, 26.0, 34.0),
        (34.0, 43.0, 32.5, 41.0),  # High = 43.0
        (64.0, 75.0, 62.0, 73.0),  # Low = 62.0 -> 43..62 is a literal empty Vacuum Block!
        (73.0, 76.0, 56.0, 67.0),  # dips into vacuum
        (67.0, 86.0, 65.0, 84.0),
    ]
    doc.zone(
        p2b.cx(1.0), p2b.py(62.0), p2b.cx(4.2), p2b.py(43.0),
        fill=RED, fill_opacity=0.14, stroke=RED, stroke_w=1.15, dash="4,3", midline=True,
    )
    doc.candles(p2b, c2b)
    doc.pill(1041.5, 144.0, t["vac_hdr"], stroke=RED, fill="#fff7f7", font_size=10.2, h=22)
    doc.text(1041.5, 526.0, t["vac_sub"], color=MUTED, size=9.6, weight=700, anchor="middle")
    doc.text(p2b.cx(3.1), p2b.py(52.5) + 3, "Vacuum", color=RED, size=10.0, weight=800, anchor="middle")

    # ---- Panel 3: NWOG (Weekly Opening Gap) acting as a brick wall / magnet ----
    # Fri close (bar 3 close=74) -> Sun 18:00 open gap down (bar 4 open=56) => NWOG = 56..74 (CE=65)
    # Intraday rally tries to break up, smashes right into NWOG lower edge / CE (bar 11..12) and rejects hard!
    c3 = [
        (80.0, 82.0, 72.0, 74.0),  # 0 Fri
        (74.0, 78.0, 71.0, 76.0),  # 1 Fri
        (76.0, 77.5, 72.0, 73.5),  # 2 Fri
        (73.5, 76.0, 71.5, 74.0),  # 3 Fri 17:00 close = 74.0
        # Gap down to Sun 18:00 open = 58.0 -> NWOG 58.0..74.0 (CE = 66.0)
        (58.0, 60.0, 48.0, 50.0),  # 4 Sun 18:00 open
        (50.0, 52.0, 40.0, 42.0),  # 5
        (42.0, 44.0, 31.0, 33.0),  # 6
        (33.0, 40.0, 31.5, 39.0),  # 7 bounce
        (39.0, 48.0, 37.5, 46.5),  # 8
        (46.5, 56.5, 45.0, 55.0),  # 9 approaches NWOG
        (55.0, 66.5, 54.0, 57.0),  # 10 wick taps NWOG CE (66.0) and rejects!
        (57.0, 58.5, 43.0, 44.5),  # 11 sharp drop away from NWOG wall
        (44.5, 46.0, 32.0, 34.0),  # 12
        (34.0, 36.0, 22.0, 24.0),  # 13
    ]
    p3 = Panel(1222, 128, 1764, 554, len(c3), 12, 95)
    doc.grid(p3)
    # Vertical week divider between Fri (3) and Sun (4)
    x_wk = (p3.cx(3) + p3.cx(4)) / 2.0
    doc.add(f'<line x1="{x_wk:.1f}" y1="{p3.y1:.1f}" x2="{x_wk:.1f}" y2="{p3.y2:.1f}" stroke="{PURPLE}" stroke-width="1.2" stroke-dasharray="4,4"/>')
    # NWOG zone (58..74)
    doc.zone(
        x_wk, p3.py(74.0), p3.cx(13.3), p3.py(58.0),
        fill=PURPLE, fill_opacity=0.14, stroke=PURPLE, stroke_w=1.2, midline=True, mid_stroke=PURPLE,
    )
    doc.candles(p3, c3)
    doc.text(p3.cx(1.5), p3.py(86.0), t["fri"], color=MUTED, size=9.8, weight=800, anchor="middle")
    doc.text(p3.cx(5.2), p3.py(86.0), t["sun"], color=PURPLE, size=9.8, weight=800, anchor="middle")
    doc.text(p3.cx(9.5), p3.py(77.0), t["nwog"], color=PURPLE, size=10.2, weight=800, anchor="middle")
    doc.dot(p3.cx(10), p3.py(66.0), color=RED, r=4.2)
    doc.callout(p3.cx(9.2), p3.py(22.0), p3.cx(10.0), p3.py(57.0), t["wall"], stroke=RED, fill="#fff7f7", font_size=9.8)

    doc.baseline(36, 578, 574)
    doc.baseline(629, 1171, 574)
    doc.baseline(1222, 1764, 574)
    doc.footer_box(36, 578, 594, t["f1"], tone="blue")
    doc.footer_box(629, 1171, 594, t["f2"], tone="amber")
    doc.footer_box(1222, 1764, 594, t["f3"], tone="purple")
    return doc.to_svg()


STAGE23_BUILDERS: dict[str, Callable[[str], str]] = {
    "g22_breaker_mitigation": build_g22,
    "g23_flip_propulsion": build_g23,
    "g24_rejection_block": build_g24,
    "g35_ict_2022_model": build_g35,
    "g28_unicorn_ifvg": build_g28,
    "g25_bpr_fvg_continuacao": build_g25,
    "g10_irl_erl": build_g10,
    "g07_gestao_2r": build_g07,
    "g37_framework_5_passos": build_g37,
    "g38_candle_science_orderflow": build_g38,
    "g42_voids_vi_vacuum_nwog": build_g42,
}
