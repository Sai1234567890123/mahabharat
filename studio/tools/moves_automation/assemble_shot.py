"""Task 6b: layout.blend + the captured battle move(s) -> one shot .blend (<shot>_scene.blend) for the render queue.

Called by the ASM_<shot> jobs of render_queue_dispatcher.py (settings.assemble.command), with exactly these arguments:

  blender -b --factory-startup --python assemble_shot.py -- --shot A04 --layout <layout.blend> --captures <captures_dir>
      --moves move02_full_draw --capture-files <captured/move02_full_draw.json[<pathsep>...]> --heroes arjuna
      --frames 0-95 --fps 24 --size 1920x1080 --out <out_root>/jobs/ASM_A04/A04_scene.blend
  python3 assemble_shot.py -- (same arguments)                 (bpy as a module, as the tests run it)

What it does (ASSEMBLE.md has the long version):
  1. opens layout.blend (layout_blender.py --blend) and keeps BASE (ground, sky, armies) and SHOT_<shot> only;
     CAM_<shot> becomes the scene camera.
  2. per hero (--heroes), picks the move that hero performs in this shot (the first of --moves whose moves_map.py heroes
     list him), and places a rig where the layout's mannequin FIG_<hero>_* stands, facing the same way; the mannequin
     is hidden.
  3. the rig and its action come from, in order (--rig auto): the retarget's <hero>_moves_captured.blend in the captures
     folder (action MOV_<folder>, baked there); else the hero's real Rigify rig (studio/cast/<hero>/model/rig/
     <hero>_hero_v*.blend, newest) baked here from captured/<folder>.json; else the stand-in rig with the Rigify FK names
     (retarget_freemocap_10moves.build_standin_rig), baked from the same JSON.
  4. the action plays at its own speed on an NLA strip, starting at the part of the move the shot needs (SHOT_PLAY:
     a phase the retarget report found, minus a lead-in), held on its first / last pose outside the clip. The strip is
     also baked into one action ASM_<shot>_<hero> so the render file needs nothing else.
  5. frame range (--frames), fps, size; saves --out and <out>.assemble.json (what was used, and any warnings).

Exit code 0 when the .blend was written, 2 on a missing input (the message says which).
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import pathlib
import re
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import bpy                                                  # noqa: E402
from mathutils import Matrix, Vector                        # noqa: E402

# Which part of each move a shot shows: phase = "start" (the move from its first frame), "end" (the shot ends where the
# move ends) or a phase name found by moves_map.find_phases (in reports/<folder>.json); lead_s = seconds of the move
# shown before that phase starts. Shots not listed play their move from the start.
SHOT_PLAY = {
    "A03": {"move01": ("start", 0.0)},           # salute: whole move, the look lands near the end
    "A04": {"move02": ("start", 0.0)},           # Arjuna draws Gandiva: nock, raise, draw, into the hold
    "A07": {"move02": ("release", 1.5), "move03": ("start", 0.0)},
    "A19": {"move02": ("hold", 1.0)},            # draws the Anjalika: the end of the draw and the hold
    "A10": {"move04": ("start", 0.0)},
    "A11": {"move04": ("hold", 1.5)},            # draw to the ear, then the hold
    "A14": {"move05": ("start", 0.0)},
    "A15": {"move06": ("start", 0.0)},
    "A16": {"move07": ("start", 0.0)},
    "A17": {"move08": ("hold", 0.8)},
    "A05": {"move09": ("start", 0.0)},
    "A13": {"move09": ("press", 1.0)},           # the foot press lands in the middle of the shot
    "A20": {"move10": ("start", 0.0)},
    "A22": {"move10": ("still", 0.5)},           # lowered bow, the held final pose
}
# Which of the hero's own axes points at the opponent in each move. The archer stands side-on with the target on his
# left (+X, moves_map.ARCHER: bow_on_target, looks_left); the palm, the reins and the falls face front (-Y).
TOWARD_OPPONENT = {"move01": "+X", "move02": "+X", "move03": "+X", "move04": "+X", "move10": "+X"}
# Where a hero stands when the layout has no mannequin for him (layout_blender.spot(): chariots 12 m from the centre)
DEFAULT_SPOTS = {"arjuna": ((-12.35, 0.0, 1.07), 0.0), "karna": ((12.35, 0.0, 1.07), math.pi),
                 "krishna": ((-11.0, 0.0, 0.85), 0.0)}


SKY_DEFAULT = dict(horizon="#F4E6C8", zenith="#A9C4DD", strength=1.0, sun=4.0, fill=1.6, disc=True)   # Stage.sky()
LAYOUT_PY = REPO / "studio" / "tools" / "layout_blender.py"


class InputError(Exception):
    pass


def log(msg):
    print("ASSEMBLE", msg, flush=True)


# ------------------------------------------------------------------------------------------------------------- inputs
def parse(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--shot", required=True)
    ap.add_argument("--layout", required=True, help="layout.blend from layout_blender.py --blend")
    ap.add_argument("--captures", default="", help="the retarget's --out folder (captured/, reports/, *.blend)")
    ap.add_argument("--moves", required=True, help="move folders, comma separated (move02_full_draw,...)")
    ap.add_argument("--capture-files", default="", help="captured/<folder>.json files, separated by os.pathsep")
    ap.add_argument("--heroes", default="", help="heroes, comma separated (default: the moves' heroes)")
    ap.add_argument("--frames", required=True, help="START-END (the dispatcher: 0-<dur x fps - 1>)")
    ap.add_argument("--fps", type=float, default=24.0)
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--out", required=True)
    ap.add_argument("--rig", default="auto", choices=["auto", "captured", "hero", "standin"],
                    help="where the hero rig comes from (auto: captured .blend, then the hero rig, then the stand-in)")
    ap.add_argument("--no-bake", action="store_true", help="leave the move on the NLA strip only")
    return ap.parse_args(argv)


def move_info(folder):
    import moves_map as mm
    try:
        return mm.get(folder)
    except Exception:
        m = re.match(r"(move\d\d)", folder)
        return mm.get(m.group(1)) if m else None


def capture_file(folder, files, captures):
    for f in files:
        if pathlib.Path(f).stem == folder and pathlib.Path(f).is_file():
            return pathlib.Path(f)
    if captures:
        base = pathlib.Path(captures)
        cands = [base / "captured" / f"{folder}.json", base / f"{folder}.json"]
        if base.is_dir():
            for sub in sorted(p for p in base.iterdir() if p.is_dir()):
                cands.append(sub / "captured" / f"{folder}.json")
        for c in cands:
            if c.is_file():
                return c
    return None


def read_report(cap_path, folder):
    rep = cap_path.parent.parent / "reports" / f"{folder}.json" if cap_path.parent.name == "captured" else None
    if rep and rep.is_file():
        try:
            return json.loads(rep.read_text(encoding="utf-8"))
        except ValueError:
            return {}
    return {}


def play_start_s(shot, move, report, move_len_s, shot_len_s, warnings):
    """seconds into the captured move that land on the shot's first frame"""
    phase, lead = SHOT_PLAY.get(shot, {}).get(move["id"], ("start", 0.0))
    if phase == "start":
        return 0.0, phase
    if phase == "end":
        return max(0.0, move_len_s - shot_len_s), phase
    ph = (report.get("phases") or {}).get(phase)
    fs = float(report.get("capture_fps") or 60.0)
    if not ph:
        warnings.append(f"{move['folder']}: phase '{phase}' not in the retarget report; playing from the start")
        return 0.0, "start"
    return max(0.0, min(ph[0] / fs - lead, max(0.0, move_len_s - 0.5))), phase


