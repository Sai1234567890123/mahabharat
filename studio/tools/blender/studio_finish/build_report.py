"""Collect every per-asset report and the review verdicts into one table.

python3 build_report.py [--root /mnt/project-files/studio-finish] [--csv OUT.csv] [--json OUT.json]
Verdicts come from batches/*_review.json (the batch reviewers) and batches/final_review.json (later passes,
which win). An asset with no verdict gets one from its own report (PASS -> READY, flags -> READY_WITH_NOTES).
"""
import argparse, csv, glob, json, os

ap = argparse.ArgumentParser()
ap.add_argument("--root", default="/mnt/project-files/studio-finish")
ap.add_argument("--csv", default="")
ap.add_argument("--json", default="")
a = ap.parse_args()

verdict = {}
for f in sorted(glob.glob(os.path.join(a.root, "batches", "batch_*_review.json"))) + \
        [os.path.join(a.root, "batches", "final_review.json")]:
    if os.path.exists(f):
        for x in json.load(open(f)).get("assets", []):
            verdict[x["id"]] = x

rows = []
for lst in sorted(glob.glob(os.path.join(a.root, "batches", "batch_[0-9][0-9].txt"))):
    for line in open(lst):
        if not line.strip():
            continue
        path, cat = line.split()[:2]
        aid = os.path.splitext(os.path.basename(path))[0]
        aid = aid[3:] if aid.startswith("SM_") else aid
        d = os.path.join(a.root, "assets", cat, aid)
        rp = os.path.join(d, f"{aid}_report.json")
        r = json.load(open(rp)) if os.path.exists(rp) else None
        v = verdict.get(aid, {})
        if r is None:
            auto = "FAILED"
        else:
            auto = "READY" if r["status"] == "PASS" else "READY_WITH_NOTES"
        after = (r or {}).get("after", {})
        rows.append({
            "id": aid, "category": cat, "source": path,
            "verdict": v.get("verdict", auto),
            "notes": v.get("notes", "; ".join((r or {}).get("flags", [])) or ("" if r else "no output")),
            "tris_before": (r or {}).get("before", {}).get("tris", ""),
            "tris_lod0": after.get("tris", ""), "tris_lod1": (after.get("lod_tris") or ["", ""])[0],
            "tris_lod2": (after.get("lod_tris") or ["", ""])[-1],
            "size_m": "x".join(str(x) for x in after.get("dims", [])),
            "texture_px": after.get("texture_px", "") if cat != "hastinapur_kit" else "tiling",
            "emissive": bool(r and any("emissive" in x for x in r.get("fixed", []))),
            "rigged": bool(r and r.get("checks", {}).get("rigged")),
            "collision": "UCX" if after.get("ucx") else "complex-as-simple",
            "mb": after.get("size_mb", ""),
            "fixed": " | ".join((r or {}).get("fixed", [])),
        })

if a.csv:
    with open(a.csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
if a.json:
    json.dump(rows, open(a.json, "w"), indent=1)
from collections import Counter
print(len(rows), dict(Counter(r["verdict"] for r in rows)))
for c in sorted(set(r["category"] for r in rows)):
    print(c, dict(Counter(r["verdict"] for r in rows if r["category"] == c)))
