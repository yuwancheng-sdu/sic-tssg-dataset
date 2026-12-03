#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""v2 figures (improved): overview 2x2, sorted coverage, design map with n=."""
import csv, statistics
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "paper" / "figures_v4"
OUT.mkdir(exist_ok=True)
FONT = r"C:\Windows\Fonts\arial.ttf"
FBOLD = r"C:\Windows\Fonts\arialbd.ttf"
GRAY = (70, 70, 70)
BLUE = (49, 87, 130)
RED = (170, 50, 50)

def F(sz, bold=False):
    try: return ImageFont.truetype(FBOLD if bold else FONT, sz)
    except Exception: return ImageFont.load_default()

def nice_max(v):
    if v <= 0: return 1
    import math
    mag = 10 ** math.floor(math.log10(v))
    for m in (1, 1.5, 2, 2.5, 3, 4, 5, 7.5, 10):
        if m*mag >= v: return m*mag
    return 10*mag

IMG = None  # 由 main() 设置，供旋转文字使用


def rot_text(xy, text, font, fill, angle=45):
    """在画布上绘制旋转文字（用于 x 轴长标签）。"""
    bbox = font.getbbox(text)
    w = max(1, bbox[2] - bbox[0])
    h = max(1, bbox[3] - bbox[1])
    tmp = Image.new("RGBA", (w + 10, h + 10), (255, 255, 255, 0))
    td = ImageDraw.Draw(tmp)
    td.text((5 - bbox[0], 5 - bbox[1]), text, font=font, fill=fill)
    rot = tmp.rotate(angle, expand=True, resample=Image.BICUBIC)
    IMG.paste(rot, (int(xy[0] - rot.width / 2), int(xy[1])), rot)


def bar_panel(d, box, title, labels, values, ymax=None, color=BLUE, label_bars=False, xfont=13, bottom=70, rotx=False):
    x0,y0,x1,y1 = box
    d.text((x0, y0), title, fill="black", font=F(20, True))
    px0,py0,px1,py1 = x0+70, y0+48, x1-15, y1-bottom
    vmax = nice_max(max(values)*1.1) if (ymax is None and values) else (ymax or 1)
    for k in range(5):
        y = py1 - k*(py1-py0)/4
        d.line([(px0,y),(px1,y)], fill=(228,228,228), width=1)
        val = vmax*k/4
        txt = f"{val:.0f}" if vmax >= 10 else f"{val:.2f}"
        d.text((px0-58, y-8), txt, fill=GRAY, font=F(12))
    d.line([(px0,py0),(px0,py1)], fill=GRAY, width=1)
    d.line([(px0,py1),(px1,py1)], fill=GRAY, width=1)
    n = len(values) or 1
    bw = (px1-px0)/n
    for i,(lab,v) in enumerate(zip(labels, values)):
        bx0 = px0+i*bw+bw*0.16; bx1 = px0+(i+1)*bw-bw*0.16
        by = py1 - (v/vmax)*(py1-py0)
        d.rectangle([bx0,by,bx1,py1], fill=color, outline=GRAY)
        if label_bars:
            d.text((bx0+(bx1-bx0)/2-16, by-22), f"n={v}" if v<1000 else "", fill=GRAY, font=F(12))
        cx = bx0 + (bx1 - bx0) / 2
        if rotx:
            rot_text((cx, py1 + 8), lab, F(xfont), "black", angle=90)
        else:
            d.text((cx-14, py1+6), lab, fill="black", font=F(xfont))

