"""Layout pass for S1E01 sc03 (story scenes 10-15: Menaka and Viswamitra to the voice from heaven), Blender 5.3.

Same method as sc01's layout_sc01.py, on proxy sets: none of sc03's six locations is built yet (Kanwa's asylum,
the Malini bank, the forest road, Indra's sky, Dushmanta's court hall; Vyasa's hermitage exists as
world/hermitage/hermitage_set.blend but sc03 only cuts back to it for V35, so its proxy stands in). The proxy sets,
character marks and default framing come from blockout_sc03.py; this script adds the layout on top:

    python  layout_sc03.py -- --render                       # 35 layout stills + contact sheets in sc03/layout/
    python  layout_sc03.py -- --render --only V21,V30 --samples 32 --res 100
    python  layout_sc03.py -- --write-cams                   # write each shot's camera into shots.json blockout
    blender -b -P layout_sc03.py -- --render                 # same, with a Blender 5.3 install
    (`python` is any Python 3.13 with the `bpy` 5.3 wheel installed.)

  * one camera per shot, LAY_<id>_<panel>, keyframed over dur*24 frames. A shot whose shots.json blockout carries
    `cam` and `target` (and, for a moving camera, `cam_end` and `target_end`) uses those values exactly; otherwise
    the camera is computed from the shot's set anchor, shot_type and lens (blockout_sc03.camera_path).
    All four are set-local metres (the proxy sets sit side by side on X; the script adds each set's origin), so
    they carry over to the built sets once P2 makes them.
    `--write-cams` writes the values every camera actually used back into shots.json, so the file is the record.
  * scene frame range 1..5472 (228 s at 24 fps), one timeline marker per shot bound to its camera.
  * render size 1280x536 (the 2.39:1 picture inside the 16:9 frame), Cycles on the CPU, one still per shot at its
    middle frame to sc03/layout/<id>_<panel>.png, plus contact_sheet_1.png .. _3.png (12 shots each).
    Renders and .blend files stay out of git (layout/.gitignore).

Screen direction (set space; cameras look roughly along +Y, so -X is frame LEFT): see layout.md.
"""
import importlib.util
import json
import math
import pathlib
import sys

import bpy
from mathutils import Vector

HERE = pathlib.Path(__file__).resolve().parent
OUT_DIR = HERE / "layout"
FPS = 24

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def _arg(name, default=None, cast=str):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return cast(argv[i + 1])
    return default


DO_RENDER = "--render" in argv
DO_SAVE = "--save" in argv
WRITE_CAMS = "--write-cams" in argv
SAMPLES = _arg("--samples", 16, int)
RES_PCT = _arg("--res", 50, int)
ONLY = set(filter(None, (_arg("--only", "") or "").split(",")))

_spec = importlib.util.spec_from_file_location("blockout_sc03", HERE / "blockout_sc03.py")
bk = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bk)  # defines sets, proxies and camera maths; its main() is not run on import
bk.DO_RENDER = bk.DO_SAVE = False

SHOTS_PATH = HERE / "shots.json"
DATA = json.loads(SHOTS_PATH.read_text(encoding="utf-8"))
SHOTS = DATA["shots"]
bk.SHOTS = SHOTS
bk.DATA = DATA


def _r(v):
    return [round(float(x), 2) for x in v]


def key_camera(cam, shot, f0, f1):
    """Re-key cam and its target from shots.json blockout values, where the shot has them."""
    b = shot["blockout"]
    if "cam" not in b or "target" not in b:
        return False
    o = origin(shot)  # shots.json keeps set-local metres; the proxy sets sit side by side on X
    c0, t0 = Vector(b["cam"]) + o, Vector(b["target"]) + o
    c1, t1 = Vector(b.get("cam_end", b["cam"])) + o, Vector(b.get("target_end", b["target"])) + o
    tgt = cam.constraints["Track To"].target
    for obj, a, z in ((cam, c0, c1), (tgt, t0, t1)):
        if obj.animation_data:
            obj.animation_data_clear()
        obj.location = a
        obj.keyframe_insert("location", frame=f0)
        obj.location = z
        obj.keyframe_insert("location", frame=f1)
    return True


