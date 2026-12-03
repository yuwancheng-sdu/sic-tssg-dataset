#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""语料库准备（健壮版）：给 lit2+lit3 抽全文、建总登记表、更新全库 DOI。
- 逐页/逐文件 try-except，坏 PDF 跳过不中断
- 已存在的 .txt 直接复用（可断点续跑）
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\)\]\},]+")


def dump_full(pdf: Path) -> str:
    try:
        r = PdfReader(str(pdf))
    except Exception:
        return ""
    parts = []
    for p in r.pages:
        try:
            t = p.extract_text() or ""
        except Exception:
            t = ""
        parts.append(t)
    return "\n\n---- PAGE BREAK ----\n\n".join(parts)


def meta_title(pdf: Path) -> str:
    try:
        return (PdfReader(str(pdf)).metadata or {}).get("/Title", "") or ""
    except Exception:
        return ""


def main() -> int:
    idx_rows = []
    for r in list(csv.reader(open(ROOT / "data" / "index.csv", encoding="utf-8-sig")))[1:]:
        if r and r[0]:
            idx_rows.append([r[0], "lit", r[1], r[2], r[4], r[6]])
    all_dois = set(open(ROOT / "data" / "corpus_dois.txt", encoding="utf-8").read().split())
    pid = 25
    fails = []

    for folder in ["lit2", "lit3"]:
        outdir = ROOT / "data" / f"text_{folder}"
        outdir.mkdir(exist_ok=True)
        pdfs = sorted((ROOT / folder).rglob("*.pdf"))
        for i, pdf in enumerate(pdfs, 1):
            pid += 1
            txt_path = outdir / f"{pdf.stem}.txt"
            try:
                if txt_path.exists() and txt_path.stat().st_size > 0:
                    full = txt_path.read_text(encoding="utf-8", errors="ignore")
                else:
                    full = dump_full(pdf)
                    txt_path.write_text(full, encoding="utf-8", errors="ignore")
                first = full.split("---- PAGE BREAK ----", 1)[0][:600] if full else ""
                m = DOI_RE.search(first)
                doi = (m.group(0).rstrip(".,;") if m else "").lower()
                if doi:
                    all_dois.add(doi)
                title = meta_title(pdf)[:120]
                idx_rows.append([f"P{pid:03d}", folder, pdf.name, doi, "", title])
            except Exception as e:
                fails.append((folder, pdf.name, str(e)[:70]))
                idx_rows.append([f"P{pid:03d}", folder, pdf.name, "", "", ""])
            if i % 50 == 0:
                print(f"[{folder}] {i}/{len(pdfs)}", flush=True)
        print(f"[{folder}] done: {len(pdfs)} 篇", flush=True)

    with (ROOT / "data" / "index_master.csv").open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["paper_id", "folder", "filename", "doi", "year", "title"])
        w.writerows(idx_rows)
    (ROOT / "data" / "corpus_dois.txt").write_text("\n".join(sorted(all_dois)), encoding="utf-8")

    print(f"\n完成：总登记 {len(idx_rows)} 篇，DOI {len(all_dois)} 个，失败 {len(fails)} 篇", flush=True)
    if fails:
        (ROOT / "data" / "dump_failures.txt").write_text(
            "\n".join(f"{a}\t{b}\t{c}" for a, b, c in fails), encoding="utf-8")
        print(f"失败清单 -> data/dump_failures.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
