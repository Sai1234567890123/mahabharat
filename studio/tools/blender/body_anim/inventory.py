"""Inventory of every 3D file in the repo for the body-animation pass, with each asset's demo status.

  python3 inventory.py [--repo /home/claude/mahabharat] [--demos /mnt/project-files/body-anim]

Writes INVENTORY.csv and INVENTORY.md next to this script. Classes:
  character             rigged hero or animal that got a body demo
  character-superseded  older version or work file of a hero (the newest version was animated)
  source-mesh           raw TRELLIS / rebuild-kit mesh the hero rigs were built from (not animated on its own)
  movable-prop          a prop with a moving part or a use that moves it; gets a mechanical rig and a demo
  game-prop             world/kurukshetra/game_props (also got a demo)
  static                architecture, set pieces, vessels, mats: no body animation applies
"""
import csv, os, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
args = sys.argv[1:]
REPO = pathlib.Path(args[args.index("--repo") + 1] if "--repo" in args else "/home/claude/mahabharat")
DEMOS = pathlib.Path(args[args.index("--demos") + 1] if "--demos" in args else "/mnt/project-files/body-anim")
EXT = {".blend", ".glb", ".gltf", ".fbx", ".obj", ".usd", ".usda", ".usdc", ".usdz"}

CHAR_LATEST = {
    "studio/cast/karna/model/rig/karna_hero_v4.blend": ("KARNA", "characters"),
    "studio/cast/arjuna/model/rig/arjuna_hero_v4.blend": ("ARJUNA", "characters"),
    "studio/cast/arjuna_bare/model/rig/arjuna_bare_hero_v1.blend": ("ARJUNA_BARE", "characters"),
    "studio/cast/krishna/model/rig/krishna_hero_v3.blend": ("KRISHNA", "characters"),
    "studio/cast/shalya/model/rig/shalya_hero_v1.blend": ("SHALYA", "characters"),
    "studio/assets/hastinapur/hst_white_horse_rig.blend": ("HST_WHITE_HORSE", "characters"),
}
# which demo group animated each movable prop family (by asset-id prefix)
GROUPS = [
    (r"^IPK_Veh_Ratha_", "props_rathas"),
    (r"^IPK_Veh_(Shakata|Yuga)_|^IPK_Prop_(RathaWheel|TempleCartWheel|TackRack)", "props_carts"),
    (r"^IPK_Veh_(Palki|Doli|Howdah)_", "props_carried"),
    (r"^IPK_Reg_Dhvaja_", "props_banners"),
    (r"^IPK_Reg_(Chhatra|Chamara)|^IPK_Prop_Dundubhi|^IPK_Tgt_", "props_regalia"),
    (r"^IPK_Wpn_(Bow_(Gandiva|Composite|Bamboo)$|Arrow_(Nagastra|Ardhachandra|Anjalika|Barbed|Gold|Needle)$)", "props_bows"),
    (r"^IPK_Wpn_(Gada|Parashu|Hala|Vajra|Trishul|Ankusha)_", "props_heavy"),
    (r"^IPK_Wpn_(Spear_(Kunta|Vasavi|Shakti|Tomara)$|Khadga_|Dhal_)", "props_blades"),
    (r"^IPK_(Wpn_(Chakra|Chakram|Pasha)_|Shankha_(?!Stand))", "props_divine"),
    (r"^IPK_(Rit_(Ghanta_|HangingLamp$|Garland_Hanging$|PeacockFeather$|Bansuri_Tassel$|AartiThali$)|"
     r"Hh_(Chheenka_ButterPot|ButterChurn|Ulukhal_Musal|Winnow_Soop|Winnow_Soop_Rice)$|Dice_Pasa_)", "props_ritual"),
    (r"^(IPK_Arch_FortGate_Sand|IPK_Arch_DoorFrame_Teak|SM_HST_banner_pole_\d)$", "arch"),
]
STATIC_NOTES = {
    "architecture": "architecture kit piece: static",
    "SM_HST_gate_gopura": "gate doors are one placeholder slab with no leaves: rig after the studio finish pass",
    "SM_HST_palace_gate": "gate doors are one placeholder slab with no leaves: rig after the studio finish pass",
    "unbuilt_worlds": "Hastinapur kit piece: static",
    "hermitage": "set file: static",
    "props_vessels_ritual": "vessel, mat, seat or table: static (flames/smoke are FX work, cushions are cloth sim)",
    "props_weapons": "rack, stand, quiver, bundle, debris or broken prop: static",
    "props_vehicles": "static",
}