def origin(shot):
    return Vector(bk.SETS[shot["blockout"]["set"]]["origin"])


def pose(cam, frame):
    bpy.context.scene.frame_set(frame)
    tgt = cam.constraints["Track To"].target
    return Vector(cam.location), Vector(tgt.location)


def main():
    bk.main()  # builds proxy sets, cast, bible lights, cameras CAM_<id>_<panel> and timeline markers
    sc = bpy.context.scene
    starts, f = {}, 1
    for s in SHOTS:
        n = int(round(s["dur"] * FPS))
        starts[s["id"]] = (f, f + n - 1)
        f += n
    cams = {}
    for s in SHOTS:
        cam = bpy.data.objects[f"CAM_{s['id']}_{s.get('panel', '')}"]
        cam.name = f"LAY_{s['id']}_{s['panel']}"
        cam.data.clip_start = 0.02
        key_camera(cam, s, *starts[s["id"]])
        cams[s["id"]] = cam
    sc.render.resolution_x, sc.render.resolution_y = 1280, 536
    sc.render.resolution_percentage = RES_PCT
    print(f"layout: {len(SHOTS)} shots, frames 1-{f - 1} ({(f - 1) / FPS:.0f} s)")

    if WRITE_CAMS:
        for s in SHOTS:
            a, b = starts[s["id"]]
            o = origin(s)
            c0, t0 = (v - o for v in pose(cams[s["id"]], a))
            c1, t1 = (v - o for v in pose(cams[s["id"]], b))
            bo = s["blockout"]
            bo["cam"], bo["target"] = _r(c0), _r(t0)
            if (c1 - c0).length > 0.005 or (t1 - t0).length > 0.005:
                bo["cam_end"], bo["target_end"] = _r(c1), _r(t1)
            else:
                bo.pop("cam_end", None)
                bo.pop("target_end", None)
        SHOTS_PATH.write_text(json.dumps(DATA, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print("layout: wrote cam/target into shots.json")

    OUT_DIR.mkdir(exist_ok=True)
    if DO_RENDER:
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = SAMPLES
        sc.cycles.use_denoising = True
        sc.render.image_settings.file_format = "PNG"
        stills = []
        for s in SHOTS:
            if ONLY and s["id"] not in ONLY:
                continue
            a, b = starts[s["id"]]
            sc.frame_set((a + b) // 2)
            sc.camera = cams[s["id"]]
            out = OUT_DIR / f"{s['id']}_{s['panel']}.png"
            sc.render.filepath = str(out)
            bpy.ops.render.render(write_still=True)
            stills.append(out)
            print(f"layout: rendered {out.name}")
        for i in range(0, len(stills), 12):
            contact_sheet(stills[i:i + 12], OUT_DIR / f"contact_sheet_{i // 12 + 1}.png")
    if DO_SAVE:
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "layout_sc03.blend"), copy=True, compress=True)
        print("layout: saved layout/layout_sc03.blend")


def contact_sheet(paths, out_path, cols=3):
    """Tile the stills into one PNG (numpy ships with Blender and with the bpy wheel)."""
    if not paths:
        return
    import numpy as np
    imgs = []
    for p in paths:
        im = bpy.data.images.load(str(p))
        w, h = im.size
        imgs.append(np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4))
        bpy.data.images.remove(im)
    h, w = imgs[0].shape[:2]
    pad = 6
    rows = math.ceil(len(imgs) / cols)
    sheet = np.zeros((rows * (h + pad) + pad, cols * (w + pad) + pad, 4), dtype=np.float32)
    sheet[..., 3] = 1.0
    for i, px in enumerate(imgs):
        r, c = divmod(i, cols)
        y0 = sheet.shape[0] - (r + 1) * (h + pad)  # Blender pixel rows start at the bottom
        x0 = pad + c * (w + pad)
        sheet[y0:y0 + h, x0:x0 + w] = px
    out = bpy.data.images.new(out_path.stem, sheet.shape[1], sheet.shape[0], alpha=True)
    out.pixels = sheet.ravel()
    out.filepath_raw = str(out_path)
    out.file_format = "PNG"
    out.save()
    print(f"layout: {out_path.name}")


main()
