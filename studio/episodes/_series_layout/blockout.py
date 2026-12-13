"""Fill blockout.cam / blockout.target for every S1E02-S1E04 scene shot card (pure Python, no bpy).

The shot cards say WHERE (blockout.set, blockout.at, blockout.stage: zone per character) and HOW (shot_type,
lens_mm). This turns that into a first-pass camera in set space, the same keys S1E01's layout used:
blockout.cam = camera position, blockout.target = aim point (metres; -X is frame left). Then
scene_layout.py builds the proxy set, places the proxies and animates the cameras from those numbers.

    python3 blockout.py            # report only
    python3 blockout.py --write    # write cam/target into each scNN/shots.json (existing cam/target kept)
    python3 blockout.py --write --force   # recompute every cam/target

The numbers are a starting point for a layout artist, not final cameras: each lens/framing pair is solved so the
subject fills the height the shot type calls for, then the camera is swung to a three-quarter view for singles
and put behind the near shoulder for over-the-shoulder shots.
"""
import json
import math
import re
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sets import SETS, zone  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
EPISODES = HERE.parent
EPISODE_DIRS = ("s1e02_the_river_and_the_vow", "s1e03_three_princesses_three_sons", "s1e04_born_of_gods")

HEAD_Z = 1.55          # standing eye line above the floor
SENSOR_W = 36.0
ASPECT = 2.39          # the picture area inside the 16:9 frame (letterbox added in the edit)

# Height of the world the frame should cover, per shot type (metres).
COVER = {
    "extreme_close_up": 0.22, "close_up": 0.45, "insert": 0.35, "medium": 1.1, "over_the_shoulder": 1.2,
    "two_shot": 1.4, "wide": 3.6, "establishing_wide": 12.0, "crowd": 6.0, "sky": 16.0, "water": 10.0,
}
# Camera height above the aim point, as a share of the camera distance.
# Older cards (S1E02 sc01) use story words for the type; read them as the nearest framing.
ALIAS = {"hero_closeup": "close_up", "sacred": "medium", "action": "medium", "reaction": "close_up",
         "dialogue": "medium", "montage": "wide"}
RISE = {"establishing_wide": 0.28, "crowd": 0.30, "wide": 0.12, "water": 0.18}
FACING = {"left": 0.0, "right": 180.0}   # degrees, 0 = +X (screen right); everything else faces camera (-90)


def fov(lens):
    h = 2 * math.atan(SENSOR_W / 2 / lens)
    v = 2 * math.atan(SENSOR_W / ASPECT / 2 / lens)
    return h, v


# Head height per pose (metres above the floor) and the words on a card that set the pose.
POSE_HEAD = {"standing": HEAD_Z, "seated": 1.0, "kneeling": 1.12, "lying": 0.28, "infant": 1.15,
             "infant_down": 0.2}
POSE_WORDS = (
    ("lying", r"\b(lying|lies (?:on|back|still|down)|asleep|sleeping|sleeps|sprawled|collapsed|dying)\b"),
    ("kneeling", r"\b(kneel|kneels|kneeling|knelt|prostrat\w*|bows? (?:low|to the ground)|on (?:one|both) knees?)\b"),
    ("seated", r"\b(seated|sits|sitting|sat|cross-legged|squat\w*|enthroned|(?:on|at) (?:the|a|his|her) "
               r"(?:throne|seat|dais|stool|bed|day-bed|bed's edge)|(?:at|in|on) (?:her|his) lap)\b"),
)
INFANT = r"\b(infant|newborn|new-born|baby|babe|swaddl\w*|bundle)\b"
CLOSE = ("extreme_close_up", "close_up", "insert")
# Words that say an insert is low (a foot, the ground), at hand height, or on a face.
INSERT_LOW = r"\b(foot|feet|toe|toes|heel|ankle|anklets?|footprints?|ground|sand|earth|soil|dust|floor|threshold|rock|stone|grass|roots?)\b"
INSERT_HAND = r"\b(hand|hands|fingers?|palm|wrist|fist|bowl|cup|pot|lamp|garland|arrow|bow|bowstring|string|sword|mace|ring|seal|vessel|offering)\b"
INSERT_FACE = r"\b(face|eyes?|lips?|mouth|brow|forehead|tears?|cheek|ear|earrings?|hair|braid)\b"