def demo_for(group, asset):
    d = DEMOS / group / asset
    mp4 = d / f"{asset}_demo.mp4"
    return str(mp4) if mp4.exists() and mp4.stat().st_size > 10_000 else ""


def classify(rel):
    p = pathlib.PurePosixPath(rel)
    asset = p.stem
    if rel in CHAR_LATEST:
        aid, g = CHAR_LATEST[rel]
        return aid, "character", g, "newest rig version; idle, locomotion and signature action"
    if rel.startswith("studio/cast/") and "/rig/" in rel or "/work_t3/" in rel:
        return asset, "character-superseded", "", "older version or work file; the newest version was animated"
    if "trellis" in rel or rel.startswith("preproduction/"):
        return asset, "source-mesh", "", "raw generated mesh used to build a hero; animate the rigged hero instead"
    if rel.startswith("studio/assets/hastinapur/hst_white_horse"):
        return asset, "source-mesh", "", "unrigged copy of the horse; the _rig.blend was animated"
    if rel.startswith("world/kurukshetra/game_props/"):
        if p.suffix == ".fbx":
            return asset, "game-prop", "", "FBX export of the .blend that was animated"
        return asset.replace("SM_", ""), "game-prop", "props_game", "mechanical rig and demo"
    for rx, g in GROUPS:
        if re.search(rx, asset):
            return asset, "movable-prop", g, "mechanical rig and demo"
    for k, note in STATIC_NOTES.items():
        if asset == k or f"/{k}/" in rel or rel.startswith(f"world/{k}"):
            return asset, "static", "", note
    return asset, "static", "", "static"


def main():
    rows = []
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d != ".git"]
        for f in files:
            if pathlib.Path(f).suffix.lower() in EXT:
                rel = str(pathlib.Path(root, f).relative_to(REPO))
                aid, cls, g, note = classify(rel)
                demo = demo_for(g, aid) if g else ""
                if g and not demo:
                    note += "; DEMO MISSING"
                rows.append(dict(path=rel, asset_id=aid, cls=cls, demo_group=g, demo=demo, note=note))
    rows.sort(key=lambda r: (r["cls"], r["path"]))
    with open(HERE / "INVENTORY.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    counts = {}
    for r in rows:
        c = counts.setdefault(r["cls"], [0, 0])
        c[0] += 1; c[1] += bool(r["demo"])
    missing = [r for r in rows if r["demo_group"] and not r["demo"]]
    lines = ["# Body-animation inventory", "",
             f"Every 3D file in the repo ({len(rows)} files), what kind of asset it is, and its motion demo.",
             "Demos live outside git in the project files folder `body-anim/<group>/<asset>/`. "
             "Full list: [INVENTORY.csv](INVENTORY.csv). Re-run: `python3 inventory.py`.", "",
             "| Class | Files | With demo |", "|---|---|---|"]
    for k in ["character", "movable-prop", "game-prop", "character-superseded", "source-mesh", "static"]:
        if k in counts:
            lines.append(f"| {k} | {counts[k][0]} | {counts[k][1]} |")
    lines += ["", f"Movable assets without a demo: {len(missing)}"]
    lines += [f"- `{r['asset_id']}` ({r['demo_group']})" for r in missing]
    (HERE / "INVENTORY.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