# --------------------------------------------------------------------------------------------------------------- scene
def keep_only_shot(shot):
    sc = bpy.context.scene
    coll = bpy.data.collections.get("SHOT_" + shot)
    if coll is None:
        have = sorted(c.name for c in bpy.data.collections if c.name.startswith("SHOT_"))
        raise InputError(f"layout has no collection SHOT_{shot} (has: {', '.join(have) or 'none'}); rebuild it with "
                         f"layout_blender.py --only ...,{shot} --blend")
    mine = set(coll.all_objects)
    for c in [c for c in bpy.data.collections if c.name.startswith("SHOT_") and c is not coll]:
        for ob in list(c.objects):
            if ob not in mine:
                bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(c)
    coll.hide_render = False
    coll.hide_viewport = False

    def unexclude(lc):
        if lc.collection is coll:
            lc.exclude = False
            lc.hide_viewport = False
        for ch in lc.children:
            unexclude(ch)
    unexclude(bpy.context.view_layer.layer_collection)
    base = bpy.data.collections.get("BASE")
    if base is not None:
        base.hide_render = False
    cams = [o for o in coll.all_objects if o.type == "CAMERA"]
    cam = next((o for o in cams if o.name == "CAM_" + shot), None) or (sorted(cams, key=lambda o: o.name)[0]
                                                                         if cams else None)
    if cam is None:
        raise InputError(f"SHOT_{shot} in the layout has no camera")
    sc.camera = cam
    return coll, cam


