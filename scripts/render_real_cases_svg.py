#!/usr/bin/env python3
"""Agency-grade SVG -> Headless Chrome renderer for all 23 real historical SMC/ICT charts
across 3 locales (pt-br, en-us, es-latam).

Visual guarantees:
  - Unified #fffdee canvas matching f05, g09, g29, g35, g36 (#37f09c bull, #1a1c26 bear, #000000 wicks)
  - Canonical red/green Fibonacci (0-0.5 red, 0.5-1.0 green + 0.62, 0.705, 0.79, 1) on every M15 PB1 + g32 chart
  - M15 BOS & CHoCH marked first, plus orange dashed Zoom M1 highlight box
  - Dedicated 136px right price rail with TradingView-style de-stacked colored price tags (zero clipped digits!)
  - True 2D obstacle-aware anti-collision LabelPlacer for every callout pill + leader lines (zero overlap on candles!)
  - Dark #1e293b baseline divider + tinted bottom synthesis strip
"""
from __future__ import annotations

import argparse
import html
import json
import math
import subprocess
from pathlib import Path
from typing import Any

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Palette (#kit-tradingview + unified schematic design system)
BG = "#fffdee"
INK = "#171a21"
MUTED = "#525866"
GRID = "#ece7d5"
SPINE = "#c8c2aa"
BULL_BODY = "#37f09c"
BEAR_BODY = "#1a1c26"
WICK = "#000000"
PROFIT = "#15803d"
PROFIT_DARK = "#14532d"
LOSS = "#c62828"
LOSS_BRIGHT = "#dc2626"
AMBER = "#b45309"
AMBER_LINE = "#d97706"
CYAN = "#00bcd4"
CYAN_DARK = "#0e7490"
PURPLE = "#6d28d9"
OB_EDGE = "#64748b"
ZOOM_ORANGE = "#c2410c"
DARK_RULE = "#1e293b"

# Localized strings
LOC = {
    "pt-br": {
        "subdir": "",
        "h4": "1. H4 · Viés Direcional e Alvo de Liquidez (DOL)",
        "m15_pb1": "1. M15 · Estrutura (BOS / CHoCH), Fibonacci 50% e Localização",
        "m15_pb2": "1. M15 · Contexto de Sessão, Aberturas e DOL Externo",
        "m15_g32": "2. M15 · Fibonacci Canônico (OTE) e FVG de Contexto",
        "m1_pb1": "2. M1 · Execução no Order Block e Gestão (+1,5R → BE · +3R)",
        "m1_pb2": "2. M1 · Execução no Gatilho e Gestão (+1R → BE · +2R)",
        "m1_chop": "2. M1 · FPFVG Serrilhado e Trava de Chop (Sem Trade)",
        "risk_lbl": "Risco",
        "trig_lbl": "Gatilho",
        "trav_lbl": "Travessias",
        "chop_lock": "Trava Chop · 2ª travessia",
        "m1_g32": "3. M1 · Virada (CHoCH) e Execução dentro do POI M15 (+3R)",
        "entry": "Entrada",
        "stop": "Stop",
        "target": "Alvo",
        "be": "BE",
        "dol": "DOL",
        "prem": "PREMIUM (venda)",
        "disc": "DISCOUNT (compra)",
        "prem_short": "PREMIUM",
        "disc_short": "DISCOUNT",
        "zoom": "Zoom M1 ↓",
        "poi_opt": "POI M15 (confluência)",
        "prior_bos": "BOS prévio",
        "choch": "CHoCH",
        "bos": "BOS",
        "m1_bos": "M1 BOS",
        "m15_bos": "M15 BOS",
        "m15_choch": "M15 CHoCH",
        "ob": "OB M1",
        "choch_ob": "CHoCH OB",
        "bos_ob": "BOS OB",
        "fpfvg": "FPFVG",
        "ifvg": "iFVG",
        "news_fvg": "FVG Notícia 08:30",
        "cont_fvg": "FVG Continuação",
        "bpr": "BPR (Sobreposição)",
        "breaker": "Breaker + FVG (Unicorn)",
        "sweep": "Sweep",
        "barrier": "Barreira 15m (<1R)",
        "safe_bar": "FVG 15m (>1R · ok)",
        "wait_bar": "Vela contra (esperar)",
        "wall_x": "Teto AM (X)",
        "wall_y": "Piso AM (Y)",
        "s1": "S1 Sniper",
        "r2": "R2 CHoCH OB",
        "badge": {
            "win3": "+3R GAIN",
            "win2": "+2R GAIN",
            "net2": "+2R LÍQ.",
            "be": "BREAKEVEN · 0R",
            "loss": "STOP · −1R",
            "cancel": "CANCELADA",
            "veto": "VETO · SKIP",
            "chop": "SEM TRADE · CHOP",
        },
        "g32_title": "Alinhamento Top-Down Real (CME NQ · ET) — H4 → M15 → M1",
        "g32_sub": "2023-06-12 · Viés H4 altista com DOL intacto (14,687.50) + OTE FVG no M15 + CHoCH M1 entregando +3R",
        "g32_foot": "Regra MTF: H4 define direção e alvo (BSL), M15 filtra a zona verde do Discount (OTE 0.62–0.79) e M1 executa com risco de 13.75 pts.",
        "pb1_meta": {
            "pb1_01_risk_short": ("WIN Caso 1 · Entrada de Risco (Venda em Prêmio M15)", "M15 baixista com BOS marcado → recuo ao Prêmio verde (Fib 0.551) → CHoCH M1 e limite no OB entregam +3R em 8 min."),
            "pb1_02_risk_long": ("WIN Caso 2 · Entrada de Risco (Compra em Desconto M15)", "M15 altista com BOS marcado → recuo ao Desconto verde (Fib 0.646) → CHoCH M1 e limite no OB entregam +3R em 7 min."),
            "pb1_03_risk_mt50": ("WIN Caso 3 · OB Grande Refinado no 50% MT (Desconto M15)", "Na borda o risco de 205 pts só dava 1.80R (<3R); refinando no 50% MT do OB (risco 105 pts), o espaço sobe para 4.48R e paga +3R."),
            "pb1_04_sniper_win": ("WIN Caso 4 · Entrada Sniper no BOS OB (Desconto M15)", "Sniper exige duas confirmações no M1 (CHoCH + BOS) dentro do Desconto M15; limite no BOS OB paga +3R com risco de 120 pts."),
            "pb1_05_sniper_reentry": ("WIN Caso 5 · Sniper (−1R) → Reentrada no CHoCH OB (+3R)", "Trade 1 (BOS OB) estopa (−1R), mas a origem M15 segue intacta; Plano B no CHoCH OB extremo entrega +3R (+2R líquido)."),
            "pb1_06_sniper_cancel": ("WIN Caso 6 · Entrada Sniper Cancelada (Alvo Antes do Fill)", "Após CHoCH + BOS no M1, o preço dispara direto ao alvo (+3R) às 10:22 sem tocar o BOS OB → cancelar a ordem imediatamente."),
            "pb1_07_confirm_win": ("WIN Caso 7 · Confirmação Contra-M15 no Extremo (Fib 0.133)", "Contra o M15 altista só no extremo terminal (< 21%) após CHoCH + BOS no M1, entrando no CHoCH OB com alvo dentro dos 50% M15."),
            "pb1_08_confirm_be": ("WIN Caso 8 · Confirmação Contra-M15 Protegida no BE (+1,5R)", "Entrada contra-M15 no topo extremo (Fib 0.078): atinge +1,5R (179,450) às 10:17, arma BE e sai no 0R antes do stop original às 10:19."),
            "pb1_09_risk_loss": ("WIN Caso 9 · Entrada de Risco Válida Estopada no Plano (−1R)", "Localização (Desconto 0.759), CHoCH M1 e stop abaixo do OB 100% no plano — em um modelo 3R, −1R é custo operacional normal."),
            "pb1_10_veto_skip": ("WIN Caso 10 · Veto de Localização (Compra em Prêmio M15)", "Mesmo após tocar um POI M15 e fazer CHoCH M1, o OB fica acima dos 50% (Prêmio · Fib 0.387): POI é confluência, nunca corrige localização."),
        },
        "pb2_meta": {
            "pb2_01_t1_long": ("NQ Caso 1 · Tipo 1 (iFVG) Compra NY AM · +2R", "Fechamento forte invertendo o FPFVG baixista acima de todas as aberturas (00:00/08:30/09:30), caminho limpo e PDH a 3.47R → +2R."),
            "pb2_02_t1_short": ("NQ Caso 2 · Tipo 1 (iFVG) Venda NY AM · +2R", "Sweep do topo de Londres + iFVG abaixo do FPFVG e da estrutura (09:58); FVG 15m contrário só começa em 1.04R (BE protege antes) → +2R."),
            "pb2_03_t2_long": ("NQ Caso 3 · Tipo 2 (Rejeição FPFVG) Compra NY AM · +2R", "Reteste respeitando o CE do FPFVG altista e fechamento comprador limpo acima das aberturas, com PDH intacto a 7.16R → +2R."),
            "pb2_04_t2_short": ("NQ Caso 4 · Tipo 2 (Rejeição FPFVG) Venda NY AM · +2R", "A vela das 09:38 fecha contra (esperar); às 09:39 o fechamento forte abaixo do FPFVG e da abertura 08:30 aciona a venda até +2R."),
            "pb2_05_cont_fvg": ("NQ Caso 5 · FVG de Continuação Pós-BOS (Compra NY AM)", "Após BOS de alta, o preço retesta o FVG de continuação respeitando o CE e fecha forte na direção rumo ao Pre-NY BSL (3.86R) → +2R."),
            "pb2_06_bpr": ("NQ Caso 6 · Reteste de BPR Confirmado (Compra NY AM)", "FVG baixista (10:15) invertido pelo impulso com FVG altista (10:18) forma BPR; toque preciso às 10:21 e engolfo às 10:22 entregam +2R."),
            "pb2_07_breaker": ("NQ Caso 7 · Breaker / Unicorn de Continuação (Venda NY AM)", "Sweep seguido de deslocamento deixando FVG sobreposto ao Breaker Block (Unicorn); reteste da interseção entrega +2R até o Pre-NY SSL."),
            "pb2_08_t1_loss": ("NQ Caso 8 · Tipo 1 (iFVG) Válido Estopado no Plano (−1R)", "Fechamento abaixo do FPFVG, das aberturas e da estrutura (09:27) com PDL a 3.09R; reversão rápida toma −1R limpo — zero revanche."),
            "pb2_09_pm_be": ("NQ Caso 9 · Tipo 2 na Sessão NY PM Protegido no BE (0R)", "Manhã vendedora → FPFVG da tarde (13:35), espera na vela contra (13:37) e rejeição forte (13:38): bate +1R (13:43) e protege no 0R."),
            "pb2_10_news": ("NQ Caso 10 · Pós-Notícia 08:30 (FVG do Payroll · NFP)", "FVG de impulso da notícia (08:30) → sweep do fundo 08:36 → fechamento forte invertendo o FVG das 08:39 entrega +2R em 10 min."),
            "pb2_11_veto_barrier": ("NQ Caso 11 · Veto Pré-1R: Barreira FVG 15m (< 1R)", "Rejeição do FPFVG às 09:33 entra diretamente dentro de um FVG 15m altista intacto (0.00R < 1R): filtro veta — e o trade hipotético estopou."),
            "pb2_12_chop": ("NQ Caso 12 · Semáforo Vermelho: Trava na 2ª Travessia do FPFVG", "FPFVG serrilhado com 5 travessias entre as paredes AM X e Y: na 2ª travessia (10:20 ET) o plano trava imediatamente — 0R é vitória."),
        },
    },
    "en-us": {
        "subdir": "en-us",
        "h4": "1. H4 · Directional Bias & Liquidity Draw (DOL)",
        "m15_pb1": "1. M15 · Structure (BOS / CHoCH), 50% Fibonacci & Location",
        "m15_pb2": "1. M15 · Session Context, Key Opens & External DOL",
        "m15_g32": "2. M15 · Canonical Fibonacci (OTE) & Context FVG",
        "m1_pb1": "2. M1 · Order Block Execution & Management (+1.5R → BE · +3R)",
        "m1_pb2": "2. M1 · Trigger Execution & Management (+1R → BE · +2R)",
        "m1_chop": "2. M1 · Whipsawed FPFVG & Chop Lockout (No Trade)",
        "risk_lbl": "Risk",
        "trig_lbl": "Trigger",
        "trav_lbl": "Traversals",
        "chop_lock": "Chop Lockout · 2nd traversal",
        "m1_g32": "3. M1 · Shift (CHoCH) & Execution Inside M15 POI (+3R)",
        "entry": "Entry",
        "stop": "Stop",
        "target": "Target",
        "be": "BE",
        "dol": "DOL",
        "prem": "PREMIUM (sell)",
        "disc": "DISCOUNT (buy)",
        "prem_short": "PREMIUM",
        "disc_short": "DISCOUNT",
        "zoom": "M1 Zoom ↓",
        "poi_opt": "M15 POI (bonus)",
        "prior_bos": "Prior BOS",
        "choch": "CHoCH",
        "bos": "BOS",
        "m1_bos": "M1 BOS",
        "m15_bos": "M15 BOS",
        "m15_choch": "M15 CHoCH",
        "ob": "M1 OB",
        "choch_ob": "CHoCH OB",
        "bos_ob": "BOS OB",
        "fpfvg": "FPFVG",
        "ifvg": "iFVG",
        "news_fvg": "08:30 News FVG",
        "cont_fvg": "Continuation FVG",
        "bpr": "BPR (Overlap)",
        "breaker": "Breaker + FVG (Unicorn)",
        "sweep": "Sweep",
        "barrier": "15m Barrier (<1R)",
        "safe_bar": "15m FVG (>1R · ok)",
        "wait_bar": "Opposing close (wait)",
        "wall_x": "AM High Wall (X)",
        "wall_y": "AM Low Wall (Y)",
        "s1": "S1 Sniper",
        "r2": "R2 CHoCH OB",
        "badge": {
            "win3": "+3R WIN",
            "win2": "+2R WIN",
            "net2": "+2R NET",
            "be": "BREAKEVEN · 0R",
            "loss": "STOP · −1R",
            "cancel": "CANCELED",
            "veto": "HARD VETO",
            "chop": "NO TRADE · CHOP",
        },
        "g32_title": "Real Top-Down Alignment (CME NQ · ET) — H4 → M15 → M1",
        "g32_sub": "2023-06-12 · Bullish H4 bias to untouched DOL (14,687.50) + M15 OTE FVG + M1 CHoCH delivering +3R",
        "g32_foot": "MTF rule: H4 defines bias and target (BSL), M15 filters the green Discount OTE zone (0.62–0.79), and M1 executes with 13.75 pts risk.",
        "pb1_meta": {
            "pb1_01_risk_short": ("WIN Case 1 · Risk Entry Short in M15 Premium", "Bearish M15 BOS marked → pullback into green Premium (Fib 0.551) → M1 CHoCH & OB limit deliver +3R in 8 min."),
            "pb1_02_risk_long": ("WIN Case 2 · Risk Entry Long in M15 Discount", "Bullish M15 BOS marked → pullback into green Discount (Fib 0.646) → M1 CHoCH & OB limit deliver +3R in 7 min."),
            "pb1_03_risk_mt50": ("WIN Case 3 · Oversized OB Refined to 50% MT (M15 Discount)", "At OB edge 205-pt risk only gave 1.80R (<3R); refining to 50% MT (105-pt risk) lifts room to 4.48R and pays +3R."),
            "pb1_04_sniper_win": ("WIN Case 4 · Sniper Entry on BOS OB (M15 Discount)", "Sniper requires two M1 breaks (CHoCH + BOS) inside M15 Discount; BOS OB limit delivers +3R on 120-pt risk."),
            "pb1_05_sniper_reentry": ("WIN Case 5 · Sniper (−1R) → Reserve CHoCH OB Re-Entry (+3R)", "Trade 1 (BOS OB) stops out (−1R), but M15 origin holds; Plan B at extreme CHoCH OB pays +3R (+2R net)."),
            "pb1_06_sniper_cancel": ("WIN Case 6 · Sniper Entry Canceled (Target Hit Before Fill)", "After M1 CHoCH + BOS, price surges straight to +3R at 10:22 without filling BOS OB → cancel limit immediately."),
            "pb1_07_confirm_win": ("WIN Case 7 · Counter-M15 Confirmation at Extreme (Fib 0.133)", "Counter-M15 only at terminal extreme (<21%) after M1 CHoCH + BOS, entering CHoCH OB with target inside M15 50% EQ."),
            "pb1_08_confirm_be": ("WIN Case 8 · Counter-M15 Confirmation Saved at BE (+1.5R)", "Counter-M15 short at extreme top (Fib 0.078): hits +1.5R (179,450) at 10:17, arms BE, and exits 0R before stop at 10:19."),
            "pb1_09_risk_loss": ("WIN Case 9 · Compliant Risk Entry Stopped Within Plan (−1R)", "Discount location (0.759), valid M1 CHoCH, and structural stop all on plan — in a 3R model, −1R is normal operating cost."),
            "pb1_10_veto_skip": ("WIN Case 10 · Location Hard Veto (Long in M15 Premium)", "Even after tapping an M15 POI and printing M1 CHoCH, the OB sits above 50% (Premium · Fib 0.387): POI never overrides location."),
        },
        "pb2_meta": {
            "pb2_01_t1_long": ("NQ Case 1 · NY AM Type 1 (iFVG) Long · +2R", "Strong close inverting bearish FPFVG above all opens (00:00/08:30/09:30), clear path and PDH at 3.47R → +2R."),
            "pb2_02_t1_short": ("NQ Case 2 · NY AM Type 1 (iFVG) Short · +2R", "London High sweep + iFVG below FPFVG & 09:58 structure; opposing 15m FVG sits at 1.04R (BE protects first) → +2R."),
            "pb2_03_t2_long": ("NQ Case 3 · NY AM Type 2 (FPFVG Rejection) Long · +2R", "Retest respects bullish FPFVG CE followed by clean close above opens with untouched PDH at 7.16R → +2R."),
            "pb2_04_t2_short": ("NQ Case 4 · NY AM Type 2 (FPFVG Rejection) Short · +2R", "09:38 closes opposing (wait); 09:39 closes firmly below FPFVG and 08:30 open, triggering clean short to +2R."),
            "pb2_05_cont_fvg": ("NQ Case 5 · Post-BOS Continuation FVG Long (NY AM)", "After bullish BOS, price retests continuation FVG respecting CE and closes strong toward Pre-NY BSL (3.86R) → +2R."),
            "pb2_06_bpr": ("NQ Case 6 · Confirmed BPR Retest Long (NY AM)", "Bearish FVG (10:15) inverted by impulse leaving bullish FVG (10:18) creates BPR; exact 10:21 tap & 10:22 engulfing pay +2R."),
            "pb2_07_breaker": ("NQ Case 7 · Continuation Breaker / Unicorn Short (NY AM)", "Sweep + displacement leaves FVG overlapping Breaker Block (Unicorn); clean retest delivers +2R toward Pre-NY SSL."),
            "pb2_08_t1_loss": ("NQ Case 8 · Compliant Type 1 (iFVG) Stopped (−1R)", "Close below FPFVG, opens, and 09:27 low with PDL at 3.09R; swift reversal hits clean −1R stop — zero revenge trading."),
            "pb2_09_pm_be": ("NQ Case 9 · NY PM Type 2 Rejection Saved at BE (0R)", "Bearish AM trend → PM FPFVG (13:35), wait on opposing bar (13:37), strong rejection (13:38): hits +1R (13:43) → 0R exit."),
            "pb2_10_news": ("NQ Case 10 · Post-News 08:30 Payroll (NFP) FVG · +2R", "08:30 NFP impulse FVG → sweep of 08:36 low → strong close inverting 08:39 FVG delivers +2R in 10 minutes."),
            "pb2_11_veto_barrier": ("NQ Case 11 · Pre-1R Veto: Opposing 15m FVG (< 1R)", "09:33 FPFVG short enters directly inside an unmitigated bullish 15m FVG (0.00R < 1R): mandatory skip — hypothetical stopped."),
            "pb2_12_chop": ("NQ Case 12 · Red-Light Session: 2nd FPFVG Traversal Lockout", "FPFVG whipsawed 5 times between AM walls X & Y: 2nd traversal (10:20 ET) locks out the morning — staying flat at 0R wins."),
        },
    },
    "es-latam": {
        "subdir": "es-latam",
        "h4": "1. H4 · Sesgo Direccional y Liquidez Objetivo (DOL)",
        "m15_pb1": "1. M15 · Estructura (BOS / CHoCH), Fibonacci 50% y Ubicación",
        "m15_pb2": "1. M15 · Contexto de Sesión, Aperturas y DOL Externo",
        "m15_g32": "2. M15 · Fibonacci Canónico (OTE) y FVG de Contexto",
        "m1_pb1": "2. M1 · Ejecución en Order Block y Gestión (+1,5R → BE · +3R)",
        "m1_pb2": "2. M1 · Ejecución en Gatillo y Gestión (+1R → BE · +2R)",
        "m1_chop": "2. M1 · FPFVG Serruchado y Bloqueo Chop (Sin Trade)",
        "risk_lbl": "Riesgo",
        "trig_lbl": "Gatillo",
        "trav_lbl": "Travesías",
        "chop_lock": "Bloqueo Chop · 2ª travesía",
        "m1_g32": "3. M1 · Cambio (CHoCH) y Ejecución dentro del POI M15 (+3R)",
        "entry": "Entrada",
        "stop": "Stop",
        "target": "Objetivo",
        "be": "BE",
        "dol": "DOL",
        "prem": "PREMIUM (venta)",
        "disc": "DISCOUNT (compra)",
        "prem_short": "PREMIUM",
        "disc_short": "DISCOUNT",
        "zoom": "Zoom M1 ↓",
        "poi_opt": "POI M15 (confluencia)",
        "prior_bos": "BOS previo",
        "choch": "CHoCH",
        "bos": "BOS",
        "m1_bos": "M1 BOS",
        "m15_bos": "M15 BOS",
        "m15_choch": "M15 CHoCH",
        "ob": "OB M1",
        "choch_ob": "CHoCH OB",
        "bos_ob": "BOS OB",
        "fpfvg": "FPFVG",
        "ifvg": "iFVG",
        "news_fvg": "FVG Noticia 08:30",
        "cont_fvg": "FVG Continuación",
        "bpr": "BPR (Superposición)",
        "breaker": "Breaker + FVG (Unicorn)",
        "sweep": "Sweep",
        "barrier": "Barrera 15m (<1R)",
        "safe_bar": "FVG 15m (>1R · ok)",
        "wait_bar": "Vela en contra (esperar)",
        "wall_x": "Techo AM (X)",
        "wall_y": "Piso AM (Y)",
        "s1": "S1 Sniper",
        "r2": "R2 CHoCH OB",
        "badge": {
            "win3": "+3R GANANCIA",
            "win2": "+2R GANANCIA",
            "net2": "+2R NETO",
            "be": "BREAKEVEN · 0R",
            "loss": "STOP · −1R",
            "cancel": "CANCELADA",
            "veto": "VETO · SKIP",
            "chop": "SIN TRADE · CHOP",
        },
        "g32_title": "Alineación Top-Down Real (CME NQ · ET) — H4 → M15 → M1",
        "g32_sub": "2023-06-12 · Sesgo H4 alcista hacia DOL intacto (14,687.50) + OTE FVG en M15 + CHoCH M1 entregando +3R",
        "g32_foot": "Regla MTF: H4 define sesgo y objetivo (BSL), M15 filtra la zona verde de Discount (OTE 0.62–0.79) y M1 ejecuta con 13.75 pts de riesgo.",
        "pb1_meta": {
            "pb1_01_risk_short": ("WIN Caso 1 · Entrada de Riesgo (Venta en Premium M15)", "M15 bajista con BOS marcado → retroceso al Premium verde (Fib 0.551) → CHoCH M1 y límite en OB entregan +3R en 8 min."),
            "pb1_02_risk_long": ("WIN Caso 2 · Entrada de Riesgo (Compra en Descuento M15)", "M15 alcista con BOS marcado → retroceso al Descuento verde (Fib 0.646) → CHoCH M1 y límite en OB entregan +3R en 7 min."),
            "pb1_03_risk_mt50": ("WIN Caso 3 · OB Grande Refinado al 50% MT (Descuento M15)", "En el borde el riesgo de 205 pts solo daba 1.80R (<3R); refinando al 50% MT (105 pts), el espacio sube a 4.48R y paga +3R."),
            "pb1_04_sniper_win": ("WIN Caso 4 · Entrada Sniper en BOS OB (Descuento M15)", "Sniper exige dos quiebres en M1 (CHoCH + BOS) dentro del Descuento M15; límite en BOS OB entrega +3R con 120 pts de riesgo."),
            "pb1_05_sniper_reentry": ("WIN Caso 5 · Sniper (−1R) → Reentrada en CHoCH OB (+3R)", "Trade 1 (BOS OB) toca stop (−1R), pero el origen M15 resiste; Plan B en el CHoCH OB extremo entrega +3R (+2R neto)."),
            "pb1_06_sniper_cancel": ("WIN Caso 6 · Entrada Sniper Cancelada (Objetivo Antes del Fill)", "Tras CHoCH + BOS en M1, el precio vuela directo al objetivo (+3R) a las 10:22 sin tocar el BOS OB → cancelar de inmediato."),
            "pb1_07_confirm_win": ("WIN Caso 7 · Confirmación Contra-M15 en el Extremo (Fib 0.133)", "Contra el M15 alcista solo en el extremo terminal (<21%) tras CHoCH + BOS en M1, entrando en CHoCH OB con objetivo dentro del 50% M15."),
            "pb1_08_confirm_be": ("WIN Caso 8 · Confirmación Contra-M15 Protegida en BE (+1,5R)", "Venta contra-M15 en techo extremo (Fib 0.078): toca +1,5R (179,450) a las 10:17, arma BE y sale en 0R antes del stop a las 10:19."),
            "pb1_09_risk_loss": ("WIN Caso 9 · Entrada de Riesgo Válida en Stop del Plan (−1R)", "Descuento (0.759), CHoCH M1 y stop estructural 100% en el plan — en un modelo 3R, −1R es costo operativo normal."),
            "pb1_10_veto_skip": ("WIN Caso 10 · Veto de Ubicación (Compra en Premium M15)", "Aun tocando un POI M15 con CHoCH M1, el OB queda arriba del 50% (Premium · Fib 0.387): el POI es confluencia, nunca corrige ubicación."),
        },
        "pb2_meta": {
            "pb2_01_t1_long": ("NQ Caso 1 · Tipo 1 (iFVG) Compra NY AM · +2R", "Cierre fuerte invirtiendo el FPFVG bajista sobre todas las aperturas (00:00/08:30/09:30), camino libre y PDH a 3.47R → +2R."),
            "pb2_02_t1_short": ("NQ Caso 2 · Tipo 1 (iFVG) Venta NY AM · +2R", "Sweep del máximo de Londres + iFVG bajo FPFVG y estructura (09:58); FVG 15m contrario inicia en 1.04R (BE protege antes) → +2R."),
            "pb2_03_t2_long": ("NQ Caso 3 · Tipo 2 (Rechazo FPFVG) Compra NY AM · +2R", "Retest respetando el CE del FPFVG alcista y cierre comprador limpio sobre las aperturas, con PDH intacto a 7.16R → +2R."),
            "pb2_04_t2_short": ("NQ Caso 4 · Tipo 2 (Rechazo FPFVG) Venta NY AM · +2R", "La vela 09:38 cierra en contra (esperar); a las 09:39 el cierre fuerte bajo FPFVG y apertura 08:30 activa la venta hasta +2R."),
            "pb2_05_cont_fvg": ("NQ Caso 5 · FVG de Continuación Post-BOS (Compra NY AM)", "Tras BOS alcista, el precio retestea el FVG de continuación respetando el CE y cierra fuerte rumbo al Pre-NY BSL (3.86R) → +2R."),
            "pb2_06_bpr": ("NQ Caso 6 · Retest de BPR Confirmado (Compra NY AM)", "FVG bajista (10:15) invertido por impulso con FVG alcista (10:18) forma BPR; toque exacto 10:21 y envolvente 10:22 pagan +2R."),
            "pb2_07_breaker": ("NQ Caso 7 · Breaker / Unicorn de Continuación (Venta NY AM)", "Sweep seguido de desplazamiento dejando FVG sobre Breaker Block (Unicorn); retest de la intersección entrega +2R al Pre-NY SSL."),
            "pb2_08_t1_loss": ("NQ Caso 8 · Tipo 1 (iFVG) Válido en Stop del Plan (−1R)", "Cierre bajo FPFVG, aperturas y estructura (09:27) con PDL a 3.09R; reversión rápida toma −1R limpio — cero revancha."),
            "pb2_09_pm_be": ("NQ Caso 9 · Tipo 2 en Sesión NY PM Protegido en BE (0R)", "Mañana bajista → FPFVG de tarde (13:35), espera en vela contraria (13:37) y rechazo fuerte (13:38): toca +1R (13:43) y sale en 0R."),
            "pb2_10_news": ("NQ Caso 10 · Post-Noticia 08:30 (FVG del Payroll · NFP)", "FVG de impulso de la noticia (08:30) → sweep del mínimo 08:36 → cierre fuerte invirtiendo el FVG 08:39 entrega +2R en 10 min."),
            "pb2_11_veto_barrier": ("NQ Caso 11 · Veto Pre-1R: Barrera FVG 15m (< 1R)", "El rechazo del FPFVG a las 09:33 entra dentro de un FVG 15m alcista intacto (0.00R < 1R): filtro veta — el trade hipotético tocó stop."),
            "pb2_12_chop": ("NQ Caso 12 · Semáforo Rojo: Bloqueo en 2ª Travesía del FPFVG", "FPFVG serruchado con 5 travesías entre paredes AM X e Y: en la 2ª travesía (10:20 ET) el plan bloquea — cerrar en 0R es victoria."),
        },
    },
}


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def fmt_px(v: float, is_win: bool) -> str:
    return f"{v:,.0f}" if is_win else f"{v:,.2f}"


def ts_idx(bars: list[list], ts_str: str) -> int:
    """Nearest bar index by timestamp string prefix (handles TZ cleanly since bars are sorted in local TZ)."""
    target = ts_str[:16]  # YYYY-MM-DD HH:MM
    best_i = 0
    best_diff = 10**18
    # Parse YYYY-MM-DD HH:MM to minutes ordinal for exact nearest match
    def to_min(s: str) -> int:
        # 2026-08-05 10:16
        y, mo, d = int(s[0:4]), int(s[5:7]), int(s[8:10])
        hh, mm = int(s[11:13]), int(s[14:16])
        return (((y * 12 + mo) * 32 + d) * 24 + hh) * 60 + mm
    t_m = to_min(target)
    for i, b in enumerate(bars):
        diff = abs(to_min(b[0][:16]) - t_m)
        if diff < best_diff:
            best_diff = diff
            best_i = i
    return best_i


def nice_ticks(y_lo: float, y_hi: float, target_n: int = 6) -> list[float]:
    span = max(y_hi - y_lo, 1e-6)
    raw = span / max(2, target_n)
    mag = 10 ** math.floor(math.log10(raw))
    step = raw / mag
    for m in (1, 2, 2.5, 5, 10):
        if step <= m:
            step = m * mag
            break
    first = math.ceil(y_lo / step) * step
    ticks = []
    cur = first
    while cur <= y_hi + step * 1e-6:
        ticks.append(round(cur, 4))
        cur += step
    return ticks


class LabelPlacer:
    """2D obstacle-aware anti-collision callout pill engine in pixel coordinates."""

    def __init__(self, x0: float, y0: float, x1: float, y1: float) -> None:
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.hard: list[tuple[float, float, float, float]] = []
        self.lines: list[tuple[float, float, float]] = []  # (y, x_start, x_end)

    def add_obstacle(self, x0: float, y0: float, x1: float, y1: float) -> None:
        self.hard.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def add_hline(self, y: float, x_start: float, x_end: float) -> None:
        self.lines.append((y, min(x_start, x_end), max(x_start, x_end)))

    @staticmethod
    def _overlap_area(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
        ox = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
        if ox <= 0.0:
            return 0.0
        oy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
        return ox * oy

    def place_pill(
        self,
        parts: list[str],
        ax: float,
        ay: float,
        text: str,
        color: str,
        prefer: str = "above",
        draw_dot: bool = True,
        bg_fill: str = BG,
        font_size: float = 10.5,
        max_x: float | None = None,
    ) -> tuple[float, float, float, float]:
        w = max(46.0, len(text) * (font_size * 0.61) + 18.0)
        h = 22.0
        rx1 = (max_x if max_x is not None else self.x1) - 6.0
        lx0 = self.x0 + 6.0
        ty0 = self.y0 + 6.0
        by1 = self.y1 - 6.0

        # Build rich candidate offsets prioritizing preferred vertical side, close to anchor
        dys_above = [-28, -42, -58, -78, -100, -126, 26, 44, 66, 92, 120]
        dys_below = [26, 40, 56, 76, 98, 124, -28, -44, -64, -88, -118]
        dys_mid = [0, -24, 24, -42, 42, -64, 64, -90, 90]
        if prefer == "below":
            dys = dys_below
        elif prefer == "left":
            dys = dys_mid
        elif prefer == "right":
            dys = dys_mid
        else:
            dys = dys_above

        if prefer == "left":
            dxs = [-w / 2 - 18, -w / 2 - 42, -w / 2 - 74, -w / 2 - 115, 0, w / 2 + 22, -w / 2 - 160]
        elif prefer == "right":
            dxs = [w / 2 + 18, w / 2 + 42, w / 2 + 74, w / 2 + 115, 0, -w / 2 - 22, w / 2 + 160]
        else:
            dxs = [0, -28, 28, -62, 62, -102, 102, -148, 148, -196, 196]

        best_cost = 1e18
        best_box = (max(lx0, min(rx1 - w, ax - w / 2)), max(ty0, min(by1 - h, ay - h - 14)), 0.0, 0.0)
        best_box = (best_box[0], best_box[1], best_box[0] + w, best_box[1] + h)

        for dy in dys:
            for dx in dxs:
                cx = ax + dx
                cy = ay + dy
                bx0 = max(lx0, min(rx1 - w, cx - w / 2))
                by0 = max(ty0, min(by1 - h, cy - h / 2))
                box = (bx0, by0, bx0 + w, by0 + h)
                # Penalize any overlap with hard obstacles (candles + placed pills)
                hard_ov = 0.0
                for ob in self.hard:
                    hard_ov += self._overlap_area(box, ob)
                line_ov = 0.0
                for ly, lxs, lxe in self.lines:
                    if by0 - 2 <= ly <= by0 + h + 2 and bx0 <= lxe and bx0 + w >= lxs:
                        line_ov += 1.0
                dist = math.hypot((bx0 + w / 2) - ax, (by0 + h / 2) - ay)
                side_pen = 0.0
                if prefer == "above" and (by0 + h / 2) > ay:
                    side_pen = 40.0
                elif prefer == "below" and (by0 + h / 2) < ay:
                    side_pen = 40.0
                cost = hard_ov * 180.0 + line_ov * 420.0 + dist * 1.15 + side_pen
                if cost < best_cost:
                    best_cost = cost
                    best_box = box
                    if hard_ov == 0.0 and line_ov == 0.0 and dist < 38.0 and side_pen == 0.0:
                        break
            if best_cost < 48.0:
                break

        bx0, by0, bx1, by1_b = best_box
        # Register placed pill with 5px padding
        self.add_obstacle(bx0 - 5, by0 - 5, bx1 + 5, by1_b + 5)

        # Leader line from nearest point on pill border to anchor (ax, ay)
        nx = max(bx0, min(bx1, ax))
        ny = max(by0, min(by1_b, ay))
        if math.hypot(nx - ax, ny - ay) > 7.0:
            parts.append(
                f'<line x1="{nx:.1f}" y1="{ny:.1f}" x2="{ax:.1f}" y2="{ay:.1f}" '
                f'stroke="{color}" stroke-width="1.15" stroke-dasharray="3,2" stroke-opacity="0.82"/>'
            )
        if draw_dot:
            parts.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="3.4" fill="{color}" stroke="{BG}" stroke-width="1.2"/>')

        # Crisp rounded outlined pill
        parts.append(
            f'<rect x="{bx0:.1f}" y="{by0:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5" '
            f'fill="{bg_fill}" fill-opacity="0.97" stroke="{color}" stroke-width="1.3"/>'
        )
        parts.append(
            f'<text x="{(bx0 + bx1) / 2:.1f}" y="{by0 + 14.8:.1f}" font-size="{font_size}" '
            f'font-weight="700" fill="{color}" text-anchor="middle">{esc(text)}</text>'
        )
        return best_box


def draw_right_rail_tags(
    parts: list[str],
    tags: list[dict[str, Any]],
    plot_x1: float,
    y_top: float,
    y_bot: float,
    rail_w: float = 134.0,
    y_ticks: list[tuple[float, str]] | None = None,
) -> None:
    """Draw plain gray Y-axis tick labels (skipping any covered by colored tags) AND TradingView-style
    colored price tags docked on the right rail (x = plot_x1 + 4 .. plot_x1 + 4 + rail_w), de-stacked!
    """
    items = sorted(tags, key=lambda d: d["y"]) if tags else []
    min_gap = 21.5
    ys: list[float] = []
    if items:
        ys = [max(y_top + 10, min(y_bot - 10, d["y"])) for d in items]
        for _ in range(12):
            for i in range(1, len(ys)):
                if ys[i] - ys[i - 1] < min_gap:
                    mid = (ys[i] + ys[i - 1]) / 2.0
                    ys[i - 1] = mid - min_gap / 2.0
                    ys[i] = mid + min_gap / 2.0
            for i in range(len(ys)):
                ys[i] = max(y_top + 10, min(y_bot - 10, ys[i]))
            for i in range(1, len(ys)):
                if ys[i] < ys[i - 1] + min_gap:
                    ys[i] = ys[i - 1] + min_gap
            if ys[-1] > y_bot - 10:
                shift = ys[-1] - (y_bot - 10)
                ys = [y - shift for y in ys]

    if y_ticks:
        for yt, tlabel in y_ticks:
            if any(abs(yt - yb) < 13.5 for yb in ys):
                continue
            parts.append(
                f'<text x="{plot_x1 + 8:.1f}" y="{yt + 3.5:.1f}" font-size="10.2" font-weight="500" fill="{MUTED}" '
                f'style="font-variant-numeric:tabular-nums">{tlabel}</text>'
            )

    if not items:
        return

    rx = plot_x1 + 4.0
    th = 19.5
    for d, y_box in zip(items, ys):
        y_true = d["y"]
        if abs(y_box - y_true) > 1.5:
            parts.append(
                f'<path d="M {plot_x1:.1f} {y_true:.1f} L {plot_x1 + 2.5:.1f} {y_true:.1f} L {rx:.1f} {y_box:.1f}" '
                f'fill="none" stroke="{d["fill"]}" stroke-width="1.1"/>'
            )
        else:
            parts.append(f'<line x1="{plot_x1:.1f}" y1="{y_true:.1f}" x2="{rx:.1f}" y2="{y_box:.1f}" stroke="{d["fill"]}" stroke-width="1.2"/>')
        parts.append(
            f'<rect x="{rx:.1f}" y="{y_box - th / 2:.1f}" width="{rail_w:.1f}" height="{th:.1f}" rx="4" '
            f'fill="{d["fill"]}" stroke="{d.get("stroke", d["fill"])}" stroke-width="0.8"/>'
        )
        parts.append(
            f'<text x="{rx + 6:.1f}" y="{y_box + 3.6:.1f}" font-size="10.0" font-weight="700" '
            f'fill="{d.get("fg", "#ffffff")}" style="font-variant-numeric:tabular-nums">{esc(d["label"])}</text>'
        )


def draw_panel_chrome(
    parts: list[str],
    bars: list[list],
    px0: float,
    py0: float,
    px1: float,
    py1: float,
    y_lo: float,
    y_hi: float,
    title: str,
    is_win: bool,
    date_fmt: str = "hm",
    right_pad_bars: float = 2.0,
) -> tuple[Any, Any, float, list[tuple[float, str]]]:
    """Draw gridlines, spines, X-axis time ticks, and panel header. Returns (cx_fn, py_fn, candle_w, y_ticks)."""
    n = len(bars)
    usable_w = (px1 - px0) - 18.0
    dx = usable_w / max(1.0, (n - 1) + right_pad_bars + 0.8)
    bw = min(13.5, max(4.2, dx * 0.66))

    def cx_fn(i: float) -> float:
        return px0 + 12.0 + i * dx

    def py_fn(p: float) -> float:
        return py1 - (p - y_lo) / max(1e-6, y_hi - y_lo) * (py1 - py0)

    parts.append(f'<text x="{px0:.1f}" y="{py0 - 11:.1f}" font-size="13.2" font-weight="800" fill="{INK}">{esc(title)}</text>')

    ticks = nice_ticks(y_lo, y_hi, target_n=5 if (py1 - py0) < 380 else 7)
    y_ticks: list[tuple[float, str]] = []
    for tv in ticks:
        yt = py_fn(tv)
        if py0 + 4 <= yt <= py1 - 4:
            parts.append(f'<line x1="{px0:.1f}" y1="{yt:.1f}" x2="{px1:.1f}" y2="{yt:.1f}" stroke="{GRID}" stroke-width="0.9"/>')
            parts.append(f'<line x1="{px1:.1f}" y1="{yt:.1f}" x2="{px1 + 4:.1f}" y2="{yt:.1f}" stroke="{SPINE}" stroke-width="1.0"/>')
            y_ticks.append((yt, fmt_px(tv, is_win)))

    parts.append(f'<line x1="{px1:.1f}" y1="{py0:.1f}" x2="{px1:.1f}" y2="{py1:.1f}" stroke="{SPINE}" stroke-width="1.1"/>')
    parts.append(f'<line x1="{px0:.1f}" y1="{py1:.1f}" x2="{px1:.1f}" y2="{py1:.1f}" stroke="{SPINE}" stroke-width="1.1"/>')

    step = max(1, n // 8)
    for i in range(0, n, step):
        xt = cx_fn(i)
        if xt > px1 - 24:
            continue
        ts_s = bars[i][0]
        lbl = ts_s[11:16] if date_fmt == "hm" else f"{ts_s[8:10]}/{ts_s[5:7]} {ts_s[11:16]}"
        parts.append(f'<line x1="{xt:.1f}" y1="{py1:.1f}" x2="{xt:.1f}" y2="{py1 + 4:.1f}" stroke="{SPINE}" stroke-width="1.0"/>')
        parts.append(f'<text x="{xt:.1f}" y="{py1 + 16:.1f}" font-size="9.8" font-weight="500" fill="{MUTED}" text-anchor="middle">{lbl}</text>')

    return cx_fn, py_fn, bw, y_ticks


def draw_ohlc_candles(
    parts: list[str],
    bars: list[list],
    cx_fn,
    py_fn,
    bw: float,
    placer: LabelPlacer | None = None,
    highlight_idx: int | None = None,
) -> None:
    for i, b in enumerate(bars):
        _, o, hi, lo, cl = b
        x = cx_fn(i)
        y_hi, y_lo = py_fn(hi), py_fn(lo)
        y_top, y_bot = py_fn(max(o, cl)), py_fn(min(o, cl))
        bh = max(y_bot - y_top, 1.8)
        fill = BULL_BODY if cl >= o else BEAR_BODY
        if highlight_idx is not None and i == highlight_idx:
            parts.append(
                f'<rect x="{x - bw/2 - 3:.1f}" y="{y_hi - 4:.1f}" width="{bw + 6:.1f}" height="{(y_lo - y_hi) + 8:.1f}" '
                f'rx="3" fill="#f59e0b" fill-opacity="0.16" stroke="#d97706" stroke-width="1.1" stroke-dasharray="3,2"/>'
            )
        parts.append(f'<line x1="{x:.1f}" y1="{y_hi:.1f}" x2="{x:.1f}" y2="{y_lo:.1f}" stroke="{WICK}" stroke-width="1.1"/>')
        parts.append(
            f'<rect x="{x - bw/2:.1f}" y="{y_top:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="0.9" '
            f'fill="{fill}" stroke="{WICK}" stroke-width="0.85"/>'
        )
        if placer is not None:
            placer.add_obstacle(x - bw / 2 - 3.0, y_hi - 4.0, x + bw / 2 + 3.0, y_lo + 4.0)


def draw_canonical_fibo(
    parts: list[str],
    x1: float,
    x2: float,
    p_zero: float,
    p_one: float,
    py_fn,
    L: dict[str, Any],
    placer: LabelPlacer | None = None,
) -> None:
    """Exact g09/f05 canonical Red/Green Fibonacci (0-0.5 red, 0.5-1.0 green + 0.62, 0.705, 0.79, 1)."""
    def p_at(lvl: float) -> float:
        return p_zero + lvl * (p_one - p_zero)

    y0, y5, y1 = py_fn(p_zero), py_fn(p_at(0.5)), py_fn(p_one)
    r_top, r_bot = min(y0, y5), max(y0, y5)
    g_top, g_bot = min(y5, y1), max(y5, y1)
    parts.append(f'<rect x="{x1:.1f}" y="{r_top:.1f}" width="{x2 - x1:.1f}" height="{r_bot - r_top:.1f}" fill="#ef4444" fill-opacity="0.08"/>')
    parts.append(f'<rect x="{x1:.1f}" y="{g_top:.1f}" width="{x2 - x1:.1f}" height="{g_bot - g_top:.1f}" fill="#22c55e" fill-opacity="0.10"/>')

    # Solid 0, 0.5 (red) and 1 (green); soft 0.62, 0.705, 0.79 (green)
    parts.append(f'<line x1="{x1:.1f}" y1="{y0:.1f}" x2="{x2:.1f}" y2="{y0:.1f}" stroke="#dc2626" stroke-width="1.3"/>')
    parts.append(f'<line x1="{x1:.1f}" y1="{y5:.1f}" x2="{x2:.1f}" y2="{y5:.1f}" stroke="#dc2626" stroke-width="1.35"/>')
    parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y1:.1f}" stroke="#16a34a" stroke-width="1.3"/>')
    for lvl in (0.62, 0.705, 0.79):
        yl = py_fn(p_at(lvl))
        parts.append(f'<line x1="{x1:.1f}" y1="{yl:.1f}" x2="{x2:.1f}" y2="{yl:.1f}" stroke="#16a34a" stroke-width="0.95" stroke-opacity="0.72"/>')

    # Numeric tick labels cleanly to the right of Fibo box (inside plot before right spine!)
    lx = x2 + 5.0
    parts.append(f'<text x="{lx:.1f}" y="{y0 + 3.5:.1f}" font-size="9.6" font-weight="800" fill="#dc2626">0</text>')
    parts.append(f'<text x="{lx:.1f}" y="{y5 + 3.5:.1f}" font-size="9.6" font-weight="800" fill="#dc2626">0.5</text>')
    parts.append(f'<text x="{lx:.1f}" y="{y1 + 3.5:.1f}" font-size="9.6" font-weight="800" fill="#15803d">1</text>')
    # Only show OTE sub-labels if vertical spacing permits (avoid crowding when Fib band is compressed)
    if abs(y1 - y5) >= 54:
        for lvl, txt in ((0.62, "0.62"), (0.705, "0.705"), (0.79, "0.79")):
            yl = py_fn(p_at(lvl))
            parts.append(f'<text x="{lx:.1f}" y="{yl + 3.2:.1f}" font-size="9.2" font-weight="700" fill="#15803d">{txt}</text>')
    elif abs(y1 - y5) >= 28:
        yl = py_fn(p_at(0.705))
        parts.append(f'<text x="{lx:.1f}" y="{yl + 3.2:.1f}" font-size="9.2" font-weight="700" fill="#15803d">0.705</text>')

    # Subtle PREMIUM / DISCOUNT corner captions tucked cleanly at left edge of Fibo box
    is_bull = p_zero > p_one
    top_col = "#dc2626" if is_bull else "#15803d"
    bot_col = "#15803d" if is_bull else "#dc2626"
    parts.append(f'<text x="{x1 + 7:.1f}" y="{min(y0, y1) + 14:.1f}" font-size="9.6" font-weight="800" fill="{top_col}" fill-opacity="0.88">{esc(L["prem_short"])}</text>')
    parts.append(f'<text x="{x1 + 7:.1f}" y="{max(y0, y1) - 6:.1f}" font-size="9.6" font-weight="800" fill="{bot_col}" fill-opacity="0.88">{esc(L["disc_short"])}</text>')
    if placer is not None:
        placer.add_hline(y0, x1, x2)
        placer.add_hline(y5, x1, x2)
        placer.add_hline(y1, x1, x2)
        placer.add_obstacle(x2 + 1, min(y0, y1) - 6, x2 + 42, max(y0, y1) + 6)


def svg_header(W: int, H: int, title: str, sub: str, badge_txt: str, badge_style: str) -> list[str]:
    badge_colors = {
        "win": ("#ecfdf5", "#15803d"),
        "be": ("#fffbeb", "#b45309"),
        "loss": ("#fef2f2", "#c62828"),
        "skip": ("#fff1f2", "#be123c"),
        "cancel": ("#f8fafc", "#475569"),
    }
    bfill, bcol = badge_colors.get(badge_style, ("#f8fafc", "#475569"))
    bw = max(124.0, len(badge_txt) * 8.2 + 26.0)
    bx = W - 36.0 - bw
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<style>text { font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; }</style>',
        f'<rect width="{W}" height="{H}" fill="{BG}"/>',
        f'<text x="36" y="38" font-size="19.5" font-weight="800" fill="{INK}">{esc(title)}</text>',
        f'<text x="36" y="59" font-size="12.2" font-weight="500" fill="{MUTED}">{esc(sub)}</text>',
        f'<rect x="{bx:.1f}" y="20" width="{bw:.1f}" height="32" rx="7" fill="{bfill}" stroke="{bcol}" stroke-width="1.5"/>',
        f'<text x="{bx + bw / 2:.1f}" y="40.5" font-size="12.2" font-weight="800" fill="{bcol}" text-anchor="middle">{esc(badge_txt)}</text>',
    ]


def svg_footer(parts: list[str], W: int, H: int, text: str, tone: str = "blue") -> None:
    tones = {
        "win": ("#f0faf3", "#86efac"),
        "blue": ("#eff6ff", "#93c5fd"),
        "warn": ("#fffbeb", "#fcd34d"),
        "loss": ("#fff5f5", "#fca5a5"),
    }
    fill, stroke = tones.get(tone, ("#eff6ff", "#93c5fd"))
    y_rule = H - 72
    parts.append(f'<line x1="36" y1="{y_rule}" x2="{W - 36}" y2="{y_rule}" stroke="{DARK_RULE}" stroke-width="1.5"/>')
    parts.append(f'<rect x="36" y="{y_rule + 12}" width="{W - 72}" height="46" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.15"/>')
    parts.append(f'<text x="54" y="{y_rule + 40}" font-size="12.2" font-weight="600" fill="#1e293b">{esc(text)}</text>')
    parts.append("</svg>")


def draw_trade_overlay(
    parts: list[str],
    x_start: float,
    x_end: float,
    plot_x1: float,
    entry: float,
    stop: float,
    target: float,
    be_px: float | None,
    py_fn,
    L: dict[str, Any],
    is_win: bool,
    rail_tags: list[dict],
    prefix: str = "",
    dimmed: bool = False,
) -> None:
    """TradingView Long/Short Position rectangle from x_start..x_end + faint rays to right rail + de-stacked rail tags."""
    alpha_p = "0.07" if dimmed else "0.14"
    alpha_r = "0.08" if dimmed else "0.15"
    y_ent, y_stp, y_tgt = py_fn(entry), py_fn(stop), py_fn(target)
    p_top, p_bot = min(y_ent, y_tgt), max(y_ent, y_tgt)
    r_top, r_bot = min(y_ent, y_stp), max(y_ent, y_stp)
    w = max(24.0, x_end - x_start)

    parts.append(f'<rect x="{x_start:.1f}" y="{p_top:.1f}" width="{w:.1f}" height="{p_bot - p_top:.1f}" fill="{PROFIT}" fill-opacity="{alpha_p}"/>')
    parts.append(f'<rect x="{x_start:.1f}" y="{r_top:.1f}" width="{w:.1f}" height="{r_bot - r_top:.1f}" fill="{LOSS}" fill-opacity="{alpha_r}"/>')

    # Crisp box lines + subtle extension to right rail
    parts.append(f'<line x1="{x_start:.1f}" y1="{y_ent:.1f}" x2="{x_end:.1f}" y2="{y_ent:.1f}" stroke="{INK}" stroke-width="1.5"/>')
    parts.append(f'<line x1="{x_end:.1f}" y1="{y_ent:.1f}" x2="{plot_x1:.1f}" y2="{y_ent:.1f}" stroke="{INK}" stroke-width="0.8" stroke-dasharray="2,3" stroke-opacity="0.45"/>')

    parts.append(f'<line x1="{x_start:.1f}" y1="{y_stp:.1f}" x2="{x_end:.1f}" y2="{y_stp:.1f}" stroke="{LOSS}" stroke-width="1.4" stroke-dasharray="5,3"/>')
    parts.append(f'<line x1="{x_end:.1f}" y1="{y_stp:.1f}" x2="{plot_x1:.1f}" y2="{y_stp:.1f}" stroke="{LOSS}" stroke-width="0.8" stroke-dasharray="2,3" stroke-opacity="0.45"/>')

    parts.append(f'<line x1="{x_start:.1f}" y1="{y_tgt:.1f}" x2="{x_end:.1f}" y2="{y_tgt:.1f}" stroke="{PROFIT}" stroke-width="1.4" stroke-dasharray="5,3"/>')
    parts.append(f'<line x1="{x_end:.1f}" y1="{y_tgt:.1f}" x2="{plot_x1:.1f}" y2="{y_tgt:.1f}" stroke="{PROFIT}" stroke-width="0.8" stroke-dasharray="2,3" stroke-opacity="0.45"/>')

    if be_px is not None:
        y_be = py_fn(be_px)
        parts.append(f'<line x1="{x_start:.1f}" y1="{y_be:.1f}" x2="{x_end:.1f}" y2="{y_be:.1f}" stroke="{AMBER_LINE}" stroke-width="1.2" stroke-dasharray="3,2"/>')
        parts.append(f'<line x1="{x_end:.1f}" y1="{y_be:.1f}" x2="{plot_x1:.1f}" y2="{y_be:.1f}" stroke="{AMBER_LINE}" stroke-width="0.75" stroke-dasharray="2,3" stroke-opacity="0.4"/>')
        rail_tags.append({"y": y_be, "label": f"{prefix}{L['be']} {fmt_px(be_px, is_win)}", "fill": AMBER_LINE, "fg": "#ffffff"})

    rail_tags.append({"y": y_ent, "label": f"{prefix}{L['entry']} {fmt_px(entry, is_win)}", "fill": INK, "fg": "#ffffff"})
    rail_tags.append({"y": y_stp, "label": f"{prefix}{L['stop']} {fmt_px(stop, is_win)}", "fill": LOSS, "fg": "#ffffff"})
    rail_tags.append({"y": y_tgt, "label": f"{prefix}{L['target']} {fmt_px(target, is_win)}", "fill": PROFIT, "fg": "#ffffff"})


def render_pb1_svg(case_id: str, rec: dict, bdata: dict, L: dict) -> str:
    W, H = 1440, 1180
    px0, px1 = 36.0, 1272.0
    m15_bars, m1_bars = bdata["m15"], bdata["m1"]
    leg = rec["m15_leg"]
    res = rec["res"]
    is_long = rec["dir"] == "long"
    is_bull_m15 = leg["dir"] == "bull"
    outcome = res["outcome"]

    # Determine badge & footer tone
    if rec["type"] == "veto_loc":
        b_txt, b_sty, f_tone = L["badge"]["veto"], "skip", "loss"
    elif "reentry" in rec:
        b_txt, b_sty, f_tone = L["badge"]["net2"], "win", "win"
    elif outcome == "win":
        b_txt, b_sty, f_tone = L["badge"]["win3"], "win", "win"
    elif outcome == "be":
        b_txt, b_sty, f_tone = L["badge"]["be"], "be", "warn"
    elif outcome == "cancel":
        b_txt, b_sty, f_tone = L["badge"]["cancel"], "cancel", "warn"
    else:
        b_txt, b_sty, f_tone = L["badge"]["loss"], "loss", "loss"

    title, foot = L["pb1_meta"][case_id]
    be_px = round((rec["entry"] + 1.5 * rec["risk"] if is_long else rec["entry"] - 1.5 * rec["risk"]) / 5.0) * 5.0
    sub = (
        f"{rec['contract']} · {rec['day']} (BRT) · M15 {leg['dir'].upper()} "
        f"({fmt_px(leg['orig_px'], True)} → {fmt_px(leg['ext_px'], True)} · Fib {rec['fib']:.3f}) · "
        f"{L['risk_lbl']} {rec['risk']:.0f} pts · BE +1.5R ({fmt_px(be_px, True)})"
    )
    parts = svg_header(W, H, title, sub, b_txt, b_sty)

    # =================== PANEL 1: M15 CONTEXT ===================
    m15_y0, m15_y1 = 104.0, 458.0
    hi15 = max([b[2] for b in m15_bars] + [leg["orig_px"], leg["ext_px"]])
    lo15 = min([b[3] for b in m15_bars] + [leg["orig_px"], leg["ext_px"]])
    sp15 = max(hi15 - lo15, 200.0)
    y15_lo, y15_hi = lo15 - sp15 * 0.14, hi15 + sp15 * 0.16

    cx15, py15, bw15, yt15 = draw_panel_chrome(
        parts, m15_bars, px0, m15_y0, px1, m15_y1, y15_lo, y15_hi, L["m15_pb1"], True, date_fmt="dhm", right_pad_bars=4.2
    )
    pl15 = LabelPlacer(px0, m15_y0, px1 - 44, m15_y1)
    rail15: list[dict] = []

    # Step 1: Canonical Red/Green Fibonacci from M15 leg origin (1) to extreme (0)
    i_orig = ts_idx(m15_bars, leg["orig_ts"])
    i_ext = ts_idx(m15_bars, leg["ext_ts"])
    fib_x1 = cx15(max(0, min(i_orig, i_ext) - 1))
    fib_x2 = min(px1 - 46.0, cx15(len(m15_bars) - 1) + 14.0)
    draw_canonical_fibo(parts, fib_x1, fib_x2, leg["ext_px"], leg["orig_px"], py15, L, pl15)

    # Optional M15 POI (only if present and inside Fib range)
    if leg.get("poi"):
        p_ts, p_lo, p_hi = leg["poi"]
        i_poi = ts_idx(m15_bars, p_ts)
        xp = cx15(i_poi) - bw15 / 2
        yp_top, yp_bot = py15(p_hi), py15(p_lo)
        parts.append(
            f'<rect x="{xp:.1f}" y="{yp_top:.1f}" width="{max(20.0, fib_x2 - xp):.1f}" height="{max(4.0, yp_bot - yp_top):.1f}" '
            f'fill="#000000" fill-opacity="0.08" stroke="{OB_EDGE}" stroke-width="1.0"/>'
        )

    # Draw M15 candles BEFORE pills (so LabelPlacer knows every candle obstacle!)
    draw_ohlc_candles(parts, m15_bars, cx15, py15, bw15, pl15)

    # Step 2: Mark M15 BOS (and prior M15 CHoCH if present)
    if leg.get("bos_lvl") is not None and leg.get("bos_ts"):
        i_bsw = ts_idx(m15_bars, leg.get("bos_sw_ts", leg["orig_ts"]))
        i_bbr = ts_idx(m15_bars, leg["bos_ts"])
        if i_bbr > i_bsw:
            y_bos = py15(leg["bos_lvl"])
            bcol = PROFIT if is_bull_m15 else LOSS
            parts.append(
                f'<line x1="{cx15(i_bsw):.1f}" y1="{y_bos:.1f}" x2="{cx15(i_bbr) + 10:.1f}" y2="{y_bos:.1f}" '
                f'stroke="{bcol}" stroke-width="1.7" stroke-dasharray="5,3"/>'
            )
            pl15.add_hline(y_bos, cx15(i_bsw), cx15(i_bbr) + 10)
            pl15.place_pill(parts, (cx15(i_bsw) + cx15(i_bbr)) / 2, y_bos, L["m15_bos"], bcol, prefer="above" if is_bull_m15 else "below")

    ch_info = leg.get("choch_info")
    if ch_info and ch_info.get("kind") == "CHoCH":
        i_csw = ts_idx(m15_bars, ch_info["sw_ts"])
        i_cbr = ts_idx(m15_bars, ch_info["brk_ts"])
        if 0 < i_csw < i_cbr and i_cbr < len(m15_bars):
            y_ch15 = py15(ch_info["lvl"])
            ccol = PURPLE
            parts.append(
                f'<line x1="{cx15(i_csw):.1f}" y1="{y_ch15:.1f}" x2="{cx15(i_cbr) + 8:.1f}" y2="{y_ch15:.1f}" '
                f'stroke="{ccol}" stroke-width="1.5" stroke-dasharray="4,3"/>'
            )
            pl15.add_hline(y_ch15, cx15(i_csw), cx15(i_cbr) + 8)
            pl15.place_pill(parts, (cx15(i_csw) + cx15(i_cbr)) / 2, y_ch15, L["m15_choch"], ccol, prefer="below" if is_bull_m15 else "above")

    # Step 3: Orange dashed Zoom M1 box highlighting the exact M1 execution candles on M15!
    i_z1 = ts_idx(m15_bars, m1_bars[0][0])
    i_z2 = ts_idx(m15_bars, m1_bars[-1][0])
    z_slice = m15_bars[min(i_z1, i_z2) : max(i_z1, i_z2) + 1]
    z_hi = max(b[2] for b in z_slice)
    z_lo = min(b[3] for b in z_slice)
    zx0 = cx15(min(i_z1, i_z2)) - bw15 / 2 - 5
    zx1 = cx15(max(i_z1, i_z2)) + bw15 / 2 + 5
    zy0 = py15(z_hi) - 7
    zy1 = py15(z_lo) + 7
    parts.append(
        f'<rect x="{zx0:.1f}" y="{zy0:.1f}" width="{zx1 - zx0:.1f}" height="{zy1 - zy0:.1f}" rx="5" '
        f'fill="#c2410c" fill-opacity="0.06" stroke="{ZOOM_ORANGE}" stroke-width="1.6" stroke-dasharray="5,3"/>'
    )
    pl15.place_pill(parts, (zx0 + zx1) / 2, zy1, L["zoom"], ZOOM_ORANGE, prefer="below", draw_dot=False)

    # Right-rail tags for M15 50% EQ and M15 DOL (Fib 0)
    rail15.append({"y": py15(leg["eq"]), "label": f"50% EQ {fmt_px(leg['eq'], True)}", "fill": "#dc2626", "fg": "#ffffff"})
    rail15.append({"y": py15(leg["ext_px"]), "label": f"M15 DOL {fmt_px(leg['ext_px'], True)}", "fill": CYAN_DARK, "fg": "#ffffff"})
    draw_right_rail_tags(parts, rail15, px1, m15_y0, m15_y1, y_ticks=yt15)

    # =================== PANEL 2: M1 EXECUTION ===================
    m1_y0, m1_y1 = 526.0, 1068.0
    m1_prices = [b[2] for b in m1_bars] + [b[3] for b in m1_bars] + [rec["entry"], rec["stop"], rec["target"]]
    if "reentry" in rec:
        r2 = rec["reentry"]
        m1_prices += [r2["entry"], r2["stop"], r2["target"]]
    if rec.get("ob"):
        m1_prices += [rec["ob"][1], rec["ob"][2]]
    if rec.get("choch_ob"):
        m1_prices += [rec["choch_ob"][1], rec["choch_ob"][2]]
    if rec.get("bos_ob"):
        m1_prices += [rec["bos_ob"][1], rec["bos_ob"][2]]
    hi1, lo1 = max(m1_prices), min(m1_prices)
    sp1 = max(hi1 - lo1, 100.0)
    y1_lo, y1_hi = lo1 - sp1 * 0.13, hi1 + sp1 * 0.14

    cx1, py1, bw1, yt1 = draw_panel_chrome(
        parts, m1_bars, px0, m1_y0, px1, m1_y1, y1_lo, y1_hi, L["m1_pb1"], True, date_fmt="hm", right_pad_bars=2.2
    )
    pl1 = LabelPlacer(px0, m1_y0, px1, m1_y1)
    rail1: list[dict] = []

    # Show M15 50% EQ line on M1 panel if it sits inside M1 price range!
    if y1_lo + sp1 * 0.04 <= leg["eq"] <= y1_hi - sp1 * 0.04:
        y_eq1 = py1(leg["eq"])
        parts.append(f'<line x1="{px0:.1f}" y1="{y_eq1:.1f}" x2="{px1:.1f}" y2="{y_eq1:.1f}" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="6,4" stroke-opacity="0.78"/>')
        rail1.append({"y": y_eq1, "label": f"M15 50% {fmt_px(leg['eq'], True)}", "fill": "#dc2626", "fg": "#ffffff"})

    # Draw M1 OB zones behind candles
    def draw_ob_rect(ob_tuple: list, x_end_i: int) -> tuple[float, float, float]:
        oi = ts_idx(m1_bars, ob_tuple[0])
        ox0 = cx1(oi) - bw1 / 2
        ox1 = max(ox0 + 48.0, cx1(min(len(m1_bars) - 1, x_end_i)) + bw1)
        yt, yb = py1(ob_tuple[2]), py1(ob_tuple[1])
        parts.append(
            f'<rect x="{ox0:.1f}" y="{yt:.1f}" width="{ox1 - ox0:.1f}" height="{max(3.0, yb - yt):.1f}" '
            f'fill="#000000" fill-opacity="0.10" stroke="{OB_EDGE}" stroke-width="1.1"/>'
        )
        ym = (yt + yb) / 2.0
        parts.append(f'<line x1="{ox0:.1f}" y1="{ym:.1f}" x2="{ox1:.1f}" y2="{ym:.1f}" stroke="{OB_EDGE}" stroke-width="0.85" stroke-dasharray="3,2"/>')
        return ox0, yt, yb

    end_ob_i = len(m1_bars) - 2
    ob_boxes = []
    if rec.get("choch_ob"):
        ox0, yt, yb = draw_ob_rect(rec["choch_ob"], end_ob_i)
        ob_boxes.append((ox0, yt, yb, L["choch_ob"], rec["choch_ob"]))
    if rec.get("bos_ob"):
        ox0, yt, yb = draw_ob_rect(rec["bos_ob"], end_ob_i)
        ob_boxes.append((ox0, yt, yb, L["bos_ob"], rec["bos_ob"]))
    if rec.get("ob"):
        ox0, yt, yb = draw_ob_rect(rec["ob"], end_ob_i)
        lbl_ob = f"{L['ob']} (50% MT)" if rec["type"] == "risk_mt50" else L["ob"]
        ob_boxes.append((ox0, yt, yb, lbl_ob, rec["ob"]))

    # Trade Position Box(es) behind candles
    anchor_ts = res.get("fill_ts") or rec.get("bos2") or rec["choch"]
    i_fill = ts_idx(m1_bars, anchor_ts)
    if "reentry" in rec:
        i_ex1 = ts_idx(m1_bars, res["exit_ts"])
        draw_trade_overlay(parts, cx1(i_fill), cx1(max(i_ex1, i_fill + 4)), px1, rec["entry"], rec["stop"], rec["target"], None, py1, L, True, [], prefix="S1 ", dimmed=True)
        r2 = rec["reentry"]
        i_f2 = ts_idx(m1_bars, r2["res"]["fill_ts"])
        i_e2 = ts_idx(m1_bars, r2["res"]["exit_ts"])
        be2 = round((r2["entry"] - 1.5 * r2["risk"]) / 5.0) * 5.0
        draw_trade_overlay(parts, cx1(i_f2), cx1(max(i_e2 + 2, i_f2 + 8)), px1, r2["entry"], r2["stop"], r2["target"], be2, py1, L, True, rail1, prefix="R2 ")
        # Trade 1 stop marker + pill later
    else:
        ex_ts = res.get("exit_ts") or res.get("cancel_ts")
        i_ex = ts_idx(m1_bars, ex_ts) if ex_ts else min(len(m1_bars) - 2, i_fill + 12)
        draw_trade_overlay(
            parts, cx1(i_fill), cx1(max(i_ex + 2, i_fill + 7)), px1,
            rec["entry"], rec["stop"], rec["target"], be_px, py1, L, True, rail1,
            dimmed=(rec["type"] == "veto_loc" or outcome == "cancel"),
        )

    # Draw M1 candles + register obstacles + reserve entry anchor dot so pills never sit on dots!
    draw_ohlc_candles(parts, m1_bars, cx1, py1, bw1, pl1)
    pl1.add_obstacle(cx1(i_fill) - 9, py1(rec["entry"]) - 9, cx1(i_fill) + 9, py1(rec["entry"]) + 9)

    # Mark M1 CHoCH line & pill
    i_prot = ts_idx(m1_bars, rec["prot"])
    i_ch = ts_idx(m1_bars, rec["choch"])
    ch_px = m1_bars[i_prot][2] if is_long else m1_bars[i_prot][3]
    ch_col = PROFIT if is_long else LOSS
    y_ch = py1(ch_px)
    parts.append(f'<line x1="{cx1(i_prot):.1f}" y1="{y_ch:.1f}" x2="{cx1(i_ch) + 10:.1f}" y2="{y_ch:.1f}" stroke="{ch_col}" stroke-width="1.7" stroke-dasharray="5,3"/>')
    pl1.add_hline(y_ch, cx1(i_prot), cx1(i_ch) + 10)
    pl1.place_pill(parts, (cx1(i_prot) + cx1(i_ch)) / 2, y_ch, f"{L['choch']} ({rec['choch'][11:16]})", ch_col, prefer="above" if is_long else "below")

    # Mark M1 BOS (for Sniper / Confirmation)
    if rec.get("bos2"):
        i_b2 = ts_idx(m1_bars, rec["bos2"])
        # Find swing high/low between choch and bos2
        seg = m1_bars[min(i_ch, i_b2) : max(i_ch + 1, i_b2)]
        if seg:
            if is_long:
                sw_i = min(i_ch, i_b2) + max(range(len(seg)), key=lambda j: seg[j][2])
                b2_px = m1_bars[sw_i][2]
            else:
                sw_i = min(i_ch, i_b2) + min(range(len(seg)), key=lambda j: seg[j][3])
                b2_px = m1_bars[sw_i][3]
            y_b2 = py1(b2_px)
            parts.append(f'<line x1="{cx1(sw_i):.1f}" y1="{y_b2:.1f}" x2="{cx1(i_b2) + 8:.1f}" y2="{y_b2:.1f}" stroke="{CYAN_DARK}" stroke-width="1.6" stroke-dasharray="4,3"/>')
            pl1.add_hline(y_b2, cx1(sw_i), cx1(i_b2) + 8)
            pl1.place_pill(parts, cx1(i_b2), y_b2, f"{L['m1_bos']} ({rec['bos2'][11:16]})", CYAN_DARK, prefer="above" if is_long else "below")

    # Place OB pills cleanly (zero overlap!)
    for ox0, yt, yb, lbl_ob, ob_t in ob_boxes:
        prefer_dir = "below" if is_long else "above"
        ay = yb if is_long else yt
        pl1.place_pill(parts, ox0 + 18, ay, f"{lbl_ob} ({fmt_px(ob_t[1], True)}–{fmt_px(ob_t[2], True)})", "#334155", prefer=prefer_dir)

    # Entry & exit markers + key event pills
    if "reentry" in rec:
        i_ex1 = ts_idx(m1_bars, res["exit_ts"])
        r2 = rec["reentry"]
        i_f2 = ts_idx(m1_bars, r2["res"]["fill_ts"])
        i_e2 = ts_idx(m1_bars, r2["res"]["exit_ts"])
        parts.append(f'<circle cx="{cx1(i_fill):.1f}" cy="{py1(rec["entry"]):.1f}" r="4.8" fill="{INK}" stroke="{BG}" stroke-width="1.5"/>')
        parts.append(f'<circle cx="{cx1(i_ex1):.1f}" cy="{py1(rec["stop"]):.1f}" r="4.8" fill="{LOSS}" stroke="{BG}" stroke-width="1.5"/>')
        pl1.place_pill(parts, cx1(i_ex1), py1(rec["stop"]), f"{L['s1']} (−1R)", LOSS, prefer="above")
        parts.append(f'<circle cx="{cx1(i_f2):.1f}" cy="{py1(r2["entry"]):.1f}" r="5.2" fill="{INK}" stroke="{BG}" stroke-width="1.6"/>')
        parts.append(f'<polygon points="{cx1(i_e2):.1f},{py1(r2["target"])-6:.1f} {cx1(i_e2)+6:.1f},{py1(r2["target"]):.1f} {cx1(i_e2):.1f},{py1(r2["target"])+6:.1f} {cx1(i_e2)-6:.1f},{py1(r2["target"]):.1f}" fill="{PROFIT}" stroke="{BG}" stroke-width="1.4"/>')
        pl1.place_pill(parts, cx1(i_e2), py1(r2["target"]), f"{L['r2']} (+3R)", PROFIT, prefer="below")
    elif rec["type"] == "veto_loc":
        pl1.place_pill(parts, cx1(i_fill), py1(rec["entry"]), f"{L['badge']['veto']} · Fib {rec['fib']:.3f}", "#be123c", prefer="above")
    elif outcome == "cancel":
        i_c = ts_idx(m1_bars, res["cancel_ts"])
        parts.append(f'<rect x="{cx1(i_c)-5:.1f}" y="{py1(rec["target"])-5:.1f}" width="10" height="10" fill="{AMBER_LINE}" stroke="{BG}" stroke-width="1.5"/>')
        pl1.place_pill(parts, cx1(i_c), py1(rec["target"]), L["badge"]["cancel"], AMBER, prefer="above")
    else:
        parts.append(f'<circle cx="{cx1(i_fill):.1f}" cy="{py1(rec["entry"]):.1f}" r="5.2" fill="{INK}" stroke="{BG}" stroke-width="1.6"/>')
        i_ex = ts_idx(m1_bars, res["exit_ts"])
        if outcome == "win":
            parts.append(f'<polygon points="{cx1(i_ex):.1f},{py1(rec["target"])-6.5:.1f} {cx1(i_ex)+6.5:.1f},{py1(rec["target"]):.1f} {cx1(i_ex):.1f},{py1(rec["target"])+6.5:.1f} {cx1(i_ex)-6.5:.1f},{py1(rec["target"]):.1f}" fill="{PROFIT}" stroke="{BG}" stroke-width="1.4"/>')
            pl1.place_pill(parts, cx1(i_ex), py1(rec["target"]), f"+3R ({res['exit_ts'][11:16]})", PROFIT, prefer="above" if is_long else "below")
        elif outcome == "be":
            parts.append(f'<circle cx="{cx1(i_ex):.1f}" cy="{py1(rec["entry"]):.1f}" r="5.5" fill="{AMBER_LINE}" stroke="{BG}" stroke-width="1.6"/>')
            pl1.place_pill(parts, cx1(i_ex), py1(rec["entry"]), f"BE 0R ({res['exit_ts'][11:16]})", AMBER, prefer="above")
        elif outcome == "loss":
            x_e, y_e = cx1(i_ex), py1(rec["stop"])
            parts.append(f'<line x1="{x_e-5:.1f}" y1="{y_e-5:.1f}" x2="{x_e+5:.1f}" y2="{y_e+5:.1f}" stroke="{LOSS}" stroke-width="2.4"/>')
            parts.append(f'<line x1="{x_e+5:.1f}" y1="{y_e-5:.1f}" x2="{x_e-5:.1f}" y2="{y_e+5:.1f}" stroke="{LOSS}" stroke-width="2.4"/>')
            pl1.place_pill(parts, x_e, y_e, f"Stop −1R ({res['exit_ts'][11:16]})", LOSS, prefer="below" if is_long else "above")

    draw_right_rail_tags(parts, rail1, px1, m1_y0, m1_y1, y_ticks=yt1)
    svg_footer(parts, W, H, foot, tone=f_tone)
    return "\n".join(parts)


def render_pb2_svg(case_id: str, rec: dict, bdata: dict, L: dict) -> str:
    W, H = 1440, 1180
    px0, px1 = 36.0, 1272.0
    m15_bars, m1_bars = bdata["m15"], bdata["m1"]
    is_chop = case_id == "pb2_12_chop"
    is_veto = rec.get("setup") == "veto_barrier"
    title, foot = L["pb2_meta"][case_id]

    if is_chop:
        b_txt, b_sty, f_tone = L["badge"]["chop"], "skip", "loss"
        sub = f"CME NQ/MNQ · {rec['day']} (ET) · FPFVG {rec['fpfvg']['lo']:,.2f}–{rec['fpfvg']['hi']:,.2f} · 5 {L['trav_lbl']} · Lockout 10:20 ET"
    else:
        res = rec["res"]
        outcome = res["outcome"]
        if is_veto:
            b_txt, b_sty, f_tone = L["badge"]["veto"], "skip", "loss"
        elif outcome == "win":
            b_txt, b_sty, f_tone = L["badge"]["win2"], "win", "win"
        elif outcome == "be":
            b_txt, b_sty, f_tone = L["badge"]["be"], "be", "warn"
        else:
            b_txt, b_sty, f_tone = L["badge"]["loss"], "loss", "loss"
        sub = (
            f"CME NQ/MNQ · {rec['day']} (ET) · {L['trig_lbl']} {rec['ts'][11:16]} · "
            f"{L['risk_lbl']} {rec['risk']:.2f} pts · BE +1R ({res['one_r']:,.2f}) · +2R ({res['two_r']:,.2f}) · "
            f"DOL: {rec['dol'][0]} ({rec['dol'][2]:.2f}R)"
        )

    parts = svg_header(W, H, title, sub, b_txt, b_sty)

    # =================== PANEL 1: M15 CONTEXT ===================
    m15_y0, m15_y1 = 104.0, 458.0
    p15 = [b[2] for b in m15_bars] + [b[3] for b in m15_bars]
    if not is_chop:
        # Include DOL on M15 unless wildly far (>2.2x M15 candle range)
        c15_span = max(p15) - min(p15)
        dol_px = rec["dol"][1]
        if abs(dol_px - sum(p15) / len(p15)) < max(c15_span * 1.8, 250.0):
            p15.append(dol_px)
    if rec.get("barrier_fvg"):
        p15 += [rec["barrier_fvg"]["lo"], rec["barrier_fvg"]["hi"]]
    if rec.get("safe_barrier"):
        p15 += [rec["safe_barrier"]["lo"], rec["safe_barrier"]["hi"]]
    hi15, lo15 = max(p15), min(p15)
    sp15 = max(hi15 - lo15, 60.0)
    y15_lo, y15_hi = lo15 - sp15 * 0.13, hi15 + sp15 * 0.14

    cx15, py15, bw15, yt15 = draw_panel_chrome(
        parts, m15_bars, px0, m15_y0, px1, m15_y1, y15_lo, y15_hi, L["m15_pb2"], False, date_fmt="dhm", right_pad_bars=2.5
    )
    pl15 = LabelPlacer(px0, m15_y0, px1, m15_y1)
    rail15: list[dict] = []

    # Draw 15m FVG barrier (for Veto Case 11 or safe 1.04R Case 2)
    if rec.get("barrier_fvg"):
        bf = rec["barrier_fvg"]
        yt, yb = py15(bf["hi"]), py15(bf["lo"])
        parts.append(f'<rect x="{px0:.1f}" y="{yt:.1f}" width="{px1 - px0:.1f}" height="{max(5.0, yb - yt):.1f}" fill="{PURPLE}" fill-opacity="0.16" stroke="{PURPLE}" stroke-width="1.2"/>')
        rail15.append({"y": (yt + yb) / 2, "label": f"15m FVG ({bf['r_dist']:.2f}R)", "fill": PURPLE, "fg": "#ffffff"})
    if rec.get("safe_barrier"):
        sb = rec["safe_barrier"]
        yt, yb = py15(sb["hi"]), py15(sb["lo"])
        parts.append(f'<rect x="{px0:.1f}" y="{yt:.1f}" width="{px1 - px0:.1f}" height="{max(5.0, yb - yt):.1f}" fill="{CYAN}" fill-opacity="0.13" stroke="{CYAN_DARK}" stroke-width="1.1"/>')
        rail15.append({"y": (yt + yb) / 2, "label": sb["label"], "fill": CYAN_DARK, "fg": "#ffffff"})

    # Draw Session Opens on M15 (subtle dashed lines + de-stacked right-rail tags!)
    open_colors = {"00:00": "#d97706", "08:30": "#64748b", "09:30": "#334155", "13:30": "#0e7490"}
    for clk, opx in rec.get("opens", {}).items():
        if y15_lo <= opx <= y15_hi:
            yo = py15(opx)
            oc = open_colors.get(clk, "#64748b")
            parts.append(f'<line x1="{px0:.1f}" y1="{yo:.1f}" x2="{px1:.1f}" y2="{yo:.1f}" stroke="{oc}" stroke-width="1.0" stroke-dasharray="3,3" stroke-opacity="0.72"/>')
            rail15.append({"y": yo, "label": f"{clk} {opx:,.2f}", "fill": oc, "fg": "#ffffff"})

    # External DOL line on M15
    if not is_chop:
        dol_lbl, dol_px, dol_r = rec["dol"]
        if y15_lo <= dol_px <= y15_hi:
            yd = py15(dol_px)
            parts.append(f'<line x1="{px0:.1f}" y1="{yd:.1f}" x2="{px1:.1f}" y2="{yd:.1f}" stroke="{PURPLE}" stroke-width="1.6" stroke-dasharray="6,3"/>')
            rail15.append({"y": yd, "label": f"DOL {dol_px:,.2f}", "fill": PURPLE, "fg": "#ffffff"})
            pl15.add_hline(yd, px0, px1)
        else:
            # Show clean DOL pointer pill at top/bottom corner when DOL is far away (e.g. 9.88R or 15.33R!)
            yd_edge = m15_y0 + 18 if dol_px > y15_hi else m15_y1 - 18
            arrow = "↑" if dol_px > y15_hi else "↓"
            parts.append(f'<rect x="{px0 + 8:.1f}" y="{yd_edge - 11:.1f}" width="275" height="22" rx="5" fill="#f5f3ff" stroke="{PURPLE}" stroke-width="1.2"/>')
            parts.append(f'<text x="{px0 + 18:.1f}" y="{yd_edge + 4:.1f}" font-size="10.5" font-weight="700" fill="{PURPLE}">{arrow} DOL: {esc(dol_lbl)} ({dol_px:,.2f} · {dol_r:.2f}R)</text>')

    draw_ohlc_candles(parts, m15_bars, cx15, py15, bw15, pl15)

    # Orange dashed Zoom M1 box on M15
    i_z1 = ts_idx(m15_bars, m1_bars[0][0])
    i_z2 = ts_idx(m15_bars, m1_bars[-1][0])
    z_slice = m15_bars[min(i_z1, i_z2) : max(i_z1, i_z2) + 1]
    z_hi, z_lo = max(b[2] for b in z_slice), min(b[3] for b in z_slice)
    zx0 = cx15(min(i_z1, i_z2)) - bw15 / 2 - 5
    zx1 = cx15(max(i_z1, i_z2)) + bw15 / 2 + 5
    zy0, zy1 = py15(z_hi) - 7, py15(z_lo) + 7
    parts.append(
        f'<rect x="{zx0:.1f}" y="{zy0:.1f}" width="{zx1 - zx0:.1f}" height="{zy1 - zy0:.1f}" rx="5" '
        f'fill="#c2410c" fill-opacity="0.06" stroke="{ZOOM_ORANGE}" stroke-width="1.6" stroke-dasharray="5,3"/>'
    )
    pl15.place_pill(parts, (zx0 + zx1) / 2, zy1, L["zoom"], ZOOM_ORANGE, prefer="below", draw_dot=False)
    draw_right_rail_tags(parts, rail15, px1, m15_y0, m15_y1, y_ticks=yt15)

    # =================== PANEL 2: M1 EXECUTION ===================
    m1_y0, m1_y1 = 526.0, 1068.0
    p1 = [b[2] for b in m1_bars] + [b[3] for b in m1_bars]
    if is_chop:
        p1 += [rec["wall_x"], rec["wall_y"]]
    else:
        res = rec["res"]
        p1 += [rec["entry"], rec["stop"], res["two_r"]]
        if rec.get("fpfvg"):
            p1 += [rec["fpfvg"]["lo"], rec["fpfvg"]["hi"]]
        if rec.get("barrier_fvg"):
            p1 += [rec["barrier_fvg"]["lo"], rec["barrier_fvg"]["hi"]]
    hi1, lo1 = max(p1), min(p1)
    sp1 = max(hi1 - lo1, 35.0)
    y1_lo, y1_hi = lo1 - sp1 * 0.13, hi1 + sp1 * 0.14

    cx1, py1, bw1, yt1 = draw_panel_chrome(
        parts, m1_bars, px0, m1_y0, px1, m1_y1, y1_lo, y1_hi, L["m1_chop"] if is_chop else L["m1_pb2"], False, date_fmt="hm", right_pad_bars=2.2
    )
    pl1 = LabelPlacer(px0, m1_y0, px1, m1_y1)
    rail1: list[dict] = []

    vis_opens = [(clk, opx) for clk, opx in rec.get("opens", {}).items() if y1_lo + sp1 * 0.04 <= opx <= y1_hi - sp1 * 0.04]
    vis_opens.sort(key=lambda t: t[1], reverse=True)
    for clk, opx in vis_opens:
        yo = py1(opx)
        oc = open_colors.get(clk, "#64748b")
        parts.append(f'<line x1="{px0:.1f}" y1="{yo:.1f}" x2="{px1:.1f}" y2="{yo:.1f}" stroke="{oc}" stroke-width="0.95" stroke-dasharray="3,3" stroke-opacity="0.72"/>')

    def draw_open_badges_clean() -> None:
        last_y = -999.0
        for clk, opx in vis_opens:
            yo = py1(opx)
            oc = open_colors.get(clk, "#64748b")
            y_lbl = yo
            if abs(y_lbl - last_y) < 17.5:
                y_lbl = last_y + 17.5
            last_y = y_lbl
            parts.append(f'<rect x="{px0 + 4:.1f}" y="{y_lbl - 8.5:.1f}" width="92" height="16.0" rx="3.5" fill="{BG}" fill-opacity="0.96" stroke="{oc}" stroke-width="0.95"/>')
            parts.append(f'<text x="{px0 + 9:.1f}" y="{y_lbl + 3.0:.1f}" font-size="9.0" font-weight="700" fill="{oc}">{clk} {opx:,.2f}</text>')
            pl1.add_obstacle(px0 + 2, y_lbl - 10, px0 + 98, y_lbl + 10)

    # Case-specific zones behind candles
    zone_pills: list[tuple[float, float, str, str, str]] = []
    if is_chop:
        # AM Walls X & Y
        yx, yy = py1(rec["wall_x"]), py1(rec["wall_y"])
        parts.append(f'<line x1="{px0:.1f}" y1="{yx:.1f}" x2="{px1:.1f}" y2="{yx:.1f}" stroke="{CYAN_DARK}" stroke-width="1.5" stroke-dasharray="5,3"/>')
        parts.append(f'<line x1="{px0:.1f}" y1="{yy:.1f}" x2="{px1:.1f}" y2="{yy:.1f}" stroke="{CYAN_DARK}" stroke-width="1.5" stroke-dasharray="5,3"/>')
        rail1.append({"y": yx, "label": f"X {rec['wall_x']:,.2f}", "fill": CYAN_DARK, "fg": "#ffffff"})
        rail1.append({"y": yy, "label": f"Y {rec['wall_y']:,.2f}", "fill": CYAN_DARK, "fg": "#ffffff"})
        f = rec["fpfvg"]
        i_f = ts_idx(m1_bars, f["c2"])
        yt, yb = py1(f["hi"]), py1(f["lo"])
        parts.append(f'<rect x="{cx1(i_f):.1f}" y="{yt:.1f}" width="{px1 - cx1(i_f) - 10:.1f}" height="{max(4.0, yb - yt):.1f}" fill="#f23645" fill-opacity="0.16" stroke="#f23645" stroke-width="1.1"/>')
        draw_ohlc_candles(parts, m1_bars, cx1, py1, bw1, pl1)
        draw_open_badges_clean()
        pl1.place_pill(parts, cx1(i_f) + 20, yt, f"{L['fpfvg']} ({f['lo']:,.2f}–{f['hi']:,.2f})", LOSS, prefer="above")
        for idx_t, (t_ts, _, t_px) in enumerate(rec["traversals"], start=1):
            it = ts_idx(m1_bars, t_ts)
            xt, yt_p = cx1(it), py1(t_px)
            is_lock = idx_t == 2
            col = LOSS if is_lock else AMBER_LINE
            parts.append(f'<circle cx="{xt:.1f}" cy="{yt_p:.1f}" r="{"5.5" if is_lock else "4.3"}" fill="{col}" stroke="{BG}" stroke-width="1.4"/>')
            if is_lock:
                pl1.place_pill(parts, xt, yt_p, f"{L['chop_lock']} ({t_ts[11:16]})", LOSS, prefer="below")
            elif idx_t in (1, 5):
                pl1.place_pill(parts, xt, yt_p, f"#{idx_t}", AMBER, prefer="above" if idx_t == 1 else "below")
        draw_right_rail_tags(parts, rail1, px1, m1_y0, m1_y1, y_ticks=yt1)
        svg_footer(parts, W, H, foot, tone=f_tone)
        return "\n".join(parts)

    # Non-chop NQ setups: draw zones first
    is_long = rec["dir"] == "long"
    i_trig = ts_idx(m1_bars, rec["ts"])
    res = rec["res"]
    i_ex = ts_idx(m1_bars, res["exit_ts"]) if res.get("exit_ts") else min(len(m1_bars) - 2, i_trig + 12)

    if rec.get("fpfvg"):
        f = rec["fpfvg"]
        i_f = ts_idx(m1_bars, f["c2"])
        xf0 = cx1(i_f) - bw1 / 2
        xf1 = min(px1 - 12, cx1(max(i_ex, i_trig + 10)) + 16)
        yt, yb = py1(f["hi"]), py1(f["lo"])
        parts.append(f'<rect x="{xf0:.1f}" y="{yt:.1f}" width="{max(40.0, xf1 - xf0):.1f}" height="{max(4.0, yb - yt):.1f}" fill="#f23645" fill-opacity="0.14" stroke="#f23645" stroke-width="1.15"/>')
        ym = (yt + yb) / 2
        parts.append(f'<line x1="{xf0:.1f}" y1="{ym:.1f}" x2="{xf1:.1f}" y2="{ym:.1f}" stroke="#f23645" stroke-width="0.9" stroke-dasharray="3,2"/>')
        zone_pills.append((xf0 + 22, yt if is_long else yb, f"{L['fpfvg']} ({f['lo']:,.2f}–{f['hi']:,.2f})", LOSS, "below" if is_long else "above"))

    if rec.get("inv_fvg"):
        iv = rec["inv_fvg"]
        i_iv = ts_idx(m1_bars, iv["c2"])
        x0_iv = cx1(i_iv) - bw1 / 2
        x1_iv = cx1(min(len(m1_bars) - 2, i_trig + 6))
        yt, yb = py1(iv["hi"]), py1(iv["lo"])
        parts.append(f'<rect x="{x0_iv:.1f}" y="{yt:.1f}" width="{max(32.0, x1_iv - x0_iv):.1f}" height="{max(4.0, yb - yt):.1f}" fill="#f59e0b" fill-opacity="0.16" stroke="#d97706" stroke-width="1.1"/>')
        zone_pills.append((x0_iv + 14, yb if is_long else yt, f"{L['ifvg']} ({iv['c2'][11:16]})", AMBER, "below" if is_long else "above"))

    if rec.get("cont_fvg"):
        cf = rec["cont_fvg"]
        i_cf = ts_idx(m1_bars, cf["c2"])
        x0_c = cx1(i_cf) - bw1 / 2
        x1_c = cx1(min(len(m1_bars) - 2, i_ex + 3))
        yt, yb = py1(cf["hi"]), py1(cf["lo"])
        parts.append(f'<rect x="{x0_c:.1f}" y="{yt:.1f}" width="{max(36.0, x1_c - x0_c):.1f}" height="{max(4.0, yb - yt):.1f}" fill="{CYAN}" fill-opacity="0.15" stroke="{CYAN_DARK}" stroke-width="1.15"/>')
        zone_pills.append((x0_c + 16, yb, f"{L['cont_fvg']} ({cf['lo']:,.2f}–{cf['hi']:,.2f})", CYAN_DARK, "below"))

    if rec.get("bpr"):
        f1, f2, bp = rec["fvg1"], rec["fvg2"], rec["bpr"]
        i1, i2 = ts_idx(m1_bars, f1["c2"]), ts_idx(m1_bars, f2["c2"])
        xb_end = cx1(min(len(m1_bars) - 2, i_ex + 2))
        parts.append(f'<rect x="{cx1(i1):.1f}" y="{py1(f1["hi"]):.1f}" width="{max(30.0, xb_end - cx1(i1)):.1f}" height="{max(3.0, py1(f1["lo"]) - py1(f1["hi"])):.1f}" fill="#f23645" fill-opacity="0.09" stroke="#f23645" stroke-width="0.9" stroke-dasharray="3,2"/>')
        parts.append(f'<rect x="{cx1(i2):.1f}" y="{py1(f2["hi"]):.1f}" width="{max(30.0, xb_end - cx1(i2)):.1f}" height="{max(3.0, py1(f2["lo"]) - py1(f2["hi"])):.1f}" fill="{CYAN}" fill-opacity="0.11" stroke="{CYAN_DARK}" stroke-width="0.9" stroke-dasharray="3,2"/>')
        parts.append(f'<rect x="{cx1(i2):.1f}" y="{py1(bp["hi"]):.1f}" width="{max(30.0, xb_end - cx1(i2)):.1f}" height="{max(5.0, py1(bp["lo"]) - py1(bp["hi"])):.1f}" fill="{PURPLE}" fill-opacity="0.22" stroke="{PURPLE}" stroke-width="1.4"/>')
        zone_pills.append((cx1(i2) + 18, py1(bp["lo"]), f"{L['bpr']} ({bp['lo']:,.2f}–{bp['hi']:,.2f})", PURPLE, "below"))

    if rec.get("bb"):
        bb, fv = rec["bb"], rec["fvg"]
        ib, ifv = ts_idx(m1_bars, bb["ts"]), ts_idx(m1_bars, fv["c2"])
        xe = cx1(min(len(m1_bars) - 2, i_ex + 2))
        parts.append(f'<rect x="{cx1(ib):.1f}" y="{py1(bb["hi"]):.1f}" width="{max(36.0, xe - cx1(ib)):.1f}" height="{max(4.0, py1(bb["lo"]) - py1(bb["hi"])):.1f}" fill="#ff9800" fill-opacity="0.18" stroke="#d97706" stroke-width="1.2"/>')
        parts.append(f'<rect x="{cx1(ifv):.1f}" y="{py1(fv["hi"]):.1f}" width="{max(36.0, xe - cx1(ifv)):.1f}" height="{max(4.0, py1(fv["lo"]) - py1(fv["hi"])):.1f}" fill="{CYAN}" fill-opacity="0.15" stroke="{CYAN_DARK}" stroke-width="1.0" stroke-dasharray="3,2"/>')
        zone_pills.append((cx1(ib) + 20, py1(bb["hi"]), f"{L['breaker']} ({bb['lo']:,.2f}–{bb['hi']:,.2f})", AMBER, "above"))

    if rec.get("news_fvg"):
        nf = rec["news_fvg"]
        i_nf = ts_idx(m1_bars, nf["c2"])
        xe = cx1(min(len(m1_bars) - 2, i_ex + 3))
        yt, yb = py1(nf["hi"]), py1(nf["lo"])
        parts.append(f'<rect x="{cx1(i_nf) - bw1/2:.1f}" y="{yt:.1f}" width="{max(40.0, xe - cx1(i_nf)):.1f}" height="{max(4.0, yb - yt):.1f}" fill="{CYAN}" fill-opacity="0.16" stroke="{CYAN_DARK}" stroke-width="1.2"/>')
        parts.append(f'<line x1="{cx1(i_nf) - bw1/2:.1f}" y1="{py1(nf["ce"]):.1f}" x2="{xe:.1f}" y2="{py1(nf["ce"]):.1f}" stroke="{CYAN_DARK}" stroke-width="0.9" stroke-dasharray="3,2"/>')
        zone_pills.append((cx1(i_nf) + 16, yb, f"{L['news_fvg']} ({nf['lo']:,.2f}–{nf['hi']:,.2f})", CYAN_DARK, "below"))

    if rec.get("barrier_fvg"):
        bf = rec["barrier_fvg"]
        yt, yb = py1(bf["hi"]), py1(bf["lo"])
        parts.append(f'<rect x="{px0:.1f}" y="{yt:.1f}" width="{px1 - px0:.1f}" height="{max(6.0, yb - yt):.1f}" fill="{PURPLE}" fill-opacity="0.20" stroke="{PURPLE}" stroke-width="1.35"/>')
        zone_pills.append((cx1(max(4, i_trig - 14)), yb, f"{L['barrier']} ({bf['lo']:,.2f}–{bf['hi']:,.2f})", PURPLE, "below"))

    if rec.get("safe_barrier") and y1_lo <= rec["safe_barrier"]["hi"] <= y1_hi:
        sb = rec["safe_barrier"]
        yt, yb = max(m1_y0, py1(sb["hi"])), min(m1_y1, py1(sb["lo"]))
        parts.append(f'<rect x="{px0:.1f}" y="{yt:.1f}" width="{px1 - px0:.1f}" height="{max(4.0, yb - yt):.1f}" fill="{CYAN}" fill-opacity="0.11" stroke="{CYAN_DARK}" stroke-width="1.0" stroke-dasharray="4,3"/>')
        zone_pills.append((cx1(max(5, i_trig - 12)), yt, L["safe_bar"], CYAN_DARK, "below"))

    # Trade Position Box behind candles
    draw_trade_overlay(
        parts, cx1(i_trig), cx1(max(i_ex + 2, i_trig + 7)), px1,
        rec["entry"], rec["stop"], res["two_r"], res["one_r"], py1, L, False, rail1,
        dimmed=is_veto,
    )

    draw_ohlc_candles(parts, m1_bars, cx1, py1, bw1, pl1, highlight_idx=i_trig)
    draw_open_badges_clean()
    pl1.add_obstacle(cx1(i_trig) - 9, py1(rec["entry"]) - 9, cx1(i_trig) + 9, py1(rec["entry"]) + 9)

    # Optional sweep & structure markers
    if rec.get("swept") and isinstance(rec["swept"], list) and len(rec["swept"]) >= 2:
        sw_lbl, sw_px = rec["swept"][0], float(rec["swept"][1])
        if y1_lo <= sw_px <= y1_hi:
            ys = py1(sw_px)
            i_sw = ts_idx(m1_bars, rec["swept"][2]) if isinstance(rec["swept"][2], str) else max(2, i_trig - 6)
            parts.append(f'<line x1="{cx1(max(0, i_sw - 10)):.1f}" y1="{ys:.1f}" x2="{cx1(min(len(m1_bars)-1, i_sw + 4)):.1f}" y2="{ys:.1f}" stroke="{PURPLE}" stroke-width="1.4" stroke-dasharray="4,3"/>')
            pl1.add_hline(ys, cx1(max(0, i_sw - 10)), cx1(min(len(m1_bars) - 1, i_sw + 4)))
            pl1.place_pill(parts, cx1(i_sw), ys, f"{L['sweep']} {sw_lbl}", PURPLE, prefer="above" if not is_long else "below")

    if rec.get("sweep") and isinstance(rec["sweep"], dict):
        sw = rec["sweep"]
        i_sw = ts_idx(m1_bars, sw["b_ts"])
        pl1.place_pill(parts, cx1(i_sw), py1(sw["b_px"]), L["sweep"], PURPLE, prefer="above")

    if rec.get("struct_lvl"):
        sl_lbl, sl_px = rec["struct_lvl"]
        if y1_lo <= sl_px <= y1_hi:
            ysl = py1(sl_px)
            parts.append(f'<line x1="{cx1(max(0, i_trig - 14)):.1f}" y1="{ysl:.1f}" x2="{cx1(i_trig) + 8:.1f}" y2="{ysl:.1f}" stroke="#475569" stroke-width="1.35" stroke-dasharray="4,3"/>')
            pl1.add_hline(ysl, cx1(max(0, i_trig - 14)), cx1(i_trig) + 8)
            pl1.place_pill(parts, cx1(max(2, i_trig - 7)), ysl, f"{L['bos']} ({sl_lbl})", "#475569", prefer="above" if is_long else "below")

    if rec.get("wait_bar"):
        i_wb = ts_idx(m1_bars, rec["wait_bar"])
        wb_y = py1(m1_bars[i_wb][2] if not is_long else m1_bars[i_wb][3])
        pl1.place_pill(parts, cx1(i_wb), wb_y, L["wait_bar"], AMBER, prefer="above" if not is_long else "below")

    # Place all zone pills with collision avoidance
    for ax, ay, txt, col, pref in zone_pills:
        pl1.place_pill(parts, ax, ay, txt, col, prefer=pref)

    # Entry & Exit markers
    parts.append(f'<circle cx="{cx1(i_trig):.1f}" cy="{py1(rec["entry"]):.1f}" r="5.2" fill="{INK}" stroke="{BG}" stroke-width="1.6"/>')
    if is_veto:
        x_e, y_e = cx1(i_ex), py1(rec["stop"])
        parts.append(f'<line x1="{x_e-5:.1f}" y1="{y_e-5:.1f}" x2="{x_e+5:.1f}" y2="{y_e+5:.1f}" stroke="{LOSS}" stroke-width="2.3"/>')
        parts.append(f'<line x1="{x_e+5:.1f}" y1="{y_e-5:.1f}" x2="{x_e-5:.1f}" y2="{y_e+5:.1f}" stroke="{LOSS}" stroke-width="2.3"/>')
        pl1.place_pill(parts, cx1(i_trig), py1(rec["entry"]), L["badge"]["veto"], "#be123c", prefer="above")
    elif res["outcome"] == "win":
        parts.append(f'<polygon points="{cx1(i_ex):.1f},{py1(res["two_r"])-6.5:.1f} {cx1(i_ex)+6.5:.1f},{py1(res["two_r"]):.1f} {cx1(i_ex):.1f},{py1(res["two_r"])+6.5:.1f} {cx1(i_ex)-6.5:.1f},{py1(res["two_r"]):.1f}" fill="{PROFIT}" stroke="{BG}" stroke-width="1.4"/>')
        pl1.place_pill(parts, cx1(i_ex), py1(res["two_r"]), f"+2R ({res['exit_ts'][11:16]})", PROFIT, prefer="above" if is_long else "below")
    elif res["outcome"] == "be":
        parts.append(f'<circle cx="{cx1(i_ex):.1f}" cy="{py1(rec["entry"]):.1f}" r="5.5" fill="{AMBER_LINE}" stroke="{BG}" stroke-width="1.6"/>')
        pl1.place_pill(parts, cx1(i_ex), py1(rec["entry"]), f"BE 0R ({res['exit_ts'][11:16]})", AMBER, prefer="above")
    elif res["outcome"] == "loss":
        x_e, y_e = cx1(i_ex), py1(rec["stop"])
        parts.append(f'<line x1="{x_e-5:.1f}" y1="{y_e-5:.1f}" x2="{x_e+5:.1f}" y2="{y_e+5:.1f}" stroke="{LOSS}" stroke-width="2.4"/>')
        parts.append(f'<line x1="{x_e+5:.1f}" y1="{y_e-5:.1f}" x2="{x_e-5:.1f}" y2="{y_e+5:.1f}" stroke="{LOSS}" stroke-width="2.4"/>')
        pl1.place_pill(parts, x_e, y_e, f"Stop −1R ({res['exit_ts'][11:16]})", LOSS, prefer="below" if is_long else "above")

    draw_right_rail_tags(parts, rail1, px1, m1_y0, m1_y1, y_ticks=yt1)
    svg_footer(parts, W, H, foot, tone=f_tone)
    return "\n".join(parts)


def render_g32_svg(rec: dict, bdata: dict, L: dict) -> str:
    W, H = 1440, 1320
    px0, px1 = 36.0, 1272.0
    h4_bars, m15_bars, m1_bars = bdata["h4"], bdata["m15"], bdata["m1"]
    is_long = rec["direction"] == "long"

    parts = svg_header(W, H, L["g32_title"], L["g32_sub"], L["badge"]["win3"], "win")

    # ---- Panel 1: H4 (y=102..386) ----
    y4_0, y4_1 = 102.0, 386.0
    hi4 = max([b[2] for b in h4_bars] + [rec["dol_lvl"]])
    lo4 = min(b[3] for b in h4_bars)
    sp4 = max(hi4 - lo4, 80.0)
    cx4, py4, bw4, yt4 = draw_panel_chrome(parts, h4_bars, px0, y4_0, px1, y4_1, lo4 - sp4 * 0.12, hi4 + sp4 * 0.14, L["h4"], False, date_fmt="dhm", right_pad_bars=2.0)
    pl4 = LabelPlacer(px0, y4_0, px1, y4_1)
    rail4: list[dict] = []
    draw_ohlc_candles(parts, h4_bars, cx4, py4, bw4, pl4)
    i_dol = ts_idx(h4_bars, rec["dol_ts"])
    yd = py4(rec["dol_lvl"])
    parts.append(f'<line x1="{cx4(i_dol):.1f}" y1="{yd:.1f}" x2="{px1:.1f}" y2="{yd:.1f}" stroke="{PURPLE}" stroke-width="1.65" stroke-dasharray="6,3"/>')
    rail4.append({"y": yd, "label": f"H4 BSL {rec['dol_lvl']:,.2f}", "fill": PURPLE, "fg": "#ffffff"})
    i_now4 = ts_idx(h4_bars, rec["filled_ts"])
    parts.append(f'<rect x="{cx4(i_now4) - bw4/2 - 5:.1f}" y="{py4(h4_bars[i_now4][2]) - 6:.1f}" width="{bw4 + 10:.1f}" height="{(py4(h4_bars[i_now4][3]) - py4(h4_bars[i_now4][2])) + 12:.1f}" rx="4" fill="#c2410c" fill-opacity="0.06" stroke="{ZOOM_ORANGE}" stroke-width="1.5" stroke-dasharray="4,3"/>')
    pl4.place_pill(parts, cx4(i_dol) + 32, yd, f"H4 {L['dol']} (BSL · {rec['dol_lvl']:,.2f})", PURPLE, prefer="above")
    draw_right_rail_tags(parts, rail4, px1, y4_0, y4_1, y_ticks=yt4)

    # ---- Panel 2: M15 with Canonical Red/Green Fibo + OTE FVG (y=446..752) ----
    y15_0, y15_1 = 446.0, 752.0
    hi15 = max([b[2] for b in m15_bars] + [rec["m15_hi"]])
    lo15 = min([b[3] for b in m15_bars] + [rec["m15_lo"]])
    sp15 = max(hi15 - lo15, 40.0)
    cx15, py15, bw15, yt15 = draw_panel_chrome(parts, m15_bars, px0, y15_0, px1, y15_1, lo15 - sp15 * 0.14, hi15 + sp15 * 0.14, L["m15_g32"], False, date_fmt="dhm", right_pad_bars=4.2)
    pl15 = LabelPlacer(px0, y15_0, px1 - 44, y15_1)
    rail15: list[dict] = []

    i_lo15, i_hi15 = ts_idx(m15_bars, rec["m15_lo_ts"]), ts_idx(m15_bars, rec["m15_hi_ts"])
    fib_x1 = cx15(max(0, min(i_lo15, i_hi15)))
    fib_x2 = min(px1 - 46.0, cx15(len(m15_bars) - 1) + 12.0)
    draw_canonical_fibo(parts, fib_x1, fib_x2, rec["m15_hi"], rec["m15_lo"], py15, L, pl15)

    i_f15 = ts_idx(m15_bars, rec["fvg15_ts"])
    yf_t, yf_b = py15(rec["fvg15_top"]), py15(rec["fvg15_bot"])
    parts.append(f'<rect x="{cx15(i_f15):.1f}" y="{yf_t:.1f}" width="{max(40.0, fib_x2 - cx15(i_f15)):.1f}" height="{max(5.0, yf_b - yf_t):.1f}" fill="{CYAN}" fill-opacity="0.22" stroke="{CYAN_DARK}" stroke-width="1.3"/>')

    draw_ohlc_candles(parts, m15_bars, cx15, py15, bw15, pl15)
    pl15.place_pill(parts, cx15(min(len(m15_bars) - 4, i_f15 + 10)), yf_b, f"M15 OTE FVG ({rec['fvg15_bot']:,.2f}–{rec['fvg15_top']:,.2f})", CYAN_DARK, prefer="below")

    i_z1, i_z2 = ts_idx(m15_bars, m1_bars[0][0]), ts_idx(m15_bars, m1_bars[-1][0])
    zs = m15_bars[min(i_z1, i_z2) : max(i_z1, i_z2) + 1]
    zx0, zx1 = cx15(min(i_z1, i_z2)) - bw15 / 2 - 5, cx15(max(i_z1, i_z2)) + bw15 / 2 + 5
    zy0, zy1 = py15(max(b[2] for b in zs)) - 6, py15(min(b[3] for b in zs)) + 6
    parts.append(f'<rect x="{zx0:.1f}" y="{zy0:.1f}" width="{zx1 - zx0:.1f}" height="{zy1 - zy0:.1f}" rx="5" fill="#c2410c" fill-opacity="0.06" stroke="{ZOOM_ORANGE}" stroke-width="1.6" stroke-dasharray="5,3"/>')
    pl15.place_pill(parts, (zx0 + zx1) / 2, zy0, L["zoom"], ZOOM_ORANGE, prefer="above", draw_dot=False)
    rail15.append({"y": (yf_t + yf_b) / 2, "label": f"OTE FVG {rec['fvg15_top']:,.2f}", "fill": CYAN_DARK, "fg": "#ffffff"})
    draw_right_rail_tags(parts, rail15, px1, y15_0, y15_1, y_ticks=yt15)

    # ---- Panel 3: M1 Execution (y=812..1208) ----
    y1_0, y1_1 = 812.0, 1208.0
    p1 = [b[2] for b in m1_bars] + [b[3] for b in m1_bars] + [rec["entry"], rec["stop"], rec["tp_px"], rec["fvg15_bot"]]
    hi1, lo1 = max(p1), min(p1)
    sp1 = max(hi1 - lo1, 20.0)
    cx1, py1, bw1, yt1 = draw_panel_chrome(parts, m1_bars, px0, y1_0, px1, y1_1, lo1 - sp1 * 0.12, hi1 + sp1 * 0.13, L["m1_g32"], False, date_fmt="hm", right_pad_bars=2.2)
    pl1 = LabelPlacer(px0, y1_0, px1, y1_1)
    rail1: list[dict] = []

    parts.append(f'<rect x="{px0:.1f}" y="{py1(rec["fvg15_top"]):.1f}" width="{px1 - px0:.1f}" height="{py1(rec["fvg15_bot"]) - py1(rec["fvg15_top"]):.1f}" fill="{CYAN}" fill-opacity="0.11"/>')
    i_f1 = ts_idx(m1_bars, rec["fvg1_ts"])
    i_fill = ts_idx(m1_bars, rec["filled_ts"])
    i_tp = ts_idx(m1_bars, rec["tp_ts"])
    parts.append(f'<rect x="{cx1(i_f1) - bw1/2:.1f}" y="{py1(rec["fvg1_top"]):.1f}" width="{max(44.0, cx1(i_fill + 4) - cx1(i_f1)):.1f}" height="{py1(rec["fvg1_bot"]) - py1(rec["fvg1_top"]):.1f}" fill="#000000" fill-opacity="0.10" stroke="{OB_EDGE}" stroke-width="1.1"/>')

    draw_trade_overlay(parts, cx1(i_fill), cx1(max(i_tp + 2, i_fill + 7)), px1, rec["entry"], rec["stop"], rec["tp_px"], rec["be_px"], py1, L, False, rail1)
    draw_ohlc_candles(parts, m1_bars, cx1, py1, bw1, pl1)
    pl1.add_obstacle(cx1(i_fill) - 9, py1(rec["entry"]) - 9, cx1(i_fill) + 9, py1(rec["entry"]) + 9)

    i_sw, i_ch = ts_idx(m1_bars, rec["choch_sw_ts"]), ts_idx(m1_bars, rec["choch_ts"])
    ych = py1(rec["choch_lvl"])
    parts.append(f'<line x1="{cx1(i_sw):.1f}" y1="{ych:.1f}" x2="{cx1(i_ch) + 10:.1f}" y2="{ych:.1f}" stroke="{PROFIT}" stroke-width="1.7" stroke-dasharray="5,3"/>')
    pl1.add_hline(ych, cx1(i_sw), cx1(i_ch) + 10)
    pl1.place_pill(parts, (cx1(i_sw) + cx1(i_ch)) / 2, ych, f"M1 {L['choch']} ({rec['choch_ts'][11:16]})", PROFIT, prefer="above")
    pl1.place_pill(parts, cx1(i_f1), py1(rec["fvg1_bot"]), "M15 OTE POI + M1 FVG", CYAN_DARK, prefer="below")

    parts.append(f'<circle cx="{cx1(i_fill):.1f}" cy="{py1(rec["entry"]):.1f}" r="5.2" fill="{INK}" stroke="{BG}" stroke-width="1.6"/>')
    parts.append(f'<polygon points="{cx1(i_tp):.1f},{py1(rec["tp_px"])-6.5:.1f} {cx1(i_tp)+6.5:.1f},{py1(rec["tp_px"]):.1f} {cx1(i_tp):.1f},{py1(rec["tp_px"])+6.5:.1f} {cx1(i_tp)-6.5:.1f},{py1(rec["tp_px"]):.1f}" fill="{PROFIT}" stroke="{BG}" stroke-width="1.4"/>')
    pl1.place_pill(parts, cx1(i_tp), py1(rec["tp_px"]), f"+3R ({rec['tp_ts'][11:16]})", PROFIT, prefer="above")
    draw_right_rail_tags(parts, rail1, px1, y1_0, y1_1, y_ticks=yt1)
    svg_footer(parts, W, H, L["g32_foot"], tone="win")
    return "\n".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--bars", type=Path, required=True)
    ap.add_argument("--svg-dir", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--ledger-out", type=Path, required=True)
    ap.add_argument("--skip-chrome", action="store_true", help="Generate SVGs + ledger only (rasterize separately)")
    args = ap.parse_args()

    man = json.loads(args.manifest.read_text(encoding="utf-8"))
    bars = json.loads(args.bars.read_text(encoding="utf-8"))
    args.svg_dir.mkdir(parents=True, exist_ok=True)

    ledger: dict[str, Any] = {}
    jobs: list[tuple[Path, Path, int, int]] = []

    # 1. g32
    g = man["g32"]
    ledger["g32"] = {
        "file": "g32_mtf_real_nq.png", "date": g["date"], "direction": g["direction"],
        "entry_x_frac": bars["g32"]["entry_x_frac"], "entry": g["entry"], "stop": g["stop"],
        "risk": g["risk"], "tp": g["tp_px"], "dol": g["dol_lvl"],
    }
    for loc_k, L in LOC.items():
        svg_str = render_g32_svg(g, bars["g32"], L)
        sp = args.svg_dir / f"{loc_k}__g32_mtf_real_nq.svg"
        sp.write_text(svg_str, encoding="utf-8")
        dp = (args.out_dir / L["subdir"] / "g32_mtf_real_nq.png") if L["subdir"] else (args.out_dir / "g32_mtf_real_nq.png")
        dp.parent.mkdir(parents=True, exist_ok=True)
        jobs.append((sp, dp, 1440, 1320))

    # 2. PB1 (10 WIN cases)
    for k, rec in man["pb1"].items():
        is_long = rec["dir"] == "long"
        be_px = round((rec["entry"] + 1.5 * rec["risk"] if is_long else rec["entry"] - 1.5 * rec["risk"]) / 5.0) * 5.0
        ledger[k] = {
            "file": f"win/{k}.png", "day": rec["day"], "contract": rec["contract"],
            "dir": rec["dir"], "type": rec["type"], "outcome": rec["res"]["outcome"],
            "entry": rec["entry"], "stop": rec["stop"], "risk": rec["risk"],
            "target": rec["target"], "be_px": be_px, "fib": rec["fib"],
            "entry_x_frac": bars["pb1"][k]["entry_x_frac"],
        }
        for loc_k, L in LOC.items():
            svg_str = render_pb1_svg(k, rec, bars["pb1"][k], L)
            sp = args.svg_dir / f"{loc_k}__{k}.svg"
            sp.write_text(svg_str, encoding="utf-8")
            dp = (args.out_dir / L["subdir"] / "win" / f"{k}.png") if L["subdir"] else (args.out_dir / "win" / f"{k}.png")
            dp.parent.mkdir(parents=True, exist_ok=True)
            jobs.append((sp, dp, 1440, 1180))

    # 3. PB2 (12 NQ cases)
    for k, rec in man["pb2"].items():
        if k == "pb2_12_chop":
            ledger[k] = {"file": f"mnq/{k}.png", "day": rec["day"], "setup": "chop_lockout", "entry_x_frac": 0.65}
        else:
            res = rec["res"]
            ledger[k] = {
                "file": f"mnq/{k}.png", "day": rec["day"], "dir": rec["dir"], "setup": rec["setup"],
                "outcome": res["outcome"], "entry": rec["entry"], "stop": rec["stop"],
                "risk": rec["risk"], "one_r": res["one_r"], "two_r": res["two_r"],
                "dol": rec["dol"], "entry_x_frac": bars["pb2"][k]["entry_x_frac"],
            }
        for loc_k, L in LOC.items():
            svg_str = render_pb2_svg(k, rec, bars["pb2"][k], L)
            sp = args.svg_dir / f"{loc_k}__{k}.svg"
            sp.write_text(svg_str, encoding="utf-8")
            dp = (args.out_dir / L["subdir"] / "mnq" / f"{k}.png") if L["subdir"] else (args.out_dir / "mnq" / f"{k}.png")
            dp.parent.mkdir(parents=True, exist_ok=True)
            jobs.append((sp, dp, 1440, 1180))

    args.ledger_out.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # Save manifest of chrome rasterization jobs
    (args.svg_dir / "jobs.json").write_text(
        json.dumps([[str(s), str(d), w, h] for s, d, w, h in jobs], indent=2), encoding="utf-8"
    )
    print(f"Generated {len(jobs)} SVGs + ledger ({len(ledger)} entries) cleanly!")

    if not args.skip_chrome:
        for sp, dp, w, h in jobs:
            subprocess.run(
                [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                 "--force-device-scale-factor=1", f"--window-size={w},{h}",
                 f"--screenshot={dp}", sp.as_uri()],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        print(f"Rasterized all {len(jobs)} PNGs via Headless Chrome!")


if __name__ == "__main__":
    main()
