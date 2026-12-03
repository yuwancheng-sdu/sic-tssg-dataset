#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""投稿前全量审计：数据完整性 + 数据-正文一致性 + schema + 示例 + 代码。"""
import csv, json, re, statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ok = []
bad = []

def check(cond, msg):
    (ok if cond else bad).append(msg)

# ---------- 1. 数据文件完整性 ----------
rows = list(csv.reader(open(ROOT/"data"/"cases.csv", encoding="utf-8-sig")))
h, b = rows[0], rows[1:]
check(len(h) == 55, f"cases.csv 列数 = 55 (实际 {len(h)})")
check(len(b) == 772, f"cases.csv 行数 = 772 (实际 {len(b)})")
check(all(len(r) == 55 for r in rows), "cases.csv 无错行")
ids = [r[0] for r in b]
check(len(ids) == len(set(ids)), "case_id 无重复")

idx = list(csv.reader(open(ROOT/"data"/"index_master.csv", encoding="utf-8-sig")))
check(len(idx)-1 == 480, f"index_master 480 篇 (实际 {len(idx)-1})")
idx_ids = set(r[0] for r in idx[1:])
check(set(r[1] for r in b) <= idx_ids, "所有 paper_id 都在 index_master")

# ---------- 2. 关键统计（供人工对照正文） ----------
ci = {x:i for i,x in enumerate(h)}
sol = Counter(r[ci["solvent"]].strip() for r in b if r[ci["solvent"]].strip())
gr = Counter(r[ci["quality_grade"]].strip() or "-" for r in b)
binf = ["step_bunching_present","surface_rough_reported","solvent_inclusion","polytype_inclusion","micropipe","TSD","BPD","stacking_fault","crack"]
any_rec = sum(1 for r in b if any(r[ci[f]].strip() for f in binf))
any_bad = sum(1 for r in b if any(r[ci[f]].strip()=="1" for f in binf))
hard = ["solvent_inclusion","polytype_inclusion","micropipe","TSD","BPD","stacking_fault","crack"]
hard_bad = sum(1 for r in b if any(r[ci[f]].strip()=="1" for f in hard))

print("=== 数据统计 ===")
print("溶剂:", dict(sol))
print("分级:", dict(gr))
print(f"负样本: any_rec={any_rec} ({100*any_rec/772:.0f}%), any_bad={any_bad} ({100*any_bad/772:.0f}%), hard={hard_bad} ({100*hard_bad/772:.0f}%)")

# 检查正文数字（论文未随仓库分发时自动跳过）
paper_path = ROOT/"paper"/"datadescriptor_en_v2.md"
if paper_path.exists():
    paper = paper_path.read_text(encoding="utf-8")
    print("\n=== 数据-正文一致性 ===")
    check("772" in paper, "正文含 772")
    check("320" in paper, "正文含 320")
    check("49%" in paper, "正文含 49% (负样本)")
    check(str(any_bad) in paper, f"正文含 {any_bad} (负样本数)")
    check(str(hard_bad) in paper, f"正文含 {hard_bad} (硬缺陷数)")
else:
    print("\n=== 数据-正文一致性: 跳过（仓库未含论文源） ===")

# ---------- 3. schema.md ----------
sm = (ROOT/"data"/"schema.md").read_text(encoding="utf-8")
check("772" in sm, "schema.md 含 772")
missing_cols = [c for c in h if c not in sm]
check(not missing_cols, f"schema.md 含全部 55 列名 (缺: {missing_cols})")
check("Si-Sc" in sm, "schema.md 含 Si-Sc")
check("simulation" in sm, "schema.md 含 simulation")

# ---------- 4. 示例记录 P478-C8 ----------
ex = None
for r in b:
    if r[0] == "P478-C8":
        ex = r
check(ex is not None, "示例 case P478-C8 存在")
if ex:
    check(ex[ci["solvent"]].strip() == "Si-Cr", "P478-C8 溶剂 = Si-Cr")
    check(ex[ci["T_setpoint_C"]].strip() == "1850", "P478-C8 T = 1850")
    check(ex[ci["growth_time_h"]].strip() == "40", "P478-C8 time = 40")
    check(ex[ci["growth_rate_um_per_h"]].strip() == "230", "P478-C8 rate = 230")
    check(ex[ci["polytype"]].strip() == "4H", "P478-C8 polytype = 4H")
    check(ex[ci["quality_grade"]].strip() == "B", "P478-C8 grade = B")

# ---------- 5. 代码文件 ----------
scripts = sorted(p.name for p in (ROOT/"scripts").glob("*.py"))
print(f"\n=== 代码文件 ({len(scripts)}) ===")
print(", ".join(scripts))

# ---------- 6. 结果 ----------
print(f"\n=== 审计结果: {len(ok)} 通过, {len(bad)} 失败 ===")
for x in ok: print("  OK:", x)
for x in bad: print("  FAIL:", x)
