#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""数据清理：删除全空 case、归一化 rate_source、标记仿真速率。"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIM_PAPERS = {"P001", "P012", "P017", "P024", "P025", "P009", "P022"}
KEY = ["solvent", "T_setpoint_C", "growth_rate_um_per_h", "polytype",
       "step_bunching_present", "surface_rough_reported", "solvent_inclusion",
       "polytype_inclusion", "micropipe", "TSD", "BPD", "stacking_fault"]


def main() -> int:
    rows = list(csv.reader(open(ROOT / "data" / "cases.csv", encoding="utf-8-sig")))
    header, body = rows[0], rows[1:]
    col = {h: i for i, h in enumerate(header)}
    key_idx = [col[k] for k in KEY]

    kept, removed = [], []
    n_rs = 0
    n_sim = 0
    for r in body:
        # 删除全空
        if all((r[i] or "").strip() == "" for i in key_idx):
            removed.append(r[col["case_id"]])
            continue
        # 归一化 rate_source
        rs = r[col["rate_source"]].strip()
        if rs in ("figure-manual", "figure-auto"):
            r[col["rate_source"]] = "figure"
            n_rs += 1
        # 标记仿真速率
        pid = r[col["paper_id"]]
        if pid in SIM_PAPERS and r[col["growth_rate_um_per_h"]].strip():
            if r[col["rate_source"]].strip() in ("", "text", "figure", "table", "derived"):
                r[col["rate_source"]] = "simulation"
                n_sim += 1
        kept.append(r)

    with (ROOT / "data" / "cases.csv").open("w", newline="", encoding="utf-8-sig") as fh:
        csv.writer(fh).writerows([header] + kept)
    print(f"删除全空 case: {len(removed)}（{removed}）")
    print(f"归一化 rate_source: {n_rs}")
    print(f"标记仿真速率: {n_sim}")
    print(f"cases.csv 现为 {len(kept)} 条")
    return 0


if __name__ == "__main__":
    sys.exit(main())
