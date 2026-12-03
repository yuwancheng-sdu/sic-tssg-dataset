#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Figure 1 v3: Scientific-Data-style pipeline with cylinders, callouts, annotations."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "paper" / "figures_v3"
OUT.mkdir(exist_ok=True)
FB = r"C:\Windows\Fonts\arialbd.ttf"
FR = r"C:\Windows\Fonts\arial.ttf"
FC = r"C:\Windows\Fonts\consola.ttf"
INK = (50, 50, 50)
FILL = (232, 240, 248)
FILL2 = (245, 245, 245)
ACC = (49, 87, 130)

def F(sz, bold=False, mono=False):
    try:
        return ImageFont.truetype(FC if mono else (FB if bold else FR), sz)
    except Exception:
        return ImageFont.load_default()

W, H = 1500, 1250
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

def cylinder(x0, y0, x1, y1, t1, t2="", fill=FILL):
    ry = 22
    d.ellipse([x0, y0, x1, y0 + 2*ry], fill=fill, outline=INK, width=2)
    d.rectangle([x0, y0+ry, x1, y1-ry], fill=fill, outline=None)
    d.line([(x0, y0+ry), (x0, y1-ry)], fill=INK, width=2)
    d.line([(x1, y0+ry), (x1, y1-ry)], fill=INK, width=2)
    d.arc([x0, y1-2*ry, x1, y1], 0, 180, fill=INK, width=2)
    cy = y0 + (y1-y0)//2
    d.text((x0+18, cy-24), t1, fill=INK, font=F(21, True))
    if t2:
        d.text((x0+18, cy+6), t2, fill=(90, 90, 90), font=F(15))

def procbox(x0, y0, x1, y1, t1, t2=""):
    d.rounded_rectangle([x0, y0, x1, y1], radius=10, fill="white", outline=INK, width=2)
    cy = y0 + (y1-y0)//2
    d.text((x0+16, cy-24), t1, fill=INK, font=F(20, True))
    if t2:
        d.text((x0+16, cy+6), t2, fill=(90, 90, 90), font=F(14))

def arrow(x, y0, y1):
    d.line([(x, y0), (x, y1-14)], fill=INK, width=2)
    d.polygon([(x-7, y1-14), (x+7, y1-14), (x, y1)], fill=INK)

def dashed(x0, y0, x1, y1, seg=9, gap=7):
    # horizontal or vertical dash
    if y0 == y1:
        x = x0
        while x < x1:
            d.line([(x, y0), (min(x+seg, x1), y0)], fill=INK, width=2)
            x += seg + gap
    else:
        y = y0
        while y < y1:
            d.line([(x0, y), (x0, min(y+seg, y1))], fill=INK, width=2)
            y += seg + gap

# ---------------- Left: main flow ----------------
LX0, LX1 = 60, 520
cylinder(LX0, 40, LX1, 170, "Literature corpus", "480 papers · 1967–2026")
arrow(290, 170, 210)
procbox(LX0, 210, LX1, 300, "Deduplication + screening", "DOI / SHA-256 · PVT, CVD, non-SiC removed")
arrow(290, 300, 340)
cylinder(LX0, 340, LX1, 470, "In-scope corpus", "320 papers")
arrow(290, 470, 510)
procbox(LX0, 510, LX1, 640, "LLM extraction", "55 fields · coding manual · page anchors")
arrow(290, 640, 680)
cylinder(LX0, 680, LX1, 810, "Structured dataset", "772 cases × 55 fields")

# ---------------- Left annotations (recovery + validation) ----------------
d.rounded_rectangle([40, 850, 540, 1010], radius=8, fill=FILL2, outline=INK, width=2)
d.text((58, 862), "Recovery of unreadable records", fill=INK, font=F(15, True))
for i, s in enumerate(["12 scanned papers → page-image extraction",
                       "7 theses → pypdfium2 page rendering",
                       "1,000+ text-layer PDFs → pypdf"]):
    d.text((58, 886+i*26), "• " + s, fill=INK, font=F(13))