def shot_sky(shot, path=LAYOUT_PY):
    """the st.sky(...) arguments of layout_blender.shot_<shot>() (read with ast), on top of Stage.sky()'s defaults.
    layout.blend keeps only the sky of the last shot it built, so each assembled shot puts its own back."""
    import ast
    sky = dict(SKY_DEFAULT)
    try:
        tree = ast.parse(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        return sky
    fn = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == f"shot_{shot}"), None)
    for node in ast.walk(fn) if fn else []:
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "sky":
            try:
                for k, v in zip(("horizon", "zenith", "strength", "sun", "fill", "disc"), node.args):
                    sky[k] = ast.literal_eval(v)
                for kw in node.keywords:
                    sky[kw.arg] = ast.literal_eval(kw.value)
            except ValueError:
                pass
            break
    return sky


def apply_sky(sky):
    """the same changes as layout_blender.Stage.sky(), on the objects layout.blend saved; returns what was found"""
    def lin(h):
        h = h.lstrip("#")
        return tuple(pow(int(h[i:i + 2], 16) / 255, 2.2) for i in (0, 2, 4)) + (1,)
    done = []
    w = bpy.context.scene.world
    nt = w.node_tree if w is not None and w.use_nodes else None
    ramp = next((n for n in nt.nodes if n.type == "VALTORGB"), None) if nt else None
    bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None) if nt else None
    if ramp is not None and bg is not None:
        e = ramp.color_ramp.elements
        e[0].color, e[-1].color = lin(sky["horizon"]), lin(sky["zenith"])
        bg.inputs[1].default_value = float(sky["strength"])
        done.append("world")
    for name, key in (("LAY_sun", "sun"), ("LAY_fill", "fill")):
        ob = bpy.data.objects.get(name)
        if ob is not None and ob.type == "LIGHT":
            ob.data.energy = float(sky[key])
            if key == "sun":
                ob.data.color = (1.0, 0.86, 0.66)
            done.append(name)
    disc = bpy.data.objects.get("LAY_sun_disc")
    if disc is not None:
        disc.hide_render = not sky["disc"]
        done.append("LAY_sun_disc")
    return done


def mannequin(coll, hero):
    """the layout's stand-in figure for a hero: FIG_<hero>_<pose> (FIG_arjuna_bare_draw counts for arjuna)"""
    figs = sorted((o for o in coll.all_objects if o.name.startswith(f"FIG_{hero}_")), key=lambda o: o.name)
    return figs[0] if figs else None


def find_captured_blend(captures, hero):
    if not captures:
        return None
    base = pathlib.Path(captures)
    for c in [base / f"{hero}_moves_captured.blend", base / hero / f"{hero}_moves_captured.blend"] + \
            [pathlib.Path(p) for p in sorted(glob.glob(str(base / "*" / f"{hero}_moves_captured.blend")))]:
        if c.is_file():
            return c
    return None


def find_hero_blend(hero):
    def ver(p):
        m = re.search(r"_v(\d+)\.blend$", p)
        return int(m.group(1)) if m else -1
    c = sorted(glob.glob(str(REPO / "studio" / "cast" / hero / "model" / "rig" / f"{hero}_hero_v*.blend")), key=ver)
    return pathlib.Path(c[-1]) if c else None


def link_tree(ob, coll):
    if ob.name not in coll.objects:
        coll.objects.link(ob)
    for ch in ob.children:
        link_tree(ch, coll)


