#!/usr/bin/env python3
"""Generate & rasterize all 28 rebuilt schematic diagrams across PT-BR, EN-US, ES-LATAM (84 PNGs).

Usage:
  python3 scripts/render_schematics_svg.py --skip-chrome   # Generate & validate all 84 SVGs only
  python3 scripts/render_schematics_svg.py                 # Generate SVGs + rasterize all 84 PNGs via Chrome
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from schematics_engine import LOCALE_DIRS
from schematics_pb1 import PB1_BUILDERS
from schematics_stage1 import STAGE1_BUILDERS
from schematics_stage23 import STAGE23_BUILDERS

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SCRATCH_DIR = Path(tempfile.gettempdir()) / "smc_schematics_svg"

ALL_BUILDERS = {}
ALL_BUILDERS.update(STAGE1_BUILDERS)
ALL_BUILDERS.update(PB1_BUILDERS)
ALL_BUILDERS.update(STAGE23_BUILDERS)


def extract_dims(svg_text: str) -> tuple[int, int]:
    m_w = re.search(r'width="(\d+)"', svg_text[:300])
    m_h = re.search(r'height="(\d+)"', svg_text[:300])
    assert m_w and m_h, "Missing SVG dimensions"
    return int(m_w.group(1)), int(m_h.group(1))


def rasterize_one(svg_path: Path, png_path: Path, w: int, h: int) -> str:
    html_path = svg_path.with_suffix(".html")
    html_path.write_text(
        f'<!DOCTYPE html><html><head><meta charset="utf-8">'
        f'<style>*{{margin:0;padding:0;}}html,body{{width:{w}px;height:{h}px;overflow:hidden;background:#fffdee;}}</style>'
        f'</head><body>{svg_path.read_text(encoding="utf-8")}</body></html>',
        encoding="utf-8",
    )
    png_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_profile = tempfile.mkdtemp(prefix="agy_chrome_")
    try:
        cmd = [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--no-first-run",
            "--no-default-browser-check",
            f"--user-data-dir={tmp_profile}",
            "--force-device-scale-factor=1",
            f"--window-size={w},{h}",
            f"--screenshot={png_path}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=30)
        if res.returncode != 0 or not png_path.exists():
            raise RuntimeError(f"Chrome failed for {png_path}: {res.stderr}")
    finally:
        shutil.rmtree(tmp_profile, ignore_errors=True)
    return str(png_path)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-chrome", action="store_true")
    parser.add_argument("--only", nargs="*", help="Optional subset of diagram names")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    names = args.only if args.only else list(ALL_BUILDERS.keys())

    jobs: list[tuple[Path, Path, int, int]] = []
    for name in names:
        fn = ALL_BUILDERS[name]
        for loc, out_dir in LOCALE_DIRS.items():
            svg_text = fn(loc)
            w, h = extract_dims(svg_text)
            svg_path = SCRATCH_DIR / f"{loc}__{name}.svg"
            svg_path.write_text(svg_text, encoding="utf-8")
            jobs.append((svg_path, out_dir / f"{name}.png", w, h))

    print(f"Validated & generated {len(jobs)} SVGs ({len(names)} diagrams x 3 locales) in {SCRATCH_DIR}")
    if args.skip_chrome:
        return 0

    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(rasterize_one, s, p, w, h) for s, p, w, h in jobs]
        for fut in as_completed(futs):
            fut.result()
            done += 1
            if done % 12 == 0 or done == len(jobs):
                print(f"Rasterized {done}/{len(jobs)} PNGs...")

    print("All PNGs rasterized successfully!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
