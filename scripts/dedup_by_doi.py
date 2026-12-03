# -*- coding: utf-8 -*-
"""按 DOI 去重：同一 DOI 多份登记合并为一份（字段互补、独有配置保留）。"""
import csv, json
from collections import Counter, defaultdict
from pathlib import Path

def main():
    root = Path(__file__).resolve().parent.parent
    D = root / "data"
    cases = list(csv.reader(open(D / "cases.csv", encoding="utf-8-sig")))
    H, B = cases[0], cases[1:]
    ci = {c: i for i, c in enumerate(H)}
    im = list(csv.reader(open(D / "index_master.csv", encoding="utf-8-sig")))
    ih, ib = im[0], im[1:]
    ii = {c: i for i, c in enumerate(ih)}

    # 验证集（保留其所在副本，避免影响 κ 的分母）
    val = set()
    for fn in ["kappa_fulltext.json", "kappa_fulltext_a.json", "kappa_fulltext_b.json", "beta_result.json"]:
        p = root / fn
        if p.exists():
            for it in json.loads(p.read_text(encoding="utf-8")):
                if it.get("case_id"): val.add(it["case_id"])
    def valcnt(pid):
        return sum(1 for c in val if c.startswith(pid + "-"))

    cnt = Counter(r[ci["paper_id"]] for r in B)
    doi2p = defaultdict(list)
    for r in ib:
        d = r[ii["doi"]].strip().lower()
        if d: doi2p[d].append(r[ii["paper_id"]])

    keep_meta = {"case_id", "paper_id"}
    dropset = set()
    for d, ps in doi2p.items():
        ps = [p for p in ps if p in cnt]
        if len(ps) < 2: continue
        keep = max(ps, key=lambda p: (valcnt(p), cnt[p], -int(p[1:])))
        base = [r for r in B if r[ci["paper_id"]] == keep]
        nxt = 1 + max([int(r[ci["case_id"]].rsplit("-C", 1)[1]) for r in base] or [0])
        for p in ps:
            if p == keep: continue
            for r in [x for x in B if x[ci["paper_id"]] == p]:
                cand = [b for b in base if b[ci["solvent_full"]] == r[ci["solvent_full"]]
                        and b[ci["T_setpoint_C"]] == r[ci["T_setpoint_C"]]]
                tgt = cand[0] if len(cand) == 1 else None
                if tgt is None and len(cand) > 1:
                    c2 = [b for b in cand if b[ci["growth_rate_um_per_h"]] == r[ci["growth_rate_um_per_h"]]]
                    tgt = c2[0] if len(c2) == 1 else None
                if tgt is not None:
                    for f in H:
                        if f not in keep_meta and not tgt[ci[f]].strip() and r[ci[f]].strip():
                            tgt[ci[f]] = r[ci[f]]
                else:
                    nr = list(r); nr[ci["case_id"]] = f"{keep}-C{nxt}"; nr[ci["paper_id"]] = keep
                    base.append(nr); nxt += 1
            dropset.add(p)

    out = [r for r in B if r[ci["paper_id"]] not in dropset] + \
          [r for r in base if r[ci["paper_id"]] not in {x[ci["paper_id"]] for x in out}]
    with open(D / "cases.csv", "w", newline="", encoding="utf-8-sig") as fh:
        csv.writer(fh).writerows([H] + out)
    kept = [r for r in ib if r[ii["paper_id"]] not in dropset]
    with open(D / "index_master.csv", "w", newline="", encoding="utf-8-sig") as fh:
        csv.writer(fh).writerows([ih] + kept)
    print(f"dedup: 论文 -{len(dropset)}，case {len(B)} -> {len(out)}，index_master {len(ib)} -> {len(kept)}")

if __name__ == "__main__":
    main()
