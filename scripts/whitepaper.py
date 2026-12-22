#!/usr/bin/env python3
"""Copy the canonical L1 manuscript with --write, or verify it by default."""

import argparse
import json
import re
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
HEADER = b"""---
title: "Post Fiat Whitepaper"
layout: "whitepaper_page"
url: "/whitepaper/"
summary: "Exchange portfolios as coins, replay the decisions behind them and verify settlement on Post Fiat."
paper_kind: "current"
source_repo: "postfiatorg/postfiatl1v2"
source_path: "docs/whitepaper.md"
source_commit: "main"
math: true
---
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--l1-dir", required=True, type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--public", type=Path, help="Also verify both built sites")
    args = parser.parse_args()
    docs = args.l1_dir / "docs"
    source = (docs / "whitepaper.md").read_bytes()
    copies = {SITE / "content/whitepaper.md": HEADER + source}
    figures = re.findall(
        rb"^\[[a-z-]+\]: https://postfiat\.org/whitepaper/figures/([a-z-]+\.svg)$", source, re.M
    )
    if not 4 <= len(set(figures)) <= 6:
        raise SystemExit("Expected four to six whitepaper figures")
    for raw in figures:
        name = raw.decode()
        copies[SITE / "static/whitepaper/figures" / name] = (docs / "assets/whitepaper" / name).read_bytes()
    if args.write:
        for path, data in copies.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    copies[docs / "assets/raw/whitepaper.md.txt"] = source
    if args.public:
        html = (args.public / "whitepaper/index.html").read_text(encoding="utf-8")
        embedded = re.search(r'<script id="?whitepaperSource"?[^>]*>(.*?)</script>', html, re.S)
        if not embedded or json.loads(embedded[1]).encode() != source:
            raise SystemExit("Whitepaper clipboard source differs from docs/whitepaper.md")
        copies[args.public / "whitepaper/index.md"] = source
        copies[args.public / "docs/l1/assets/raw/whitepaper.md.txt"] = source
        for raw in figures:
            name = raw.decode()
            for directory in ("whitepaper/figures", "docs/l1/assets/whitepaper"):
                copies[args.public / directory / name] = copies[SITE / "static/whitepaper/figures" / name]
    stale = [str(p) for p, data in copies.items() if not p.is_file() or p.read_bytes() != data]
    if stale:
        raise SystemExit("Whitepaper differs from docs/whitepaper.md or its figures. "
                         "Run scripts/whitepaper.py --l1-dir PATH --write and rebuild.\n" + "\n".join(stale))
    print(f"Verified {len(copies)} whitepaper copies and figures")


if __name__ == "__main__":
    main()
