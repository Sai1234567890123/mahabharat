"""Insert a figure into the hermitage plate with separate subject / shadow / plate passes (study 030).
Blender 5.x, headless (Cycles CPU for the shadow catcher, small samples):
  blender -b world/hermitage/hermitage_set.blend -P insert_passes.py -- --char GANESHA --cam CAM_S06_ganesha_arrives [--frame 1] [--out //insert/S06_]
--char is a collection or object name; if missing, a 1.2 m stand-in (box mannequin proportions) is placed at Ganesha's mat.
Writes S06_plate.png, S06_subject.png (RGBA, set as holdout so roots/altar still occlude), S06_shadow.png (shadow
catcher only), S06_comp.png (plate x shadow, subject alpha-over, light colour match). Does not save the .blend.
Not run in the study container (no Blender there)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--char", default="GANESHA")
ap.add_argument("--cam", default="CAM_S06_ganesha_arrives")
ap.add_argument("--frame", type=int, default=1)
ap.add_argument("--out", default="//insert/S06_")
ap.add_argument("--samples", type=int, default=32)
a = ap.parse_args(argv)
sc = bpy.context.scene
sc.camera = bpy.data.objects[a.cam]
sc.frame_set(a.frame)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 540, 100
out = bpy.path.abspath(a.out); os.makedirs(os.path.dirname(out), exist_ok=True)

# ---- subject objects -------------------------------------------------------------------
if a.char in bpy.data.collections:
    subj = [o for o in bpy.data.collections[a.char].all_objects]
elif a.char in bpy.data.objects:
    subj = [bpy.data.objects[a.char]]
else:   # stand-in: seated figure on Ganesha's mat (+1.45, 0.08, 0.03), sc01/set_cameras.md
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.45, 0.08, 0.63))
    body = bpy.context.active_object; body.name = "STANDIN_body"; body.scale = (0.7, 0.55, 1.2)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(1.45, 0.08, 1.45))
    head = bpy.context.active_object; head.name = "STANDIN_head"
    subj = [body, head]
    print("[030] no --char found, using stand-in")
subj_names = {o.name for o in subj}
setobjs = [o for o in sc.objects if o.type in {"MESH", "CURVE", "SURFACE", "META"} and o.name not in subj_names]

def vis(o, cam=True, shadow=True, holdout=False, catcher=False):
    o.visible_camera = cam
    o.visible_shadow = shadow
    o.is_holdout = holdout
    o.is_shadow_catcher = catcher

def render(path, engine, transparent):
    sc.render.engine = engine
    sc.render.film_transparent = transparent
    if engine == "CYCLES":
        sc.cycles.samples = a.samples; sc.cycles.device = "CPU"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

eevee = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"

# 1 plate: set only (subject hidden)
for o in subj: o.hide_render = True
render(out + "plate.png", eevee, False)

# 2 subject: subject lit by the set's lights, set as holdout so it still occludes the subject
for o in subj: o.hide_render = False; vis(o)
for o in setobjs: vis(o, holdout=True)
render(out + "subject.png", eevee, True)

# 3 shadow: Cycles shadow catcher on the set, subject casts shadow but is invisible to camera
for o in setobjs: vis(o, holdout=False, catcher=True)
for o in subj: vis(o, cam=False, shadow=True)
render(out + "shadow.png", "CYCLES", True)

# restore flags
for o in setobjs: vis(o)
for o in subj: vis(o)

# 4 comp in Python (no compositor version issues): plate * (1 - shadow alpha * 0.85), then alpha-over subject
def load(p):
    im = bpy.data.images.load(p); px = list(im.pixels); w, h = im.size; bpy.data.images.remove(im); return px, w, h
P, w, h = load(out + "plate.png"); S, _, _ = load(out + "subject.png"); D, _, _ = load(out + "shadow.png")
# colour match: scale subject so its mean matches 60 % of the plate's mean in each channel near the subject
n = w * h
pm = [sum(P[i * 4 + c] for i in range(0, n, 7)) / (n / 7) for c in range(3)]
sa = [i for i in range(0, n, 7) if S[i * 4 + 3] > 0.5]
sm = [sum(S[i * 4 + c] for i in sa) / max(len(sa), 1) for c in range(3)]
gain = [max(0.7, min(1.3, (pm[c] / max(sm[c], 1e-4)) ** 0.25)) for c in range(3)]   # gentle, never more than +-30 %
C = [0.0] * (n * 4)
for i in range(n):
    k = i * 4
    sh = 1.0 - 0.85 * D[k + 3]                    # shadow catcher alpha = shadow strength
    al = S[k + 3]
    for c in range(3):
        C[k + c] = P[k + c] * sh * (1 - al) + S[k + c] * gain[c] * al
    C[k + 3] = 1.0
im = bpy.data.images.new("comp", w, h); im.pixels = C
im.filepath_raw = out + "comp.png"; im.file_format = "PNG"; im.save()
print("[030] wrote plate, subject, shadow, comp; colour gain", [round(g, 2) for g in gain])
