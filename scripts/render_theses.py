#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""用 pypdfium2 把 theses 全部页面渲染为 PNG（解决矢量页问题）。"""
import sys
from pathlib import Path

try:
    import pypdfium2 as pdfium
except ImportError:  # 若使用随仓库附带的本地库
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "libs"))
    import pypdfium2 as pdfium

D = Path(__file__).resolve().parent.parent / "theses_decrypted"
OUT = Path(__file__).resolve().parent.parent / "paper" / "thesis_render"

for f in sorted(D.glob("*.pdf")):
    outdir = OUT / f.stem
    outdir.mkdir(parents=True, exist_ok=True)
    try:
        pdf = pdfium.PdfDocument(str(f))
        n = 0
        for i in range(len(pdf)):
            page = pdf[i]
            img = page.render(scale=2).to_pil()
            img.save(outdir / f"p{i+1:03d}.png")
            n += 1
        print(f"{f.stem}: {n} 页")
    except Exception as e:
        print(f"{f.stem}: 失败 {e}")
