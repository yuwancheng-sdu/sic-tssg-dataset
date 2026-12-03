#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把 doi_metadata.csv 的 first_author/journal/year 按 doi 并入 cases.csv，并重跑 index_master 的 doi/year。"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    # doi -> (year, author, journal)
    doi_meta = {}
    for r in csv.reader(open(ROOT / "data" / "doi_metadata.csv", encoding="utf-8-sig")):
        if r and len(r) > 1 and r[0].strip():
            doi_meta[r[0].strip().lower()] = (r[1].strip() if len(r) > 1 else "",
                                             r[2].strip() if len(r) > 2 else "",
                                             r[3].strip() if len(r) > 3 else "")
    # cases.csv
    rows = list(csv.reader(open(ROOT / "data" / "cases.csv", encoding="utf-8-sig")))
    header, body = rows[0], rows[1:]
    # 列索引
    col = {h: i for i, h in enumerate(header)}
    n_a = n_j = n_y = 0
    for r in body:
        doi = r[col["doi"]].strip().lower()
        if doi in doi_meta:
            y, a, j = doi_meta[doi]
            if y and not r[col["year"]].strip():
                r[col["year"]] = y
                n_y += 1
            if a and not r[col["first_author"]].strip():
                r[col["first_author"]] = a
                n_a += 1
            if j and not r[col["journal"]].strip():
                r[col["journal"]] = j
                n_j += 1
    with (ROOT / "data" / "cases.csv").open("w", newline="", encoding="utf-8-sig") as fh:
        csv.writer(fh).writerows([header] + body)
    print(f"并入：year {n_y}、first_author {n_a}、journal {n_j}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
