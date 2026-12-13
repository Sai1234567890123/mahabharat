#!/usr/bin/env python3
"""Validate character and prop specs against SCHEMA.md. Usage: python3 validate_specs.py [--only tag1,tag2]"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
E = {
    "kind": "human deity rakshasa naga sage child animal_form celestial",
    "sex": "male female",
    "build": "slim athletic heroic heavy giant elder_frail child petite",
    "hair.style": "bald shaved_tuft short shoulder long_loose curly_long top_knot jata braid bun wild",
    "beard.style": "none stubble moustache short full long long_white_sage",
    "headgear.type": "none crown_tall crown_flame crown_low diadem turban jata_crescent cobra_hood helmet veil flower_wreath hood_cloth",
    "headgear.crest": "none palm peacock_feather jewel sun_disc crescent lotus plume",
    "mark.type": "none tilak_u tripundra bindi vertical_line ash",
    "upper.type": "bare cuirass scale_mail breast_band bark deerskin shawl_wrap kancuka_armour skins_rough",
    "uttariya.type": "none left_shoulder both_shoulders over_head waist_tied",
    "lower.type": "dhoti_short dhoti_long antariya_pleated skirt_long bark_skirt loincloth tiger_skin",
    "lower.pattern": "plain stripes checks floral_border temple_border dots",
    "girdle.type": "none sash gold_belt plaque_girdle rope",
    "jewellery.collar": "none thin broad layered",
    "jewellery.earrings": "none studs hoops kundala lotus serpent",
    "jewellery.bracelets": "none thin stacked wide",
    "jewellery.necklace": "none pearls rudraksha beads medallion kaustubha",
    "jewellery.garland": "none flowers vaijayanti skulls_none_for_now lotus",
    "feet": "bare sandals wrapped",
    "pose": "stand hands_folded holds_weapon_low weapon_shoulder namaste blessing staff",
}
EXTRAS = set("quiver shield halo extra_arms_4 third_eye fangs tusks tail wings horns blindfold cobra_hoods_5 cobra_hoods_7 "
             "river_waves flames crescent_moon elephant_head monkey_face sun_rays lotus_seat water_pot rosary ash_body tattoos".split())
PTYPES = set("bow longbow arrow quiver mace sword spear trident axe discus conch chariot banner umbrella flute crown vessel "
             "kamandalu garland shield plough noose staff vajra lotus dice rosary pot lamp fan jewel book chain club".split())
ORN = set("none band rings filigree gems lotus serpent sun palm ape peacock elephant flag".split())
EMB = set("ape palm elephant serpent peacock bull lion boar sun garuda star plough flag".split())


def get(d, path):
    for p in path.split("."):
        if not isinstance(d, dict) or p not in d:
            return None
        d = d[p]
    return d


def check_colours(obj, where, errs):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("color", "accent", "border", "skin", "hex", "body", "metal", "wood", "cloth", "horses") and v is not None:
                if not (isinstance(v, str) and HEX.match(v)):
                    errs.append(f"{where}: bad colour {k}={v!r}")
            else:
                check_colours(v, where, errs)
    elif isinstance(obj, list):
        for v in obj:
            check_colours(v, where, errs)


def check_char(p, prop_ids, errs):
    s = json.loads(p.read_text())
    w = p.name
    for k in ("tag", "name", "kind", "sex", "height_cm", "build", "skin", "hair", "headgear", "upper", "lower", "palette", "callouts", "props"):
        if k not in s:
            errs.append(f"{w}: missing {k}")
    if s.get("tag") != p.stem:
        errs.append(f"{w}: tag != file name")
    for path, allowed in E.items():
        v = get(s, path)
        if v is not None and v not in allowed.split():
            errs.append(f"{w}: {path}={v!r} not in enum")
    for x in s.get("extras", []):
        if x not in EXTRAS:
            errs.append(f"{w}: extra {x!r} not in enum")
    check_colours(s, w, errs)
    for pid in s.get("props", []) + [v for v in (s.get("held") or {}).values() if v]:
        if pid not in prop_ids:
            errs.append(f"{w}: prop {pid} has no spec")
    for v in s.get("variants", []):
        for k in v.get("override", {}):
            if k not in s and k not in ("beard", "mark", "uttariya", "girdle", "jewellery", "held", "extras", "feet", "pose"):
                errs.append(f"{w}: variant overrides unknown key {k}")
    if not (isinstance(s.get("height_cm"), (int, float)) and 40 <= s["height_cm"] <= 900):
        errs.append(f"{w}: height_cm out of range")


def check_prop(p, errs):
    s = json.loads(p.read_text())
    w = p.name
    for k in ("id", "name", "owners", "type", "palette", "params", "callouts"):
        if k not in s:
            errs.append(f"{w}: missing {k}")
    if s.get("id") != p.stem:
        errs.append(f"{w}: id != file name")
    if s.get("type") not in PTYPES:
        errs.append(f"{w}: type {s.get('type')!r} not in enum")
    pr = s.get("params", {})
    if pr.get("ornament", "none") not in ORN:
        errs.append(f"{w}: ornament {pr.get('ornament')!r} not in enum")
    if "emblem" in pr and pr["emblem"] not in EMB:
        errs.append(f"{w}: emblem {pr['emblem']!r} not in enum")
    if "shape" in pr and pr["shape"] not in ("octagonal", "ladle", "wheel"):
        errs.append(f"{w}: shape {pr['shape']!r} not in enum")
    check_colours(s, w, errs)


def main():
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    errs = []
    props = sorted((ROOT / "specs/props").glob("*.json"))
    prop_ids = {p.stem for p in props}
    for p in props:
        try:
            check_prop(p, errs)
        except Exception as e:
            errs.append(f"{p.name}: {e}")
    chars = sorted((ROOT / "specs/characters").glob("*.json"))
    for p in chars:
        if only and p.stem not in only:
            continue
        try:
            check_char(p, prop_ids, errs)
        except Exception as e:
            errs.append(f"{p.name}: {e}")
    if only:
        errs = [e for e in errs if e.split(".json")[0] in only or not e.split(":")[0].endswith(".json")]
    print(f"{len(chars)} characters, {len(props)} props, {len(errs)} errors")
    for e in errs:
        print("  " + e)
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