def _text(shot):
    return " ".join(str(shot.get(k, "")) for k in ("frame", "action"))


def pose_of(shot, tag):
    """The pose a card's words give a character: standing unless the clause that names it says otherwise.
    Cards name characters by tag (@kunti), so the clause is the text from the tag to the next tag or full stop."""
    text = _text(shot)
    tags = shot.get("chars", [])
    clauses = []
    for m in re.finditer(re.escape(tag) + r"\b", text):
        rest = text[m.end():]
        stop = len(rest)
        for other in tags:
            if other != tag:
                i = rest.find(other)
                if i != -1:
                    stop = min(stop, i)
        for punct in (";", ". "):
            i = rest.find(punct)
            if i != -1:
                stop = min(stop, i)
        clauses.append(text[max(0, m.start() - 40):m.start()].split(";")[-1] + rest[:stop])
    if not clauses and len(tags) == 1:
        clauses = [text]
    hay = " ".join(clauses).lower()
    low = text.lower()
    t = re.escape(tag)
    if re.search(INFANT + r"[^@;.]{0,30}" + t + r"\b", low) or re.search(t + r"\s*\((?:infant|newborn|baby)", low):
        # an infant is a small bundle: held at chest height while someone holds it, else down on the bed or stone
        held = re.search(r"\b(holding|holds|held|cradl\w*|in (?:her|his|their) arms|lifting|lifts|raises|hands? "
                         r"(?:out|over)|carr(?:y|ies|ying))\b", low)
        return "infant" if held else "infant_down"
    hits = [(m.start(), pose) for pose, rx in POSE_WORDS for m in [re.search(rx, hay)] if m]
    return min(hits)[1] if hits else "standing"      # the first pose word in the clause wins


def poses(shot):
    return {t: pose_of(shot, t) for t in shot.get("chars", [])}


def char_positions(shot, set_code):
    """{tag: (x, y, z)} feet positions for the characters on screen. Several in one zone stand 0.75 m apart.
    For close framings the group is pulled in round its centre (no more than 0.7 m wide), the way actors cheat
    closer for a tight lens; scene_layout.py places the proxies from this same function."""
    stage = (shot.get("blockout") or {}).get("stage") or {}
    by_zone = {}
    for tag in shot.get("chars", []):
        by_zone.setdefault(stage.get(tag, "centre"), []).append(tag)
    out = {}
    for zname, tags in by_zone.items():
        x, y, z = zone(set_code, zname)
        n = len(tags)
        for i, tag in enumerate(tags):
            off = (i - (n - 1) / 2) * 0.75
            out[tag] = (x + off, y, z)
    st = ALIAS.get(shot.get("shot_type", "medium"), shot.get("shot_type", "medium"))
    ground = {t: p for t, p in out.items() if stage.get(t, "centre") != "sky"}
    if st in CLOSE and len(ground) > 1:
        xs = [p[0] for p in ground.values()]
        ys = [p[1] for p in ground.values()]
        cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        width = max(xs) - min(xs)
        k = min(1.0, 0.7 / width) if width else 1.0
        for t, (x, y, z) in ground.items():
            out[t] = (round(cx + (x - cx) * k, 3), round(cy + (y - cy) * 0.3, 3), z)
    return out


def part_height(shot, pose):
    """Height of what a tight shot shows: the ground (foot, sand, rock), the hands, or the face, whichever the card
    names first; None when it names none of them."""
    text = _text(shot).lower()
    hits = []
    for rx, kind in ((INSERT_LOW, "low"), (INSERT_HAND, "hand"), (INSERT_FACE, "face")):
        m = re.search(rx, text)
        if m:
            hits.append((m.start(), kind))
    if "face is out of frame" in text or "face out of frame" in text:
        hits = [h for h in hits if h[1] != "face"]
    if not hits:
        return None
    kind = min(hits)[1]
    if kind == "low":
        return 0.08
    if kind == "face":
        return POSE_HEAD.get(pose, HEAD_Z)
    return {"seated": 0.6, "kneeling": 0.7, "lying": 0.3, "infant_down": 0.2}.get(pose, 1.0)


