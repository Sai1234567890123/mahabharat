"""Build the master asset sheet: data.json (one record per asset), atlases of real thumbnails, CSV.
python build_sheet.py OUT [--thumbs DIR_FROM_PC]
"""
import csv, hashlib, io, json, os, re, subprocess, sys, struct, zlib
from pathlib import Path
from PIL import Image

REPO = Path("/home/user/mahabharat"); PF = Path("/mnt/project-files")
PICKS = REPO / "studio/refs/asset-catalogue"
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
THUMBS = Path(sys.argv[sys.argv.index("--thumbs") + 1]) if "--thumbs" in sys.argv else None
CELL, GRID = 128, 10
CAT = json.load(open(PICKS / "catalogue.json"))["rows"]
PARVA = {1: "Adi", 2: "Sabha", 3: "Vana", 4: "Virata", 5: "Udyoga", 6: "Bhishma", 7: "Drona", 8: "Karna", 9: "Shalya", 10: "Sauptika",
         11: "Stri", 12: "Shanti", 13: "Anushasana", 14: "Ashvamedhika", 15: "Ashramavasika", 16: "Mausala", 17: "Mahaprasthanika", 18: "Svargarohana"}
SRC = {"MS": "Quixel Megascans (Fab)", "MP": "Megaplants (Fab)", "FAB": "Fab free / Epic", "PH": "Poly Haven", "ACG": "ambientCG",
       "SK": "Sketchfab", "SI": "Smithsonian 3D", "QK": "Quaternius", "MX": "Adobe Mixamo", "FS": "Freesound", "JG": "JangaFX VDB",
       "OWN": "Built by us", "UE": "Unreal Fab packs", "BK": "BlenderKit"}
LIC = {"MS": "Fab Standard (film OK, no raw redistribution)", "MP": "Fab Standard", "FAB": "Fab Standard / Epic content licence",
       "PH": "CC0", "ACG": "CC0", "SI": "CC0", "QK": "CC0", "MX": "Mixamo terms (royalty-free)", "JG": "JangaFX free licence",
       "OWN": "Ours", "UE": "Fab Standard (per listing)"}
TYPEK = {"surface": "Material", "scan": "3D model", "plant": "Plant", "hdri": "Sky (HDRI)", "decal": "Decal", "vdb": "VFX",
         "kit": "VFX", "anim": "Animation", "sound": "SFX", "lowpoly": "3D model", "own": "3D model", "pack": "3D model",
         "material": "Material", "3d-model": "3D model"}
recs = []


def parvas_txt(p):
    if not p: return ""
    if p.strip() == "all": return "All 18 parvas"
    out = []
    for part in p.split(","):
        part = part.strip()
        if "-" in part:
            a, b = map(int, part.split("-")); out += [f"P{n:02d} {PARVA[n]}" for n in range(a, b + 1)]
        elif part.isdigit(): out.append(f"P{int(part):02d} {PARVA[int(part)]}")
    return ", ".join(dict.fromkeys(out))


def add(**k):
    k.setdefault("t", ""); k.setdefault("q", ""); k.setdefault("p", ""); k.setdefault("n_", 1)
    recs.append(k)


# ---------------- thumbnails into atlases ----------------
atlas_imgs, atlas_i, cell_i, seen = [], 0, 0, {}
cur = None


