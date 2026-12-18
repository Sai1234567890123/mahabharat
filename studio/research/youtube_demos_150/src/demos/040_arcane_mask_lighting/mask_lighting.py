"""Arcane-style "lighting pass + painted masks" relight (study 040, TheBean), in our gold key / blue shadow colours.

Blender 5.x, headless (no compositor API needed: the merge is done in numpy inside Blender):
  blender -b world/hermitage/hermitage_set.blend -P mask_lighting.py -- --camera CAM_S06_ganesha_arrives \
      --subject Ganesha_standin --out C:/tmp/s06_masklight [--masks C:/.../masks]
Renders three passes of the same frame, then merges them:
  tex.png    flat texture pass (Workbench, flat light, texture colour)       = "base colour"
  light.png  pure direct light: white diffuse override, one sun, world 0, 0 bounces (video 3:47-4:12)
  rim.png    same, sun from behind for the rim
  final.png  base where lit, shadow colour where the light pass is dark, + rim colour, with optional painted masks
Masks (optional, painted by sai in Krita at the render size, PNG with alpha): masks/darken_*.png add shadow,
masks/lift_*.png bring the base colour back (video 12:28-13:19). A soft floor gradient is always applied (16:03).
Not run in the study container (no Blender there)."""
import bpy, sys, os, glob, argparse, math
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--camera", default="CAM_S06_ganesha_arrives")
ap.add_argument("--subject", default="", help="object to aim the key/rim suns at (default: camera target)")
ap.add_argument("--out", default="//masklight")
ap.add_argument("--masks", default="")
ap.add_argument("--res", default="960x540")
ap.add_argument("--key-az", type=float, default=-40.0, help="key sun azimuth in degrees from camera (dawn, left)")
ap.add_argument("--key-el", type=float, default=25.0)
ap.add_argument("--edge", type=float, default=0.12, help="softness of the light/shadow edge (0 = hard cel, ours ~0.1-0.2)")
a = ap.parse_args(argv)

BASE_GRADE = np.array([1.00, 0.97, 0.92])             # slight warm lift for lit areas (#FFC27A key feel)
SHADOW = np.array([0.243, 0.353, 0.525])               # bible blue shadow #3E5A86, multiplied into the base
SHADOW_MIX = 0.55                                       # how far the shadow pulls toward that blue
RIM = np.array([1.0, 0.76, 0.48])                       # gold rim #FFC27A
FLOOR_DARK = 0.35                                       # strength of the "ambient from above" floor gradient

sc = bpy.context.scene
cam = bpy.data.objects[a.camera]
sc.camera = cam
w, h = (int(x) for x in a.res.split("x"))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
sc.render.film_transparent = True
out = bpy.path.abspath(a.out)
os.makedirs(out, exist_ok=True)

def render(path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path, check_existing=False)
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]   # top row first
    bpy.data.images.remove(img)
    return px

# ---- pass 1: flat texture (Workbench) ------------------------------------------------------------------------
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light, sh.color_type = "FLAT", "TEXTURE"
sh.show_shadows = sh.show_cavity = False
tex = render(os.path.join(out, "tex.png"))

# ---- pass 2 and 3: pure direct light (Cycles, white diffuse override, no world, no bounces) -------------------
target = bpy.data.objects[a.subject].matrix_world.translation if a.subject else cam.matrix_world @ Vector((0, 0, -4))
for ob in sc.objects:                                    # only our sun lights the light pass
    if ob.type == "LIGHT":
        ob.hide_render = True
white = bpy.data.materials.new("WHITE_DIFFUSE_040")
white.use_nodes = True
white.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.8, 0.8, 0.8, 1)
white.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
vl = sc.view_layers[0]
vl.material_override = white
world_backup = sc.world
sc.world = bpy.data.worlds.new("BLACK_040")             # world strength 0: no sky light
sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising = 32, True
sc.cycles.max_bounces = 0                               # direct light only (video 4:12)

def sun(name, az, el):
    d = bpy.data.lights.new(name, "SUN")
    d.energy, d.angle = 4.0, math.radians(3)
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    fwd = (target - cam.matrix_world.translation).normalized()
    yaw = math.atan2(fwd.y, fwd.x) + math.radians(180 + az)
    src = Vector((math.cos(yaw) * math.cos(math.radians(el)), math.sin(yaw) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    o.rotation_euler = (-src).to_track_quat("-Z", "Y").to_euler()
    return o

k = sun("KEY_040", a.key_az, a.key_el)
light = render(os.path.join(out, "light.png"))
k.hide_render = True
r = sun("RIM_040", a.key_az + 160, 20)
rim = render(os.path.join(out, "rim.png"))
vl.material_override = None
sc.world = world_backup

# ---- merge (the Fusion tree from the video, as arrays) ------------------------------------------------------------
def lum(px):
    return 0.2126 * px[..., 0] + 0.7152 * px[..., 1] + 0.0722 * px[..., 2]

def soft_step(x, edge):
    lo, hi = 0.5 - edge, 0.5 + edge
    t = np.clip((x - lo) / max(hi - lo, 1e-4), 0, 1)
    return t * t * (3 - 2 * t)

L = soft_step(np.clip(lum(light) / max(lum(light).max(), 1e-4), 0, 1), a.edge)
ys = np.linspace(0, 1, h)[:, None]                      # floor gradient: bottom 35% of frame drifts into shadow
L = L * (1 - FLOOR_DARK * np.clip((ys - 0.65) / 0.35, 0, 1))
if a.masks:                                             # painted masks: darken_* pull to shadow, lift_* back to base
    for p in sorted(glob.glob(os.path.join(a.masks, "*.png"))):
        img = bpy.data.images.load(p, check_existing=False)
        m = np.array(img.pixels[:], np.float32).reshape(img.size[1], img.size[0], 4)[::-1][..., 3]
        bpy.data.images.remove(img)
        if m.shape != L.shape:
            print("[040] skip mask with wrong size", p); continue
        L = L * (1 - m) if os.path.basename(p).startswith("darken") else L + (1 - L) * m

base = tex[..., :3] * BASE_GRADE
shadow = base * (1 - SHADOW_MIX + SHADOW_MIX * SHADOW / SHADOW.max())
col = shadow * (1 - L[..., None]) + base * L[..., None]
R = soft_step(np.clip(lum(rim) / max(lum(rim).max(), 1e-4), 0, 1), 0.05)
col = np.clip(col + RIM * R[..., None] * 0.55, 0, 1)    # linear-dodge style rim
final = np.dstack([col, tex[..., 3]])

img = bpy.data.images.new("final_040", w, h, alpha=True)
img.pixels[:] = final[::-1].ravel()
img.filepath_raw, img.file_format = os.path.join(out, "final.png"), "PNG"
img.save()
print("[040] wrote tex/light/rim/final in", out)