def angle_of(shot):
    """'top' for a top-down card, 'high' for a high angle, 'low' for a low angle, else None."""
    text = _text(shot).lower()
    if re.search(r"\b(top-down|top down|overhead|bird's-eye|from (?:directly )?above)\b", text):
        return "top"
    if re.search(r"\b(high angle|high-angle|looking down)\b", text):
        return "high"
    if re.search(r"\b(low angle|low-angle|from below|looking up at|worm's-eye)\b", text):
        return "low"
    return None


def _basis(cam, tgt):
    fwd = [t - c for t, c in zip(tgt, cam)]
    n = math.sqrt(sum(v * v for v in fwd)) or 1.0
    fwd = [v / n for v in fwd]
    rn = math.hypot(fwd[1], fwd[0]) or 1.0
    right = [fwd[1] / rn, -fwd[0] / rn, 0.0]
    up = [right[1] * fwd[2] - right[2] * fwd[1], right[2] * fwd[0] - right[0] * fwd[2],
          right[0] * fwd[1] - right[1] * fwd[0]]
    return fwd, right, up


def _outside(cam, tgt, points, hf, vf, margin=1.0):
    """Which of {name: (x, y, z)} project outside the frame (or behind the camera)."""
    fwd, right, up = _basis(cam, tgt)
    out = []
    for name, pt in points.items():
        v = [a - c for a, c in zip(pt, cam)]
        depth = sum(a * c for a, c in zip(v, fwd))
        if depth <= 0.05:
            out.append(name)
            continue
        sx = sum(a * c for a, c in zip(v, right)) / depth / math.tan(hf / 2)
        sy = sum(a * c for a, c in zip(v, up)) / depth / math.tan(vf / 2)
        if abs(sx) > margin or abs(sy) > margin:
            out.append(name)
    return out


def head_xy(shot, tag, x, y, pose):
    """Where the head is in plan: over the feet, except a lying figure whose head lies 0.85 m along its facing."""
    if pose != "lying":
        return x, y
    stage = (shot.get("blockout") or {}).get("stage") or {}
    ang = math.radians(FACING.get(stage.get(tag, "centre"), -90.0))
    return x + 0.85 * math.cos(ang), y + 0.85 * math.sin(ang)


def _heads(shot, set_code, tags):
    pos = char_positions(shot, set_code)
    pz = poses(shot)
    out = {}
    for t in tags:
        if t in pos:
            pose = pz.get(t, "standing")
            hx, hy = head_xy(shot, t, pos[t][0], pos[t][1], pose)
            out[t] = (hx, hy, pos[t][2] + POSE_HEAD[pose])
    return out


def _ots_near(shot, tags):
    m = re.search(r"\bover (@[a-z0-9_]+)", _text(shot).lower())
    if m and m.group(1) in tags:
        return m.group(1)
    return tags[0]


def must_see(shot):
    """The characters whose heads the frame has to hold: the first one for close framings, the far one for an
    over-the-shoulder, none for an insert, otherwise everyone not staged in the background."""
    b = shot.get("blockout") or {}
    stage = b.get("stage") or {}
    st = ALIAS.get(shot.get("shot_type", "medium"), shot.get("shot_type", "medium"))
    tags = list(shot.get("chars", []))
    fore = [t for t in tags if stage.get(t, "centre") not in ("background",)]
    if st == "insert":
        return []
    if st == "over_the_shoulder":
        near = _ots_near(shot, tags)
        return [t for t in tags if t != near][:1]
    if st in CLOSE:
        return [t for t in fore if stage.get(t) != "sky"][:1] or fore[:1]
    return fore


