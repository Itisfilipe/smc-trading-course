#!/usr/bin/env python3
"""Playbook 1 (Order Block) schematics (8 diagrams x 3 locales = 24 SVGs).

Every structural pullback is programmatically verified to have >= 4 isolated candles
with zero shared pivot bars and strict body-close BOS / CHoCH confirmation.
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
    validate_swings,
)


# ============================================================================
# 1. f05_mapa_m15 (1440x660)
# ============================================================================
F05_TEXT = {
    "pt-br": {
        "title": "O Mapa do M15: Direção, Premium/Discount e Alvo",
        "sub": "Responde três perguntas antes de olhar o M1: qual lado operar, em qual metade do Fibo procurar entrada e qual é o alvo",
        "step1": "LH protegido (1.0)",
        "bos": "BOS M15",
        "poi": "OB de M15 (confluência opcional)",
        "prem": "PREMIUM (> 50%) · Zona autorizada para vendas",
        "disc": "DISCOUNT (< 50%) · Aguarde retração (não venda aqui)",
        "step2": "Fundo / Alvo SSL (0.0)",
        "step3": "Preço no Premium (> 50%) → Descer para o M1",
        "step4": "Alvo M15 (SSL)",
        "foot": "① BOS M15 define viés de baixa → ② trace o Fibo (1.0 a 0.0) → ③ no Premium (> 50%), desça ao M1 pelos OBs de entrada (OB de M15 é bônus) → ④ mire o fundo (0.0).",
    },
    "en-us": {
        "title": "The M15 Map: Bias, Premium/Discount & Target",
        "sub": "Answers three questions before dropping to M1: which side to trade, which half of the Fib authorizes entries, and where the target sits",
        "step1": "Protected LH (1.0)",
        "bos": "BOS M15",
        "poi": "M15 OB (optional confluence)",
        "prem": "PREMIUM (> 50%) · Authorized short zone",
        "disc": "DISCOUNT (< 50%) · Wait for pullback (no with-trend shorts)",
        "step2": "Range Low / SSL Target (0.0)",
        "step3": "Price in Premium (> 50%) → Drop to M1",
        "step4": "M15 Target (SSL)",
        "foot": "① Bearish M15 BOS sets sell bias → ② draw Fib (1.0 to 0.0) → ③ in Premium (> 50%), drop to M1 for M1 OB entries (M15 OB is bonus) → ④ target the low (0.0).",
    },
    "es-latam": {
        "title": "El Mapa del M15: Dirección, Premium/Discount y Objetivo",
        "sub": "Responde tres preguntas antes de bajar a M1: qué lado operar, qué mitad del Fibo autoriza entradas y cuál es el objetivo",
        "step1": "LH protegido (1.0)",
        "bos": "BOS M15",
        "poi": "OB de M15 (confluencia opcional)",
        "prem": "PREMIUM (> 50%) · Zona autorizada para ventas",
        "disc": "DISCOUNT (< 50%) · Espera retroceso (no vendas aquí)",
        "step2": "Mínimo / Objetivo SSL (0.0)",
        "step3": "Precio en Premium (> 50%) → Bajar a M1",
        "step4": "Objetivo M15 (SSL)",
        "foot": "① BOS M15 fija sesgo bajista → ② traza el Fibo (1.0 a 0.0) → ③ en Premium (> 50%), baja a M1 por los OBs de entrada (OB de M15 es extra) → ④ apunta al mínimo (0.0).",
    },
}


def build_f05(loc: str) -> str:
    t = F05_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])

    # Prior drop to L(4, lo=40) -> 5-bar isolated bull PB to LH(9, hi=88 = Fib 1.0 & optional M15 OB!)
    # -> 6-bar BOS leg down to LL(15, lo=12 = Fib 0.0) -> 9-bar pullback into Premium (>50%, taps M15 OB at 24) -> 4-bar expansion to 0.0(28)!
    b = SeriesBuilder(92.0)
    b.leg(42.0, 5, end_lo=40.0)              # 0..4 -> L at 4 = 40.0
    b.leg(77.5, 4, end_hi=79.5)              # 5..8 -> 4 bull pullback bars
    b.raw(77.5, 88.0, 76.5, 86.5)            # 9 -> 5th bull bar = LH protegido (1.0 = 88.0) & M15 Supply OB (76.5..88.0)!
    b.leg(14.5, 6, end_lo=12.0)              # 10..15 -> BOS body close < 40.0, LL at 15 = 12.0 (Fib 0.0)
    # Realistic 9-bar retracement from 12.0 into Premium/OB (with minor natural pause bars)
    b.bar(27.0, hi_pad=1.5, lo_pad=1.0)      # 16 bull
    b.bar(37.5, hi_pad=1.5, lo_pad=1.0)      # 17 bull
    b.bar(33.5, hi_pad=1.2, lo_pad=1.2)      # 18 bear small dip in Discount
    b.bar(46.0, hi_pad=1.5, lo_pad=1.0)      # 19 bull approaching 50%
    b.bar(58.5, hi_pad=1.5, lo_pad=1.0)      # 20 bull crosses 50% into Premium!
    b.bar(67.5, hi_pad=1.5, lo_pad=1.0)      # 21 bull into OTE (0.62–0.705)
    b.bar(63.5, hi_pad=1.2, lo_pad=1.2)      # 22 bear small breather
    b.bar(75.5, hi_pad=1.5, lo_pad=1.0)      # 23 bull approaching M15 OB
    b.raw(75.5, 83.5, 70.0, 72.0)            # 24 bear rejection inside M15 OB -> Drop to M1!
    b.leg(15.5, 4, end_lo=13.5)              # 25..28 -> expansion toward 0.0 SSL target
    c = b.build()
    bos = next(i for i in range(10, 16) if c[i][3] < c[4][2])
    validate_swings(c, [(4, "L"), (9, "H"), (15, "L"), (24, "H")], name="f05", min_gap=5, min_opp_candles=4)
    validate_break(c, 4, bos, "bear", name="f05", label="BOS_M15")

    p = Panel(44, 130, 1340, 540, len(c), 2, 100, pad_left=16, pad_right=16)
    doc.grid(p, n_lines=5)
    # Canonical red/green Fibo (bearish: 0.0=12 bottom red Discount, 1.0=88 top green Premium!)
    doc.fibo(p, p.cx(9) - 10, p.cx(28) + 26, p_zero=12.0, p_one=88.0)
    # Optional M15 Supply OB
    doc.ob_box(p, 9, 28.4, 76.5, 88.0)
    doc.text(p.cx(16.5), p.py(82.0), t["poi"], color=INK, size=10.8, weight=800, anchor="middle")
    # Orange dashed zoom box on bar 24
    zx1, zx2 = p.cx(23.4), p.cx(24.6)
    doc.add(f'<rect x="{zx1:.1f}" y="{p.py(86.5):.1f}" width="{zx2 - zx1:.1f}" height="{p.py(67.0) - p.py(86.5):.1f}" rx="6" fill="#f97316" fill-opacity="0.12" stroke="{ORANGE}" stroke-width="1.6" stroke-dasharray="4,3"/>')
    doc.candles(p, c)

    # Labels
    doc.struct_line(p, 4, bos + 0.6, c[4][2], t["bos"], color=RED, above=False)
    doc.badge(p.cx(9), p.py(95.0), "1", bg=INK, r=10.5)
    doc.text(p.cx(9) + 16, p.py(95.0) + 3.8, t["step1"], color=INK, size=11, weight=800)

    doc.text(p.cx(15.0), p.py(52.5), t["prem"], color=GREEN, size=10.8, weight=800, anchor="middle")
    doc.text(p.cx(21.5), p.py(16.0), t["disc"], color=RED, size=10.8, weight=800, anchor="middle")

    doc.badge(p.cx(15), p.py(5.5), "2", bg=RED, r=10.5)
    doc.text(p.cx(15) + 16, p.py(5.5) + 3.8, t["step2"], color=INK, size=11, weight=800)

    doc.callout(p.cx(23.5), p.py(96.0), p.cx(24.0), p.py(86.5), "③  " + t["step3"], stroke=ORANGE, fill="#fff7ed", font_size=10.8)

    # Target arrow at right
    ax = p.cx(28.5)
    doc.hline(ax, ax, p.py(15.0), color=TEAL, sw=1.5)
    doc.add(f'<line x1="{ax:.1f}" y1="{p.py(72.0):.1f}" x2="{ax:.1f}" y2="{p.py(16.0):.1f}" stroke="{TEAL}" stroke-width="1.8" stroke-dasharray="5,4"/>')
    doc.add(f'<polygon points="{ax:.1f},{p.py(12.5):.1f} {ax - 5:.1f},{p.py(19.5):.1f} {ax + 5:.1f},{p.py(19.5):.1f}" fill="{TEAL}"/>')
    doc.badge(p.cx(26.2), p.py(5.5), "4", bg=TEAL, r=10.5)
    doc.text(p.cx(26.2) + 16, p.py(5.5) + 3.8, t["step4"], color=INK, size=11, weight=800)

    doc.baseline(36, 1404, 574)
    doc.footer_box(36, 1404, 594, t["foot"], tone="blue")
    return doc.to_svg()


# ============================================================================
# 2. f06_risk (1440x660) — Risk Entry with 4-bar isolated swings
# ============================================================================
F06_TEXT = {
    "pt-br": {
        "title": "Risk Entry: Entrada no OB do CHoCH a Favor do M15",
        "sub": "Mais precoce e agressiva — exige preço no Premium do M15 (> 50%) e CHoCH limpo de swing isolado no M1",
        "poi": "POI · OB de venda do M15 (confluência opcional)",
        "eq50": "50% da perna M15",
        "ch": "① CHoCH (M1)",
        "sell": "② Venda limitada no OB do CHoCH",
        "entry": "Entrada",
        "stop": "Stop -1R (M1)",
        "be": "+1,5R → BE",
        "tp": "Alvo +3R",
        "foot": "No Premium do M15, o M1 forma pullback isolado (HL), faz BOS e depois quebra o HL protegido (CHoCH); a ordem limitada vai na borda do OB do CHoCH mirando ≥ 3R.",
    },
    "en-us": {
        "title": "Risk Entry: Selling the CHoCH OB With M15 Bias",
        "sub": "Earlier and more aggressive — requires price in M15 Premium (> 50%) and a clean isolated-swing M1 CHoCH",
        "poi": "M15 Supply OB (optional confluence)",
        "eq50": "50% of M15 leg",
        "ch": "① CHoCH (M1)",
        "sell": "② Limit short at CHoCH OB",
        "entry": "Entry",
        "stop": "Stop -1R (M1)",
        "be": "+1.5R → BE",
        "tp": "Target +3R",
        "foot": "Inside M15 Premium, M1 builds an isolated pullback (HL), prints BOS, then breaks the protected HL (CHoCH); place your limit order at the CHoCH OB edge targeting ≥ 3R.",
    },
    "es-latam": {
        "title": "Risk Entry: Entrada en el OB del CHoCH a Favor del M15",
        "sub": "Más precoz y agresiva — exige precio en Premium de M15 (> 50%) y CHoCH limpio de swing aislado en M1",
        "poi": "POI · OB de venta M15 (confluencia opcional)",
        "eq50": "50% de la pierna M15",
        "ch": "① CHoCH (M1)",
        "sell": "② Venta limitada en el OB del CHoCH",
        "entry": "Entrada",
        "stop": "Stop -1R (M1)",
        "be": "+1,5R → BE",
        "tp": "Objetivo +3R",
        "foot": "En Premium del M15, M1 forma retroceso aislado (HL), hace BOS y luego rompe el HL protegido (CHoCH); la orden límite va en el borde del OB del CHoCH apuntando a ≥ 3R.",
    },
}


def build_f06(loc: str) -> str:
    t = F06_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])

    # 0..3: prior M15/M1 drop to low(3, 18) -> 4..7: M1 rally to H(7, hi=66) -> 8..11: 4-bar bear PB to HL(11, lo=47)
    # -> 12..15: 4-bar BOS into M15 POI peaking at HH(15, hi=85 = CHoCH OB: 76..85)
    # -> 16..19: 4-bar drop closing body below HL(47) -> CHoCH! Low at 19 (lo=39)
    # -> 20..23: 4-bar pullback tapping bottom of CHoCH OB (76) at idx 23!
    # -> 24..28: 5-bar expansion delivering +1.5R BE and +3R target!
    b = SeriesBuilder(88.0)
    b.leg(20.0, 4, end_lo=18.0)              # 0..3 -> prior swing low
    b.leg(64.0, 4, end_hi=66.0)              # 4..7 -> H at 7 = 66.0
    b.leg(49.0, 4, end_lo=47.0)              # 8..11 -> 4 bear PB -> HL at 11 = 47.0
    b.leg(83.5, 4, end_hi=85.5)              # 12..15 -> BOS above 66! HH at 15 (OB: open~76, hi=85.5)
    b.leg(41.0, 4, end_lo=39.0)              # 16..19 -> CHoCH body close < 47.0!
    b.leg(74.5, 4, end_hi=77.0)              # 20..23 -> 4 bull PB tapping CHoCH OB bottom (~76)!
    b.leg(24.0, 5, end_lo=21.5)              # 24..28 -> delivers +1.5R BE and +3R!
    c = b.build()
    bos = next(i for i in range(12, 16) if c[i][3] > c[7][1])
    ch = next(i for i in range(16, 20) if c[i][3] < c[11][2])
    validate_swings(c, [(3, "L"), (7, "H"), (11, "L"), (15, "H"), (19, "L"), (23, "H")], name="f06", min_gap=4, min_opp_candles=4)
    validate_break(c, 7, bos, "bull", name="f06", label="BOS_M1")
    validate_break(c, 11, ch, "bear", name="f06", label="CHoCH_M1")

    p = Panel(44, 128, 1270, 548, len(c), 12, 98, pad_left=16, pad_right=16)
    doc.grid(p)
    # M15 POI optional zone (74..92) + 50% M15 line (49)
    doc.zone(p.x1, p.py(92), p.x2, p.py(74), fill="#c5beab", fill_opacity=0.28, stroke="#8a8474")
    doc.text(p.x1 + 10, p.py(89), t["poi"], color=INK, size=10.5, weight=800)
    doc.hline(p.x1, p.x2, p.py(50.0), color=MUTED, sw=1.3, dash="5,4")
    doc.text(p.x1 + 8, p.py(50.0) + 14, t["eq50"], color=MUTED, size=10, weight=700)

    # CHoCH OB (idx 15 -> 23.5)
    ob_bot, ob_top = c[15][0], c[15][1]
    doc.ob_box(p, 15, 23.5, ob_bot, ob_top)

    p_entry = ob_bot
    p_stop = ob_top + 2.5
    R = p_stop - p_entry
    p_be = p_entry - 1.5 * R
    p_tp = p_entry - 3.0 * R
    doc.rr_box(
        p, 23.0, 28.4, p_entry, p_stop, p_tp,
        p_be=p_be, lbl_entry=t["entry"], lbl_stop=t["stop"], lbl_be=t["be"], lbl_target=t["tp"],
    )
    doc.candles(p, c)
    doc.struct_line(p, 7, bos + 0.5, c[7][1], "BOS", color=GREEN, above=True)
    doc.struct_line(p, 11, ch + 0.5, c[11][2], t["ch"], color=RED, above=False)
    doc.callout(p.cx(21.5), p.py(96.0), p.cx(23.0), p.py(p_entry), t["sell"], stroke=RED, fill="#fff7f7", font_size=10.5, dot=True)

    doc.baseline(36, 1404, 574)
    doc.footer_box(36, 1404, 594, t["foot"], tone="red")
    return doc.to_svg()


# ============================================================================
# 3. f07_sniper (1440x660) — Sniper Entry with 4-bar isolated swings EVERYWHERE
# ============================================================================
F07_TEXT = {
    "pt-br": {
        "title": "Sniper Entry: CHoCH + BOS no M1 a Favor do M15",
        "sub": "A entrada mais filtrada a favor do M15 — exige pullback isolado (≥ 4 velas) + BOS confirmando a virada antes de vender o OB do BOS",
        "poi": "POI · OB de venda do M15",
        "ch_ob": "OB do CHoCH (reentrada)",
        "ch": "① CHoCH",
        "bos2": "② BOS",
        "sell": "③ Venda no OB do BOS",
        "entry": "Entrada",
        "stop": "Stop -1R (M1)",
        "be": "+1,5R → BE",
        "tp": "Alvo +3R",
        "foot": "Após CHoCH + pullback isolado + BOS confirmando a virada no M1, a ordem vai no OB do BOS (e o OB do CHoCH acima fica como reentrada).",
    },
    "en-us": {
        "title": "Sniper Entry: M1 CHoCH + BOS Aligned With M15",
        "sub": "The highest-confirmation with-trend entry — waits for an isolated pullback (≥ 4 bars) + BOS before selling the BOS OB",
        "poi": "M15 Supply OB (POI)",
        "ch_ob": "CHoCH OB (re-entry backup)",
        "ch": "① CHoCH",
        "bos2": "② BOS",
        "sell": "③ Short at BOS OB",
        "entry": "Entry",
        "stop": "Stop -1R (M1)",
        "be": "+1.5R → BE",
        "tp": "Target +3R",
        "foot": "After M1 CHoCH + isolated pullback + confirming BOS, place your limit order at the BOS OB (keeping the CHoCH OB above as backup).",
    },
    "es-latam": {
        "title": "Sniper Entry: CHoCH + BOS en M1 a Favor del M15",
        "sub": "La entrada más filtrada a favor del M15 — espera retroceso aislado (≥ 4 velas) + BOS confirmando el giro para vender en el OB del BOS",
        "poi": "POI · OB de venta M15",
        "ch_ob": "OB del CHoCH (reentrada)",
        "ch": "① CHoCH",
        "bos2": "② BOS",
        "sell": "③ Venta en el OB del BOS",
        "entry": "Entrada",
        "stop": "Stop -1R (M1)",
        "be": "+1,5R → BE",
        "tp": "Objetivo +3R",
        "foot": "Tras CHoCH + retroceso aislado + BOS confirmando el giro en M1, la orden va en el OB del BOS (y el OB del CHoCH arriba queda como reentrada).",
    },
}


def build_f07(loc: str) -> str:
    t = F07_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])

    # 0..2: prior drop to low(2, 16) -> 3..6: rally to H(6, hi=64) -> 7..10: 4-bar bear PB to HL(10, lo=47)
    # -> 11..14: 4-bar BOS into POI peaking at HH(14, hi=85 = CHoCH OB)
    # -> 15..18: 4-bar drop breaking HL(47) -> ① CHoCH! Low1 at 18 (lo=39)
    # -> 19..22: 4-bar ISOLATED bull PB to LH(22, hi=60 = BOS OB: 54..60!)
    # -> 23..26: 4-bar drop breaking Low1(39) -> ② BOS! Low2 at 26 (lo=29)
    # -> 27..29: 3-bar pullback tapping bottom of BOS OB (54) at idx 29!
    # -> 30..34: 5-bar dump delivering +1.5R BE and +3R!
    b = SeriesBuilder(88.0)
    b.leg(18.0, 3, end_lo=16.0)              # 0..2
    b.leg(62.0, 4, end_hi=64.0)              # 3..6 -> H at 6 = 64.0
    b.leg(49.0, 4, end_lo=47.0)              # 7..10 -> 4 bear PB -> HL at 10 = 47.0
    b.leg(83.0, 4, end_hi=85.5)              # 11..14 -> BOS above 64, HH at 14 (CHoCH OB)
    b.leg(41.0, 4, end_lo=39.0)              # 15..18 -> ① CHoCH (< 47.0), Low1 at 18 = 39.0
    b.leg(58.5, 4, end_hi=60.5)              # 19..22 -> 4 bull PB -> isolated LH at 22 = 60.5 (BOS OB: ~53.5..60.5!)
    b.leg(31.0, 4, end_lo=29.0)              # 23..26 -> ② BOS (< 39.0), Low2 at 26 = 29.0
    b.leg(53.0, 3, end_hi=55.5)              # 27..29 -> retest taps BOS OB bottom (~54)!
    b.leg(15.0, 5, end_lo=13.0)              # 30..34 -> delivers +1.5R BE and +3R!
    c = b.build()
    bos1 = next(i for i in range(11, 15) if c[i][3] > c[6][1])
    ch = next(i for i in range(15, 19) if c[i][3] < c[10][2])
    bos2 = next(i for i in range(23, 27) if c[i][3] < c[18][2])
    validate_swings(c, [(2, "L"), (6, "H"), (10, "L"), (14, "H"), (18, "L"), (22, "H"), (26, "L")], name="f07", min_gap=4, min_opp_candles=4)
    validate_break(c, 6, bos1, "bull", name="f07", label="BOS1")
    validate_break(c, 10, ch, "bear", name="f07", label="CHoCH")
    validate_break(c, 18, bos2, "bear", name="f07", label="BOS2")

    p = Panel(44, 128, 1270, 548, len(c), 8, 98, pad_left=14, pad_right=14)
    doc.grid(p)
    doc.zone(p.x1, p.py(92), p.x2, p.py(75), fill="#c5beab", fill_opacity=0.25, stroke="#8a8474")
    doc.text(p.x1 + 10, p.py(89), t["poi"], color=INK, size=10.5, weight=800)
    # Dashed backup CHoCH OB
    doc.ob_box(p, 14, 34.0, c[14][0], c[14][1], dashed=True, fill_opacity=0.26, midline=False)
    doc.text(p.x2 - 8, p.py(c[14][1]) - 5, t["ch_ob"], color=MUTED, size=9.8, weight=800, anchor="end")
    # Active BOS OB (idx 22 -> 29.6)
    ob_bot, ob_top = c[22][0], c[22][1]
    doc.ob_box(p, 22, 29.6, ob_bot, ob_top)

    p_entry = ob_bot
    p_stop = ob_top + 2.5
    R = p_stop - p_entry
    p_be = p_entry - 1.5 * R
    p_tp = p_entry - 3.0 * R
    doc.rr_box(
        p, 29.0, 34.4, p_entry, p_stop, p_tp,
        p_be=p_be, lbl_entry=t["entry"], lbl_stop=t["stop"], lbl_be=t["be"], lbl_target=t["tp"],
    )
    doc.candles(p, c)
    doc.struct_line(p, 6, bos1 + 0.5, c[6][1], "BOS", color=GREEN, above=True)
    doc.struct_line(p, 10, ch + 0.5, c[10][2], t["ch"], color=RED, above=False)
    doc.struct_line(p, 18, bos2 + 0.5, c[18][2], t["bos2"], color=RED, above=False)
    doc.callout(p.cx(26.5), p.py(95.5), p.cx(29.0), p.py(p_entry), t["sell"], stroke=RED, fill="#fff7f7", font_size=10.5, dot=True)

    doc.baseline(36, 1404, 574)
    doc.footer_box(36, 1404, 594, t["foot"], tone="red")
    return doc.to_svg()


# ============================================================================
# 4. f08_confirmation (1440x660) — Confirmation Entry (Against M15, 4-bar PBs!)
# ============================================================================
F08_TEXT = {
    "pt-br": {
        "title": "Confirmation Entry: Contra o M15 Mirando 50% da Perna",
        "sub": "Contra a tendência do M15, exija CHoCH + pullback isolado (≥ 4 velas) + BOS no M1 e entre apenas na extremidade (OB do CHoCH)",
        "tgt_line": "Alvo · 50% da perna atual do M15",
        "poi": "POI de compra no M15 (extremo da perna)",
        "ch": "① CHoCH",
        "bos2": "② BOS",
        "ignore": "OB do BOS (ignorar contra M15)",
        "buy": "③ Compra limitada no OB do CHoCH",
        "entry": "Entrada",
        "stop": "Stop -1R (M1)",
        "be": "+1,5R → BE",
        "tp": "Alvo 50% (3R+)",
        "foot": "Operando contra o M15, ignore o OB do BOS e exija o retorno à extremidade (OB do CHoCH) mirando o 50% da perna atual do M15.",
    },
    "en-us": {
        "title": "Confirmation Entry: Counter-M15 Targeting 50% Equilibrium",
        "sub": "Against M15 bias, require M1 CHoCH + isolated pullback (≥ 4 bars) + BOS and execute only at the extreme CHoCH OB",
        "tgt_line": "Target · 50% of current M15 leg",
        "poi": "M15 Demand POI (extreme of leg)",
        "ch": "① CHoCH",
        "bos2": "② BOS",
        "ignore": "BOS OB (skip against M15)",
        "buy": "③ Limit buy at CHoCH OB",
        "entry": "Entry",
        "stop": "Stop -1R (M1)",
        "be": "+1.5R → BE",
        "tp": "50% Target (3R+)",
        "foot": "Counter-trend against M15: ignore the mid-leg BOS OB and demand the deep extreme (CHoCH OB) targeting M15 50% equilibrium.",
    },
    "es-latam": {
        "title": "Confirmation Entry: Contra el M15 Apuntando al 50%",
        "sub": "Contra el sesgo del M15, exige CHoCH + retroceso aislado (≥ 4 velas) + BOS en M1 y entra solo en el extremo (OB del CHoCH)",
        "tgt_line": "Objetivo · 50% de la pierna actual M15",
        "poi": "POI de compra M15 (extremo)",
        "ch": "① CHoCH",
        "bos2": "② BOS",
        "ignore": "OB del BOS (ignorar contra M15)",
        "buy": "③ Compra limitada en OB del CHoCH",
        "entry": "Entrada",
        "stop": "Stop -1R (M1)",
        "be": "+1,5R → BE",
        "tp": "Objetivo 50% (3R+)",
        "foot": "Contra el M15, ignora el OB del BOS y exige la extremidad (OB del CHoCH) apuntando al 50% de la pierna actual del M15.",
    },
}


def build_f08(loc: str) -> str:
    t = F08_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])

    # 0..2: drop to L(2, lo=28) -> 3..6: 4-bar bull PB to LH(6, hi=41) -> 7..10: 4-bar bearish BOS into M15 extreme (LL at 10, lo=15 = CHoCH OB!)
    # -> 11..14: 4-bar rally breaking LH(41) -> ① CHoCH! HH1 at 14 (hi=52)
    # -> 15..18: 4-bar ISOLATED bear PB to HL(18, lo=37 = BOS OB to IGNORE!)
    # -> 19..22: 4-bar rally breaking HH1(52) -> ② BOS! HH2 at 22 (hi=62)
    # -> 23..27: 5-bar deep sweep through BOS OB down to CHoCH OB top (~24) at idx 27!
    # -> 28..33: 6-bar rally hitting +1.5R BE and 50% M15 Target (66.0)!
    b = SeriesBuilder(90.0)
    b.leg(30.0, 3, end_lo=28.0)              # 0..2 -> L at 2 = 28.0
    b.leg(39.0, 4, end_hi=41.0)              # 3..6 -> 4 bull PB -> isolated LH at 6 = 41.0!
    b.leg(17.5, 4, end_lo=15.0)              # 7..10 -> BOS below 28 into M15 extreme (CHoCH OB at 10: 15..24.5)
    b.leg(50.0, 4, end_hi=52.0)              # 11..14 -> ① CHoCH (> 41.0), HH1 at 14 = 52.0
    b.leg(39.0, 4, end_lo=37.0)              # 15..18 -> 4 bear PB -> isolated HL at 18 = 37.0 (BOS OB to ignore!)
    b.leg(60.0, 4, end_hi=62.0)              # 19..22 -> ② BOS (> 52.0), HH2 at 22 = 62.0
    b.leg(26.0, 5, end_lo=23.5)              # 23..27 -> slices through BOS OB, taps CHoCH OB top (24.5) at idx 27!
    b.leg(67.0, 6, end_hi=69.5)              # 28..33 -> delivers +1.5R BE and 50% M15 target (66.0)!
    c = b.build()
    bos0 = next(i for i in range(7, 11) if c[i][3] < c[2][2])
    ch = next(i for i in range(11, 15) if c[i][3] > c[6][1])
    bos2 = next(i for i in range(19, 23) if c[i][3] > c[14][1])
    validate_swings(c, [(2, "L"), (6, "H"), (10, "L"), (14, "H"), (18, "L"), (22, "H"), (27, "L")], name="f08", min_gap=4, min_opp_candles=4)
    validate_break(c, 2, bos0, "bear", name="f08", label="BOS0")
    validate_break(c, 6, ch, "bull", name="f08", label="CHoCH")
    validate_break(c, 14, bos2, "bull", name="f08", label="BOS2")

    p = Panel(44, 128, 1264, 548, len(c), 4, 96, pad_left=14, pad_right=14)
    doc.grid(p)
    # M15 extreme POI band (8..26)
    doc.zone(p.x1, p.py(26.5), p.x2, p.py(8.0), fill="#c5beab", fill_opacity=0.25, stroke="#8a8474", midline=False)
    doc.text(p.x1 + 10, p.py(10.5), t["poi"], color=INK, size=10.2, weight=800)
    # Ignored BOS OB (dashed)
    doc.ob_box(p, 18, 25.0, c[18][2], c[18][0], dashed=True, fill_opacity=0.25, midline=False)
    doc.text(p.cx(21.5), p.py(31.5), t["ignore"], color=RED, size=9.8, weight=800, anchor="middle")
    # Active CHoCH OB (idx 10 -> 27.6)
    ob_bot, ob_top = c[10][2], c[10][0]
    doc.ob_box(p, 10, 27.6, ob_bot, ob_top)

    p_entry = ob_top
    p_stop = ob_bot - 2.5
    R = p_entry - p_stop
    p_be = p_entry + 1.5 * R
    p_tp = 66.0  # 50% M15 equilibrium (3R+)
    doc.hline(p.x1, p.cx(27.0), p.py(p_tp), color=RED, sw=1.45, dash="5,4")
    doc.text(p.cx(12.0), p.py(p_tp) - 7, t["tgt_line"], color=RED, size=10.5, weight=800, anchor="middle")
    doc.rr_box(
        p, 27.0, 33.4, p_entry, p_stop, p_tp,
        p_be=p_be, lbl_entry=t["entry"], lbl_stop=t["stop"], lbl_be=t["be"], lbl_target=t["tp"],
    )
    doc.candles(p, c)
    doc.struct_line(p, 2, bos0 + 0.5, c[2][2], "BOS", color=RED, above=False)
    doc.struct_line(p, 6, ch + 0.5, c[6][1], t["ch"], color=GREEN, above=True)
    doc.struct_line(p, 14, bos2 + 0.5, c[14][1], t["bos2"], color=GREEN, above=True)
    doc.dot(p.cx(27.0), p.py(p_entry), color=GREEN)
    doc.pill(p.cx(18.5), p.py(5.5), t["buy"], stroke=GREEN, fill="#edfbf3", font_size=10.5)

    doc.baseline(36, 1404, 574)
    doc.footer_box(36, 1404, 594, t["foot"], tone="blue")
    return doc.to_svg()


# ============================================================================
# 5. f09_ob_grande (1440x620) — Oversized OB MT 50% WITH Real Structure Context
# ============================================================================
F09_TEXT = {
    "pt-br": {
        "title": "OB Muito Grande: Refinamento no MT (50% da Vela)",
        "sub": "Quando a borda do OB deixa o stop caro demais (abaixo de 3R), posicione a entrada nos 50% da vela inteira (MT) após o CHoCH",
        "p1": "1. OB de Baixa Grande · Venda no MT (50%)",
        "p2": "2. OB de Alta Grande · Compra no MT (50%)",
        "mt": "MT · 50%",
        "stop": "Stop -1R",
        "tp": "Alvo ≥ +3R",
        "f1": "Entrar nos 50% da vela inteira (MT no Playbook 1) corta o stop estrutural pela metade e recupera ≥ 3R.",
        "f2": "Aceite perder alguns toques rasos na borda em troca de um stop curto e assimetria limpa.",
    },
    "en-us": {
        "title": "Oversized Order Block: Refining Entry at 50% MT (Full Candle)",
        "sub": "When the OB edge makes the stop too wide (< 3R), shift the limit order to the 50% midpoint of the full OB candle after the CHoCH",
        "p1": "1. Oversized Bearish OB · Short at MT (50%)",
        "p2": "2. Oversized Bullish OB · Long at MT (50%)",
        "mt": "MT · 50%",
        "stop": "Stop -1R",
        "tp": "Target ≥ +3R",
        "f1": "Entering at 50% MT (full operational candle in Playbook 1) cuts your structural stop in half and restores ≥ 3R.",
        "f2": "Accept missing occasional shallow edge taps in exchange for a tight stop and clean R:R.",
    },
    "es-latam": {
        "title": "OB Muy Grande: Refinamiento en el MT (50% de la Vela)",
        "sub": "Cuando el borde del OB encarece el stop (< 3R), mueve la orden límite al 50% de la vela completa (MT) tras el CHoCH",
        "p1": "1. OB Bajista Grande · Venta en MT (50%)",
        "p2": "2. OB Alcista Grande · Compra en MT (50%)",
        "mt": "MT · 50%",
        "stop": "Stop -1R",
        "tp": "Objetivo ≥ +3R",
        "f1": "Entrar en el 50% de la vela completa (MT en Playbook 1) acorta el stop estructural a la mitad y recupera ≥ 3R.",
        "f2": "Acepta perder algunos toques superficiales en el borde a cambio de un stop corto y limpio.",
    },
}


def build_f09(loc: str) -> str:
    t = F09_TEXT[loc]
    doc = SVGDoc(1440, 620, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1: H(2, 66) -> 4-bar PB HL(6, 51) -> 2-bar push + OVERSIZED green OB at idx 8 (o=59, c=82, hi=84.5 -> MT=70.5)
    # -> 4-bar drop breaking HL(51) = CHoCH to L(12, 41) -> 3-bar retest into MT 70.5 at idx 15 -> 4-bar dump to +3R (20)!
    b1 = SeriesBuilder(44.0)
    b1.leg(64.0, 3, end_hi=66.0)             # 0..2 -> H at 2
    b1.leg(53.0, 4, end_lo=51.0)             # 3..6 -> 4 bear PB -> HL at 6 = 51.0
    b1.bar(59.5, hi_pad=1.0, lo_pad=1.0)     # 7 -> bull
    b1.raw(59.5, 85.0, 58.0, 82.0)           # 8 -> OVERSIZED OB candle! Body 59.5..82.0 -> MT 50% = 70.75!
    b1.leg(43.0, 4, end_lo=41.0)             # 9..12 -> CHoCH body < 51.0!
    b1.leg(69.5, 3, end_hi=72.0)             # 13..15 -> Retest taps MT 50% (70.75)!
    b1.leg(18.0, 4, end_lo=15.5)             # 16..19 -> delivers ≥ +3R!
    c1 = b1.build()
    ch1 = next(i for i in range(9, 13) if c1[i][3] < c1[6][2])
    validate_swings(c1, [(2, "H"), (6, "L"), (8, "H"), (12, "L"), (15, "H")], name="f09_p1", min_gap=2, min_opp_candles=2, check_isolation=False)
    validate_swings(c1, [(2, "H"), (6, "L")], name="f09_p1_pb", min_gap=4, min_opp_candles=4)
    validate_break(c1, 6, ch1, "bear", name="f09_p1", label="CHoCH")

    p1 = Panel(36, 128, 616, 514, len(c1), 10, 96)
    doc.grid(p1)
    mt1 = (c1[8][2] + c1[8][1]) / 2.0
    doc.ob_box(p1, 8, 15.6, c1[8][2], c1[8][1])
    p_stop1 = c1[8][1] + 2.5
    R1 = p_stop1 - mt1
    doc.rr_box(p1, 15.0, 19.3, mt1, p_stop1, mt1 - 3.0 * R1, lbl_entry=t["mt"], lbl_stop=t["stop"], lbl_target=t["tp"])
    doc.candles(p1, c1)
    doc.struct_line(p1, 6, ch1 + 0.5, c1[6][2], "CHoCH", color=RED, above=False)
    doc.dot(p1.cx(15), p1.py(mt1), color=RED)

    # Panel 2: Mirror Bullish Oversized OB
    b2 = SeriesBuilder(56.0)
    b2.leg(36.0, 3, end_lo=34.0)             # 0..2 -> L at 2
    b2.leg(47.0, 4, end_hi=49.0)             # 3..6 -> 4 bull PB -> LH at 6 = 49.0
    b2.bar(40.5, hi_pad=1.0, lo_pad=1.0)     # 7 -> bear
    b2.raw(40.5, 42.0, 15.0, 18.0)           # 8 -> OVERSIZED bear OB! Body 18.0..40.5 -> MT 50% = 29.25!
    b2.leg(57.0, 4, end_hi=59.0)             # 9..12 -> CHoCH body > 49.0!
    b2.leg(30.5, 3, end_lo=28.0)             # 13..15 -> Retest taps MT 50% (29.25)!
    b2.leg(82.0, 4, end_hi=84.5)             # 16..19 -> delivers ≥ +3R!
    c2 = b2.build()
    ch2 = next(i for i in range(9, 13) if c2[i][3] > c2[6][1])
    validate_swings(c2, [(2, "L"), (6, "H")], name="f09_p2_pb", min_gap=4, min_opp_candles=4)
    validate_break(c2, 6, ch2, "bull", name="f09_p2", label="CHoCH")

    p2 = Panel(746, 128, 1324, 514, len(c2), 4, 90)
    doc.grid(p2)
    mt2 = (c2[8][2] + c2[8][1]) / 2.0
    doc.ob_box(p2, 8, 15.6, c2[8][2], c2[8][1])
    p_stop2 = c2[8][2] - 2.5
    R2 = mt2 - p_stop2
    doc.rr_box(p2, 15.0, 19.3, mt2, p_stop2, mt2 + 3.0 * R2, lbl_entry=t["mt"], lbl_stop=t["stop"], lbl_target=t["tp"])
    doc.candles(p2, c2)
    doc.struct_line(p2, 6, ch2 + 0.5, c2[6][1], "CHoCH", color=GREEN, above=True)
    doc.dot(p2.cx(15), p2.py(mt2), color=GREEN)

    doc.baseline(36, 696, 536)
    doc.baseline(746, 1404, 536)
    doc.footer_box(36, 696, 554, t["f1"], tone="red")
    doc.footer_box(746, 1404, 554, t["f2"], tone="green")
    return doc.to_svg()


# ============================================================================
# 6. f10_gestao (1440x620) — 3R Filter with Realistic Multi-Candle Structure
# ============================================================================
F10_TEXT = {
    "pt-br": {
        "title": "Filtro de Risco/Retorno no Playbook OB: Mínimo 3R",
        "sub": "O modelo OB trabalha com stops curtos e alvos longos — sem espaço para 3R até o alvo técnico, fique fora",
        "p1": "1. Aprovado · Espaço para ≥ 3R até o alvo",
        "p2": "2. Descartado · Apenas 2R até o obstáculo",
        "ok": "✓ Aprovado (≥ 3R · BE em +1,5R)",
        "no": "✗ Descartado (< 3R → pule)",
        "entry": "Entrada",
        "stop": "Stop -1R",
        "be": "+1,5R → BE",
        "tp3": "Alvo +3R",
        "tp2": "Alvo +2R",
        "f1": "Com ≥ 3R, acertar 1 de cada 3 trades já deixa a conta positiva — proteja no zero em +1,5R.",
        "f2": "Com apenas 2R livres até o obstáculo técnico, a margem matemática do modelo OB aperta demais: pule.",
    },
    "en-us": {
        "title": "Risk/Reward Filter in Playbook 1: Minimum 3R",
        "sub": "The OB model pairs tight stops with wide targets — if room to the technical target is below 3R, skip it",
        "p1": "1. Approved · Clear Room for ≥ 3R Target",
        "p2": "2. Skipped · Only 2R Available Before Barrier",
        "ok": "✓ Approved (≥ 3R · BE at +1.5R)",
        "no": "✗ Skipped (< 3R → pass)",
        "entry": "Entry",
        "stop": "Stop -1R",
        "be": "+1.5R → BE",
        "tp3": "Target +3R",
        "tp2": "Target +2R",
        "f1": "At ≥ 3R, winning just 1 out of 3 trades keeps you profitable — lock breakeven at +1.5R.",
        "f2": "With only 2R before an opposing level, the OB model's expectancy compresses too much: wait for a clean setup.",
    },
    "es-latam": {
        "title": "Filtro Riesgo/Beneficio en Playbook OB: Mínimo 3R",
        "sub": "El modelo OB usa stops cortos y objetivos largos — sin espacio para 3R hasta el objetivo técnico, queda fuera",
        "p1": "1. Aprobado · Espacio para ≥ 3R al objetivo",
        "p2": "2. Descartado · Solo 2R hasta el obstáculo",
        "ok": "✓ Aprobado (≥ 3R · BE en +1,5R)",
        "no": "✗ Descartado (< 3R → saltar)",
        "entry": "Entrada",
        "stop": "Stop -1R",
        "be": "+1,5R → BE",
        "tp3": "Objetivo +3R",
        "tp2": "Objetivo +2R",
        "f1": "Con ≥ 3R, acertar 1 de cada 3 trades ya mantiene la cuenta positiva — protege en BE a +1,5R.",
        "f2": "Con solo 2R hasta la barrera técnica, la esperanza matemática del modelo OB se estrecha demasiado: espera.",
    },
}


def build_f10(loc: str) -> str:
    t = F10_TEXT[loc]
    doc = SVGDoc(1440, 620, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # Panel 1: Realistic 18-bar setup (L->4-bar LH->CHoCH->3-bar retest to OB at 30->6-bar rally to 81)
    # Entry=30, Stop=13 (R=17), BE=55.5 (+1.5R), Target=81 (+3R)
    b1 = SeriesBuilder(48.0)
    b1.leg(24.0, 2, end_lo=22.0)             # 0..1 -> L
    b1.leg(38.0, 4, end_hi=40.0)             # 2..5 -> 4 bull PB -> LH at 5 = 40.0
    b1.leg(18.0, 2, end_lo=16.0)             # 6..7 -> OB at 7 (16..30)
    b1.leg(47.0, 3, end_hi=49.0)             # 8..10 -> CHoCH > 40!
    b1.leg(31.5, 3, end_lo=29.5)             # 11..13 -> retest taps OB top (30.0)!
    b1.leg(81.5, 6, end_hi=84.0)             # 14..19 -> smooth delivery through +1.5R BE to +3R!
    c1 = b1.build()
    ch1 = next(i for i in range(8, 11) if c1[i][3] > c1[5][1])
    validate_swings(c1, [(1, "L"), (5, "H")], name="f10_p1", min_gap=4, min_opp_candles=4)
    validate_break(c1, 5, ch1, "bull", name="f10_p1", label="CHoCH")

    p1 = Panel(36, 148, 614, 514, len(c1), 8, 92)
    doc.grid(p1)
    doc.pill(160, 126, t["ok"], stroke=GREEN, fill="#edfbf3", font_size=10.5)
    doc.ob_box(p1, 7, 13.5, 16.0, 30.0)
    doc.rr_box(p1, 13.0, 19.3, 30.0, 13.0, 81.0, p_be=55.5, lbl_entry=t["entry"], lbl_stop=t["stop"], lbl_be=t["be"], lbl_target=t["tp3"])
    doc.candles(p1, c1)
    doc.struct_line(p1, 5, ch1 + 0.5, c1[5][1], "CHoCH", color=GREEN, above=True)
    doc.dot(p1.cx(13), p1.py(30.0), color=GREEN)

    # Panel 2: Wider stop / nearer target -> only 2R (Entry=36, Stop=14, R=22, Target=80 = +2R!)
    b2 = SeriesBuilder(50.0)
    b2.leg(26.0, 2, end_lo=24.0)             # 0..1
    b2.leg(42.0, 4, end_hi=44.0)             # 2..5 -> 4 bull PB -> LH at 5
    b2.leg(19.0, 2, end_lo=17.0)             # 6..7 -> wider OB (17..36)
    b2.leg(51.0, 3, end_hi=53.0)             # 8..10 -> CHoCH > 44
    b2.leg(37.5, 3, end_lo=35.5)             # 11..13 -> retest taps 36.0
    b2.leg(80.0, 6, end_hi=82.5)             # 14..19 -> hits +2R ceiling
    c2 = b2.build()
    ch2 = next(i for i in range(8, 11) if c2[i][3] > c2[5][1])
    validate_swings(c2, [(1, "L"), (5, "H")], name="f10_p2", min_gap=4, min_opp_candles=4)
    validate_break(c2, 5, ch2, "bull", name="f10_p2", label="CHoCH")

    p2 = Panel(746, 148, 1324, 514, len(c2), 8, 92)
    doc.grid(p2)
    doc.pill(862, 126, t["no"], stroke=RED, fill="#fff7f7", font_size=10.5)
    doc.ob_box(p2, 7, 13.5, 17.0, 36.0)
    doc.rr_box(p2, 13.0, 19.3, 36.0, 14.0, 80.0, lbl_entry=t["entry"], lbl_stop=t["stop"], lbl_target=t["tp2"])
    doc.candles(p2, c2)
    doc.struct_line(p2, 5, ch2 + 0.5, c2[5][1], "CHoCH", color=GREEN, above=True)
    doc.dot(p2.cx(13), p2.py(36.0), color=RED)

    doc.baseline(36, 696, 536)
    doc.baseline(746, 1404, 536)
    doc.footer_box(36, 696, 554, t["f1"], tone="green")
    doc.footer_box(746, 1404, 554, t["f2"], tone="red")
    return doc.to_svg()


# ============================================================================
# 7. f11_reentrada (1440x660) — Re-entry After Sniper Stop (4-bar isolated PBs!)
# ============================================================================
F11_TEXT = {
    "pt-br": {
        "title": "Reentrada no OB do CHoCH Após Stop na Sniper",
        "sub": "Enquanto o topo protegido do CHoCH permanece intacto, um stop na Sniper (-1R) abre espaço para +3R na extremidade",
        "ch_ob": "OB do CHoCH (extremidade protegida)",
        "s1": "① Sniper no OB do BOS (-1R)",
        "s2": "② Reentrada no OB do CHoCH (+3R)",
        "entry": "Entrada",
        "stop": "Stop -1R (M1)",
        "be": "+1,5R → BE",
        "tp": "Alvo +3R",
        "foot": "Mesmo com -1R na Sniper, a reentrada na extremidade intacta (+3R) fecha o cenário em +2R líquidos.",
    },
    "en-us": {
        "title": "Re-Entry at the CHoCH OB After a Sniper Stop-Out",
        "sub": "While the protected CHoCH extreme remains intact, a -1R Sniper stop sets up a +3R re-entry at the extreme OB",
        "ch_ob": "CHoCH OB (protected extreme)",
        "s1": "① Sniper at BOS OB (-1R)",
        "s2": "② Re-entry at CHoCH OB (+3R)",
        "entry": "Entry",
        "stop": "Stop -1R (M1)",
        "be": "+1.5R → BE",
        "tp": "Target +3R",
        "foot": "Even after taking -1R on the Sniper entry, re-entering at the intact CHoCH extreme (+3R) nets +2R overall.",
    },
    "es-latam": {
        "title": "Reentrada en el OB del CHoCH Tras Stop en Sniper",
        "sub": "Mientras el máximo protegido del CHoCH siga intacto, un stop en Sniper (-1R) habilita +3R en la extremidad",
        "ch_ob": "OB del CHoCH (extremo protegido)",
        "s1": "① Sniper en OB del BOS (-1R)",
        "s2": "② Reentrada en OB del CHoCH (+3R)",
        "entry": "Entrada",
        "stop": "Stop -1R (M1)",
        "be": "+1,5R → BE",
        "tp": "Objetivo +3R",
        "foot": "Incluso tras -1R en la Sniper, la reentrada en la extremidad intacta (+3R) cierra la secuencia con +2R netos.",
    },
}


def build_f11(loc: str) -> str:
    t = F11_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])

    # 0..2: rise to H(2, 60) -> 3..6: 4-bar bear PB to HL(6, 47) -> 7..10: 4-bar BOS to HH(10, 86 = CHoCH OB 78..86)
    # -> 11..14: 4-bar drop breaking HL(47) -> CHoCH! Low1 at 14 (lo=39)
    # -> 15..18: 4-bar ISOLATED bull PB to LH(18, hi=56 = Sniper BOS OB 50..56!)
    # -> 19..22: 4-bar drop breaking Low1(39) -> BOS! Low2 at 22 (lo=31)
    # -> 23..28: 6-bar rally blows straight through Sniper OB (stopping ① at -1R!) up to CHoCH OB bottom (78) at idx 28!
    # -> 29..34: 6-bar dump delivering +1.5R BE and +3R target!
    b = SeriesBuilder(22.0)
    b.leg(58.0, 3, end_hi=60.0)              # 0..2 -> H at 2 = 60.0
    b.leg(49.0, 4, end_lo=47.0)              # 3..6 -> 4 bear PB -> HL at 6 = 47.0
    b.leg(84.0, 4, end_hi=86.5)              # 7..10 -> BOS > 60, HH at 10 = 86.5 (CHoCH OB ~78..86.5)
    b.leg(41.0, 4, end_lo=39.0)              # 11..14 -> CHoCH (< 47.0), Low1 at 14 = 39.0
    b.leg(54.5, 4, end_hi=56.5)              # 15..18 -> 4 bull PB -> isolated LH at 18 = 56.5 (BOS OB ~50..56.5)
    b.leg(33.0, 4, end_lo=31.0)              # 19..22 -> BOS (< 39.0), Low2 at 22 = 31.0
    b.leg(77.5, 6, end_hi=80.5)              # 23..28 -> sweeps Sniper OB (-1R!), taps CHoCH OB (78..86.5) at idx 28!
    b.leg(18.0, 6, end_lo=15.0)              # 29..34 -> delivers +1.5R BE and +3R!
    c = b.build()
    bos1 = next(i for i in range(7, 11) if c[i][3] > c[2][1])
    ch = next(i for i in range(11, 15) if c[i][3] < c[6][2])
    bos2 = next(i for i in range(19, 23) if c[i][3] < c[14][2])
    validate_swings(c, [(2, "H"), (6, "L"), (10, "H"), (14, "L"), (18, "H"), (22, "L"), (28, "H")], name="f11", min_gap=4, min_opp_candles=4)
    validate_break(c, 2, bos1, "bull", name="f11", label="BOS1")
    validate_break(c, 6, ch, "bear", name="f11", label="CHoCH")
    validate_break(c, 14, bos2, "bear", name="f11", label="BOS2")

    p = Panel(44, 128, 1270, 548, len(c), 10, 98, pad_left=14, pad_right=14)
    doc.grid(p)
    # Protected CHoCH OB (idx 10 -> 28.6)
    ob_bot, ob_top = c[10][0], c[10][1]
    doc.ob_box(p, 10, 28.6, ob_bot, ob_top)
    doc.text(p.cx(15.5), p.py(ob_top) - 7, t["ch_ob"], color=INK, size=10.5, weight=800, anchor="middle")
    # Stopped Sniper BOS OB (idx 18 -> 25.5)
    doc.ob_box(p, 18, 25.5, c[18][0], c[18][1], dashed=True, fill_opacity=0.25, midline=False)

    p_entry = ob_bot
    p_stop = ob_top + 2.5
    R = p_stop - p_entry
    p_be = p_entry - 1.5 * R
    p_tp = p_entry - 3.0 * R
    doc.rr_box(
        p, 28.0, 34.4, p_entry, p_stop, p_tp,
        p_be=p_be, lbl_entry=t["entry"], lbl_stop=t["stop"], lbl_be=t["be"], lbl_target=t["tp"],
    )
    doc.candles(p, c)
    doc.struct_line(p, 2, bos1 + 0.5, c[2][1], "BOS", color=GREEN, above=True)
    doc.struct_line(p, 6, ch + 0.5, c[6][2], "CHoCH", color=RED, above=False)
    doc.struct_line(p, 14, bos2 + 0.5, c[14][2], "BOS", color=RED, above=False)
    doc.callout(p.cx(21.5), p.py(18.0), p.cx(25.2), p.py(c[18][1]), t["s1"], stroke=RED, fill="#fff7f7", font_size=10.2)
    doc.callout(p.cx(26.0), p.py(95.5), p.cx(28.0), p.py(p_entry), t["s2"], stroke=GREEN, fill="#edfbf3", font_size=10.5, dot=True)

    doc.baseline(36, 1404, 574)
    doc.footer_box(36, 1404, 594, t["foot"], tone="green")
    return doc.to_svg()


# ============================================================================
# 8. g14_ob_negativos (1440x760) — 4 Classic Vetoes (4-bar isolated PBs!)
# ============================================================================
G14_TEXT = {
    "pt-br": {
        "title": "Os 4 Vetos Clássicos do Playbook OB",
        "sub": "O que parece setup bonito na tela, mas quebra as regras estruturais ou de gestão — evite os quatro",
        "p1": "1. Quebra interna ≠ CHoCH de swing",
        "p2": "2. Pullback independente × vela compartilhada",
        "p3": "3. Alvo atingido antes da execução",
        "p4": "4. BOS já fechou além do alvo",
        "v1": "✗ Veto estrutural",
        "v3": "✗ Cancele a ordem!",
        "v4": "✗ Nem envie ordem!",
        "ch_real": "CHoCH real (swing LH · 4 velas)",
        "int_brk": "quebra interna (não vale)",
        "bos_ok": "BOS válido",
        "bos_ok_sub": "pullback isolado (4 velas)",
        "bos_bad": "BOS inválido",
        "bos_bad_sub": "vela compartilhada",
        "tgt": "Alvo técnico",
        "foot": "Disciplina de descarte: eliminar essas 4 armadilhas corta grande parte dos stops evitáveis no M1.",
    },
    "en-us": {
        "title": "The 4 Classic Playbook 1 Vetoes",
        "sub": "Setups that look tempting on the chart but break structure or management rules — skip all four",
        "p1": "1. Internal Break ≠ Real Swing CHoCH",
        "p2": "2. Independent Pullback vs. Shared Candle",
        "p3": "3. Target Hit Before Limit Fill",
        "p4": "4. BOS Bar Already Closed Past Target",
        "v1": "✗ Structural veto",
        "v3": "✗ Cancel the order!",
        "v4": "✗ Don't even place it!",
        "ch_real": "Real CHoCH (4-bar LH swing)",
        "int_brk": "internal break (invalid)",
        "bos_ok": "Valid BOS",
        "bos_ok_sub": "isolated pullback (4 bars)",
        "bos_bad": "Invalid BOS",
        "bos_bad_sub": "shared candle",
        "tgt": "Technical target",
        "foot": "Filtering discipline: cutting out these 4 traps eliminates most avoidable M1 stop-outs.",
    },
    "es-latam": {
        "title": "Los 4 Vetos Clásicos del Playbook OB",
        "sub": "Lo que parece setup atractivo, pero rompe reglas estructurales o de gestión — evita los cuatro",
        "p1": "1. Ruptura interna ≠ CHoCH de swing",
        "p2": "2. Retroceso independiente × vela compartida",
        "p3": "3. Objetivo alcanzado antes de la entrada",
        "p4": "4. BOS ya cerró más allá del objetivo",
        "v1": "✗ Veto estructural",
        "v3": "✗ ¡Cancela la orden!",
        "v4": "✗ ¡Ni envíes orden!",
        "ch_real": "CHoCH real (swing LH · 4 velas)",
        "int_brk": "ruptura interna (no vale)",
        "bos_ok": "BOS válido",
        "bos_ok_sub": "retroceso aislado (4 velas)",
        "bos_bad": "BOS inválido",
        "bos_bad_sub": "vela compartida",
        "tgt": "Objetivo técnico",
        "foot": "Disciplina de descarte: eliminar estas 4 trampas corta gran parte de los stops evitables en M1.",
    },
}


def build_g14(loc: str) -> str:
    t = G14_TEXT[loc]
    doc = SVGDoc(1440, 760, t["title"], t["sub"])

    # ---- Panel 1 (Top Left): Internal break vs Real Swing CHoCH (4-bar LH!) ----
    doc.panel_header(36, 102, t["p1"])
    doc.pill(612, 96, t["v1"], stroke=RED, fill="#fff7f7", font_size=10.5, min_w=160)
    b1 = SeriesBuilder(88.0)
    b1.leg(62.0, 2, end_lo=60.0)             # 0..1 -> L at 1 = 60.0
    b1.leg(77.0, 4, end_hi=79.5)             # 2..5 -> 4 bull PB -> REAL isolated LH at 5 = 79.5!
    b1.leg(47.0, 2, end_lo=45.0)             # 6..7 -> drop
    b1.bar(53.0, hi=55.0, lo_pad=1.0)        # 8 -> tiny 1-bar internal pause (hi=55.0 — NOT a swing!)
    b1.leg(18.0, 3, end_lo=15.5)             # 9..11 -> LL at 11 = 15.5
    b1.leg(59.0, 3, end_hi=61.0)             # 12..14 -> breaks 55.0 internal pause (trap!)
    b1.bar(52.0, hi_pad=1.0, lo_pad=1.5)     # 15 -> small dip
    b1.leg(85.0, 2, end_hi=87.5)             # 16..17 -> REAL CHoCH closing > 79.5!
    c1 = b1.build()
    validate_swings(c1, [(1, "L"), (5, "H")], name="g14_p1", min_gap=4, min_opp_candles=4)
    validate_break(c1, 5, 17, "bull", name="g14_p1", label="CHoCH_real")

    p1 = Panel(36, 128, 696, 354, len(c1), 8, 96)
    doc.grid(p1, n_lines=4)
    doc.candles(p1, c1)
    doc.struct_line(p1, 5, 17.5, c1[5][1], t["ch_real"], color=PURPLE, above=True, label_x_frac=0.45)
    doc.struct_line(p1, 8, 15.5, c1[8][1], t["int_brk"], color=MUTED, above=True, label_x_frac=0.52)
    doc.baseline(36, 696, 366)

    # ---- Panel 2 (Top Right): Independent 4-bar pullback vs Shared Candle ----
    doc.panel_header(746, 102, t["p2"])
    doc.pill(1322, 96, t["v1"], stroke=RED, fill="#fff7f7", font_size=10.5, min_w=160)

    # Sub-left (Valid BOS with 4 isolated bear pullback bars!)
    b2a = SeriesBuilder(22.0)
    b2a.leg(74.0, 3, end_hi=76.5)            # 0..2 -> H at 2 = 76.5
    b2a.leg(44.0, 4, end_lo=41.5)            # 3..6 -> 4 ISOLATED bear PB bars -> HL at 6 = 41.5!
    b2a.leg(87.0, 3, end_hi=89.5)            # 7..9 -> BOS body close > 76.5!
    c2a = b2a.build()
    bos2a = next(i for i in range(7, 10) if c2a[i][3] > c2a[2][1])
    validate_swings(c2a, [(2, "H"), (6, "L")], name="g14_p2_valid", min_gap=4, min_opp_candles=4)
    validate_break(c2a, 2, bos2a, "bull", name="g14_p2_valid", label="BOS_valid")

    p2a = Panel(746, 128, 1110, 354, len(c2a), 14, 98, pad_left=16, pad_right=16)
    doc.grid(p2a, n_lines=4)
    # Green highlight around the 4 isolated pullback candles (bars 3..6)
    doc.add(f'<rect x="{p2a.cx(3) - 12:.1f}" y="{p2a.py(74):.1f}" width="{p2a.cx(6) - p2a.cx(3) + 24:.1f}" height="{p2a.py(36) - p2a.py(74):.1f}" rx="6" fill="#22c55e" fill-opacity="0.11" stroke="{GREEN}" stroke-width="1.1" stroke-dasharray="3,3" stroke-opacity="0.6"/>')
    doc.candles(p2a, c2a)
    doc.struct_line(p2a, 2, bos2a + 0.4, c2a[2][1], t["bos_ok"], color=GREEN, above=True)
    doc.text((p2a.cx(3) + p2a.cx(6)) / 2, p2a.py(30), t["bos_ok_sub"], color=GREEN, size=10, weight=800, anchor="middle")

    # Sub-right (Invalid BOS: 1 shared candle!)
    b2b = SeriesBuilder(22.0)
    b2b.leg(74.0, 3, end_hi=76.5)            # 0..2 -> H at 2
    b2b.bar(58.0, hi=73.0, lo=54.0)          # 3 -> SINGLE SHARED CANDLE!
    b2b.bar(86.0, hi=89.5, lo=57.0)          # 4 -> immediately breaks H!
    c2b = b2b.build()
    p2b = Panel(1136, 128, 1404, 354, len(c2b), 14, 98, pad_left=16, pad_right=16)
    doc.grid(p2b, n_lines=4)
    doc.add(f'<rect x="{p2b.cx(3) - 14:.1f}" y="{p2b.py(78):.1f}" width="28" height="{p2b.py(48) - p2b.py(78):.1f}" rx="5" fill="#ef4444" fill-opacity="0.14" stroke="{RED}" stroke-width="1.2" stroke-dasharray="3,3"/>')
    doc.candles(p2b, c2b)
    doc.struct_line(p2b, 2, 4.4, c2b[2][1], t["bos_bad"], color=RED, above=True)
    doc.text(p2b.cx(3), p2b.py(42), t["bos_bad_sub"], color=RED, size=10, weight=800, anchor="middle")
    doc.baseline(746, 1404, 366)

    # ---- Panel 3 (Bottom Left): Target hit BEFORE order filled (4-bar valid PB + BOS!) ----
    doc.panel_header(36, 408, t["p3"])
    doc.pill(612, 402, t["v3"], stroke=RED, fill="#fff7f7", font_size=10.5, min_w=160)
    b3 = SeriesBuilder(88.0)
    b3.leg(56.0, 3, end_lo=54.0)             # 0..2 -> L at 2 = 54.0
    b3.leg(73.0, 4, end_hi=75.0)             # 3..6 -> 4 bull PB -> isolated LH at 6 = 75.0 (OB: ~68..75)
    b3.leg(44.0, 3, end_lo=42.0)             # 7..9 -> BOS below 54.0 (still above Target=24!)
    b3.leg(23.5, 2, end_lo=21.0)             # 10..11 -> price HITS Technical Target (24.0) before returning!
    b3.leg(68.0, 4, end_hi=70.5)             # 12..15 -> returns late to OB -> MUST CANCEL!
    c3 = b3.build()
    bos3 = next(i for i in range(7, 10) if c3[i][3] < c3[2][2])
    validate_swings(c3, [(2, "L"), (6, "H")], name="g14_p3", min_gap=4, min_opp_candles=4)
    validate_break(c3, 2, bos3, "bear", name="g14_p3", label="BOS")

    p3 = Panel(36, 434, 696, 658, len(c3), 12, 96)
    doc.grid(p3, n_lines=4)
    doc.ob_box(p3, 6, 15.5, c3[6][0], c3[6][1], dashed=True, fill_opacity=0.28, midline=False)
    doc.candles(p3, c3)
    doc.struct_line(p3, 2, bos3 + 0.5, c3[2][2], "BOS", color=BLUE, above=False)
    doc.hline(p3.cx(9.5), p3.cx(15.5), p3.py(24.0), color=GREEN, sw=1.55, dash="")
    doc.text(p3.cx(15.3), p3.py(24.0) - 7, t["tgt"], color=GREEN, size=10, weight=800, anchor="end")
    doc.dot(p3.cx(11), p3.py(24.0), color=RED, r=4.8)
    doc.baseline(36, 696, 672)

    # ---- Panel 4 (Bottom Right): BOS candle ITSELF already closed past target (4-bar valid PB!) ----
    doc.panel_header(746, 408, t["p4"])
    doc.pill(1322, 402, t["v4"], stroke=RED, fill="#fff7f7", font_size=10.5, min_w=160)
    b4 = SeriesBuilder(88.0)
    b4.leg(56.0, 3, end_lo=54.0)             # 0..2 -> L at 2 = 54.0
    b4.leg(73.0, 4, end_hi=75.0)             # 3..6 -> 4 bull PB -> isolated LH at 6 = 75.0 (OB: ~68..75)
    b4.bar(63.0, hi_pad=1.0, lo_pad=1.0)     # 7 -> bear
    b4.raw(63.0, 64.5, 19.0, 21.5)           # 8 -> GIANT BOS candle closes ALREADY BELOW Target (28.0)!
    b4.leg(68.0, 5, end_hi=70.5)             # 9..13 -> bounces back to OB -> DO NOT EVEN PLACE ORDER!
    c4 = b4.build()
    validate_swings(c4, [(2, "L"), (6, "H")], name="g14_p4", min_gap=4, min_opp_candles=4)
    validate_break(c4, 2, 8, "bear", name="g14_p4", label="BOS")

    p4 = Panel(746, 434, 1404, 658, len(c4), 12, 96)
    doc.grid(p4, n_lines=4)
    doc.ob_box(p4, 6, 13.5, c4[6][0], c4[6][1], dashed=True, fill_opacity=0.28, midline=False)
    doc.candles(p4, c4)
    doc.struct_line(p4, 2, 8.8, c4[2][2], "BOS", color=BLUE, above=False)
    doc.hline(p4.cx(7.2), p4.cx(13.5), p4.py(28.0), color=GREEN, sw=1.55, dash="")
    doc.text(p4.cx(13.3), p4.py(28.0) - 7, t["tgt"], color=GREEN, size=10, weight=800, anchor="end")
    doc.dot(p4.cx(8), p4.py(21.5), color=RED, r=4.8)
    doc.baseline(746, 1404, 672)

    doc.footer_box(36, 1404, 694, t["foot"], tone="red")
    return doc.to_svg()


# ============================================================================
# 1b. f05b_mapa_m15_avancado (1440x660) — Advanced M15 POIs inside Premium/Discount:
#     Panel 1: Drop-Base-Drop (DBD) / Intermediary OB inside Premium (> 50%)
#     Panel 2: Rally-Base-Rally (RBR) / Intermediary OB inside Discount (< 50%)
# ============================================================================
F05B_TEXT = {
    "pt-br": {
        "title": "Mapa do M15 (Avançado): Bases (DBD / RBR) e OBs Intermediários no Premium/Discount",
        "sub": "Confluência opcional de precisão: o preço não precisa tocar o extremo 1.0 — qualquer base ou OB intacto no lado certo do 50% já serve de gatilho de atenção",
        "p1": "1. Venda no Premium · Base Drop-Base-Drop (DBD) / OB Intermediário",
        "p2": "2. Compra no Discount · Base Rally-Base-Rally (RBR) / OB Intermediário",
        "ext_ob": "OB extremo (1.0 · não tocado)",
        "dbd": "Base DBD / OB intermediário (Premium)",
        "rbr": "Base RBR / OB intermediário (Discount)",
        "zoom": "Reação no M15 → Zoom M1",
        "f1": "Na baixa, uma pausa de continuação (Drop-Base-Drop) dentro do Premium (> 50%) antecipa a reação sem precisar ir ao extremo 1.0.",
        "f2": "Na alta, uma base Rally-Base-Rally (ou OB anterior intacto) dentro do Discount (< 50%) oferece precisão extra para descer ao M1.",
    },
    "en-us": {
        "title": "The M15 Map (Advanced): Bases (DBD / RBR) & Intermediary OBs in Premium/Discount",
        "sub": "Optional precision confluence: price does not have to tag the 1.0 extreme — any intact base or mid-leg OB on the right side of 50% works",
        "p1": "1. Short in Premium · Drop-Base-Drop (DBD) / Intermediary OB",
        "p2": "2. Long in Discount · Rally-Base-Rally (RBR) / Intermediary OB",
        "ext_ob": "Extreme OB (1.0 · unreached)",
        "dbd": "DBD Base / Mid-leg OB (Premium)",
        "rbr": "RBR Base / Mid-leg OB (Discount)",
        "zoom": "M15 Reaction → Drop to M1",
        "f1": "In a downtrend, a mid-leg Drop-Base-Drop base inside Premium (> 50%) gives early precision without waiting for the 1.0 extreme.",
        "f2": "In an uptrend, a Rally-Base-Rally base (or intact prior OB) inside Discount (< 50%) adds precision when dropping to M1.",
    },
    "es-latam": {
        "title": "Mapa del M15 (Avanzado): Bases (DBD / RBR) y OBs Intermedios en Premium/Discount",
        "sub": "Confluencia opcional de precisión: el precio no tiene que llegar al extremo 1.0 — cualquier base u OB intacto del lado correcto del 50% sirve",
        "p1": "1. Venta en Premium · Base Drop-Base-Drop (DBD) / OB Intermedio",
        "p2": "2. Compra en Discount · Base Rally-Base-Rally (RBR) / OB Intermedio",
        "ext_ob": "OB extremo (1.0 · sin tocar)",
        "dbd": "Base DBD / OB intermedio (Premium)",
        "rbr": "Base RBR / OB intermedio (Discount)",
        "zoom": "Reacción M15 → Bajar a M1",
        "f1": "En tendencia bajista, una base Drop-Base-Drop dentro de Premium (> 50%) anticipa el giro sin necesidad de llegar al extremo 1.0.",
        "f2": "En tendencia alcista, una base Rally-Base-Rally (u OB previo intacto) dentro de Discount (< 50%) da precisión extra al bajar a M1.",
    },
}


def build_f05b(loc: str) -> str:
    t = F05B_TEXT[loc]
    doc = SVGDoc(1440, 660, t["title"], t["sub"])
    doc.panel_header(36, 98, t["p1"])
    doc.panel_header(746, 98, t["p2"])

    # ---- Panel 1 (Bearish M15 with Drop-Base-Drop inside Premium 0.62..0.705!) ----
    # 0..2: prior drop to L(2, 42) -> 3..6: 4-bar bull PB to LH(6, hi=88 = 1.0!)
    # -> 7..8: initial Drop to 65 -> 9..10: BASE (inside consolidation / green pause candle 62..69 = DBD Base inside Premium!)
    # -> 11..13: second Drop breaking L(42) = BOS down to LL(13, lo=12 = 0.0!)
    # -> 14..18: 5-bar retracement up into Premium (>50%), tapping DBD Base (62..69 = OTE ~0.68) at idx 18 -> NEVER reaches 1.0!
    # -> 19..22: 4-bar expansion straight down to 0.0!
    b1 = SeriesBuilder(84.0)
    b1.leg(44.0, 3, end_lo=42.0)             # 0..2 -> L at 2 = 42.0
    b1.leg(86.0, 4, end_hi=88.0)             # 3..6 -> 4 bull PB -> LH at 6 = 88.0 (Fib 1.0, Extreme OB ~79..88)
    b1.leg(66.0, 2, end_lo=64.0)             # 7..8 -> Drop 1
    b1.raw(66.0, 70.0, 62.5, 68.5)           # 9 -> BASE candle (Drop-Base-Drop inside Premium 0.62–0.79!)
    b1.raw(68.5, 69.5, 62.0, 63.5)           # 10 -> BASE bar 2 (tight consolidation)
    b1.leg(14.5, 4, end_lo=12.0)             # 11..14 -> Drop 2 -> BOS < 42.0 -> LL at 14 = 12.0 (Fib 0.0!)
    b1.leg(62.5, 4, end_hi=65.0)             # 15..18 -> retraces above 50% into Premium
    b1.raw(62.5, 67.5, 57.5, 59.0)           # 19 -> taps DBD Base (62..70) & rejects -> Drop to M1!
    b1.leg(14.5, 4, end_lo=12.5)             # 20..23 -> delivers to 0.0 SSL!
    c1 = b1.build()
    bos1 = next(i for i in range(11, 15) if c1[i][3] < c1[2][2])
    validate_swings(c1, [(2, "L"), (6, "H"), (14, "L"), (19, "H")], name="f05b_p1", min_gap=4, min_opp_candles=4)
    validate_break(c1, 2, bos1, "bear", name="f05b_p1", label="BOS_M15")

    p1 = Panel(36, 130, 660, 548, len(c1), 4, 98)
    doc.grid(p1)
    doc.fibo(p1, p1.cx(6) - 6, p1.cx(23) + 12, p_zero=12.0, p_one=88.0)
    # Extreme OB (dashed, unreached!)
    doc.ob_box(p1, 6, 23.2, 79.0, 88.0, dashed=True, fill_opacity=0.22, midline=False)
    doc.text(p1.cx(15.0), p1.py(83.5), t["ext_ob"], color=MUTED, size=9.6, weight=800, anchor="middle")
    # Intermediary DBD Base (solid orange/tan highlight!)
    doc.ob_box(p1, 9, 19.8, 62.0, 70.0, fill="#f59e0b", stroke=ORANGE, fill_opacity=0.24, midline=True)
    doc.text(p1.cx(14.5), p1.py(72.0), t["dbd"], color=ORANGE, size=9.8, weight=800, anchor="middle")
    # Orange dashed Zoom M1 box on bar 19
    doc.add(f'<rect x="{p1.cx(18.3):.1f}" y="{p1.py(70.5):.1f}" width="{p1.cx(19.7) - p1.cx(18.3):.1f}" height="{p1.py(55.0) - p1.py(70.5):.1f}" rx="5" fill="#f97316" fill-opacity="0.12" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="4,3"/>')
    doc.candles(p1, c1)
    doc.struct_line(p1, 2, bos1 + 0.5, c1[2][2], "BOS M15", color=RED, above=False)
    doc.callout(p1.cx(18.8), p1.py(95.0), p1.cx(19.0), p1.py(70.5), t["zoom"], stroke=ORANGE, fill="#fff7ed", font_size=9.8)

    # ---- Panel 2 (Bullish M15 with Rally-Base-Rally inside Discount < 50%!) ----
    # 0..2: rise to H(2, 58) -> 3..6: 4-bar bear PB to HL(6, lo=12 = 1.0!)
    # -> 7..8: Rally 1 to 34 -> 9..10: BASE (RBR inside Discount 30..38 = OTE ~0.68!)
    # -> 11..14: Rally 2 breaking H(58) = BOS up to HH(14, hi=88 = 0.0!)
    # -> 15..19: 5-bar pullback below 50% into green Discount, tapping RBR Base (30..38) at idx 19 -> NEVER reaches 1.0!
    # -> 20..23: 4-bar expansion straight to 0.0 BSL!
    b2 = SeriesBuilder(16.0)
    b2.leg(56.0, 3, end_hi=58.0)             # 0..2 -> H at 2 = 58.0
    b2.leg(14.0, 4, end_lo=12.0)             # 3..6 -> 4 bear PB -> HL at 6 = 12.0 (Fib 1.0, Extreme OB ~12..21)
    b2.leg(34.0, 2, end_hi=36.0)             # 7..8 -> Rally 1
    b2.raw(34.0, 37.5, 30.0, 31.5)           # 9 -> BASE candle (Rally-Base-Rally inside green Discount!)
    b2.raw(31.5, 38.0, 30.5, 36.5)           # 10 -> BASE bar 2
    b2.leg(85.5, 4, end_hi=88.0)             # 11..14 -> Rally 2 -> BOS > 58.0 -> HH at 14 = 88.0 (Fib 0.0!)
    b2.leg(37.5, 4, end_lo=35.0)             # 15..18 -> retraces below 50% into green Discount
    b2.raw(37.5, 42.5, 32.5, 41.0)           # 19 -> taps RBR Base (30..38) & bounces -> Drop to M1!
    b2.leg(85.5, 4, end_hi=87.5)             # 20..23 -> delivers to 0.0 BSL!
    c2 = b2.build()
    bos2 = next(i for i in range(11, 15) if c2[i][3] > c2[2][1])
    validate_swings(c2, [(2, "H"), (6, "L"), (14, "H"), (19, "L")], name="f05b_p2", min_gap=4, min_opp_candles=4)
    validate_break(c2, 2, bos2, "bull", name="f05b_p2", label="BOS_M15")

    p2 = Panel(746, 130, 1368, 548, len(c2), 4, 98)
    doc.grid(p2)
    doc.fibo(p2, p2.cx(6) - 6, p2.cx(23) + 12, p_zero=88.0, p_one=12.0)
    # Extreme OB (dashed, unreached!)
    doc.ob_box(p2, 6, 23.2, 12.0, 21.0, dashed=True, fill_opacity=0.22, midline=False)
    doc.text(p2.cx(15.0), p2.py(15.5), t["ext_ob"], color=MUTED, size=9.6, weight=800, anchor="middle")
    # Intermediary RBR Base (solid green/teal highlight!)
    doc.ob_box(p2, 9, 19.8, 30.0, 38.0, fill="#06b6d4", stroke=TEAL, fill_opacity=0.22, midline=True)
    doc.text(p2.cx(14.5), p2.py(26.5), t["rbr"], color=TEAL, size=9.8, weight=800, anchor="middle")
    # Orange dashed Zoom M1 box on bar 19
    doc.add(f'<rect x="{p2.cx(18.3):.1f}" y="{p2.py(44.5):.1f}" width="{p2.cx(19.7) - p2.cx(18.3):.1f}" height="{p2.py(29.5) - p2.py(44.5):.1f}" rx="5" fill="#f97316" fill-opacity="0.12" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="4,3"/>')
    doc.candles(p2, c2)
    doc.struct_line(p2, 2, bos2 + 0.5, c2[2][1], "BOS M15", color=GREEN, above=True)
    doc.callout(p2.cx(18.8), p2.py(7.0), p2.cx(19.0), p2.py(29.5), t["zoom"], stroke=ORANGE, fill="#fff7ed", font_size=9.8)

    doc.baseline(36, 696, 574)
    doc.baseline(746, 1404, 574)
    doc.footer_box(36, 696, 594, t["f1"], tone="amber")
    doc.footer_box(746, 1404, 594, t["f2"], tone="green")
    return doc.to_svg()


PB1_BUILDERS: dict[str, Callable[[str], str]] = {
    "f05_mapa_m15": build_f05,
    "f05b_mapa_m15_avancado": build_f05b,
    "f06_risk": build_f06,
    "f07_sniper": build_f07,
    "f08_confirmation": build_f08,
    "f09_ob_grande": build_f09,
    "f10_gestao": build_f10,
    "f11_reentrada": build_f11,
    "g14_ob_negativos": build_g14,
}
