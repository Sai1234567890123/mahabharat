"""Per-shot asset lists from the master asset register (studio/refs/asset-catalogue/master_register/master_register.csv).
Gemini reads the whole register (id | name | kind | category | status) and picks, for each shot, the environment,
props/weapons, characters, animation, VFX and sound rows it needs. Writes shot_assets.csv and shot_assets.md.
"""
import csv, json, os, collections
import map_studies_llm as m1

H = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(m1.M, "studio", "refs", "asset-catalogue", "master_register", "master_register.csv")
rows = list(csv.DictReader(open(REG, encoding="utf-8-sig")))
byid = {r["id"]: r for r in rows}
compact = "\n".join(f"{r['id']}|{r['name'][:60]}|{r['kind']}|{r['category'][:30]}|{r['status'][:20]}" for r in rows)
SH = json.load(open(os.path.join(H, "storyboard.json"), encoding="utf-8"))["shots"]
cache = os.path.join(H, "shot_assets.json")
res = json.load(open(cache, encoding="utf-8")) if os.path.exists(cache) else {}
acts = collections.OrderedDict()
for x in SH: acts.setdefault(x["act"], []).append(x)
for act, shots in acts.items():
    todo = [x for x in shots if x["id"] not in res and not x["src"].startswith(("card", "black", "impact", "yantra"))]
    if not todo: continue
    p = ("You are the asset supervisor. For each trailer shot below, pick from the ASSET REGISTER the rows this shot needs "
         "when it is built in 3D: environment/terrain/scans/plants/HDRI sky, props and weapons, characters (our cast), animation "
         "clips or sets, VFX packs, and 2-4 sound effects. 6 to 15 register ids per shot, only ids that exist in the register, "
         "most important first. Return JSON {\"TRxxx\": [\"id\", ...], ...}.\n\nSHOTS:\n" +
         "\n".join(f"{x['id']}: {x['shot']} | chars: {x['chars']} | sound: {x['sound']}" for x in todo) +
         "\n\nASSET REGISTER (id|name|kind|category|status):\n" + compact)
    out = m1.ask(p)
    if isinstance(out, list):  # sometimes [{"TR001": [...]}, ...] or [{"shot": "TR001", "ids": [...]}]
        norm = {}
        for d in out:
            if isinstance(d, dict):
                if "shot" in d: norm[d["shot"]] = d.get("ids") or d.get("assets") or []
                else: norm.update({k: v for k, v in d.items() if isinstance(v, list)})
        out = norm
    for k, v in out.items():
        res[k] = [i for i in v if i in byid]
    json.dump(res, open(cache, "w", encoding="utf-8"), indent=0)
    print("act", act, len(todo), flush=True)
used = collections.Counter(i for v in res.values() for i in v)
with open(os.path.join(H, "shot_assets.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["shot", "asset_id", "name", "kind", "source", "status", "location"])
    for x in SH:
        for i in res.get(x["id"], []):
            r = byid[i]; w.writerow([x["id"], i, r["name"], r["kind"], r["source"], r["status"], r["location"]])
with open(os.path.join(H, "shot_assets.md"), "w", encoding="utf-8") as f:
    f.write(f"# Assets per trailer shot\n\n{len(used)} distinct register rows used across {len(res)} shots "
            f"(register has {len(rows)} rows / 11,393 assets). Kinds used: " +
            ", ".join(f"{k} {v}" for k, v in collections.Counter(byid[i]['kind'] for i in used).most_common()) + "\n\n| Shot | Assets |\n|---|---|\n")
    for x in SH:
        if x["id"] in res:
            f.write(f"| {x['id']} | " + "; ".join(byid[i]["name"][:40] for i in res[x["id"]]) + " |\n")
print("distinct", len(used))