def solve(shot, set_code):
    b = shot.get("blockout") or {}
    st = shot.get("shot_type", "medium")
    st = ALIAS.get(st, st)
    lens = float(shot.get("lens_mm") or 35)
    hf, vf = fov(lens)
    stage = b.get("stage") or {}
    pos = char_positions(shot, set_code)
    pz = poses(shot)
    at = b.get("at", "centre")
    sky_tags = [t for t in pos if stage.get(t) == "sky"]
    ground_tags = [t for t in pos if t not in sky_tags]

    # A god in the sky over people on the ground: one low-angle frame that holds both.
    if sky_tags and ground_tags and st not in CLOSE + ("over_the_shoulder",):
        gx = [pos[t][0] for t in ground_tags]
        sx = [pos[t][0] for t in sky_tags]
        floor = min(pos[t][2] for t in ground_tags)
        top = max(pos[t][2] for t in sky_tags) + 1.8
        cx = (sum(gx) / len(gx) + sum(sx) / len(sx)) / 2
        cy = sum(pos[t][1] for t in ground_tags) / len(ground_tags)
        tgt = [cx, cy + 1.5, (floor + top) / 2]
        span_v = (top - floor) * 1.15
        span_h = (max(gx + sx) - min(gx + sx)) + 1.5
        d = max(span_v / 2 / math.tan(vf / 2), span_h / 2 / math.tan(hf / 2), COVER.get(st, 3.6) / 2 / math.tan(vf / 2))
        cam = [cx, tgt[1] - d, floor + 0.6]
        return [round(v, 2) for v in cam], [round(v, 2) for v in tgt]

    on = [t for t in (ground_tags or sky_tags) if stage.get(t, "centre") != "background"] or ground_tags or sky_tags
    if st in CLOSE and on:
        first = must_see(shot)
        on = first or on[:1]
    if on:
        hxy = [head_xy(shot, t, pos[t][0], pos[t][1], pz.get(t, "standing")) for t in on]
        xs = [h[0] for h in hxy]
        ys = [h[1] for h in hxy]
        zs = [pos[t][2] for t in on]
        heads = [POSE_HEAD[pz.get(t, "standing")] for t in on]
        head = sum(heads) / len(heads)
        part = part_height(shot, pz.get(on[0], "standing"))
        lift = {"extreme_close_up": part if part is not None else head + 0.03, "close_up": head - 0.05,
                "insert": part if part is not None else 0.9, "medium": head * 0.8,
                "over_the_shoulder": head - 0.1, "two_shot": head * 0.82}.get(st, max(0.5, head * 0.65))
        tgt = [sum(xs) / len(xs), sum(ys) / len(ys), sum(zs) / len(zs) + lift]
        spread = (max(xs) - min(xs)) if len(xs) > 1 else 0.0
        if st == "insert":      # an insert frames the thing at its mark (blockout.at); hands come into it
            zx, zy, zz = zone(set_code, at)
            tgt = [zx, zy, zz + lift]
            spread = 0.0
    else:
        x, y, z = zone(set_code, at)
        part = part_height(shot, "standing") if st in CLOSE else None
        tgt = [x, y, z + (0.0 if at in ("sky", "water") else part if part is not None else 0.9 if st == "insert"
                          else 1.0)]
        spread = 0.0
        head = HEAD_Z
    cover = COVER.get(st, 1.2)
    d = (cover / 2) / math.tan(vf / 2)
    if spread:
        pad = 0.35 if st in CLOSE else 1.0
        if st != "over_the_shoulder":
            d = max(d, (spread + pad) / 2 / math.tan(hf / 2))
    d = max(d, 0.35)
    # direction from target to camera (unit, in XY), default straight down -Y
    dx, dy = 0.0, -1.0
    if len(on) == 1 and st in ("close_up", "extreme_close_up", "medium"):
        zname = stage.get(on[0], "centre")
        if zname == "left":      # faces screen right: swing the camera to frame right for a 3/4 face
            dx = 0.45
        elif zname == "right":
            dx = -0.45
    n = math.hypot(dx, dy)
    dx, dy = dx / n, dy / n
    rise = RISE.get(st, 0.0)
    if on and all(pz.get(t) == "lying" for t in on) and st in CLOSE + ("medium",):
        rise = 0.45            # look down on someone lying
    ang = angle_of(shot)
    if ang in ("top", "high"):
        rise = max(rise, 1.6 if ang == "top" else 0.7)
        k = 1.0 / math.sqrt(1.0 + rise * rise)     # same distance to the subject, along the slant
        cam = [tgt[0] + dx * d * k, tgt[1] + dy * d * k, tgt[2] + rise * d * k]
    elif ang == "low" and st not in CLOSE:
        cam = [tgt[0] + dx * d, tgt[1] + dy * d, max(0.3, tgt[2] - 0.3 * d)]
    else:
        cam = [tgt[0] + dx * d, tgt[1] + dy * d, tgt[2] + rise * d]
    if st == "insert" and tgt[2] < 0.3 and ang not in ("top", "high"):
        cam[2] = tgt[2] + 0.22 + 0.25 * d   # low, a little above the ground, angled down onto it
    if st == "over_the_shoulder" and len(pos) >= 2:
        tags = list(pos)
        near = _ots_near(shot, tags)
        far = next(t for t in tags if t != near)
        nx, ny, nz = pos[near]
        fx, fy, fz = pos[far]
        side = 1.0 if nx >= fx else -1.0          # stand on the outside of the near shoulder
        cam = [nx + side * 0.45, ny - 0.9, nz + POSE_HEAD[pz.get(near, "standing")] + 0.05]
        tgt = [fx, fy, fz + POSE_HEAD[pz.get(far, "standing")] - 0.05]
    if sky_tags and not ground_tags:
        cam[2] = min(cam[2], 1.5)   # look up at the gods from the ground
    if at == "sky" and not pos:
        cam = [0.0, -6.0, 1.6]
    # Pull straight back along the lens axis until every head the frame must hold is inside it, with a margin.
    want = _heads(shot, set_code, must_see(shot)) if st != "over_the_shoulder" else {}
    for _ in range(30):
        if not want or not _outside(cam, tgt, want, hf, vf, margin=0.9):
            break
        cam = [t + (c - t) * 1.12 for c, t in zip(cam, tgt)]
    if at != "water" and st != "water":
        cam[2] = max(cam[2], 0.15 if st == "insert" else 0.3)
    return [round(v, 2) for v in cam], [round(v, 2) for v in tgt]


