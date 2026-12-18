"""shots.json -> three-strikes tracker CSV (study 021). Plain Python 3, no Blender.
python make_tracker.py <shots.json> <tracker.csv>     (keeps status/strikes/notes already in the CSV)"""
import csv, json, os, sys

src, dst = sys.argv[1], sys.argv[2]
shots = json.load(open(src, encoding="utf-8"))["shots"]
cols = ["shot", "grade", "dur_s", "beat", "status", "strikes", "last_review", "fix_priority", "notes"]
old = {}
if os.path.exists(dst):
    with open(dst, newline="", encoding="utf-8") as f:
        old = {r["shot"]: r for r in csv.DictReader(f)}
with open(dst, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for s in shots:
        r = old.get(s["id"], {})
        w.writerow({
            "shot": s["id"], "grade": s.get("grade", ""), "dur_s": s.get("dur", ""), "beat": s.get("beat", ""),
            "status": r.get("status", "todo"), "strikes": r.get("strikes", "0"),
            "last_review": r.get("last_review", ""), "fix_priority": r.get("fix_priority", ""),
            "notes": r.get("notes", ""),
        })
over = [k for k, r in old.items() if r.get("strikes", "0").isdigit() and int(r["strikes"]) >= 3]
print(f"{len(shots)} shots -> {dst}" + (f"; at three strikes: {', '.join(over)}" if over else ""))