def rig_from_captured(path, hero, folder, coll):
    tag = hero.upper()
    act_name = f"MOV_{folder}"
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        if act_name not in src.actions:
            return None, None
        rig_names = [n for n in src.objects if n == f"{tag}_rig"] or [n for n in src.objects if n.endswith("_rig")]
        if not rig_names:
            return None, None
        dst.objects = [n for n in src.objects if n == rig_names[0] or n.startswith(rig_names[0].rsplit("_rig", 1)[0])]
        dst.actions = [act_name]
    rig = next(o for o in dst.objects if o is not None and o.type == "ARMATURE")
    for o in dst.objects:
        if o is not None and o.name not in coll.objects:
            coll.objects.link(o)
    return rig, dst.actions[0]


def rig_from_hero_blend(path, hero, coll):
    tag = hero.upper()
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith((tag + "_", "FACE_"))]
    obs = [o for o in dst.objects if o is not None]
    for o in obs:
        coll.objects.link(o)
    rig = next((o for o in obs if o.type == "ARMATURE" and o.name.startswith(tag + "_rig")), None)
    return rig


def bake_from_json(rig, data, folder):
    """the captured JSON -> MOV_<folder> on this rig, with the retarget's own baker (same keys as a captured .blend)"""
    import numpy as np
    import retarget_core as rc
    import retarget_freemocap_10moves as R
    Q = {b: rc.quat_to_mat(np.asarray(q, float)) for b, q in data["bones"].items()}
    hip = np.asarray(data["hip_offset"], float)
    fingers = {b: np.asarray(v, float) for b, v in (data.get("finger_deg") or {}).items()}
    bpy.context.view_layer.objects.active = rig
    stats = R.bake_action(rig, {"Q": Q, "hip_offset": hip}, f"MOV_{folder}", root_motion="in_place", start_frame=1,
                          verify=False, foot_ik="off", fingers=fingers or None)
    act = bpy.data.actions[stats["action"]]
    rig.animation_data.action = None
    return act


def get_rig(hero, folder, data, mode, captures, coll, warnings):
    tried = []
    if mode in ("auto", "captured"):
        p = find_captured_blend(captures, hero)
        if p:
            rig, act = rig_from_captured(p, hero, folder, coll)
            if rig is not None:
                return rig, act, f"captured blend {p.name}"
            tried.append(f"{p.name} has no MOV_{folder}")
        else:
            tried.append(f"no {hero}_moves_captured.blend in the captures folder")
        if mode == "captured":
            raise InputError(f"{hero}: --rig captured, but " + "; ".join(tried))
    if mode in ("auto", "hero"):
        p = find_hero_blend(hero)
        rig = rig_from_hero_blend(p, hero, coll) if p else None
        if rig is not None:
            return rig, bake_from_json(rig, data, folder), f"hero rig {p.name}, baked from captured JSON"
        tried.append(f"no hero rig for {hero} in studio/cast/{hero}/model/rig")
        if mode == "hero":
            raise InputError(f"{hero}: --rig hero, but " + "; ".join(tried))
    import retarget_core as rc
    import retarget_freemocap_10moves as R
    if mode == "auto":
        warnings.append(f"{hero}: stand-in rig ({'; '.join(tried)})")
    rig = R.build_standin_rig(rc.HeroSkeleton(hero), f"{hero.upper()}_rig")
    for o in list(bpy.context.scene.collection.objects):
        if o is rig or o.parent is rig:
            bpy.context.scene.collection.objects.unlink(o)
            coll.objects.link(o)
    return rig, bake_from_json(rig, data, folder), "stand-in rig, baked from captured JSON"


def action_range(act):
    fr = getattr(act, "frame_range", None)
    if fr is not None and fr[1] > fr[0]:
        return float(fr[0]), float(fr[1])
    return 1.0, 1.0


def put_on_strip(rig, act, frame_start, frame_end, start_s, move_fps, fps):
    """the action on an NLA strip: move time start_s on frame_start, real-time speed, first/last pose held"""
    a0, a1 = action_range(act)
    ad = rig.animation_data or rig.animation_data_create()
    ad.action = None
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    tr = ad.nla_tracks.new()
    tr.name = act.name
    src0 = min(a0 + start_s * move_fps, a1 - 1)
    strip = tr.strips.new(act.name, int(frame_start), act)
    if hasattr(strip, "action_slot") and strip.action_slot is None and len(getattr(act, "slots", [])):
        strip.action_slot = act.slots[0]
    strip.action_frame_start = src0
    strip.action_frame_end = a1
    strip.scale = fps / move_fps
    strip.repeat = 1.0
    strip.extrapolation = "HOLD"
    strip.blend_type = "REPLACE"
    strip.frame_start = float(frame_start)              # setting the action range moves the end; pin the start again
    return {"action": act.name, "action_frames": [a0, a1], "move_start_s": round(start_s, 3),
            "strip_frames": [round(strip.frame_start, 2), round(strip.frame_end, 2)],
            "holds_last_pose_from": round(strip.frame_end, 2) if strip.frame_end < frame_end else None}