d.rounded_rectangle([40, 1030, 540, 1170], radius=8, fill=FILL2, outline=INK, width=2)
d.text((58, 1042), "Double-coding validation", fill=INK, font=F(15, True))
d.text((58, 1066), "40 full-text re-coded cases", fill=INK, font=F(13))
d.text((58, 1090), "Cohen's κ = 0.81 – 1.00", fill=INK, font=F(13))
d.text((58, 1114), "(4 principal outcome fields)", fill=(90, 90, 90), font=F(12))

# ---------------- Right: example input ----------------
RX0, RX1 = 600, 1460
d.rectangle([RX0, 40, RX1, 400], fill="white", outline=INK, width=2)
d.text((RX0+16, 52), "Example source passage", fill=INK, font=F(15, True))
lines = [
    '"...at 1850 °C the crystal surface was relatively smooth, hexagonal..."',
    '"...thickness tests at 1750/1800/1850 °C gave 160/200/230 µm/h..."',
    '"...this section does not mention internal solvent inclusions..."',
]
# highlight bars drawn FIRST so text stays on top; aligned to the key phrases
d.rectangle([RX0+16, 110, RX0+130, 128], fill=(205, 225, 250))     # 1850 °C
d.rectangle([RX0+16, 140, RX0+360, 158], fill=(205, 245, 210))     # 230 µm/h
d.rectangle([RX0+16, 170, RX0+240, 188], fill=(255, 228, 205))     # does not mention
for i, s in enumerate(lines):
    d.text((RX0+16, 110+i*30), s, fill=(30, 30, 30), font=F(12))
d.text((RX0+16, 260), "Every code is anchored to a verbatim quote + page number", fill=(90, 90, 90), font=F(13))

# ---------------- Right: example record ----------------
d.rectangle([RX0, 430, RX1, 700], fill="white", outline=INK, width=2)
d.text((RX0+16, 442), "Structured record (one case = one row)", fill=INK, font=F(15, True))
js = [
    '{',
    '  "case_id": "P478-C8", "solvent": "Si-Cr",',
    '  "T_setpoint_C": 1850, "growth_time_h": 40,',
    '  "growth_rate_um_per_h": 0.230,',
    '  "rate_source": "text", "polytype": "4H",',
    '  "surface_rough_reported": 0,',
    '  "quality_grade": "B", "notes": "p53-54, 3.4.3"',
    '}',
]
for i, s in enumerate(js):
    d.text((RX0+18, 472+i*24), s, fill=INK, font=F(13, mono=True))

# ---------------- Right bottom: table ----------------
ty = 730
d.text((RX0, ty-26), "Dataset composition", fill=INK, font=F(15, True))
cols = [RX0, RX0+300, RX0+560, RX0+800]
rows = [
    ["Grade", "Meaning", "Cases", "Share"],
    ["A", "rate + ΔT + defects", "7", "0.9%"],
    ["B", "rate or main qualitative", "412", "53.7%"],
    ["C", "supporting / no growth", "267", "34.8%"],
    ["—", "not graded", "81", "10.6%"],
]
for ri, row in enumerate(rows):
    yy = ty + ri*32
    if ri == 0:
        d.rectangle([RX0, yy, RX1, yy+32], fill=FILL2)
    for ci, cell in enumerate(row):
        d.text((cols[ci]+10, yy+6), cell, fill=INK, font=F(14, ri == 0))
    d.line([(RX0, yy+32), (RX1, yy+32)], fill=(180, 180, 180), width=1)
for cx in cols[1:]:
    d.line([(cx, ty), (cx, ty+5*32)], fill=(180, 180, 180), width=1)
d.rectangle([RX0, ty, RX1, ty+5*32], outline=INK, width=2)

# ---------------- connectors from left to right ----------------
dashed(RX0-40, 240, RX0, 240)
dashed(RX0-40, 240, RX0-40, 560)
dashed(RX0-40, 560, RX0, 560)
d.text((RX0-38, 250), "sampled", fill=(90, 90, 90), font=F(11))

img.save(OUT / "fig1_pipeline.png")
print("saved", OUT / "fig1_pipeline.png")
