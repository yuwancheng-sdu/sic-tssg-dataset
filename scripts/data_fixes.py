#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""数据后处理（幂等）：去重 + 仿真标记 + 多组元溶剂归一化 + 年份按DOI校正。
在 merge2.py + clean_cases.py 之后、join_meta.py 之前运行。"""
import csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# 同一篇论文的重复抽取：保留后者（更全），删除前者
DROP_CASES_OF = {"P244"}   # P244 = P260（Shin 2016 同一博士论文），保留 P260 的 6 个 case
DROP_CASES_OF |= {"P266"}  # P266 = P176（Syväjärvi 同一篇），保留 P176
# 纯仿真论文，rate_source 应为 simulation
SIM_PAPERS = {"P329"}
# T 单位修正：8 个 case 的 T_setpoint_C 误存为 K（未换算 °C），K-273.15
T_CORRECT = {
    "P041-C2": "1600",        # 1873 K
    "P158-C1": "1600",        # 1873 K（notes 明写 1600C）
    "P313-C1": "1649.85",     # 1923 K（同文 P313-C3 经字段验证确认）
    "P313-C2": "1649.85",
    "P313-C3": "1649.85",
    "P313-C4": "1649.85",
    "P317-C1": "1550-1650",   # 1823-1923 K
    "P429-C4": "1649.85",     # 1923 K（notes 明写 1923 K）
}
# Si-Sc 重分类：编码手册后加入 Si-Sc 前，20 个二元 Si-Sc case 被误归为 other
SI_SC_CASES = {
    "P093-C1","P093-C2","P168-C1","P176-C1","P324-C1","P325-C1",
    "P353-C1","P353-C2","P353-C3","P353-C4","P353-C5","P353-C6","P353-C7","P353-C8",
    "P409-C1","P459-C1","P459-C2","P459-C3","P461-C1","P461-C2",
}
# Si-Al 重分类：9 个 Al-Si 二元熔体被误归为 other（Si-Al 是命名类别）
SI_AL_CASES = {
    "P166-C1",
    "P172-C1","P172-C2","P172-C3","P172-C4",
    "P339-C1","P381-C1","P382-C1","P383-C1",
}
# 多型修正：P013 中 notes 明写 "6H" 的 7 例被误标 mixed，应为 6H
POLYTYPE_FIX = {
    "P013-C8":"6H","P013-C9":"6H","P013-C10":"6H","P013-C12":"6H",
    "P013-C13":"6H","P013-C15":"6H","P013-C16":"6H",
}
# 分级修正：不满足 A 级三要素（速率+ΔT+缺陷）的 case
BINARY_FIELDS = ["step_bunching_present","surface_rough_reported","solvent_inclusion","polytype_inclusion","micropipe","TSD","BPD","stacking_fault","crack"]
GRADE_FIX = {"P478-C3": "C", "P478-C8": "B", "P478-C13": "C", "P478-C11": "C"}
# 补充：这些论文也是纯仿真（学位论文），rate_source 应为 simulation
SIM_PAPERS |= {"P477", "P480", "P479"}  # 钱昊、刘博涛、贺磊（纯数值模拟学位论文）
# 审计发现的纯仿真论文（notes 明确写 no experiment / simulation only）
SIM_PAPERS |= {"P012", "P017", "P130", "P141", "P188", "P217", "P218", "P248",
               "P311", "P316", "P347", "P348", "P404", "P439", "P452", "P453"}
# 多组元溶剂归一化：solvent 只留二元主溶剂，多余组元已在 additive 记录
SOLVENT_NORM = {
    "Si-Cr-Al": "Si-Cr",
    "Si-Cr-Al-Ce": "Si-Cr",
    "Si-Cr-Cu-Al": "Si-Cr",
}
# 分类字段规范化：精确映射（同义词/中英文 → 规范值）
POLYTYPE_NORM = {"4H-SiC": "4H", "多晶（黑色多晶，未定具体多型）": ""}
DOPING_NORM = {"Al": "p", "N": "n", "Al（助熔剂中添加Al，未明确导电类型）": ""}
INTERFACE_NORM = {
    "中心区域突出、两侧不平整（凸界面）": "convex",
    "生长界面较平整": "flat",
    "晶体表面较为平整": "flat",
    "表面不平整（丘状/岛状台阶起伏）": "wavy",
}


def normalize_category(r, ci):
    """按字段规范化分类值（精确 + 前缀匹配），返回修改计数。"""
    n = 0

    def setv(field, new):
        nonlocal n
        if r[ci[field]].strip() != new:
            r[ci[field]] = new
            n += 1

    v = r[ci["polytype"]].strip()
    if v in POLYTYPE_NORM:
        setv("polytype", POLYTYPE_NORM[v])
    v = r[ci["doping_type"]].strip()
    if v in DOPING_NORM:
        setv("doping_type", DOPING_NORM[v])
    v = r[ci["crucible_type"]].strip()
    if v.startswith("石墨"):
        setv("crucible_type", "graphite")
    v = r[ci["rate_source"]].strip()
    if v.startswith("正文"):
        setv("rate_source", "text")
    v = r[ci["delta_T_source"]].strip()
    if v.startswith("原文"):
        setv("delta_T_source", "derived")
    elif v == "na":
        setv("delta_T_source", "")
    v = r[ci["interface_shape"]].strip()
    if v in INTERFACE_NORM:
        setv("interface_shape", INTERFACE_NORM[v])
    return n


# 速率单位 mm/h -> µm/h（×1000），列重命名
RATE_FIELDS = [
    ("growth_rate_mm_per_h", "growth_rate_um_per_h"),
    ("rate_peak_mm_per_h", "rate_peak_um_per_h"),
    ("rate_edge_mm_per_h", "rate_edge_um_per_h"),
]
_rename = dict(RATE_FIELDS)


def _conv_rate(v: str) -> str:
    """mm/h -> µm/h（×1000），支持区间；非数值原样返回。幂等性由调用方保证。"""
    v = (v or "").strip()
    if not v:
        return v
    m = re.fullmatch(r"(-?\d+\.?\d*)\s*-\s*(-?\d+\.?\d*)", v)
    if m:
        a, b = float(m.group(1)) * 1000, float(m.group(2)) * 1000
        return f"{a:.6f}".rstrip("0").rstrip(".") + "-" + f"{b:.6f}".rstrip("0").rstrip(".")
    if re.fullmatch(r"-?\d+\.?\d*", v):
        x = float(v) * 1000
        s = f"{x:.6f}".rstrip("0").rstrip(".")
        return s if s else "0"
    return v


def main() -> int:
    p = ROOT / "data" / "cases.csv"
    rows = list(csv.reader(open(p, encoding="utf-8-sig")))
    h, b = rows[0], rows[1:]
    ci = {x: i for i, x in enumerate(h)}

    # 速率单位 mm/h -> µm/h（幂等：仅当表头仍为旧名时执行一次）
    if any(old in ci for old, _ in RATE_FIELDS):
        old_ci = {x: i for i, x in enumerate(h)}
        h = [(_rename.get(x, x)) for x in h]
        for r in b:
            for old, _new in RATE_FIELDS:
                if old in old_ci:
                    i = old_ci[old]
                    r[i] = _conv_rate(r[i])
        ci = {x: i for i, x in enumerate(h)}

    # DOI -> 权威年份（Crossref 元数据）
    doi_year = {}
    for r in csv.reader(open(ROOT / "data" / "doi_metadata.csv", encoding="utf-8-sig")):
        if r and len(r) > 1 and r[0].strip() and r[1].strip():
            doi_year[r[0].strip().lower()] = r[1].strip()

    kept, removed, marked, norm, yrfix, catfix = [], [], 0, 0, 0, 0
    for r in b:
        pid = r[ci["paper_id"]]
        if pid in DROP_CASES_OF:
            removed.append(r[ci["case_id"]])
            continue
        if pid in SIM_PAPERS and r[ci["rate_source"]].strip() in ("figure", "text", "table", "derived"):
            r[ci["rate_source"]] = "simulation"
            marked += 1
        if not r[ci["rate_source"]].strip() and not r[ci["growth_rate_um_per_h"]].strip():
            r[ci["rate_source"]] = "none"
            marked += 1
        sv = r[ci["solvent"]].strip()
        if sv in SOLVENT_NORM:
            r[ci["solvent"]] = SOLVENT_NORM[sv]
            norm += 1
        if r[ci["case_id"]] in SI_SC_CASES:
            r[ci["solvent"]] = "Si-Sc"
            norm += 1
        if r[ci["case_id"]] in SI_AL_CASES:
            r[ci["solvent"]] = "Si-Al"
            norm += 1
        if r[ci["case_id"]] in POLYTYPE_FIX:
            r[ci["polytype"]] = POLYTYPE_FIX[r[ci["case_id"]]]
            norm += 1
        for bf in BINARY_FIELDS:
            v = r[ci[bf]].strip()
            if v == "True": r[ci[bf]] = "1"
            elif v == "False": r[ci[bf]] = "0"
            elif v not in ("0","1","","improved"): r[ci[bf]] = ""
        catfix += normalize_category(r, ci)
        if r[ci["case_id"]] in T_CORRECT:
            r[ci["T_setpoint_C"]] = T_CORRECT[r[ci["case_id"]]]
        if r[ci["case_id"]] in GRADE_FIX:
            r[ci["quality_grade"]] = GRADE_FIX[r[ci["case_id"]]]
        doi = r[ci["doi"]].strip().lower()
        if doi in doi_year:
            y = r[ci["year"]].strip()
            if y != doi_year[doi]:
                r[ci["year"]] = doi_year[doi]
                yrfix += 1
        kept.append(r)

    with p.open("w", newline="", encoding="utf-8-sig") as fh:
        csv.writer(fh).writerows([h] + kept)
    print(f"删除重复 case {len(removed)} 个")
    print(f"仿真标记: {marked} 个")
    print(f"溶剂归一化: {norm} 个")
    print(f"分类字段规范化: {catfix} 个")
    print(f"年份按DOI校正: {yrfix} 个")
    print(f"cases.csv 现为 {len(kept)} 条")
    return 0


if __name__ == "__main__":
    sys.exit(main())
