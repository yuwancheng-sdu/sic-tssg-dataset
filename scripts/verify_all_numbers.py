#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""核对论文中所有关键数字与 cases.csv 的一致性。"""
import csv, statistics, re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rows = list(csv.reader(open(ROOT/"data"/"cases.csv", encoding="utf-8-sig")))
h, b = rows[0], rows[1:]
ci = {x:i for i,x in enumerate(h)}
N = len(b)
papers = len(set(r[ci["paper_id"]] for r in b))

print(f"=== 基本 ===")
print(f"cases={N}  papers={papers}")

print(f"\n=== 溶剂 ===")
sol = Counter(r[ci["solvent"]].strip() for r in b if r[ci["solvent"]].strip())
for k, v in sol.most_common():
    print(f"  {k}: {v}")

print(f"\n=== 分级 ===")
gr = Counter(r[ci["quality_grade"]].strip() or "-" for r in b)
for k, v in gr.most_common():
    print(f"  {k}: {v}")

print(f"\n=== 速率 ===")
has = sum(1 for r in b if r[ci["growth_rate_um_per_h"]].strip())
print(f"  有速率: {has} ({100*has/N:.0f}%)")
vals = []
for r in b:
    if r[ci["rate_source"]].strip() in ("simulation","relative-only","none",""): continue
    try: vals.append(float(r[ci["growth_rate_um_per_h"]]))
    except: pass
print(f"  实验速率: n={len(vals)} median={statistics.median(vals):.3f} range={min(vals):.3f}-{max(vals):.3f}")

print(f"\n=== 表3：各溶剂中位速率与包裹/多型 ===")
for s in ["Si-Cr","Si","Si-Ti","Si-Fe","Si-Al"]:
    sub = [r for r in b]
    sv = [r for r in b if r[ci["solvent"]].strip()==s]
    rv = []
    for r in sv:
        if r[ci["rate_source"]].strip() in ("simulation","relative-only","none",""): continue
        try: rv.append(float(r[ci["growth_rate_um_per_h"]]))
        except: pass
    inc = [r for r in sv if r[ci["solvent_inclusion"]].strip() in ("0","1")]
    inc1 = sum(1 for r in inc if r[ci["solvent_inclusion"]].strip()=="1")
    pin = [r for r in sv if r[ci["polytype_inclusion"]].strip() in ("0","1")]
    pin1 = sum(1 for r in pin if r[ci["polytype_inclusion"]].strip()=="1")
    med = statistics.median(rv) if rv else None
    print(f"  {s}: cases={len(sv)} median={med} incl={inc1}/{len(inc)} polyincl={pin1}/{len(pin)}")

print(f"\n=== 负样本 ===")
binf = ['step_bunching_present','surface_rough_reported','solvent_inclusion','polytype_inclusion','micropipe','TSD','BPD','stacking_fault','crack']
any_rec = sum(1 for r in b if any(r[ci[f]].strip() for f in binf))
any_bad = sum(1 for r in b if any(r[ci[f]].strip()=='1' for f in binf))
hard = ['solvent_inclusion','polytype_inclusion','micropipe','TSD','BPD','stacking_fault','crack']
hard_bad = sum(1 for r in b if any(r[ci[f]].strip()=='1' for f in hard))
print(f"  any_result={any_rec} ({100*any_rec/N:.0f}%) any_bad={any_bad} ({100*any_bad/N:.0f}%) hard={hard_bad} ({100*hard_bad/N:.0f}%)")

print(f"\n=== 年份范围 ===")
ys = [int(r[ci["year"]]) for r in b if r[ci["year"]].strip()]
print(f"  {min(ys)}-{max(ys)}")
