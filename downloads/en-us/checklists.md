# Trading Checklists

SMC / ICT Handbook  ·  English  ·  D.1–D.8

For study, replay, and live execution. Use D.3 (Playbook 1 · Order Block), D.4 (Playbook 2 · FVG / iFVG), or D.5 (Playbook 3 · ICT 2022 Model) matching your active model.

- **Date:** …
- **Market & session:** …
- **Time zone:** …

## D.1 Pre-Market (5–10 min)

- [ ] Readiness checklist completed (no vetoes).
- [ ] Trading plan and risk limits reviewed.
- [ ] Calendar, news, and holidays checked in exchange time zone.
- [ ] Chart mapped (Prep B).
- [ ] Scenarios written: primary, alternative, and stand-aside.
- [ ] Platform lockout turned on.
- [ ] Consciously decided today is a trading day.

## D.2 Optional Context Scorecard

### HTF (H4 / M15)

- [ ] Key liquidity marked (M, W, D, H4, M15).
- [ ] Clear IRL ↔ ERL cycle.
- [ ] Latest HTF break aligned.
- [ ] HTF POI (OB, FVG, or Breaker).
- [ ] OTE on H4 / M15 (confluence).

### LTF (M5 / M1)

- [ ] Session liquidity identified.
- [ ] Local liquidity / clear sweep.
- [ ] IRL and ERL on M5.
- [ ] CHoCH or BOS confirmed on LTF.
- [ ] Clean reaction zone (OB, FVG, or Breaker).
- [ ] OTE on LTF.
- [ ] Complete playbook setup.

---

## D.3 Playbook 1 · Order Block (B3 IND / WIN · BRT)

### M15 Map

- [ ] Latest CHoCH & BOS marked on closed candles.
- [ ] Range drawn (0 at end, 0.5 as a zone).
- [ ] BOS followed 50% pullback? Otherwise extend range.
- [ ] Intact POIs in Premium/Discount (current/prior OB, H1/H4, BB, MB, gap — confluence) + H4/D1 verified.
- [ ] EQH/EQL, PDH/PDL, and gaps marked.
- [ ] Range width checked against session volatility.

### Risk Entry (with M15)

- [ ] Price in M15 premium (shorts) or discount (longs).
- [ ] M1 swing CHoCH with candle body close.
- [ ] Independent swings (≥3 bars, opposite color, no shared bar).
- [ ] Order on intact OB that originated the CHoCH.
- [ ] No intact liquidity sitting right behind stop.
- [ ] M15 POI nearby (confluence).

### Sniper Entry (with M15)

- [ ] Price in M15 premium (shorts) or discount (longs).
- [ ] M1 CHoCH + BOS with independent swings.
- [ ] Order on intact BOS OB (or consolidation base).
- [ ] No intact liquidity sitting right behind stop.
- [ ] CHoCH OB reserved for single re-entry if stopped.

### Confirmation Entry (counter-M15)

- [ ] Within countertrend window and loss cap.
- [ ] At terminal extreme of M15 leg (Fib 0.00–0.21, before 12:00 BRT).
- [ ] M1 CHoCH + BOS counter-M15, independent swings.
- [ ] Order at extreme CHoCH OB (never BOS OB).
- [ ] At least 3:1 room back to 50% of the current M15 leg (fixed +3R target at or before 50%).
- [ ] Strong confluence (POI + sweep + clear behind stop).

### Before Submitting Order

- [ ] Limit order 2–3 ticks in front of OB edge (or 50% MT on oversized OBs).
- [ ] Stop buffered a few ticks beyond block & liquidity; size fits risk budget.
- [ ] At least 3R clean room before first barrier.
- [ ] Target not yet reached (if hit before fill, cancel).
- [ ] Breakeven set at +1.33R (5-pt WIN tick).
- [ ] No Section 2.4 vetoes and within daily trade limit.

### Hard Vetoes (Section 2.4)

- [ ] OB far edge was never violated before the CHoCH/BOS.
- [ ] No high-impact news in the active order window.
- [ ] No fading M15 outside the terminal extreme (Fib 0.00–0.21).