def main():
    rows = list(csv.reader(open(ROOT/"data"/"cases.csv", encoding="utf-8-sig")))
    h,b = rows[0], rows[1:]; ci = {x:i for i,x in enumerate(h)}; N = len(b)

    # ---------- Fig 2: overview ----------
    W,H = 1500, 1150
    img = Image.new("RGB",(W,H),"white"); d = ImageDraw.Draw(img)
    global IMG
    IMG = img
    d.text((40,20),"Figure 2  Dataset overview",fill="black",font=F(26,True))
    q = [(40,70,740,570),(760,70,1460,570),(40,600,740,1120),(760,600,1460,1120)]
    sol = Counter(r[ci["solvent_full"]].strip() for r in b if r[ci["solvent_full"]].strip())
    items = sorted([(k, v) for k, v in sol.items() if k != "other" and v >= 6], key=lambda t: -t[1])
    labs = [k.replace("-", "\u2013") for k, _ in items] + (["other"] if sol.get("other", 0) >= 6 else [])
    vals = [v for _, v in items] + ([sol["other"]] if sol.get("other", 0) >= 6 else [])
    bar_panel(d,q[0],"a  Cases by solvent system",labs,vals,xfont=11,bottom=150,rotx=True)
    dec = Counter((int(r[ci["year"]])//10*10) for r in b if r[ci["year"]].strip())
    ds = list(range(1960,2030,10))
    bar_panel(d,q[1],"b  Cases by publication decade",[f"{x}s" for x in ds],[dec.get(x,0) for x in ds])
    gr = Counter(r[ci["quality_grade"]].strip() or "—" for r in b)
    bar_panel(d,q[2],"c  Data-completeness grade",["A","B","C"],[gr.get("A",0),gr.get("B",0),gr.get("C",0)])
    rates=[]
    for r in b:
        if r[ci["rate_source"]].strip() in ("simulation","relative-only","none",""): continue
        try: rates.append(float(r[ci["growth_rate_um_per_h"]]))
        except: pass
    bins=[0,5,20,50,100,200,500,1000,2001]
    labels=["<5","5\u201320","20\u201350","50\u2013100","100\u2013200","200\u2013500","500\u20131000","1000\u20132000"]
    cnt=[0]*(len(bins)-1)
    for v in rates:
        for i in range(len(bins)-1):
            if bins[i] <= v < bins[i+1]: cnt[i]+=1; break
    bar_panel(d,q[3],"d  Experimental growth-rate distribution (\u00b5m/h)",labels,cnt,xfont=9)
    img.save(OUT/"fig2_overview.png"); print("fig2", len(rates), "rates")

    # ---------- Fig 3: sorted coverage ----------
    W,H = 1500, 1000
    img = Image.new("RGB",(W,H),"white"); d = ImageDraw.Draw(img)
    d.text((40,20),"Figure 3  Field coverage: fraction of the 772 cases in which each field is reported",fill="black",font=F(24,True))
    fields=[("solvent","Solvent"),("crucible_type","Crucible"),("T_setpoint_C","Temperature"),
            ("polytype","Polytype"),("polarity","Polarity"),("offcut_deg","Off-cut"),
            ("growth_time_h","Growth time"),("crystal_diameter_mm","Diameter"),
            ("polytype_inclusion","Polytype incl."),("growth_rate_um_per_h","Growth rate"),
            ("step_bunching_present","Step bunching"),("pressure_pa","Pressure"),
            ("surface_rough_reported","Roughness"),("rot_crystal_rpm","Rotation"),
            ("solution_height_mm","Solution height"),("solvent_inclusion","Solvent incl."),
            ("doping_type","Doping"),("delta_T_K","ΔT"),
            ("TSD","TSD"),("XRD_FWHM_arcsec","XRD FWHM"),
            ("BPD","BPD"),("stacking_fault","Stacking fault"),
            ("micropipe","Micropipe"),("carrier_cm3","Carrier"),
            ("rate_uniformity","Rate uniformity")]
    vals=[100*sum(1 for r in b if r[ci[k]].strip())/N for k,_ in fields]
    pairs=sorted(zip(fields,vals), key=lambda t:-t[1])
    xl,ytop,ybot = 360,80,920
    bh=(ybot-ytop)/len(pairs)
    for k in range(6):
        x=xl+k*(W-xl-140)/5
        d.line([(x,ytop-10),(x,ybot)],fill=(228,228,228),width=1)
        d.text((x-10,ybot+8),f"{k*20}",fill=GRAY,font=F(13))
    for i,((key,lab),v) in enumerate(pairs):
        yy=ytop+i*bh
        w=(v/100)*(W-xl-140)
        col=RED if lab in ("ΔT","Rate uniformity") else BLUE
        d.rectangle([xl,yy+bh*0.15,xl+max(w,2),yy+bh*0.85],fill=col,outline=GRAY)
        d.text((xl-310,yy+bh*0.25),lab,fill="black",font=F(14))
        d.text((xl+max(w,2)+6,yy+bh*0.25),f"{v:.0f}%",fill="black",font=F(13))
    img.save(OUT/"fig3_coverage.png"); print("fig3")

    # ---------- Fig 4: design map with n= ----------
    W,H = 1500, 700
    img = Image.new("RGB",(W,H),"white"); d = ImageDraw.Draw(img)
    d.text((40,15),"Figure 4  Solvent-system-dependent growth rate and defect outcomes (solvent_full)",fill="black",font=F(24,True))
    rate=defaultdict(list)
    for r in b:
        if r[ci["rate_source"]].strip() in ("simulation","relative-only","none",""): continue
        try: v=float(r[ci["growth_rate_um_per_h"]])
        except: continue
        if r[ci["solvent_full"]].strip(): rate[r[ci["solvent_full"]].strip()].append(v)
    order=["Si","Si-Cr","Si-Cr-Al","Si-Cr-Al-Ce","Si-Ti","Si-Fe","Si-Al","Si-Sc","other"]
    ml=[o for o in order if rate.get(o)]; mv=[round(statistics.median(rate[o]),3) for o in ml]
    bar_panel(d,(40,60,740,690),"a  Median experimental growth rate (µm/h)",ml,mv,label_bars=False)
    # n= under labels
    for i,o in enumerate(ml):
        bw=(740-40-85)/len(ml)
        d.text((40+70+i*bw+bw*0.16, 690-40), f"n={len(rate[o])}", fill=GRAY, font=F(12))
    inc=[]; inc_l=[]
    for o in order:
        sub=[r for r in b if r[ci["solvent_full"]].strip()==o and r[ci["solvent_inclusion"]].strip() in ("0","1","improved")]
        if sub:
            ones=sum(1 for r in sub if r[ci["solvent_inclusion"]].strip()=="1")
            inc_l.append(o); inc.append(round(100*ones/len(sub)))
    bar_panel(d,(760,60,1460,690),"b  Solvent-inclusion rate (% of reporting cases)",inc_l,inc,ymax=100)
    for i,o in enumerate(inc_l):
        sub=[r for r in b if r[ci["solvent_full"]].strip()==o and r[ci["solvent_inclusion"]].strip() in ("0","1","improved")]
        bw=(1460-760-85)/len(inc_l)
        d.text((760+70+i*bw+bw*0.16, 690-40), f"n={len(sub)}", fill=GRAY, font=F(12))
    img.save(OUT/"fig4_designmap.png"); print("fig4")

if __name__ == "__main__":
    main()