def action_fcurves(act):
    """every F-curve of an action (Blender 5 keeps them in layers / strips / channel bags)"""
    out = list(getattr(act, "fcurves", []) or [])
    for layer in getattr(act, "layers", []):
        for st in layer.strips:
            for bag in getattr(st, "channelbags", []):
                out += list(bag.fcurves)
    return out


def action_bones(act):
    names = []
    for fc in action_fcurves(act):
        m = re.match(r'pose\.bones\["(.+?)"\]', fc.data_path)
        if m and m.group(1) not in names:
            names.append(m.group(1))
    return names


def bake_strip(rig, name, frame_start, frame_end, src_action):
    """the NLA result -> one plain action on the rig (the source action's bones, rotation and location, every frame)"""
    sc = bpy.context.scene
    want = set(action_bones(src_action))
    pbs = [pb for pb in rig.pose.bones if pb.name in want] or list(rig.pose.bones)
    frames = list(range(int(frame_start), int(frame_end) + 1))
    poses = []
    for f in frames:
        sc.frame_set(f)
        poses.append([(pb.rotation_mode, tuple(pb.rotation_quaternion), tuple(pb.rotation_euler), tuple(pb.location))
                      for pb in pbs])
    ad = rig.animation_data
    for t in list(ad.nla_tracks):
        t.mute = True
    act = bpy.data.actions.new(name)
    ad.action = act
    for f, pose in zip(frames, poses):
        for pb, (mode, q, e, loc) in zip(pbs, pose):
            pb.location = loc
            if mode == "QUATERNION":
                pb.rotation_quaternion = q
                pb.keyframe_insert("rotation_quaternion", frame=f)
            else:
                pb.rotation_euler = e
                pb.keyframe_insert("rotation_euler", frame=f)
            pb.keyframe_insert("location", frame=f)
    return act


def place(rig, fig, hero, move_id, warnings):
    bpy.context.view_layer.update()                     # a freshly opened file can hold stale world matrices
    if fig is not None:
        loc, face = fig.matrix_world.translation.copy(), fig.matrix_world.to_euler("XYZ").z
        fig.hide_render = True
        fig.hide_set(True) if fig.name in bpy.context.view_layer.objects else None
        fig.hide_viewport = True
    else:
        loc, face = DEFAULT_SPOTS.get(hero, ((0.0, 0.0, 0.0), 0.0))
        loc = Vector(loc)
        warnings.append(f"{hero}: no FIG_{hero}_* mannequin in the layout; placed at the default spot {tuple(loc)}")
    # a mannequin faces its opponent along +X when face = 0 (layout_blender.figure: nose on +X). The rig's axis toward
    # the opponent is +X for the archery moves (no extra turn) and -Y (front) for the others (a further 90 degrees).
    turn = face + (0.0 if TOWARD_OPPONENT.get(move_id, "-Y") == "+X" else math.pi / 2)
    rig.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(turn, 4, "Z")
    return [round(v, 3) for v in loc], round(math.degrees(face), 1), round(math.degrees(turn), 1)


