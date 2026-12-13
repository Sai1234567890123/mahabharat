"""Render a short facial-expression demo clip for a hero face rig made by production/face_rig.py.

The clip plays the core expression library the way an animator would block it: neutral, joy, anger, sorrow, fear,
surprise, disgust and determination, each eased in and held, with an eye blink leading every change (the eyes move
first, as in studio facial animation), a slight asymmetry on the held poses so they don't look mirrored, and then a
short run of the Rhubarb visemes (X, A-H) laid over a calm face, as lip sync would drive them.

Values are set on the ARKit shape keys straight from the rig's emotions.json and visemes.json, frame by frame, so the
clip does not depend on drivers or on the file's scripts being trusted. The input .blend is never saved.

Usage (cloud Blender 5.3 as the bpy module, CPU):
  python3 -I face_demo.py RIG_DIR NAME OUT_DIR [--tag PREFIX] [--size 360] [--samples 10] [--fps 12] [--threads 2]
    RIG_DIR  folder with <name>_face.blend, emotions.json, visemes.json, <name>_face_landmarks.json
  writes OUT_DIR/<name>_expressions.mp4 (H.264) and OUT_DIR/<name>_expressions_sheet.jpg (one still per expression)
"""
import argparse, json, math, os, pathlib, subprocess, sys

import bpy
from mathutils import Vector

PROD = pathlib.Path(__file__).resolve().parents[1] / "production"
sys.path.insert(0, str(PROD))
import face_rig  # noqa: E402  (find_objects, EMOTIONS)

ORDER = [("neutral", "neutral"), ("joy", "joy"), ("anger", "anger"), ("sorrow", "grief"), ("fear", "fear"),
         ("surprise", "surprise"), ("disgust", "disgust"), ("determination", "resolve")]
VIS_RUN = "XBCDEFGAHBX"          # a short phrase of mouth shapes over a calm face


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    keys = set(a) | set(b)
    return {k: a.get(k, 0.0) * (1 - t) + b.get(k, 0.0) * t for k in keys}


def asym(pose, amt=0.12):
    """film faces are never mirror-perfect: push the Left side a little and ease the Right"""
    out = {}
    for k, v in pose.items():
        if k.endswith("Left"):
            out[k] = v * (1 + amt)
        elif k.endswith("Right"):
            out[k] = v * (1 - amt)
        else:
            out[k] = v
    return out


def timeline(emos, vis, fps):
    """list of (label, weights) per frame"""
    blend, hold = int(0.5 * fps), int(0.75 * fps)
    frames = []
    prev = {}
    for label, key in ORDER:
        tgt = asym(emos.get(key, {}))
        for i in range(blend):
            t = ease((i + 1) / blend)
            w = mix(prev, tgt, t)
            # the blink leads the change: lids close in the first frames of the move, then open
            b = math.sin(math.pi * min(1.0, i / max(1, blend * 0.6))) if i < blend * 0.6 else 0.0
            w["eyeBlinkLeft"] = max(w.get("eyeBlinkLeft", 0.0), b)
            w["eyeBlinkRight"] = max(w.get("eyeBlinkRight", 0.0), b * 0.95)
            frames.append((label, w))
        for i in range(hold):
            # a tiny settle on the hold so the face is never frozen
            s = 1.0 + 0.04 * math.sin(2 * math.pi * i / max(1, hold))
            frames.append((label, {k: v * s for k, v in tgt.items()}))
        prev = tgt
    calm = {k: v * 0.4 for k, v in emos.get("serenity", {}).items()}
    for i in range(blend):
        frames.append(("lip sync", mix(prev, calm, ease((i + 1) / blend))))
    step = max(2, int(0.17 * fps))
    last = {}
    for ch in VIS_RUN:
        tgt = vis.get(ch, {})
        for i in range(step):
            w = dict(calm)
            for k, v in mix(last, tgt, ease((i + 1) / max(1, step - 1))).items():
                w[k] = max(w.get(k, 0.0), v) if v > 0 else w.get(k, 0.0)
            frames.append((f"lip sync {ch}", w))
        last = tgt
    for i in range(blend):
        frames.append(("neutral", mix(calm, {}, ease((i + 1) / blend))))
    return frames


