#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Quick start for the SiC solution growth dataset.

Run from the repository root:

    python examples/quickstart.py

Requires: pandas
"""

import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# 数据集由 Zenodo 分发（CC BY 4.0）。请先从 Zenodo 下载 cases.csv，放到仓库根目录，
# 或用 CASES_CSV 环境变量 / 第一个命令行参数指定路径。
import os, sys
DATA = Path(os.environ.get("CASES_CSV", "") or (sys.argv[1] if len(sys.argv) > 1 else "")) if os.environ.get("CASES_CSV") or len(sys.argv) > 1 else ROOT / "cases.csv"
if not DATA.exists():
    raise SystemExit(
        f"未找到数据集文件: {DATA}\n"
        "请先从 Zenodo 下载 cases.csv（https://doi.org/10.5281/zenodo.<DOI>），"
        "放到本仓库根目录，或通过 CASES_CSV 环境变量 / 命令行参数指定路径。"
    )

# ---------------------------------------------------------------- load
# Blanks are the meaningful "not reported" state: disable pandas' default NA set
# and turn only truly empty cells into NaN.
df = pd.read_csv(DATA, encoding="utf-8-sig", keep_default_na=False,
                 na_values=[""], dtype=str)

# Keep binary fields as strings so that blanks remain visible
binary = [
    "step_bunching_present", "surface_rough_reported",
    "solvent_inclusion", "polytype_inclusion",
    "micropipe", "TSD", "BPD", "stacking_fault", "crack",
]
for col in binary:
    if col in df.columns:
        df[col] = df[col].astype("string")

print(f"shape: {df.shape}  ({len(df)} cases x {df.shape[1]} fields)")
print(f"papers: {df['paper_id'].nunique()}")
print(f"years: {df['year'].dropna().astype(int).min()}-{df['year'].dropna().astype(int).max()}")

# ---------------------------------------------------------------- distribution
print("\n-- solvent distribution --")
print(df["solvent"].value_counts(dropna=False).head(12).to_string())

print("\n-- quality grade --")
print(df["quality_grade"].fillna("ungraded").value_counts().to_string())

# ---------------------------------------------------------------- rates
# Only experimental rates: exclude simulation / relative-only / blank
exp = df[df["rate_source"].isin(["text", "derived", "table", "figure"])].copy()
exp["growth_rate_um_per_h"] = pd.to_numeric(exp["growth_rate_um_per_h"], errors="coerce")
exp = exp.dropna(subset=["growth_rate_um_per_h"])

print(f"\n-- experimental growth rate (n={len(exp)}) --")
print(f"median: {exp['growth_rate_um_per_h'].median():.4f} um/h")
print(f"range : {exp['growth_rate_um_per_h'].min():.4f} - {exp['growth_rate_um_per_h'].max():.4f} um/h")

print("\n-- median rate by solvent system (experimental only; cf. Table 4) --")
by_sol = (exp.groupby("solvent_full")["growth_rate_um_per_h"]
            .agg(["count", "median"])
            .sort_values("median", ascending=False))
print(by_sol.to_string())

# ---------------------------------------------------------------- negative data
hard = ["solvent_inclusion", "polytype_inclusion", "micropipe",
        "TSD", "BPD", "stacking_fault", "crack"]

has_any = df[binary].notna().any(axis=1).sum()
has_bad = (df[binary] == "1").any(axis=1).sum()
hard_bad = (df[hard] == "1").any(axis=1).sum()

print("\n-- negative data --")
print(f"cases with any outcome reported : {has_any} ({100*has_any/len(df):.0f}%)")
print(f"cases with >=1 non-ideal outcome: {has_bad} ({100*has_bad/len(df):.0f}%)")
print(f"cases with a hard defect        : {hard_bad} ({100*hard_bad/len(df):.0f}%)")

# ---------------------------------------------------------------- coverage
print("\n-- lowest-coverage fields --")
coverage = df.notna().mean().sort_values().head(8)
print((coverage * 100).round(0).to_string())
