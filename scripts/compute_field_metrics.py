#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""计算数值/分类字段验证的误差指标（coder A = cases.csv, coder B = field_result*.json）。"""
import csv, json, statistics
from pathlib import Path

ROOT = Path(r"D:\deeepseekharness\tssg")
NUM = ["T_setpoint_C", "delta_T_K", "growth_rate_um_per_h"]
CAT = ["solvent", "polytype"]

df = {r["case_id"]: r for r in csv.DictReader(open(ROOT/"data"/"cases.csv", encoding="utf-8-sig"))}
brows = {}
for fn in ["field_result_1.json", "field_result_2.json", "field_result_3.json"]:
    p = ROOT/"data"/fn
    if p.exists():
        for c in json.load(open(p, encoding="utf-8")):
            brows[c["case_id"]] = c

common = sorted(set(df) & set(brows))
print(f"可比对: {len(common)} 例\n")

# 分类字段
for f in CAT:
    a = [df[c].get(f, "").strip().lower() for c in common]
    b = [brows[c].get(f, "").strip().lower() for c in common]
    agree = sum(1 for x, y in zip(a, b) if x == y and x != "")
    both = sum(1 for x, y in zip(a, b) if x != "" and y != "")
    print(f"{f}: 双方都填 {both} 例，一致 {agree} 例 ({100*agree/both if both else 0:.0f}%)")

# 数值字段
for f in NUM:
    pairs = []
    for c in common:
        av = df[c].get(f, "").strip()
        bv = brows[c].get(f, "").strip()
        if not av or not bv: continue
        try:
            a = float(av); b = float(bv)
        except ValueError:
            continue
        pairs.append((a, b))
    if not pairs:
        print(f"\n{f}: 无共同数值")
        continue
    abs_err = [abs(a-b) for a, b in pairs]
    rel_err = [abs(a-b)/abs(a) if a != 0 else float('nan') for a, b in pairs]
    rel_valid = [r for r in rel_err if r == r]  # 去掉 NaN
    # 容差
    if f == "growth_rate_um_per_h":
        within = sum(1 for a, b in pairs if abs(a-b) <= max(0.01, 0.1*abs(a)))
        tol_desc = "±10% 或 ±0.01 mm/h"
    elif f == "T_setpoint_C":
        within = sum(1 for a, b in pairs if abs(a-b) <= 5)
        tol_desc = "±5 °C"
    else:
        within = sum(1 for a, b in pairs if abs(a-b) <= 5)
        tol_desc = "±5 K"
    print(f"\n{f}: n={len(pairs)}")
    print(f"  绝对误差: median={statistics.median(abs_err):.4g}, mean={sum(abs_err)/len(abs_err):.4g}, max={max(abs_err):.4g}")
    print(f"  相对误差: median={statistics.median(rel_valid):.2%}" if rel_valid else "  相对误差: -")
    print(f"  {tol_desc} 内: {within}/{len(pairs)} ({100*within/len(pairs):.0f}%)")