def put_thumb(im):
    global cur, atlas_i, cell_i
    if cur is None: cur = Image.new("RGB", (CELL * GRID, CELL * GRID), (24, 22, 20))
    im = im.convert("RGB"); w, h = im.size; s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((CELL, CELL), Image.LANCZOS)
    cur.paste(im, ((cell_i % GRID) * CELL, (cell_i // GRID) * CELL))
    ref = f"{atlas_i}:{cell_i}"; cell_i += 1
    if cell_i == GRID * GRID: flush()
    return ref


def flush():
    global cur, atlas_i, cell_i
    if cur is None: return
    (OUT / "atlas").mkdir(exist_ok=True)
    cur.save(OUT / "atlas" / f"a{atlas_i:03d}.jpg", "JPEG", quality=74, optimize=True)
    atlas_i += 1; cell_i = 0; cur = None


def thumb_file(path):
    try:
        b = Path(path).read_bytes(); hsh = hashlib.md5(b).hexdigest()
        if hsh in seen: return seen[hsh], True
        im = Image.open(io.BytesIO(b)); im.draft("RGB", (256, 256)); ref = put_thumb(im); seen[hsh] = ref
        return ref, False
    except Exception:
        return "", False


def video_thumb(path):
    try:
        b = subprocess.run(["ffmpeg", "-v", "quiet", "-ss", "1.5", "-i", str(path), "-frames:v", "1", "-vf", "scale=256:-1", "-f", "image2", "-c:v", "png", "-"],
                           capture_output=True, timeout=60).stdout
        return put_thumb(Image.open(io.BytesIO(b))) if b else ""
    except Exception:
        return ""


def blend_thumb(path):
    """the preview Blender stores in the .blend header (TEST block), zstd/gzip aware"""
    try:
        data = open(path, "rb").read(4 << 20)
        if data[:4] == b"\x28\xb5\x2f\xfd":
            import zstandard; data = zstandard.ZstdDecompressor().decompressobj().decompress(open(path, "rb").read(8 << 20))
        elif data[:2] == b"\x1f\x8b":
            import gzip; data = gzip.open(path).read(4 << 20)
        if not data.startswith(b"BLENDER"): return ""
        if data[7:8] == b"1" or data[7:9] == b"17":  # 5.x large header
            ptr, endian = 8, "<"; hdr = 17
        else:
            ptr = 8 if data[7:8] == b"-" else 4; endian = "<" if data[8:9] == b"v" else ">"; hdr = 12
        p = hdr
        while p < len(data) - 24:
            code = data[p:p + 4]
            if hdr == 17:
                size = struct.unpack(endian + "q", data[p + 8:p + 16])[0] if False else struct.unpack(endian + "i", data[p + 8:p + 12])[0]
                bh = 4 + 4 + 8 + 8 + 8  # code, sdna, old ptr, len, nr (v1 large header)
                size = struct.unpack(endian + "q", data[p + 16:p + 24])[0]; bh = 40
            else:
                size = struct.unpack(endian + "i", data[p + 4:p + 8])[0]; bh = 16 + ptr
            if code == b"TEST":
                body = data[p + bh:p + bh + size]; w, h = struct.unpack(endian + "ii", body[:8])
                im = Image.frombuffer("RGBA", (w, h), body[8:8 + w * h * 4], "raw", "RGBA", 0, 1).transpose(Image.FLIP_TOP_BOTTOM)
                return put_thumb(im)
            if code in (b"REND", b"GLOB", b"DNA1", b"ENDB") and code != b"REND": break
            p += bh + size
    except Exception:
        pass
    return ""


# ---------------- 1. built by us: scan repo + project files ----------------
SHOTS = {}
for sj in [REPO / "studio/episodes/ep01_arjuna_vs_karna/shots.json"]:
    for s in json.load(open(sj))["shots"]: SHOTS[s["id"]] = s.get("panel", "") + ": " + s.get("action", "")[:90]
CITY = {"dwaraka": "Dwaraka (P16 Mausala; Krishna episodes)", "indraprastha": "Indraprastha (P02 Sabha, S3)", "vrindavan": "Vrindavan (Krishna side stories)",
        "hastinapur": "Hastinapura (P01 Adi onward; most seasons)"}


def where(rel):
    r = rel.lower(); bits = []
    m = re.search(r"(?<![a-z0-9])(a\d\d)(?![0-9])", r)
    if any(k in r for k in ("ep01_arjuna", "arjuna-karna", "keyframes_nb3", "battle-arjuna", "kurukshetra")):
        bits.append("EP01 teaser: Arjuna vs Karna (P08 Karna Parva, Ep 21)")
        if m and m.group(1).upper() in SHOTS: bits.append(f"shot {m.group(1).upper()} ({SHOTS[m.group(1).upper()][:70]})")
    if "s1e01" in r or "hermitage" in r: bits.append("S1E01 The Scribe (Vyasa and Ganesha, P01)")
    if "preproduction" in r or re.search(r"(^|/)sh\d{3}", r):
        bits.append("Pilot 'The First Conch' (P06 Bhishma, Gita conches)"); mm = re.search(r"sh(\d{3})", r)
        if mm: bits.append(f"shot SH{mm.group(1)}")
    if "ai-trailer" in r: bits.append("AI trailer, Oct 2026 (archived)")
    for k, v in CITY.items():
        if k in r: bits.append(v)
    if "forest" in r: bits.append("Forest sets (P03 Vana exile, hermitages)")
    m2 = re.search(r"cast/([a-z_]+)/", r)
    if m2 and m2.group(1) not in ("kit", "checks"): bits.append(f"Character: {m2.group(1).replace('_', ' ').title()} (all episodes they appear in)")
    return "; ".join(dict.fromkeys(bits)) or "Series library"


def kind_for(rel, ext):
    r = rel.lower()
    if ext in (".blend", ".glb", ".fbx"):
        if "/rig/" in r or "rig" in Path(r).stem: return "Character rig" if "cast/" in r else "3D model"
        if "cast/" in r or "trellis" in r: return "3D model"
        return "World set" if any(k in r for k in ("world/", "kurukshetra", "hastinapur")) else "3D model"
    if ext in (".mp4", ".webm"): return "FX 2D" if "/fx/" in r else "Video / animation"
    if ext in (".wav", ".mp3"): return "SFX"
    if "/fx/" in r or "fx-sheet" in r: return "FX 2D"
    if any(k in r for k in ("check", "debug", "_before_after", "compare")): return "Check render"
    if any(k in r for k in ("storyboard", "animatic", "layout")): return "Storyboard / layout"
    if any(k in r for k in ("sheet", "turnaround", "passport", "cast/")): return "Character art"
    if any(k in r for k in ("unreal", "blender", "world/", "kurukshetra", "forestruins", "showcase", "hastinapur", "dwaraka", "indraprastha", "vrindavan")): return "World render"
    if any(k in r for k in ("keyframe", "frames/", "/sh", "shots/", "frame")): return "Key frame"
    return "Concept art"


SKIP = re.compile(r"(/\.git/|node_modules|/uploads/|/asset-catalogue/|/asset-sheet/|/rea-qa/|/trailer-analysis/|/mahabharat-research/|Screenshot |/research/|/local-agents/|/site/|favicon)", re.I)
files = []
for root in (REPO, PF):
    for p in root.rglob("*"):
        if not p.is_file() or SKIP.search(str(p)): continue
        ext = p.suffix.lower()
        if ext in (".png", ".jpg", ".jpeg", ".webp", ".mp4", ".blend", ".glb", ".fbx", ".wav", ".mp3"):
            files.append(p)
files.sort(key=lambda p: (0 if str(p).startswith(str(REPO)) else 1, str(p)))
bykey = {}
nb = 0
for p in files:
    ext = p.suffix.lower()
    rel = str(p.relative_to(REPO)) if str(p).startswith(str(REPO)) else "project-files/" + str(p.relative_to(PF))
    if ext in (".png", ".jpg", ".jpeg", ".webp"):
        if p.stat().st_size < 3000: continue
        ref, dup = thumb_file(p)
        if dup: continue
    elif ext == ".mp4":
        key = (p.name, p.stat().st_size)
        if key in bykey: continue
        bykey[key] = 1; ref = video_thumb(p)
    elif ext == ".blend":
        if re.search(r"\.blend\d$", p.name): continue
        ref = blend_thumb(p)
    else:
        key = (p.name, p.stat().st_size)
        if key in bykey: continue
        bykey[key] = 1; ref = ""
    if not ref and ext in (".glb", ".fbx", ".blend", ".wav", ".mp3"):
        sib = sorted([q for q in p.parent.glob("*") if q.suffix.lower() in (".png", ".jpg", ".webp")], key=lambda q: -q.stat().st_size)
        if not sib: sib = sorted([q for q in p.parent.parent.glob("*") if q.suffix.lower() in (".png", ".jpg", ".webp")], key=lambda q: -q.stat().st_size)
        if sib:
            r2, _ = thumb_file(sib[0]); ref = r2
    k = kind_for(rel, ext)
    status = "Archived" if rel.startswith("archive/") else "Built"
    add(n=p.stem.replace("_", " "), k=k, g="Our work: " + k, s="OWN", l="Ours", st=status, u=where(rel), h=rel, t=ref,
        q=f"{ext[1:]} {p.stat().st_size / 1e6:.1f} MB")
    nb += 1
print("built", nb)

# FX library effects (code-drawn): crop cells from the contact sheet
fxc = PF / "arjuna-karna/fx/fx_contact.jpg"
FX = [("Arrow streak", "arrow_streak", "A06, A07, A08, A12, A18, A20"), ("Gold sun-fire", "sun_fire", "A01, A06, A10, A11, A12"),
      ("Blue lightning", "lightning", "A01, A04, A07, A19"), ("Lightning wrap (crawling arcs)", "lightning_wrap", "A01, A04, A07, A19"),
      ("Shockwave ring", "shockwave", "A01, A06, A13, A14, A19"), ("Dust burst (cel)", "dust_burst", "A05, A13, A16"),
      ("Sacred ring / yantra halo", "sacred_ring", "A01, A19, A21"), ("Impact card (paper/energy/ink)", "impact_card", "A01, A07, A14, A20"),
      ("Flash (white-gold / white-blue)", "flash", "A01, A07, A14, A20"), ("Embers", "_embers", "A06, A10, A11, A12")]
fxim = Image.open(fxc) if fxc.exists() else None
for i, (nm, fn, shots) in enumerate(FX):
    ref = ""
    if fxim:
        W, H = fxim.size; cols = 4; rows_ = 2; cw, ch = W // cols, H // rows_
        j = min(i, cols * rows_ - 1); ref = put_thumb(fxim.crop(((j % cols) * cw, (j // cols) * ch, (j % cols + 1) * cw, (j // cols + 1) * ch)))
    add(n=nm, k="FX 2D", g="FX library v1 (studio/fx/fxlib.py)", s="OWN", l="Ours", st="Built", u=f"EP01 teaser shots {shots}; reusable for every astra scene",
        h=f"studio/fx/fxlib.py:{fn}", t=ref, q="code-drawn 2D energy FX, two-colour astra glow")

# ---------------- 2. picked library assets ----------------
tindex = {}
if THUMBS and (THUMBS / "thumbs_index.csv").exists():
    for r in csv.DictReader(open(THUMBS / "thumbs_index.csv", encoding="utf-8")): tindex[(r["source"], r["id"])] = THUMBS / r["file"]
ms_done = set()
if THUMBS and (THUMBS / "sizes.csv").exists():
    for line in open(THUMBS / "sizes.csv", encoding="utf-8", errors="ignore"): ms_done.add(line.split(",")[0].strip())


def tref(src, id_):
    p = tindex.get((src, id_))
    if p and p.exists():
        try: return put_thumb(Image.open(p))
        except Exception: return ""
    return ""


def catrow(i):
    return CAT[int(i) - 1] if str(i).isdigit() and 0 < int(i) <= len(CAT) else {}


def lib(fn, src, idk, namek, kindf, statusf, extra=lambda r: ""):
    n = 0
    for r in csv.DictReader(open(PICKS / fn, encoding="utf-8")):
        c = catrow(r.get("row", 0)); pv = r.get("parva") or r.get("parvas") or c.get("parvas", "")
        use = (c.get("item", "") + (" | " if c else "") + parvas_txt(pv)).strip(" |")
        add(n=r[namek], k=kindf(r), g=c.get("group", "Library"), s=src, l=r.get("licence") or LIC.get(src, ""), st=statusf(r), u=use,
            h=r.get("url") or r.get("fab_url") or r.get("gs", ""), t=tref(src, r[idk]), q=extra(r), p=pv)
        n += 1
    return n


print("MS", lib("megascans_picks.csv", "MS", "listing_id", "title", lambda r: TYPEK.get(r["type"], "3D model") if r["listing_type"] != "decal" else "Decal",
                lambda r: "In cloud (installed)" if r["listing_id"] in ms_done else "Picked (install batch pending)",
                lambda r: f"{r['category']}; search '{r['search_term']}'"))
print("MP", lib("megaplants_picks.csv", "MP", "listing_id", "title", lambda r: "Plant", lambda r: "Picked (needs Fab step)", lambda r: r["category"]))
for fn, src in (("ambientcg_picks.csv", "ACG"), ("polyhaven_picks.csv", "PH"), ("smithsonian_picks.csv", "SI"), ("sketchfab_picks.csv", "SK")):
    print(src, lib(fn, src, "id", "title", lambda r: TYPEK.get(r.get("type", "scan"), "3D model") if not (src == "PH" and catrow(r["row"]).get("type") == "hdri") else "Sky (HDRI)",
                   lambda r: "In cloud", lambda r: f"{r.get('author', '')} search '{r.get('search_term', '')}'".strip()))
print("FS", lib("freesound_picks.csv", "FS", "id", "name", lambda r: "SFX", lambda r: "In cloud",
                lambda r: f"by {r['author']}, {float(r['duration'] or 0):.1f} s, tag '{r['term']}'"))
# quaternius pack: 63 files counted as one pack + animals inside
for r in csv.DictReader(open(PICKS / "quaternius_picks.csv")):
    add(n="Ultimate Animated Animals (Quaternius pack, 63 files)", k="3D model", g="Creatures", s="QK", l="CC0", st="In cloud",
        u="Base animals for crowds and far shots | All 18 parvas", h=r["url"], t=tref("QK", r["id"]), q="horse, deer, cow, dog, wolf, birds... low-poly, rigged", n_=63)
mx = 0
for r in csv.DictReader(open(PICKS / "mixamo_clips.csv")):
    add(n=f"{r['clip']} ({r['file']})" if r["kind"] == "pack" else r["clip"], k="Animation", g="Animation (Mixamo)", s="MX", l=r["licence"],
        st="In cloud" if r["gs"] else "Listed (to download)", u=f"Mocap base for '{r['tag']}' moves; retarget to hero rigs | All parvas",
        h=r["gs"] or "https://www.mixamo.com", q=f"tag {r['tag']}"); mx += 1
print("MX", mx)

# ---------------- 3. Unreal Fab packs on the PC (from the 4 Dec inventory; per-item list comes from ue_inventory.csv) ----------------
UEPACKS = [("AbsorbtionFX", 71, "VFX"), ("Asian_Village", 505, "3D model"), ("Basic_VFX", 40, "VFX"), ("CozyNature", 82, "Plant"),
           ("Kadamba_Style_Sculptures", 5, "3D model"), ("Lord_Shiva", 2, "3D model"), ("Lotus_Golden_Urli", 7, "3D model"), ("Lotus_Swamp", 51, "Plant"),
           ("Medieval_Carts_low_poly", 17, "3D model"), ("Mughal_Modular_Entry", 13, "3D model"), ("South_Indian_Temple_Ruins", 294, "3D model"),
           ("Stylized_Chariot_Workshop", 5, "3D model"), ("The_Senses_Bhagavad_Gita", 453, "3D model"), ("Wooden_Bow_and_Arrow", 12, "3D model"),
           ("Fantastic_Village_Pack", 645, "3D model"), ("Free_Magic", 192, "VFX"), ("Free_Mega_Tree", 4, "Plant"), ("Free_Spells", 198, "VFX"),
           ("M5VFXVOL2", 433, "VFX"), ("Mobile_Trees_44", 18, "Plant"), ("STYLIZEDFantasyArmory", 267, "3D model"), ("StyleHex_Studio", 131, "3D model"),
           ("Stylized_NatureLite_JC", 23, "Plant"), ("TorchFire", 18, "VFX"), ("Vefects", 66, "VFX"), ("_SplineVFX", 113, "VFX"),
           ("Game Animation Sample (Epic)", 1879, "Animation")]
ueinv = THUMBS / "ue_inventory.csv" if THUMBS else None
if ueinv and ueinv.exists():
    TYP = {"static mesh": "3D model", "skeletal mesh": "3D model", "niagara fx": "VFX", "fx": "VFX", "anim": "Animation", "sound": "SFX", "map": "World set", "material": "Material"}
    OURS = {"Hastinapur", "Kurukshetra", "Cities", "Cast", "ForestRuins", "Forest", "Showcase", "Demo_StyleBible"}
    seen_ue = set()
    for r in csv.DictReader(open(ueinv, encoding="utf-8", errors="ignore")):
        gt = r.get("guessed_type", "other"); rp = r["relative_path"]
        if gt not in TYP or rp.startswith("Fab/Megascans") or rp.startswith("MSPresets"): continue
        key = (rp, r["asset_name"])
        if key in seen_ue: continue
        seen_ue.add(key)
        sub = rp.split("/")[1] if r["pack"] == "Fab" and rp.count("/") > 1 else r["pack"]
        t = tref("UE", f"{r['pack']}__{r['asset_name']}")
        if gt == "material" and not t: continue
        own = r["pack"] in OURS
        add(n=r["asset_name"], k=TYP[gt], g=("Our Unreal set: " if own else "Unreal pack: ") + sub, s="OWN" if own else ("FAB" if r["pack"] == "Characters" else "UE"),
            l="Ours" if own else LIC["UE"], st="Built (in Unreal)" if own else "In Unreal project",
            u={"Hastinapur": "Hastinapura (P01 Adi onward)", "Kurukshetra": "Kurukshetra, EP01 teaser (P06-P09)", "Cities": "Dwaraka, Indraprastha, Vrindavan city sets",
               "Cast": "Hero characters in Unreal", "ForestRuins": "Forest ruins (P03 Vana)"}.get(r["pack"], "Set dressing / FX in Unreal (" + sub + ")"),
            h=f"{r['project']}/Content/{rp}", t=t, q=f"{gt}, {int(r['size_bytes'] or 0) / 1e6:.1f} MB")
else:
    for nm, c, k in UEPACKS:
        add(n=f"{nm} (Unreal pack, {c} .uasset files)", k=k, g="Unreal packs in MahabharataWorld59", s="UE" if "Epic" not in nm else "FAB", l=LIC["UE"],
            st="In Unreal project", u="Set dressing, crowds, magic/astra FX, torches (per pack)", h=f"MahabharataWorld59/Content/{nm}", q=f"{c} files incl. textures/materials", n_=c)

# ---------------- 4. planned slots: catalogue gaps + main cast ----------------
have = {}
for fn in ("megascans_picks.csv", "ambientcg_picks.csv", "polyhaven_picks.csv", "sketchfab_picks.csv", "smithsonian_picks.csv", "freesound_picks.csv", "megaplants_picks.csv"):
    for r in csv.DictReader(open(PICKS / fn, encoding="utf-8")): have[int(r["row"])] = have.get(int(r["row"]), 0) + 1
have[24] = have.get(24, 0) + 45; have[27] = mx
for i, c in enumerate(CAT, 1):
    gap = c["count"] - have.get(i, 0)
    if gap <= 0: continue
    k = "3D model" if c["src"] == "OWN" else TYPEK.get(c["type"], "3D model")
    if c["group"] == "FX" or "FX" in c["item"] or "weapon FX" in c["item"]: k = "VFX"
    add(n=c["item"], k=k, g=c["group"], s=c["src"], l=LIC.get(c["src"], "Ours" if c["src"] == "OWN" else ""), st="Planned",
        u=parvas_txt(c["parvas"]), h="", q=f"{gap} slots still to make or pick; search: {c.get('search') or 'concept art, then TRELLIS/Blender'}", n_=gap, plan=i)

MAIN_CAST = ["Vyasa", "Ganesha", "Shantanu", "Ganga", "Bhishma", "Satyavati", "Amba", "Dhritarashtra", "Pandu", "Vidura", "Gandhari", "Kunti", "Madri",
             "Yudhishthira", "Bhima", "Arjuna", "Nakula", "Sahadeva", "Draupadi", "Krishna", "Balarama", "Subhadra", "Abhimanyu", "Ghatotkacha", "Hidimbi",
             "Duryodhana", "Duhshasana", "Karna", "Shakuni", "Drona", "Kripa", "Ashvatthama", "Drupada", "Dhrishtadyumna", "Shikhandi", "Jayadratha",
             "Shalya", "Virata", "Uttara", "Kichaka", "Ekalavya", "Shishupala", "Jarasandha", "Sanjaya", "Hanuman", "Nala", "Damayanti", "Savitri",
             "Satyavan", "Yama", "Shakuntala", "Dushmanta", "Indra", "Surya", "Agni", "Shiva (Kirata)", "Maya", "Uluchi", "Chitrangada", "Babhruvahana"]
built_rigs = {"arjuna", "karna", "krishna", "shalya"}
designed = {d.name for d in (REPO / "studio/cast").iterdir() if d.is_dir()}
for nm in MAIN_CAST:
    key = nm.lower().split(" ")[0]
    for part, need in (("concept sheet", key not in designed or not list((REPO / "studio/cast" / key).rglob("*.png"))), ("3D model + body rig", key not in built_rigs),
                       ("face rig (ARKit 52)", key not in ("karna", "arjuna", "krishna")), ("costume and weapon variants", True)):
        if need:
            add(n=f"{nm}: {part}", k="Character rig" if "rig" in part or "3D" in part else "Character art", g="Main cast (planned)", s="OWN", l="Ours",
                st="Planned", u="Series, every episode the character appears in", h="", q="Nano Banana 3 concept, then TRELLIS.2, Blender rig", plan="cast")

flush()
total = sum(r["n_"] for r in recs)
json.dump({"total": total, "atlases": atlas_i, "rows": recs}, open(OUT / "data.json", "w"), separators=(",", ":"))
with open(OUT / "asset_sheet.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["name", "type", "group", "source", "licence", "status", "where_used", "parvas", "link_or_path", "count", "notes", "has_thumbnail"])
    for r in recs: w.writerow([r["n"], r["k"], r["g"], SRC.get(r["s"], r["s"]), r["l"], r["st"], r["u"], r["p"], r["h"], r["n_"], r["q"], "yes" if r["t"] else "no"])
from collections import Counter
print("rows", len(recs), "total assets", total, "atlases", atlas_i, "with thumb", sum(1 for r in recs if r["t"]))
print(Counter(r["k"] for r in recs)); print(Counter(r["st"] for r in recs))
