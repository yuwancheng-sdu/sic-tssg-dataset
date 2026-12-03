# -*- coding: utf-8 -*-
"""把 raw_extraction_records.csv 拆分回 raw2/*.json，供四步管线复现。"""
import csv, json, shutil
from collections import OrderedDict
from pathlib import Path

def main():
    root = Path(__file__).resolve().parent.parent
    src = root / "raw_extraction_records.csv"
    if not src.exists():
        # 也允许放在 data/ 下
        src = root / "data" / "raw_extraction_records.csv"
    if not src.exists():
        raise SystemExit("未找到 raw_extraction_records.csv")
    rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
    # 55 个 schema 字段名
    schema = list(csv.reader(open(root / "data" / "cases.csv", encoding="utf-8-sig")))[0]
    outdir = root / "data" / "raw2"
    outdir.mkdir(parents=True, exist_ok=True)
    batches = OrderedDict()
    for r in rows:
        b = r["batch"]
        batches.setdefault(b, OrderedDict())
        pid = r["paper_id"]
        if pid not in batches[b]:
            batches[b][pid] = {"paper_id": pid, "doi": r.get("doi", ""), "title": r.get("title", ""), "cases": []}
        if r.get("case_index") != "":
            case = {k: (r.get(k) or "") for k in schema}
            batches[b][pid]["cases"].append(case)
    n = 0
    for b, recs in batches.items():
        j = list(recs.values())
        (outdir / f"{b}.json").write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8")
        n += len(j)
    print(f"已生成 {len(batches)} 个 raw2/*.json，共 {n} 条记录")

if __name__ == "__main__":
    main()
