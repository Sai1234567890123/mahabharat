"""Build the master asset register: one table of every asset we have or plan, across all sources.

Reads only files in this repo (pick lists, catalogue plan, Unreal inventory, built-model folders, cast, FX library)
and writes, into OUT_DIR (default studio/refs/asset-catalogue/master_register/):

  master_register.csv   one row per asset or pack, with kind, source, licence, quantity, parvas, episodes,
                        worlds, status, location, page link, thumbnail link and asset-sheet name
  register.json         same rows, for the HTML page (not committed; rebuild with this script)
  SUMMARY.md            counts by kind, source, world and status

Usage: python tools/asset_register/build_register.py [OUT_DIR]
No network, no model calls.
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAT = ROOT / "studio/refs/asset-catalogue"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else CAT / "master_register"

# Parva number -> series episodes (studio/series_plan.md). Parvas 12-18 come after episode 24.
PARVA_EPS = {1: "1-8", 2: "9-10", 3: "11-14", 4: "15", 5: "16", 6: "17-18", 7: "19-20", 8: "21", 9: "22",
             10: "23", 11: "24"}
PARVA_NAMES = {1: "Adi", 2: "Sabha", 3: "Vana", 4: "Virata", 5: "Udyoga", 6: "Bhishma", 7: "Drona", 8: "Karna",
               9: "Shalya", 10: "Sauptika", 11: "Stri", 12: "Shanti", 13: "Anushasana", 14: "Aswamedhika",
               15: "Asramavasika", 16: "Mausala", 17: "Mahaprasthanika", 18: "Svargarohana"}

# World ids from world/concepts_nb3/NB3_WORLD_CONCEPT_PROMPTS.md, matched by keywords in name/search term.
WORLD_KEYS = [
    ("KRK", "battle war chariot weapon arrow bow spear shield mace gada sword armour armor elephant horse banner conch "
            "drum army soldier cavalry quiver dry ground cracked trampled dust battlefield impact blood whoosh clash"),
    ("CMP", "tent camp torch campfire bonfire night raid owl"),
    ("HST", "palace marble throne court gate column pillar carpet hall royal crown jewel gold urn chhatri dome "
            "statue garuda ganesha mansion"),
    ("MYS", "malachite crystal dice illusion maya mirror"),
    ("IND", "garden fountain canal pergola indraprastha"),
    ("DWK", "sea ocean beach ship coral wave coast harbour harbor shell seagull dwarka dwaraka"),
    ("KMY", "forest jungle moss fern ruin leaves leaf roots log bark stump bush shrub undergrowth temple ruins"),
    ("HIM", "snow mountain cliff glacier pine himalaya granite peak boulder"),
    ("GNG", "river ganga riverbed mud sand reed lotus water stream pebble bank lake pond"),
    ("VYC", "hermit ashram manuscript palm leaf lamp diya altar homa kusa thatch hut deer"),
    ("VRN", "cow flute moon peacock village kadamba butter"),
    ("CSM", "sky hdri cosmic star nebula cloud heaven celestial"),
    ("ARN", "arena target tournament stands"),
    ("MTS", "kitchen cauldron cattle stable"),
]
WORLD_NAMES = {"VYC": "Vyasa's hermitage", "KNV": "Kanva's hermitage", "HST": "Hastinapur", "GNG": "Ganga bank",
               "KSH": "Kashi", "ARN": "Arena", "VNV": "Varanavata", "PNC": "Kampilya", "KHD": "Khandava",
               "IND": "Indraprastha", "MYS": "Maya Sabha", "DWK": "Dwaraka", "KMY": "Forests of exile",
               "HIM": "Himalaya", "NSD": "Nishadha", "SAV": "Savitri's forest", "MTS": "Matsya", "KRK": "Kurukshetra",
               "CMP": "War camps", "DVL": "Dvaipayana lake", "CSM": "Cosmic", "VRN": "Vrindavan", "ALL": "Shared"}


def worlds_for(text):
    t = " " + text.lower() + " "
    hits = [w for w, keys in WORLD_KEYS if any(re.search(r"\b" + re.escape(k), t) for k in keys.split())]
    return ";".join(hits) if hits else "ALL"


def parse_parvas(p):
    p = (p or "").strip().strip('"')
    if not p or p.lower() == "all":
        return list(range(1, 19)) if p.lower() == "all" else []
    out = set()
    for part in p.split(","):
        part = part.strip()
        m = re.match(r"^(\d+)\s*-\s*(\d+)$", part)
        if m:
            out.update(range(int(m.group(1)), int(m.group(2)) + 1))
        elif part.isdigit():
            out.add(int(part))
    return sorted(out)


def eps_for(parvas):
    eps = [PARVA_EPS[p] for p in parvas if p in PARVA_EPS]
    if any(p > 11 for p in parvas):
        eps.append("later")
    return ";".join(dict.fromkeys(eps))


def read_csv(name):
    path = CAT / name
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


rows = []


def add(**kw):
    parvas = kw.pop("parvas", [])
    row = {
        "id": kw["id"], "name": kw["name"], "kind": kw["kind"], "category": kw.get("category", ""),
        "source": kw["source"], "licence": kw.get("licence", ""), "qty": int(kw.get("qty", 1) or 1),
        "parvas": ";".join(str(p) for p in parvas) if parvas else kw.get("parvas_text", ""),
        "episodes": kw.get("episodes") or eps_for(parvas),
        "worlds": kw.get("worlds") or worlds_for(kw["name"] + " " + kw.get("search", "") + " " + kw.get("category", "")),
        "status": kw["status"], "location": kw.get("location", ""), "page": kw.get("page", ""),
        "thumb": kw.get("thumb", ""), "sheet": kw.get("sheet", ""), "search": kw.get("search", ""),
    }
    rows.append(row)


# 1. Megascans and Megaplants (Fab Standard licence)
for name, kind_default in (("megascans_picks.csv", None), ("megaplants_picks.csv", "plant")):
    for r in read_csv(name):
        t = (r.get("type") or "").lower()
        kind = {"surface": "material", "scan": "3D scan", "plant": "plant", "decal": "decal"}.get(t, kind_default or "3D scan")
        folder = "surface" if t == "surface" else "scan"
        add(id="MS-" + r["listing_id"][:8], name=r["title"], kind=kind, category=r.get("category", ""),
            source="Megascans (Fab)", licence="Fab Standard", parvas=parse_parvas(r.get("parva")),
            status="picked; installing in batches (bucket)", search=r.get("search_term", ""),
            location=f"gs://mahabharat-ue-render-07zg/asset-catalogue/megascans/{folder}/", page=r.get("fab_url", ""))

# 2. CC0 / CC-BY libraries with the same columns
LIB = {
    "ambientcg_picks.csv": ("ambientCG", "material", lambda r: ""),
    "polyhaven_picks.csv": ("Poly Haven", None, lambda r: f"https://cdn.polyhaven.com/asset_img/thumbs/{r['id']}.png?width=256"),
    "smithsonian_picks.csv": ("Smithsonian 3D", "3D scan", lambda r: ""),
    "quaternius_picks.csv": ("Quaternius", "3D animated animal pack", lambda r: ""),
}
for name, (src, kind_default, thumb) in LIB.items():
    for r in read_csv(name):
        t = (r.get("type") or "").lower()
        kind = kind_default or {"hdri": "HDRI sky", "scan": "3D scan", "surface": "material"}.get(t, t or "3D scan")
        qty = 1
        m = re.search(r"\((\d+) files\)", r.get("title", ""))
        if m:
            qty = int(m.group(1))
        add(id=f"{src[:2].upper()}-{r['id']}", name=r["title"], kind=kind, source=src, licence=r.get("licence", ""),
            qty=qty, parvas=parse_parvas(r.get("parvas")), status="in bucket", search=r.get("search_term", ""),
            location=r.get("gcs_path", ""), page=r.get("url", ""), thumb=thumb(r))

for r in read_csv("sketchfab_picks.csv"):
    add(id="SK-" + r["id"][:10], name=r["title"], kind="3D scan", source="Sketchfab", licence=r.get("licence", ""),
        status="in bucket", search=r.get("search_term", ""), location=r.get("gcs_path", ""), page=r.get("url", ""),
        category="credit: " + r.get("author", "") if r.get("licence", "").upper().startswith("CC-BY") else "")

# 3. Sounds
for r in read_csv("freesound_picks.csv"):
    add(id="FS-" + r["id"], name=r["name"], kind="SFX sound", category=r.get("term", ""), source="Freesound",
        licence=r.get("licence", ""), status="in bucket", search=r.get("term", ""), location=r.get("gs", ""),
        page=r.get("url", ""), parvas_text="as needed")

# 4. Animation clips
for r in read_csv("mixamo_clips.csv"):
    add(id="MX-" + re.sub(r"\W+", "_", (r.get("file") or "") + "_" + (r.get("clip") or ""))[:40],
        name=f"{r.get('clip', '')} ({r.get('file', '')})", kind="animation clip", category=r.get("tag", ""),
        source="Mixamo", licence=r.get("licence", ""), status="in bucket" if r.get("gs") else "listed",
        search=r.get("tag", ""), location=r.get("gs", ""), worlds=worlds_for(r.get("tag", "")) if r.get("tag") else "ALL")

# 5. Unreal project packs (INVENTORY.md section 2), one row per content folder, qty = .uasset count
inv = (CAT / "INVENTORY.md").read_text(encoding="utf-8") if (CAT / "INVENTORY.md").exists() else ""
sec = inv.split("## 2.", 1)[1].split("###", 1)[0] if "## 2." in inv else ""
OUR_UE = {"Cast", "Cities", "Hastinapur", "Kurukshetra", "ForestRuins", "Forest", "Showcase", "Demo_StyleBible",
          "MasterUniverse", "MSPresets"}
VFX = ("FX", "VFX", "Magic", "Spells", "Fire", "Vefects", "Absorbtion", "Spline")
for m in re.finditer(r"^\| `([^`]+)` \| ([\d,]+) \| ([\d.]+) GB \|", sec, re.M):
    folder, n = m.group(1), int(m.group(2).replace(",", ""))
    if folder.startswith("__") or folder.startswith("Fab/Megascans") or folder in OUR_UE:
        continue  # engine bookkeeping, Megascans rows above, and our own builds (rows below)
    kind = "VFX pack (Unreal)" if any(k.lower() in folder.lower() for k in VFX) else (
        "animation set (Unreal)" if "Animation" in folder or "Mannequin" in folder else "Unreal content pack")
    kind += " [qty = .uasset files]"
    add(id="UE-" + folder.replace("/", "_"), name=folder.replace("Fab/", ""), kind=kind, qty=n,
        source="Unreal project (MahabharataWorld59)", licence="Fab / Epic content licence",
        status="in Unreal project", location=f"MahabharataWorld59/Content/{folder}", parvas_text="as needed")

# 6. Our own built models
hero_dir = Path("/mnt/project-files/kurukshetra/hero/models")
hero = sorted(p.stem for p in hero_dir.glob("SM_*.fbx")) if hero_dir.exists() else []
if not hero:
    hero = ["SM_krk_" + n for n in ("ape_banner arjuna_chariot arrow_cluster bhishma_chariot chariot_wreck conch "
            "duryodhana_chariot gada great_bow horse_team horse_team_dark horse_white kaurava_cavalry kaurava_soldier "
            "kaurava_soldier_b pandava_archer pandava_archer_b pandava_cavalry rank_chariot rank_chariot_red "
            "war_drum_cart war_elephant war_elephant_red war_tent war_tent_red").split()]
for n in hero:
    add(id=n, name=n.replace("SM_krk_", "").replace("_", " "), kind="3D model (built)", source="Our build (Blender script)",
        licence="ours", parvas=[6, 7, 8, 9], status="built; in Unreal L_Kurukshetra", worlds="KRK",
        location="world/kurukshetra/hero; /mnt/project-files/kurukshetra/hero/models",
        sheet="kurukshetra/hero/battle_models_sheet_v2_batch2.jpg")

HST = ("palace gate_arch garuda_statue ganesha_statue chhatri royal_chariot temple mansion royal_elephant victory_column "
       "wall_section bastion_tower throne_hall lamp_pillar market_stall ghat_steps").split()
for n in HST:
    add(id="HST-" + n, name=n.replace("_", " "), kind="3D model (built)", source="Our build (TRELLIS.2 / Blender)",
        licence="ours", parvas=[1, 2, 5, 11], status="built; in Unreal /Game/Hastinapur", worlds="HST",
        location="MahabharataWorld/Content/Hastinapur", sheet="hst_assets_sheet.jpg")

for city in ("Dwaraka", "Indraprastha", "Vrindavan"):
    add(id="CITY-" + city, name=f"{city} city set", kind="world set (built)", source="Our build (world/cities)",
        licence="ours", status="built v2; in Unreal /Game/Cities", worlds={"Dwaraka": "DWK", "Indraprastha": "IND",
        "Vrindavan": "VRN"}[city], location=f"/Game/Cities/{city}", sheet=f"{city}_unreal_v2_heroes.png", parvas=[1, 2, 16])
add(id="SET-hermitage", name="Vyasa's hermitage set (S1E01 sc01)", kind="world set (built)", source="Our build (world/hermitage)",
    licence="ours + CC0", parvas=[1], episodes="1", status="built in Blender", worlds="VYC",
    location="world/hermitage/hermitage_set.blend", sheet="world/hermitage/checks/")
add(id="SET-forest_ruins", name="Forest ruins level", kind="world set (built)", source="Our build (world/forest)",
    licence="ours + Fab", parvas=[3], status="built (UE 5.9 copy)", worlds="KMY",
    location="MahabharataWorld59 ForestRuins", sheet="L_ForestRuins_v3.png")

# 7. Characters (cast folders)
for d in sorted((ROOT / "studio/cast").iterdir()):
    if d.is_dir() and d.name not in ("checks", "kit"):
        rigged = any(d.rglob("*.blend")) or any(d.rglob("*rig*"))
        add(id="CAST-" + d.name, name=d.name.replace("_", " ").title(), kind="character", source="Our cast",
            licence="ours", status="rigged" if rigged else "design / sheet", location=f"studio/cast/{d.name}",
            worlds="ALL", parvas_text="see series plan", sheet=f"studio/cast/{d.name}/sheet*.png")

# 8. Our 2D FX library
for fn, label in (("arrow_streak", "Arrow streak"), ("sun_fire", "Gold sun-fire"), ("lightning", "Blue lightning"),
                  ("lightning_wrap", "Lightning wrap"), ("shockwave", "Shockwave ring"), ("dust_burst", "Dust burst"),
                  ("sacred_ring", "Sacred ring"), ("impact_card", "Impact card"), ("flash", "Flash frame")):
    add(id="FX-" + fn, name=label, kind="2D FX (code)", source="Our FX library (studio/fx/fxlib.py)", licence="ours",
        status="built", location=f"studio/fx/fxlib.py:{fn}", worlds="KRK;CSM", parvas_text="all battles",
        episodes="teaser;17-24", sheet="arjuna-karna/fx/fx_contact.jpg")

# 9. Planned assets we build ourselves (catalogue "OWN" slots) and the NB3 kit pieces still to make
cat = json.loads((CAT / "catalogue.json").read_text(encoding="utf-8"))
for i, r in enumerate(cat["rows"]):
    if r.get("src") != "OWN" or not r.get("count"):
        continue
    add(id=f"PLAN-{i:03d}", name=r["item"], kind="planned asset (we build)", category=r.get("group", ""),
        source="Our build (planned)", licence="ours", qty=r["count"], parvas=parse_parvas(r.get("parvas")),
        status="planned", search=r.get("search", ""), sheet="NB3 sheet to make (see NB3_WORLD_CONCEPT_PROMPTS.md part 5)")

# Write outputs
OUT.mkdir(parents=True, exist_ok=True)
cols = ["id", "name", "kind", "category", "source", "licence", "qty", "parvas", "episodes", "worlds", "status",
        "location", "page", "thumb", "sheet", "search"]
with open(OUT / "master_register.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
(OUT / "register.json").write_text(json.dumps({"rows": rows, "worlds": WORLD_NAMES}, ensure_ascii=False), encoding="utf-8")

tot = sum(r["qty"] for r in rows)
def tally(key, split=False):
    c = defaultdict(lambda: [0, 0])
    for r in rows:
        for k in (r[key].split(";") if split else [r[key]]):
            c[k][0] += 1
            c[k][1] += r["qty"]
    return sorted(c.items(), key=lambda kv: -kv[1][1])

lines = ["# Master asset register: summary", "",
         f"Built by `tools/asset_register/build_register.py`. **{len(rows):,} rows, {tot:,} assets** "
         "(a pack row counts its files; a planned row counts its planned pieces).", "",
         "Unreal pack rows count `.uasset` files (meshes, textures, materials and blueprints together), so they read "
         "higher than the number of distinct objects in each pack. Every other row is one asset.", ""]
for title, key, split in (("By kind", "kind", False), ("By source", "source", False), ("By status", "status", False),
                          ("By world (an asset can serve several)", "worlds", True)):
    lines += [f"## {title}", "", "| | Rows | Assets |", "|---|---:|---:|"]
    for k, (n, q) in tally(key, split):
        label = f"{k} ({WORLD_NAMES.get(k, '')})" if key == "worlds" else k
        lines.append(f"| {label} | {n:,} | {q:,} |")
    lines.append("")
(OUT / "SUMMARY.md").write_text("\n".join(lines), encoding="utf-8")
print(f"{len(rows)} rows, {tot} assets -> {OUT}")