# ---------------------------------------------------------------------------------------------------------------- main
def assemble(a):
    t0 = time.time()
    shot = a.shot
    m = re.match(r"^\s*(-?\d+)\s*-\s*(-?\d+)\s*$", a.frames)
    if not m:
        raise InputError(f"--frames must be START-END, got {a.frames!r}")
    f0, f1 = int(m.group(1)), int(m.group(2))
    w, h = (int(v) for v in a.size.lower().split("x"))
    layout = pathlib.Path(a.layout)
    if not layout.is_file():
        raise InputError(f"layout not found: {layout} (the PREP_layout job builds it: layout_blender.py --blend)")
    folders = [f for f in a.moves.split(",") if f]
    files = [f for f in a.capture_files.split(os.pathsep) if f] if a.capture_files else []
    moves = []
    for folder in folders:
        mv = move_info(folder)
        if mv is None:
            raise InputError(f"unknown move {folder} (moves_map.py)")
        cap = capture_file(mv["folder"], files, a.captures)
        if cap is None:
            raise InputError(f"no captured/{mv['folder']}.json in {a.captures or '(no --captures)'} or --capture-files")
        moves.append((mv, cap))
    heroes = [x for x in a.heroes.split(",") if x] or sorted({hh for mv, _ in moves for hh in mv.get("heroes", [])})
    if not heroes:
        raise InputError("no heroes given and the moves list none")

    bpy.ops.wm.open_mainfile(filepath=str(layout.resolve()))
    sc = bpy.context.scene
    coll, cam = keep_only_shot(shot)
    sc.render.fps, sc.render.fps_base = int(round(a.fps)), 1.0
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sky = shot_sky(shot)
    sky_set = apply_sky(sky)
    asm = bpy.data.collections.new("ASM_" + shot)
    sc.collection.children.link(asm)

    warnings, placed = [], []
    shot_len_s = (f1 - f0 + 1) / a.fps
    for hero in heroes:
        pick = next(((mv, cap) for mv, cap in moves if hero in mv.get("heroes", [])), None)
        if pick is None:
            pick = moves[0]
            warnings.append(f"{hero}: none of {', '.join(folders)} lists him in moves_map.py; using {pick[0]['folder']}")
        mv, cap = pick
        data = json.loads(cap.read_text(encoding="utf-8"))
        rep = read_report(cap, mv["folder"])
        if rep.get("status") and rep["status"] not in ("pass", "warn"):
            warnings.append(f"{mv['folder']}: retarget report status {rep['status']}")
        if data.get("hero") and data["hero"] != hero:
            warnings.append(f"{mv['folder']} was retargeted onto {data['hero']}; played on {hero}")
        move_fps = float(data.get("fps") or a.fps)
        move_len_s = (int(data["frames"]) - 1) / move_fps
        start_s, phase = play_start_s(shot, mv, rep, move_len_s, shot_len_s, warnings)
        rig, act, source = get_rig(hero, mv["folder"], data, a.rig, a.captures, asm, warnings)
        rig.name = f"{hero.upper()}_rig_{shot}"
        loc, face, turn = place(rig, mannequin(coll, hero), hero, mv["id"], warnings)
        strip = put_on_strip(rig, act, f0, f1, start_s, move_fps, a.fps)
        baked = None
        if not a.no_bake:
            baked = bake_strip(rig, f"ASM_{shot}_{hero}", f0, f1, act).name
        if move_len_s - start_s < shot_len_s - 1e-6:
            warnings.append(f"{hero}: {mv['folder']} has {move_len_s - start_s:.2f} s from {phase}, the shot "
                            f"{shot_len_s:.2f} s; the last pose holds")
        placed.append({"hero": hero, "move": mv["id"], "folder": mv["folder"], "capture": str(cap), "phase": phase,
                       "rig": rig.name, "rig_source": source, "location": loc, "face_deg": face, "rig_turn_deg": turn,
                       "baked_action": baked, **strip})
        log(f"{shot}: {hero} <- {mv['folder']} from {phase} ({start_s:.2f} s), {source}")
    sc.frame_set(f0)
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()), compress=True)
    info = {"shot": shot, "layout": str(layout), "camera": cam.name, "frames": [f0, f1], "fps": a.fps,
            "size": [w, h], "sky": sky, "sky_applied_to": sky_set, "heroes": placed, "warnings": warnings, "seconds": round(time.time() - t0, 2),
            "out": str(out)}
    pathlib.Path(str(out) + ".assemble.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    for wmsg in warnings:
        log("warning: " + wmsg)
    log(f"ok {out} ({len(placed)} rig(s), {info['seconds']} s)")
    return info


def main(argv=None):
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    a = parse(argv)
    try:
        assemble(a)
    except InputError as e:
        print("ASSEMBLE error:", e, file=sys.stderr, flush=True)
        return 2
    return 0


if __name__ == "__main__":
    code = main()
    if code:
        sys.exit(code)
