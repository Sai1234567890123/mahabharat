"""Camera-only previs + draft-then-final render, after study 116 (CyberJungle, Blender Method).

Idea from the video: a previs that carries puppets makes the final look stiff; keep ONLY the camera path and a few
object anchors, test everything as a cheap low-res draft, and spend full-res render time only on approved takes.

Target: S1E01 sc01 S11 "the lamp" (crane up from the palm-leaf firelight into golden radiance), hermitage set.

Run on sai's PC (Blender 5.x, headless):
  blender -b C:\\Users\\dharm\\MahabharatBuild\\hermitage\\hermitage_set.blend -P camera_only_previs.py -- --mode draft
  blender -b <same .blend> -P camera_only_previs.py -- --mode final      (only after S11 is listed in approved.txt)
Output: <blend folder>\\previs_S11\\draft_####.png (480x270, EEVEE, 8 samples) or final_####.png (1920x1080).
"""
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[argv.index("--mode") + 1] if "--mode" in argv else "draft"
SHOT, FPS, SECONDS = "S11", 24, 6
HERE = os.path.dirname(bpy.data.filepath) or os.getcwd()
OUT = os.path.join(HERE, "previs_" + SHOT)
APPROVED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "approved.txt")

# 1. Object anchors we KEEP (names/prefixes as in set_cameras.md); every grey-box figure is hidden.
ANCHOR_HINTS = ("altar", "kunda", "fire", "flame", "scribe", "board", "leaf", "diya", "mat", "hut", "banyan",
                "ground", "terrain", "river", "smoke")
PUPPET_HINTS = ("figure", "vyasa", "ganesha", "brahma", "standin", "stand_in", "body", "head")

def is_puppet(ob):
    n = ob.name.lower()
    return any(h in n for h in PUPPET_HINTS) and not any(h in n for h in ("mat", "board", "station"))

hidden = 0
for ob in bpy.data.objects:
    if ob.type in {"MESH", "CURVE", "EMPTY", "ARMATURE"} and is_puppet(ob):
        ob.hide_render = ob.hide_viewport = True
        hidden += 1
print(f"[previs] hid {hidden} puppet objects; anchors kept: any of {ANCHOR_HINTS}")

# 2. The camera path is the only performance. S11: low on the palm leaf, crane up and back toward the fire glow.
cam_data = bpy.data.cameras.new(f"PREVIS_{SHOT}")
cam = bpy.data.objects.new(f"PREVIS_{SHOT}", cam_data)
bpy.context.scene.collection.objects.link(cam)
target = bpy.data.objects.new(f"PREVIS_{SHOT}_target", None)
bpy.context.scene.collection.objects.link(target)
con = cam.constraints.new("TRACK_TO"); con.target = target
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

# (frame, camera location, look-at, lens) keys; positions from CAM_S11_the_lamp in set_cameras.md, then a crane.
KEYS = [
    (1,                 (1.42, -1.28, 0.34), (0.98, -0.22, 0.06), 50),   # palm-leaf strip on the scribe board
    (int(FPS * 2.5),    (1.20, -1.60, 0.90), (0.20, 0.30, 0.60), 35),   # rise, the fire enters frame
    (FPS * SECONDS,     (0.60, -2.60, 2.40), (-0.15, 0.65, 1.15), 30),  # high, fire glow fills the frame centre
]
for f, loc, look, lens in KEYS:
    cam.location = loc; cam.keyframe_insert("location", frame=f)
    target.location = look; target.keyframe_insert("location", frame=f)
    cam_data.lens = lens; cam_data.keyframe_insert("lens", frame=f)

sc = bpy.context.scene
sc.camera, sc.frame_start, sc.frame_end, sc.render.fps = cam, 1, FPS * SECONDS, FPS

# 3. Draft first, final only for approved shots (the "480p draft, upscale keepers" rule, in render time not credits).
approved = set()
if os.path.exists(APPROVED):
    approved = {l.strip() for l in open(APPROVED) if l.strip() and not l.startswith("#")}
if MODE == "final" and SHOT not in approved:
    print(f"[previs] {SHOT} is not in approved.txt; rendering a draft instead.")
    MODE = "draft"

sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in
                   bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
if MODE == "draft":
    sc.render.resolution_x, sc.render.resolution_y = 480, 270
    try: sc.eevee.taa_render_samples = 8
    except AttributeError: pass
    sc.render.filepath = os.path.join(OUT, "draft_")
else:
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    try: sc.eevee.taa_render_samples = 64
    except AttributeError: pass
    sc.render.filepath = os.path.join(OUT, "final_")
sc.render.image_settings.file_format = "PNG"
os.makedirs(OUT, exist_ok=True)
print(f"[previs] {SHOT} {MODE} -> {OUT}")
bpy.ops.render.render(animation=True)
