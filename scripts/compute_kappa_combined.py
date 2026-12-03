#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""合并全文双编码（原 21 + 新增 A + B），重算 Cohen's kappa。"""
import csv, json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = ["step_bunching_present", "surface_rough_reported", "solvent_inclusion", "polytype_inclusion"]


def kappa(a, b):
    n = len(a)
    if n == 0: return float("nan")
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    cats = sorted(set(a) | set(b))
    pe = sum((a.count(c)/n)*(b.count(c)/n) for c in cats)
    return 1.0 if pe == 1.0 else (po-pe)/(1-pe)


df = {r["case_id"]: r for r in csv.DictReader(open(ROOT/"data"/"cases.csv", encoding="utf-8-sig"))}
brows = {}
for fn in ["kappa_fulltext.json", "kappa_fulltext_a.json", "kappa_fulltext_b.json"]:
    p = ROOT/"data"/fn
    if p.exists():
        for c in json.load(open(p, encoding="utf-8")):
            brows[c["case_id"]] = c
common = sorted(set(df) & set(brows))
print(f"合并后可比对: {len(common)} 例\n")
for v in BIN:
    a = [(df[c].get(v) or "").strip() for c in common]
    b = [(brows[c].get(v) or "").strip() for c in common]
    k3 = kappa(a, b)
    ab01 = [(x, y) for x, y in zip(a, b) if x in ("0","1") and y in ("0","1")]
    k2 = kappa([x for x,_ in ab01], [y for _,y in ab01]) if ab01 else float("nan")
    agree = sum(1 for x, y in zip(a, b) if x == y)
    ct = Counter((x or "-", y or "-") for x, y in zip(a, b))
    print(f"{v}: κ3={k3:.3f} (一致 {agree}/{len(a)}={agree/len(a):.0%}), κ2={k2:.3f} (n={len(ab01)})")
    print(f"   混淆: {dict(ct)}")
