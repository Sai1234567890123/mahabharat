"""S08 insert camera rig + gobo light (study 023). Adds objects, saves nothing."""
import bpy
from math import radians
from mathutils import Vector

FPS, FRAMES = 24, 120
BOARD = Vector((0.98, -0.22, 0.055))      # aim point from set_cameras.md
CAM_POS = Vector((0.66, -0.72, 0.42))     # as-built CAM_S08 position
LINE_DIR = Vector((1, 0, 0))              # guess: writing runs along +X
LINE_LEN = 0.22                           # metres tracked over the shot
WORDS = 3                                 # holds along the line
LENS, FSTOP = 85, 2.8
GOLD = (0.86, 0.62, 0.25)

sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FRAMES
col = bpy.data.collections.get("RIG_S08") or bpy.data.collections.new("RIG_S08")
if col.name not in sc.collection.children:
    sc.collection.children.link(col)


def empty(name, loc, size=0.03, kind="PLAIN_AXES"):
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
    ob.empty_display_type, ob.empty_display_size = kind, size
    ob.location = loc
    if ob.name not in col.objects:
        col.objects.link(ob)
    return ob


ctrl = empty("RIG_S08_CTRL", BOARD, 0.05, "CUBE")
focus = empty("RIG_S08_FOCUS", BOARD, 0.02, "SPHERE")

cd = bpy.data.cameras.get("CAM_S08_rig") or bpy.data.cameras.new("CAM_S08_rig")
cd.lens = LENS
cd.dof.use_dof = True
cd.dof.focus_object = focus
cd.dof.aperture_fstop = FSTOP
cam = bpy.data.objects.get("CAM_S08_rig") or bpy.data.objects.new("CAM_S08_rig", cd)
if cam.name not in col.objects:
    col.objects.link(cam)
cam.parent = ctrl
cam.location = CAM_POS - BOARD                   # local offset from control
cam.rotation_euler = (BOARD - CAM_POS).to_track_quat("-Z", "Y").to_euler()


def key(ob, f, loc):
    ob.location = loc
    ob.keyframe_insert("location", frame=f)


# hold-then-ease hops: each word gets a hold, then a short move (his "key, step back, key" trick)
step = LINE_LEN / WORDS
seg = FRAMES // WORDS
for i in range(WORDS + 1):
    f = 1 + i * seg if i < WORDS else FRAMES
    p = BOARD + LINE_DIR * (step * i)
    key(ctrl, f, p)
    key(focus, f, p + Vector((0, 0, 0.01)))
    if 0 < i:
        hold = max(1, f - seg // 3)            # arrive early, sit on the word
        key(ctrl, hold, p)
        key(focus, hold, p + Vector((0, 0, 0.01)))
for ob in (ctrl, focus):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.easing = "AUTO"

# gobo light: area light with a wave texture, low spread
ld = bpy.data.lights.get("LGT_S08_gobo") or bpy.data.lights.new("LGT_S08_gobo", "AREA")
ld.color, ld.energy, ld.size = GOLD, 40.0, 0.6
ld.spread = radians(30)
ld.use_nodes = True
nt = ld.node_tree
for n in [n for n in nt.nodes if n.type == "TEX_WAVE"]:
    nt.nodes.remove(n)
wave = nt.nodes.new("ShaderNodeTexWave")
wave.inputs["Scale"].default_value = 3.0
wave.inputs["Distortion"].default_value = 6.0
emit = next(n for n in nt.nodes if n.type == "EMISSION")
nt.links.new(wave.outputs["Color"], emit.inputs["Color"])
lgt = bpy.data.objects.get("LGT_S08_gobo") or bpy.data.objects.new("LGT_S08_gobo", ld)
if lgt.name not in col.objects:
    col.objects.link(lgt)
lgt.location = BOARD + Vector((-0.4, 0.5, 1.2))
lgt.rotation_euler = (BOARD - lgt.location).to_track_quat("-Z", "Y").to_euler()
lgt.keyframe_insert("rotation_euler", frame=1)
lgt.rotation_euler.z += radians(8)                 # streaks drift slowly over the shot
lgt.keyframe_insert("rotation_euler", frame=FRAMES)

sc.camera = cam
print("[023] RIG_S08 built: CTRL, FOCUS, CAM_S08_rig, LGT_S08_gobo;", FRAMES, "frames")
