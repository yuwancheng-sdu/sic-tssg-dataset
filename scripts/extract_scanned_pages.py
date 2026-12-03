#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把 12 篇真扫描件的页面图片抽出来。"""
import csv, io, sys
from pathlib import Path
from pypdf import PdfReader
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "paper" / "scan_pages"

SCANNED = ["P344", "P326", "P380", "P361", "P393", "P402", "P424", "P438",
           "P455", "P460", "P462", "P465"]

idx = {r[0]: (r[1], r[2]) for r in list(csv.reader(open(ROOT / "data" / "index_master.csv", encoding="utf-8-sig")))[1:]}

for pid in SCANNED:
    folder, fn = idx.get(pid, ("", ""))
    pdf = ROOT / folder / fn
    if not pdf.exists():
        print(f"  {pid}: PDF 不存在 {fn}")
        continue
    d = OUT / pid
    d.mkdir(parents=True, exist_ok=True)
    try:
        r = PdfReader(str(pdf))
        n = 0
        for i, page in enumerate(r.pages):
            for j, im in enumerate(page.images):
                try:
                    img = Image.open(io.BytesIO(im.data))
                    if img.mode not in ("RGB", "L"):
                        img = img.convert("RGB")
                    # 跳过太小的横幅页眉图
                    if img.size[0] * img.size[1] < 100000:
                        continue
                    fn_out = d / f"p{i+1:02d}.png"
                    img.save(fn_out)
                    n += 1
                    break  # 每页取第一张大图
                except Exception:
                    pass
        print(f"  {pid}: {len(r.pages)} 页 -> {n} 张图片")
    except Exception as e:
        print(f"  {pid}: 失败 {e}")