---

## D.4 Playbook 2 · FVG / iFVG (CME NQ / MNQ · ET)

### Pre-Open Map

- [ ] H4 & 15m: primary bias, DOL (IRL → ERL), and room.
- [ ] Opens (00:00, 08:30, 09:30, prior 13:30), NDOG & NWOGs.
- [ ] Liquidity: PDH/PDL, Monday, Asia, London, 08:00–09:30 (+ AM/lunch in PM).
- [ ] 15m and H4 POIs in the path marked.
- [ ] Day hypothesis (AMD / trend / range) and invalidation.
- [ ] Levels X and Y set (“only buy above X / sell below Y”).

### Trigger & Filters

- [ ] On the right side of the open cluster.
- [ ] Aligned with 15m flow (or range extremes only).
- [ ] Well-proportioned FPFVG (or POI + sweep + iFVG in Asia/HTF).
- [ ] Reaction to sweep, 15m/H4 POI, or continuation/Breaker.
- [ ] Clean zone (no stacked opposing FVGs).
- [ ] Type 1 (iFVG/V): body closed past entire zone + opens.
- [ ] Type 2 (Rejection/BPR/Cont.): strong close outside zone (not on counter bar).
- [ ] Opposing wick ≤ body (engulfing present on Type 1).
- [ ] First strong candle and not overextended (≤ 2× FVG width).
- [ ] No opposing defense (open, 15m FVG/OB, NWOG) before +1R.
- [ ] Clean room to +2R and no imminent news.

### Order & Management

- [ ] Market order on trigger candle close.
- [ ] Stop strictly outside defended FVG far edge & swept extreme + buffer (never inside FVG or on an open).
- [ ] Size calculated from stop within risk & drawdown.
- [ ] BE planned at +1R and full exit at +2R.
- [ ] Within window, traffic light (2nd full FPFVG traversal = chop lockout), and daily trade limit.

### Bias Check (2 “yes” = do not enter)

- [ ] Did the last push stall short of liquidity?
- [ ] Did this leg’s extreme fall short of the prior one?
- [ ] Did a with-bias FVG just flip into an opposing iFVG?

---

## D.5 Playbook 3 · ICT 2022 Model (Universal)

### HTF Narrative & Sweep

- [ ] Clear HTF bias (D1/H4/M15) and untouched opposing DOL (≥ 2R).
- [ ] Inside active Killzone (London 02:00–05:00 or NY AM 08:30–11:00 ET) with no imminent news.
- [ ] Meaningful opposing liquidity swept (SSL/BSL at HTF POI or with SMT).
- [ ] LTF (M1–M5) body-close MSS / CHoCH with displacement leaving an FVG.

### Entry, Stop & Management

- [ ] FVG (or BB + FVG = Unicorn overlap) sits in Discount (< 50%) for longs or Premium (> 50%) for shorts.
- [ ] Limit order at FVG / Unicorn edge (or 50% CE if wide).
- [ ] Stop beyond sweep (or beyond BB/FVG with no fresh liquidity behind) + BE at +1R and 2R–3R target.
- [ ] Cancel immediately if price hits target before filling the limit order.

---

## D.6 3-Second Gate Before Clicking

- [ ] Is it in my plan?
- [ ] Does context allow it?
- [ ] Is risk within limits?

> State in one sentence why you are entering. One single "no" = hands off.

## D.7 Post-Session

- [ ] Before & after screenshots saved (including skipped valid setups).
- [ ] Daily review done: expected vs. actual day & process verdict.
- [ ] Each trade logged in E.1.
- [ ] Daily summary logged in E.2.
- [ ] 20-Trade Challenge updated.
- [ ] Next session’s limits checked.

## D.8 Weekly Review (fixed day)

- [ ] Total trades, % within plan, and net R result.
- [ ] What I executed well this week.
- [ ] Key mistakes and hesitations.
- [ ] Patterns by session, setup, weekday, and emotion.
- [ ] At most one concrete adjustment for next week.
- [ ] Weekly/monthly limits and pauses honored.

## Session Notes

- …
- …
- …
