import json, pathlib
from PIL import Image
BR = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity\brain\e5d2a741-ff14-4964-9ff7-ed3769a8187f")
SITE = pathlib.Path(r"C:\Users\dharm\prasannasaidharmanaclaudefolder\cast_review\site")
chars = json.load(open(pathlib.Path(__file__).with_name("chars90.json")))
out, files = [], ["index.html", "cast2.json"]
for cid, name, _a, _e, role in chars:
    V = pathlib.Path(r"D:\mahabharat_refs") / cid / "v2"
    if not (BR / f"{cid}_nb3_c1_left.png").exists() or not (V / "manifest.json").exists(): continue
    man = json.load(open(V / "manifest.json")); d = SITE / "v2" / cid; d.mkdir(parents=True, exist_ok=True)
    for v in ("front", "back", "left"):
        im = Image.open(BR / f"{cid}_nb3_c1_{v}.png").convert("RGB"); im.thumbnail((700, 940)); im.save(d / f"tt_{v}.jpg", quality=86); files.append(f"v2/{cid}/tt_{v}.jpg")
    top = [m for m in man if m["kind"] == "concept"][:12]
    for m in top:
        im = Image.open(V / "raw" / f"{m['ref']:03d}.jpg").convert("RGB"); im.thumbnail((420, 560)); im.save(d / f"c{m['ref']:03d}.jpg", quality=82); files.append(f"v2/{cid}/c{m['ref']:03d}.jpg")
    im = Image.open(V / "sheet100.jpg") if (V / "sheet100.jpg").exists() else None
    if im: im.save(d / "sheet100.jpg", quality=78); files.append(f"v2/{cid}/sheet100.jpg")
    cands = json.load(open(V / "candidates.json")) if (V / "candidates.json").exists() else []
    out.append({"id": cid, "name": name, "role": role, "cands": len(cands), "concept": sum(1 for m in man if m["kind"] == "concept"),
                "serial": sum(1 for m in man if m["kind"] == "serial"), "top": [[m["ref"], m.get("q"), m.get("adds", ""), bool(m.get("named"))] for m in top], "sheet": bool(im)})
(SITE / "cast2.json").write_text(json.dumps(out, indent=1))
json.dump([{"as": f, "path": str(SITE / f).replace("\\", "/")} for f in files], open(pathlib.Path(__file__).with_name("site_files.json"), "w"))
print(len(out), [o["id"] for o in out], len(files))
