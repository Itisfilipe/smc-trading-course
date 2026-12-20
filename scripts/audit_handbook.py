#!/usr/bin/env python3
"""Automated QA, parity, forward-leak, and privacy auditor for the multilingual SMC/ICT Handbook.

Usage:
  python3 scripts/audit_handbook.py [--ledger /path/to/verified_ledger.json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ("pt-br", "en-us", "es-latam")

PRIVACY_PAT = re.compile(
    r"warley|smc_trading_br|shark\.map|orm-trading|\blrm\b|gapat|databento|dukascopy|henryque|hotmart|patek|fynnip|/Users/filipe",
    re.I,
)


def audit_html() -> list[str]:
    errs: list[str] = []
    stats: dict[str, dict] = {}
    referenced_imgs: set[Path] = set()

    for loc in LOCALES:
        p = ROOT / loc / "index.html"
        txt = p.read_text(encoding="utf-8")
        all_ids = re.findall(r'\bid="([^"]+)"', txt)
        dups = sorted({x for x in all_ids if all_ids.count(x) > 1})
        if dups:
            errs.append(f"[{loc}] Duplicate IDs: {dups}")
        ids = set(all_ids)
        keys = sorted(re.findall(r'data-key="([^"]+)"', txt))
        imgs = re.findall(r'<img\s+[^>]*src="([^"]+)"', txt)
        img_names = [Path(x).name for x in imgs]
        headings = re.findall(r'<h([234])[^>]*id="([^"]+)"', txt)
        cases = re.findall(r'<(?:div|details) class="case-card">', txt)
        figs = re.findall(r'<figure>', txt)
        stats[loc] = {
            "ids": ids,
            "keys": keys,
            "imgs": len(imgs),
            "img_names": img_names,
            "headings": headings,
            "cases": len(cases),
            "figs": len(figs),
        }

        # Verify every <img src> exists
        for src in imgs:
            if src.startswith("http"):
                continue
            target = (p.parent / src).resolve()
            if not target.exists():
                errs.append(f"[{loc}] Broken <img src>: {src}")
            else:
                referenced_imgs.add(target)

        # Verify internal #anchor links resolve and local <a href> download/file links exist
        for href in re.findall(r'<a\s+[^>]*href="([^"]+)"', txt):
            if href.startswith("#"):
                if href[1:] not in ids:
                    errs.append(f"[{loc}] Broken internal anchor: {href}")
                continue
            if href.startswith(("http", "mailto:")):
                continue
            target = (p.parent / href).resolve()
            if not target.exists():
                errs.append(f"[{loc}] Broken <a href>: {href}")

        # Verify TOC has no manual leading chapter numbers (app.js prepends 00..07)
        nav_m = re.search(r"<nav\b[^>]*>.*?</nav>", txt, re.S)
        if nav_m:
            dbl = re.findall(r'<a href="#[^"]+">\d+\.\s', nav_m.group(0))
            if dbl:
                errs.append(f"[{loc}] TOC double-numbering risk (app.js prepends unit numbers): {dbl}")

        # Verify zero forward-reference leaks in Chapter 1 (before FVG / Time are taught in Ch. 3)
        if '<h2 id="estrutura">' in txt and '<h2 id="ob">' in txt:
            ch1 = txt[txt.index('<h2 id="estrutura">'):txt.index('<h2 id="ob">')]
            for leak_pat in [r"\bFVG\b", r"\biFVG\b", r"\bCE\b", r"\bAMD\b", r"\bJudas\b", r"\bKillzone\b", r"\bSMT\b", r"\bSTDV\b", r"\bNWOG\b", r"\bNDOG\b"]:
                m_leak = re.search(leak_pat, ch1)
                if m_leak:
                    errs.append(f"[{loc}] Chapter 1 forward-reference leak {leak_pat!r}: {ch1[max(0, m_leak.start()-30):m_leak.end()+30]!r}")

        # Verify zero forward-reference leaks in Stage 2 (Ch. 3-4, before iFVG/BPR/NWOG/AMD/Seek&Destroy are taught in Ch. 5)
        if '<h2 id="zonas">' in txt and '<h2 id="avancado">' in txt:
            st2 = txt[txt.index('<h2 id="zonas">'):txt.index('<h2 id="avancado">')]
            for leak_pat in [r"\bFPFVG\b", r"\bNWOG\b", r"\bNDOG\b", r"\bAMD\b", r"\bJudas\b", r"Seek\s*&amp;\s*Destroy", r"\bBPR\b"]:
                m_leak = re.search(leak_pat, st2)
                if m_leak:
                    errs.append(f"[{loc}] Stage 2 (Ch. 3-4) forward-reference leak {leak_pat!r}: {st2[max(0, m_leak.start()-30):m_leak.end()+30]!r}")

        if len(cases) != 24:
            errs.append(f"[{loc}] Expected 24 .case-card blocks (10 WIN + 2 ICT 2022 + 12 NQ), found {len(cases)}")

        # Content invariants: 3 Market Calibration Cards (Playbooks 1, 2 & 3) + zero obsolete phrases/section refs
        cal_hits = len(re.findall(r'(?:Market Calibration|Calibração de Mercado|Calibración de Mercado) · Playbook [123]', txt))
        if cal_hits != 3:
            errs.append(f"[{loc}] Expected 3 Market Calibration Cards (Playbooks 1, 2 & 3), found {cal_hits}")
        bad_pats = [
            r"~79%", r"~0[.,]79", r"≤ 0[.,]125", r"<= 0[.,]125",
            r"Cases 1 &amp; 3", r"Casos OB 1", r"see NQ Case 6\b", r"Caso NQ 6\b",
            r"Real NQ Cases \(M1\)", r"Casos reais no NQ \(M1\)", r"Casos reales en NQ \(M1\)",
            r"Section 5\.5", r"Seção 5\.5", r"Sección 5\.5", r"Veto 5\.5",
            r"Section 5\.7", r"Seção 5\.7", r"Sección 5\.7",
            r"original lessons|aulas originais|clases originales",
            r"base\s*/\s*inside bar",
            r"\bCBDR\b", r"\bSTDV\b", r"1[.,]33\s*R", r"200/150",
        ]
        for bad_pat in bad_pats:
            m_bad = re.search(bad_pat, txt, re.I)
            if m_bad:
                errs.append(f"[{loc}] Obsolete phrase matched {bad_pat!r}: {m_bad.group(0)!r}")

    # Check downloads checklists.md + trading-plan.md + PDFs
    for loc in LOCALES:
        for name in ("checklists", "trading-plan"):
            md_p = ROOT / "downloads" / loc / f"{name}.md"
            pdf_p = ROOT / "downloads" / loc / f"{name}.pdf"
            if not md_p.exists():
                errs.append(f"Missing {md_p.relative_to(ROOT)}")
                continue
            if not pdf_p.exists() or pdf_p.stat().st_size < 10_000:
                errs.append(f"Missing or empty PDF: {pdf_p.relative_to(ROOT)}")
            md_t = md_p.read_text(encoding="utf-8")
            for bad_pat in [r"~79%", r"~0[.,]79", r"≤ 0[.,]125", r"<= 0[.,]125", r"Section 5\.5", r"Seção 5\.5", r"Sección 5\.5", r"base/inside bar"]:
                if re.search(bad_pat, md_t, re.I):
                    errs.append(f"[downloads/{loc}/{name}.md] Obsolete phrase matched {bad_pat!r}")

    # 3-locale parity checks
    base = stats["en-us"]
    for loc in ("pt-br", "es-latam"):
        if stats[loc]["ids"] != base["ids"]:
            errs.append(f"[{loc}] ID mismatch vs en-us: extra={stats[loc]['ids'] - base['ids']} missing={base['ids'] - stats[loc]['ids']}")
        if stats[loc]["headings"] != base["headings"]:
            errs.append(f"[{loc}] Heading order/level mismatch vs en-us")
        if stats[loc]["img_names"] != base["img_names"]:
            errs.append(f"[{loc}] Image sequence mismatch vs en-us")
        if stats[loc]["keys"] != base["keys"]:
            errs.append(f"[{loc}] data-key parity mismatch vs en-us ({len(stats[loc]['keys'])} vs {len(base['keys'])})")
        if stats[loc]["imgs"] != base["imgs"]:
            errs.append(f"[{loc}] Image count mismatch ({stats[loc]['imgs']} vs {base['imgs']})")
        if stats[loc]["figs"] != base["figs"]:
            errs.append(f"[{loc}] Figure count mismatch ({stats[loc]['figs']} vs {base['figs']})")

    # Check for orphan PNGs inside assets/img
    all_pngs = {f.resolve() for f in (ROOT / "assets" / "img").rglob("*.png")}
    orphans = sorted(all_pngs - referenced_imgs)
    for o in orphans:
        errs.append(f"Orphan PNG not referenced by any locale: {o.relative_to(ROOT)}")

    # Zero-leak privacy check across all text files in repo (excluding .git and this auditor script)
    self_path = Path(__file__).resolve()
    for f in ROOT.rglob("*"):
        if ".git" in f.parts or not f.is_file() or f.resolve() == self_path:
            continue
        if f.suffix.lower() not in {".html", ".md", ".js", ".css", ".py", ".json", ".pine", ".txt"}:
            continue
        m_priv = PRIVACY_PAT.search(f.read_text(encoding="utf-8", errors="ignore"))
        if m_priv:
            errs.append(f"[PRIVACY LEAK] {f.relative_to(ROOT)} matched {m_priv.group(0)!r}")

    print(f"HTML Parity Summary: en-us={base['imgs']} imgs, {base['figs']} figs, {base['cases']} case-cards, {len(base['keys'])} data-keys | total PNGs={len(all_pngs)}, orphans={len(orphans)}")
    return errs


def audit_ledger(ledger_path: Path) -> list[str]:
    errs: list[str] = []
    led = json.loads(ledger_path.read_text(encoding="utf-8"))
    if len(led) != 23:
        errs.append(f"Expected 23 ledger entries, found {len(led)}")
    for k, v in led.items():
        if k.startswith("pb1_"):
            for fld in ("entry", "stop", "risk", "target", "be_px"):
                if abs(v[fld] % 5.0) > 1e-6:
                    errs.append(f"[{k}] {fld}={v[fld]} not aligned to 5-pt WIN tick")
            rr = abs(v["target"] - v["entry"]) / v["risk"]
            if rr < 2.95:
                errs.append(f"[{k}] R:R={rr:.2f} < 3.0")
            if not (0.50 <= v["entry_x_frac"] <= 0.67):
                errs.append(f"[{k}] Study Mode entry_x_frac={v['entry_x_frac']} outside [0.50, 0.67]")
        elif k.startswith("pb2_") and k != "pb2_12_chop":
            for fld in ("entry", "stop", "risk", "one_r", "two_r"):
                if abs((v[fld] * 4) - round(v[fld] * 4)) > 1e-6:
                    errs.append(f"[{k}] {fld}={v[fld]} not aligned to 0.25-pt NQ tick")
            if v["dol"][2] < 2.0:
                errs.append(f"[{k}] DOL distance {v['dol'][2]}R < 2.0R")
            if not (0.50 <= v["entry_x_frac"] <= 0.67):
                errs.append(f"[{k}] Study Mode entry_x_frac={v['entry_x_frac']} outside [0.50, 0.67]")
        elif k == "g32":
            rr = abs(v["tp"] - v["entry"]) / v["risk"]
            if rr < 2.95:
                errs.append(f"[g32] R:R={rr:.2f} < 3.0")
    print(f"Ledger Audit Summary: checked {len(led)} real cases.")
    return errs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", type=Path, default=None)
    args = ap.parse_args()
    errs = audit_html()
    if args.ledger and args.ledger.exists():
        errs.extend(audit_ledger(args.ledger))
    if errs:
        print("AUDIT FAILED:")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    print("ALL QA AUDITS PASSED (0 errors)!")


if __name__ == "__main__":
    main()
