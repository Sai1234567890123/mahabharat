"""Rig our Kurukshetra chariot horse from its own joint list and key a trot cycle on twos. Blender 5.x, headless, free.

Study 108 (Stefan 3D AI, GPT-6 + Blender MCP scorpion): a non-humanoid rigs cleanly when the model is built from
logical, low-poly parts and the rig follows those parts; then actions are iterated against a reference with short
written feedback rounds (exaggerate the striking part for a few frames at the impact, break symmetry in poses).
We do it with no paid model: creatures.horse() already knows every joint (hip/shoulder, knee/hock, fetlock, hoof),
so the armature is built from the same numbers, hooves and harness ride their bones rigidly, the body blob gets
automatic weights, and a trot (diagonal pairs) is keyed on twos with a small hoof "impact" scale at each contact.

  blender -b -P horse_rig_trot.py -- --repo C:\\Users\\dharm\\MahabharatBuild\\repo [--frames 12] [--save horse_trot.blend]
          [--render horse_trot_####.png]
"""
import math, os, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

REPO = opt("--repo", ".")
CYCLE = int(opt("--frames", 12))          # one trot stride: 12 frames = 0.5 s at 24 fps
SAVE, RENDER = opt("--save"), opt("--render")
sys.path.insert(0, os.path.join(REPO, "world", "kurukshetra", "hero"))
import hero_lib as H, creatures as CR      # noqa: E402

H.reset()
horse = CR.horse("MAT_White", "MAT_Gold", "MAT_Red", harness=False, pose="stand")   # one blob + hooves, eyes, nostrils

# ---- joints: copied from creatures.horse() stand pose (facing -Y, metres) ---------------------------------------
LEGS = {
    "fl": [(-0.15, -0.46, 1.02), (-0.15, -0.50, 0.60), (-0.15, -0.50, 0.17), (-0.15, -0.53, 0.06)],
    "fr": [(0.15, -0.46, 1.02), (0.15, -0.44, 0.60), (0.15, -0.40, 0.17), (0.15, -0.43, 0.06)],
    "hl": [(-0.18, 0.70, 0.90), (-0.18, 0.92, 0.58), (-0.18, 0.86, 0.17), (-0.18, 0.83, 0.06)],
    "hr": [(0.18, 0.70, 0.90), (0.18, 0.92, 0.58), (0.18, 0.86, 0.17), (0.18, 0.83, 0.06)],
}
SPINE = [(0, 0.62, 1.23), (0, 0.10, 1.25), (0, -0.44, 1.30)]
NECK = [(0, -0.44, 1.30), (0, -0.70, 1.60), (0, -0.98, 2.00), (0, -1.36, 1.63)]
TAIL = [(0, 0.96, 1.36), (0, 1.16, 1.34), (0, 1.27, 1.02), (0, 1.32, 0.38)]

arm = bpy.data.armatures.new("HORSE_RIG"); rig = bpy.data.objects.new("HORSE_RIG", arm)
bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.edit_bones
def chain(prefix, pts, parent):
    prev = parent
    for i in range(len(pts) - 1):
        b = eb.new(f"{prefix}_{i}"); b.head, b.tail = Vector(pts[i]), Vector(pts[i + 1]); b.parent = prev
        b.use_connect = prev is not None and prev.tail == b.head; prev = b
    return prev
root = eb.new("root"); root.head, root.tail = (0, 0, 0), (0, -0.4, 0)
body = chain("spine", SPINE, root)
spine0 = eb["spine_0"]
chain("neck", NECK, body)
chain("tail", TAIL, spine0)
for k, pts in LEGS.items():
    chain(f"leg_{k}", pts, body if k[0] == "f" else spine0)
bpy.ops.object.mode_set(mode="OBJECT")

# ---- skin: the body blob (hooves, eyes joined in by horse()) gets automatic weights ------------------------------------------
bpy.ops.object.select_all(action="DESELECT")
horse.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type="ARMATURE_AUTO")       # one blob: let Blender weight it, then check with demo 102
print("weights: automatic on", horse.name)

# ---- trot on twos: diagonal pairs (FL+HR, FR+HL), half a cycle apart --------------------------------------------
pb = rig.pose.bones
for p in pb: p.rotation_mode = "XYZ"
PHASE = {"fl": 0.0, "hr": 0.0, "fr": 0.5, "hl": 0.5}
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, CYCLE * 2; sc.render.fps = 24
for f in range(1, CYCLE * 2 + 1, 2):                   # keys on twos
    for k, ph in PHASE.items():
        t = ((f - 1) / CYCLE + ph) % 1.0
        swing = math.sin(t * math.tau)                 # >0 swing forward, <0 push back
        lift = max(0.0, math.sin(t * math.tau))        # only the swinging leg folds
        fore = k[0] == "f"
        pb[f"leg_{k}_0"].rotation_euler.x = math.radians((-18 if fore else 16) * swing)
        pb[f"leg_{k}_1"].rotation_euler.x = math.radians((55 if fore else -45) * lift)
        pb[f"leg_{k}_2"].rotation_euler.x = math.radians((-30 if fore else 30) * lift)
        for i in range(3): pb[f"leg_{k}_{i}"].keyframe_insert("rotation_euler", frame=f)
        # impact accent (video 10:11): the striking part a little bigger on the contact frame, back the next drawing
        s = 1.12 if abs(t - 0.5) < 1.0 / CYCLE else 1.0
        pb[f"leg_{k}_2"].scale = (s, s, s); pb[f"leg_{k}_2"].keyframe_insert("scale", frame=f)
    bob = 0.03 * math.cos(((f - 1) / CYCLE) * 2 * math.tau)   # body drops twice a stride
    pb["spine_0"].location.z = bob; pb["spine_0"].keyframe_insert("location", frame=f)
    pb["neck_0"].rotation_euler.x = math.radians(4 * math.sin(((f - 1) / CYCLE) * 2 * math.tau + 0.6))
    pb["neck_0"].keyframe_insert("rotation_euler", frame=f)
    pb["tail_1"].rotation_euler.z = math.radians(6 * math.sin(((f - 1) / CYCLE) * math.tau + 1.2))  # asymmetric sway
    pb["tail_1"].keyframe_insert("rotation_euler", frame=f)

act = rig.animation_data.action; act.name = "horse_trot_v1"
for fc in getattr(act, "fcurves", []):
    for k in fc.keyframe_points: k.interpolation = "CONSTANT"      # twos, like our A06 scripts
print(f"trot keyed: {CYCLE}-frame stride on twos, frames 1-{CYCLE*2}")

if RENDER:
    cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); sc.collection.objects.link(cam)
    cam.location = (4.2, -1.0, 1.4); cam.rotation_euler = (math.radians(86), 0, math.radians(78)); sc.camera = cam
    sun = bpy.data.objects.new("KEY", bpy.data.lights.new("KEY", "SUN")); sc.collection.objects.link(sun)
    sun.data.color = (1.0, 0.8, 0.52); sun.rotation_euler = (math.radians(55), 0, math.radians(40))
    sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.render.filepath = RENDER
    bpy.ops.render.render(animation=True)
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=SAVE)