def frame_check(shot, set_code):
    """The tags whose head falls outside the solved frame (see must_see for who has to be in it)."""
    b = shot["blockout"]
    hf, vf = fov(float(shot.get("lens_mm") or 35))
    return _outside(b["cam"], b["target"], _heads(shot, set_code, must_see(shot)), hf, vf)


def scene_files():
    for ep in EPISODE_DIRS:
        for p in sorted((EPISODES / ep).glob("sc[0-9][0-9]/shots.json")):
            yield p


def default_set(data):
    sc = (data.get("scenes") or [{}])[0]
    code = (sc.get("world_code") or "")[:3]
    return code if code in SETS else "HST"


def main():
    write = "--write" in sys.argv
    force = "--force" in sys.argv
    n_files = n_shots = n_new = 0
    for p in scene_files():
        data = json.loads(p.read_text(encoding="utf-8"))
        changed = False
        for s in data["shots"]:
            b = s.get("blockout")
            if not isinstance(b, dict):
                b = s["blockout"] = {"set": default_set(data), "at": "centre",
                                     "stage": {t: "centre" for t in s.get("chars", [])}}
                changed = True
            b.setdefault("set", default_set(data))
            if b["set"] not in SETS:
                print(f"{p.relative_to(EPISODES)} {s['id']}: unknown set {b['set']}, using scene default")
                b["set"] = default_set(data)
            if force or "cam" not in b or "target" not in b:
                b["cam"], b["target"] = solve(s, b["set"])
                b["on"] = "proxy set (studio/episodes/_series_layout/scene_layout.py)"
                changed = True
                n_new += 1
            n_shots += 1
        n_files += 1
        if changed and write:
            p.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"blockout: {n_files} scene files, {n_shots} shots, {n_new} cameras {'written' if write else 'to write'}")
    if "--check" in sys.argv:
        bad = 0
        for p in scene_files():
            data = json.loads(p.read_text(encoding="utf-8"))
            for s in data["shots"]:
                miss = frame_check(s, s["blockout"]["set"])
                if miss:
                    bad += 1
                    print(f"  out of frame: {p.parent.parent.name}/{p.parent.name} {s['id']} {s.get('shot_type')} "
                          f"{s.get('lens_mm')}mm {miss}")
        print(f"frame check: {bad} shots with a character head outside the frame")


if __name__ == "__main__":
    main()