def setup(name, tag, L, size, samples, threads):
    face, rig = face_rig.find_objects(tag or name.upper())
    sc = bpy.context.scene
    for o in sc.objects:
        if o.name.startswith("WGT") or o.type == "ARMATURE" or o.name == "metarig":
            o.hide_render = True
    holder = rig if rig else face
    for e in face_rig.EMOTIONS:           # switch the driven emotion layer off: this clip sets the keys itself
        if f"emotion_{e}" in holder.keys():
            holder[f"emotion_{e}"] = 0.0
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.render.threads_mode = "FIXED"; sc.render.threads = threads
    sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 0
    sc.cycles.texture_limit_render = "2048"
    sc.render.resolution_x = sc.render.resolution_y = size; sc.render.resolution_percentage = 100
    w = bpy.data.worlds.new("demo_w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.16, 0.17, 0.2, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.25
    u = L["scale"]
    tgt = Vector((L["cx"], L["nose"][1], (L["eye_L"]["z"] + L["mouth"]["z"]) / 2 + 0.004))
    cam_d = bpy.data.cameras.new("demo_cam"); cam_d.lens = 85
    cam = bpy.data.objects.new("demo_cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    ang = math.radians(18); dist = 0.46 * u
    cam.location = tgt + Vector((math.sin(ang) * dist, -math.cos(ang) * dist, 0.02 * u))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    for nm, loc, e, sz in (("key", (0.35, -0.5, 0.35), 9, 0.3), ("fill", (-0.45, -0.4, 0.05), 3, 0.5),
                           ("rim", (-0.2, 0.5, 0.35), 8, 0.3)):
        d = bpy.data.lights.new(nm, "AREA"); d.energy = e * u * u; d.size = sz * u
        o = bpy.data.objects.new(nm, d); sc.collection.objects.link(o)
        o.location = tgt + Vector(loc) * u
        o.rotation_euler = (tgt - o.location).to_track_quat("-Z", "Y").to_euler()
    tc = bpy.data.curves.new("label", "FONT"); tc.size = 0.0042 * 0.46 / 0.40; tc.align_x = "LEFT"
    to = bpy.data.objects.new("label", tc); sc.collection.objects.link(to)
    lm = bpy.data.materials.new("label"); lm.use_nodes = True
    nt = lm.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1, 1, 0.6, 1); em.inputs[1].default_value = 3
    ou = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], ou.inputs[0])
    tc.materials.append(lm)
    to.parent = cam; to.location = (-0.0305, -0.0295, -0.15)
    return face, tc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rig_dir"); ap.add_argument("name"); ap.add_argument("out")
    ap.add_argument("--tag"); ap.add_argument("--size", type=int, default=360)
    ap.add_argument("--samples", type=int, default=10); ap.add_argument("--fps", type=int, default=12)
    ap.add_argument("--threads", type=int, default=2); ap.add_argument("--frames", help="only these, e.g. 0:5")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    rd, out = pathlib.Path(a.rig_dir), pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    emos = json.loads((rd / "emotions.json").read_text())
    vis = json.loads((rd / "visemes.json").read_text())
    L = json.loads((rd / f"{a.name}_face_landmarks.json").read_text())
    bpy.ops.wm.open_mainfile(filepath=str(rd / f"{a.name}_face.blend"))
    face, label = setup(a.name, a.tag, L, a.size, a.samples, a.threads)
    kb = face.data.shape_keys.key_blocks
    frames = timeline(emos, vis, a.fps)
    sel = range(len(frames))
    if a.frames:
        s, e = (int(x) for x in a.frames.split(":")); sel = range(s, min(e, len(frames)))
    tmp = out / f"_{a.name}_frames"; tmp.mkdir(exist_ok=True)
    stills, seen = [], set()
    for i in sel:
        lab, w = frames[i]
        for k in kb[1:]:
            if not k.name.startswith("emo_"):
                k.value = 0.0
        for k, v in w.items():
            if k in kb:
                kb[k].value = max(0.0, min(1.0, v))
        label.body = f"{a.name}  {lab}"
        face.update_tag(); bpy.context.view_layer.update()
        p = tmp / f"f_{i:04d}.png"
        bpy.context.scene.render.filepath = str(p)
        bpy.ops.render.render(write_still=True)
        print("frame", i, "/", len(frames), lab, flush=True)
        # the last frame of each hold goes on the contact sheet
        nxt = frames[i + 1][0] if i + 1 < len(frames) else None
        if nxt != lab and lab not in seen and not lab.startswith("lip sync "):
            stills.append(str(p)); seen.add(lab)
        elif lab.startswith("lip sync ") and lab[-1] in "DF" and lab not in seen and nxt != lab:
            stills.append(str(p)); seen.add(lab)
    if a.frames:
        return
    mp4 = out / f"{a.name}_expressions.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", str(tmp / "f_%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], check=True)
    import common  # noqa: E402
    common.contact_sheet(stills, out / f"{a.name}_expressions_sheet.jpg", cols=5)
    print("wrote", mp4, len(frames), "frames", flush=True)


if __name__ == "__main__":
    main()
