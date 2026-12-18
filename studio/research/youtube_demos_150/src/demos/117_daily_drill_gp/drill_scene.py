"""Daily animation drill scene for Grease Pencil (study 117, '100 days of animation').

Builds one practice .blend per drill: a locked GUIDE layer (timing ladder or pose silhouette), an empty ROUGH
layer and an empty CLEAN layer, onion skin on, 24 fps with keys expected on twos. Drills are the S1E01 beats we
must animate by hand: see drills.md.

Run (Blender 5.x, headless):
  blender -b -P drill_scene.py -- --drill d01_ghee_drop --out C:\\Users\\dharm\\MahabharatBuild\\drills\\d01.blend
Not run here (no Blender in this container). Uses the Grease Pencil v3 API (Blender 4.3+).
"""
import bpy, sys, math, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--drill", default="d01_ghee_drop")
ap.add_argument("--out", default="//drill.blend")
a = ap.parse_args(argv)

# drill id: (frames, guide kind, note)
DRILLS = {
    "d01_ghee_drop":     (24, "ladder", "ghee drop falls into the homa fire (S01): slow-in at top, spacing opens, splash on ones"),
    "d02_stylus_line":   (24, "ladder", "Ganesha's stylus runs a palm-leaf line (S08): even spacing, one hitch per syllable"),
    "d03_tusk_snap":     (12, "ladder", "tusk snap (S09): 4-frame anticipation hold, snap on ones, 2-frame flash"),
    "d04_uttariya_lag":  (24, "pose",   "Vyasa rises (S03): uttariya cloth trails the shoulder by 2-4 frames"),
    "d05_flame_cycle":   (16, "pose",   "homa flame cycle on twos (S11/S12): 8 drawings, loop, no symmetry"),
}
FRAMES, GUIDE, NOTE = DRILLS[a.drill]

sc = bpy.context.scene
sc.render.fps, sc.frame_start, sc.frame_end = 24, 1, FRAMES

def gp_mat(name, rgba):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    bpy.data.materials.create_gpencil_data(m)
    m.grease_pencil.color = rgba
    return m

data = bpy.data.grease_pencils.new("DRILL_" + a.drill)
ob = bpy.data.objects.new("DRILL_" + a.drill, data)
sc.collection.objects.link(ob)
ob.rotation_euler = (math.radians(90), 0, 0)          # draw plane faces the front camera
for m in (gp_mat("guide_red", (0.9, 0.35, 0.3, 0.6)), gp_mat("rough_blue", (0.2, 0.5, 0.95, 1)),
          gp_mat("clean_ink", (0.05, 0.04, 0.03, 1))):
    data.materials.append(m)

guide = data.layers.new("GUIDE"); rough = data.layers.new("ROUGH"); clean = data.layers.new("CLEAN")
drawing = guide.frames.new(1).drawing

def line(pts, r=0.01):
    drawing.add_strokes([len(pts)])
    s = drawing.strokes[-1]
    for p, (x, z) in zip(s.points, pts):
        p.position = (x, z, 0.0); p.radius = r
    s.material_index = 0

if GUIDE == "ladder":
    # Timing ladder: a vertical rule with ticks on twos, spacing easing out (slow-in at top, fast at bottom)
    line([(-1.6, 1.0), (-1.6, -1.0)])
    n = FRAMES // 2
    for i in range(n + 1):
        t = (i / n) ** 2                                   # ease-in: gaps grow toward the bottom
        z = 1.0 - 2.0 * t
        line([(-1.7, z), (-1.5, z)])
else:
    # Pose box: ground line and a seated-figure height bracket (Vyasa on his mat is about 1 unit tall)
    line([(-1.8, -0.9), (1.8, -0.9)])
    line([(-0.3, -0.9), (-0.3, 0.2)]); line([(0.3, -0.9), (0.3, 0.2)])
guide.lock = True
for lay in (rough, clean):
    lay.frames.new(1)                                      # empty key so drawing starts on frame 1

# Onion skin and a front camera
try:
    data.onion_mode = "RELATIVE"; data.ghost_before_range = 2; data.ghost_after_range = 2
except AttributeError:
    pass
cam = bpy.data.objects.new("DRILL_CAM", bpy.data.cameras.new("DRILL_CAM"))
sc.collection.objects.link(cam); cam.location = (0, -6, 0); cam.rotation_euler = (math.radians(90), 0, 0)
sc.camera = cam
sc["drill_note"] = NOTE
print(f"[drill] {a.drill}: {FRAMES} frames, guide={GUIDE}. {NOTE}")
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(a.out))
