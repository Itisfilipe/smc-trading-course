#!/usr/bin/env python3
"""Automated QA & parity auditor for the multilingual SMC/ICT Handbook.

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


def audit_html() -> list[str]:
    errs: list[str] = []
    stats: dict[str, dict] = {}
    referenced_imgs: set[Path] = set()

    for loc in LOCALES:
        p = ROOT / loc / "index.html"
        txt = p.read_text(encoding="utf-8")
        ids = set(re.findall(r'\bid="([^"]+)"', txt))
        keys = sorted(re.findall(r'data-key="([^"]+)"', txt))
        imgs = re.findall(r'<img\s+[^>]*src="([^"]+)"', txt)
        cases = re.findall(r'<div class="case-card">', txt)
        figs = re.findall(r'<figure>', txt)
        stats[loc] = {"ids": ids, "keys": keys, "imgs": len(imgs), "cases": len(cases), "figs": len(figs)}

        # Verify every <img src> exists
        for src in imgs:
            if src.startswith("http"):
                continue
            target = (p.parent / src).resolve()
            if not target.exists():
                errs.append(f"[{loc}] Broken <img src>: {src}")
            else:
                referenced_imgs.add(target)

        # Verify local <a href> download/file links exist
        for href in re.findall(r'<a\s+[^>]*href="([^"]+)"', txt):
            if href.startswith(("#", "http", "mailto:")):
                continue
            target = (p.parent / href).resolve()
            if not target.exists():
                errs.append(f"[{loc}] Broken <a href>: {href}")

        if len(cases) != 22:
            errs.append(f"[{loc}] Expected 22 .case-card blocks (10 WIN + 12 NQ), found {len(cases)}")

        # Content invariants: 3 Market Calibration Cards (Playbooks 1, 2, 3) + zero obsolete rule/cross-ref phrases
        cal_hits = len(re.findall(r'(?:Market Calibration|Calibração de Mercado|Calibración de Mercado) · Playbook [123]', txt))
        if cal_hits != 3:
            errs.append(f"[{loc}] Expected 3 Market Calibration Cards, found {cal_hits}")
        for bad_pat in [r"~79%", r"~0[.,]79", r"≤ 0[.,]125", r"<= 0[.,]125", r"Cases 1 &amp; 3", r"Casos OB 1", r"see NQ Case 6\b", r"Caso NQ 6\b", r"Real NQ Cases \(M1\)", r"Casos reais no NQ \(M1\)", r"Casos reales en NQ \(M1\)"]:
            m_bad = re.search(bad_pat, txt)
            if m_bad:
                errs.append(f"[{loc}] Obsolete phrase matched {bad_pat!r}: {m_bad.group(0)!r}")

    # Check downloads checklists.md for obsolete phrases
    for loc in LOCALES:
        md_p = ROOT / "downloads" / loc / "checklists.md"
        md_t = md_p.read_text(encoding="utf-8")
        for bad_pat in [r"~79%", r"~0[.,]79", r"≤ 0[.,]125", r"<= 0[.,]125"]:
            if re.search(bad_pat, md_t):
                errs.append(f"[downloads/{loc}/checklists.md] Obsolete phrase matched {bad_pat!r}")

    # 3-locale parity checks
    base = stats["en-us"]
    for loc in ("pt-br", "es-latam"):
        if stats[loc]["ids"] != base["ids"]:
            errs.append(f"[{loc}] ID mismatch vs en-us: extra={stats[loc]['ids'] - base['ids']} missing={base['ids'] - stats[loc]['ids']}")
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
