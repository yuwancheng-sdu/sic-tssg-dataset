#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把 data/raw2/*.json（新语料抽取结果）追加合并进 cases.csv。
- 用 index_master.csv 补 doi/year（paper_id P026-P480）
- 幂等，按 case_id 去重
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

HEADER = ["case_id", "paper_id", "doi", "first_author", "year", "journal", "group",
          "config_name", "scope", "solvent", "additive", "T_setpoint_C", "delta_T_K",
          "delta_T_source", "T_wall_C", "T_int_center_C", "rot_crystal_rpm",
          "rot_crucible_rpm", "solution_height_mm", "crystal_diameter_mm", "offcut_deg",
          "polarity", "pressure_pa", "crucible_type", "growth_time_h", "growth_rate_um_per_h",
          "rate_peak_um_per_h", "rate_edge_um_per_h", "rate_uniformity", "rate_source",
          "rate_note", "interface_shape", "step_bunching_present",
          "surface_rough_reported", "solvent_inclusion", "solvent_inclusion_density",
          "polytype_inclusion", "polytype", "micropipe", "micropipe_density", "TSD",
          "TSD_density", "BPD", "BPD_density", "stacking_fault", "crack", "doping_type",
          "carrier_cm3", "resistivity_ohm_cm", "XRD_FWHM_arcsec", "quality_grade", "notes",
          "coder1", "coder2"]

CASE_FIELDS = HEADER[8:]


def main() -> int:
    data = ROOT / "data"
    idx = {}
    with (data / "index_master.csv").open(encoding="utf-8-sig") as fh:
        for r in list(csv.reader(fh))[1:]:
            if r and r[0]:
                idx[r[0]] = r

    cases_csv = data / "cases.csv"
    existing, order = {}, []
    if cases_csv.exists():
        allrows = list(csv.reader(open(cases_csv, encoding="utf-8-sig")))
        eh = allrows[0] if allrows else []
        sf_idx = eh.index("solvent_full") if "solvent_full" in eh else -1
        for r in allrows[1:]:
            if r and r[0]:
                if sf_idx >= 0 and len(r) > sf_idx:
                    r = r[:sf_idx] + r[sf_idx+1:]  # 去掉 solvent_full，回到基础 54 字段
                r = (r + [""] * len(HEADER))[:len(HEADER)]  # 归一化宽度
                existing[r[0]] = r
                order.append(r[0])

    new_rows = {}
    rawdir = data / "raw2"
    if rawdir.exists():
        for jf in sorted(rawdir.glob("*.json")):
            if "kappa" in jf.name.lower():
                continue  # 排除双编码验证数据（kappa_coderB.json），它不是正式数据集的一部分
            try:
                papers = json.load(open(jf, encoding="utf-8"))
            except Exception as e:
                print(f"[!] {jf.name} 解析失败: {e}")
                continue
            for paper in papers:
                pid = paper.get("paper_id", "?")
                idn = idx.get(pid, ["", "", "", "", "", ""])
                for i, c in enumerate(paper.get("cases", []), start=1):
                    cid = f"{pid}-C{i}"
                    row = [""] * len(HEADER)
                    row[0] = cid
                    row[1] = pid
                    row[2] = idn[3] if len(idn) > 3 else ""
                    row[3] = ""
                    row[4] = idn[4] if len(idn) > 4 else ""
                    row[5] = ""
                    for k in CASE_FIELDS:
                        row[HEADER.index(k)] = c.get(k, "")
                    new_rows[cid] = row
                    if cid not in order:
                        order.append(cid)

    with cases_csv.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        n = 0
        for cid in order:
            row = new_rows.get(cid, existing.get(cid))
            if row is None:
                continue
            w.writerow(row)
            n += 1
    print(f"[ok] cases.csv 共 {n} case")
    return 0


if __name__ == "__main__":
    sys.exit(main())
