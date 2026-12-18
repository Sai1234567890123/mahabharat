"""Grade the hermitage set per colour-script beat, add a gradient fog card, render colour + greyscale beat sheet.
Blender 5.x: blender -b hermitage_set.blend -P beat_grade.py -- --out <dir> [--fog 0.35] [--engine BLENDER_EEVEE_NEXT]
Light multipliers from studio/episodes/s1e01_the_scribe/sc01/colour_script.md (v1, 2026-12-11).
Not run in the study container (no Blender here)."""
import bpy, sys, os, argparse
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//beat_grade")
ap.add_argument("--fog", type=float, default=0.35)
ap.add_argument("--engine", default="")
a = ap.parse_args(argv)
out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)
sc = bpy.context.scene

LIGHTS = ("Sun_DawnGoldRim", "Fill_BlueDawnSky", "Key_HomaFire", "Key_DiyaFlame")
# beat, camera, (sun, sky fill, homa, diya) multipliers; beat 6 uses its end values
BEATS = [("1 blue dawn", "CAM_S01", (0.4, 1.0, 0.6, 0.2)),
         ("2 gold visitation", "CAM_S03", (0.3, 0.6, 0.4, 0.2)),
         ("4 Ganesha arrives", "CAM_S06", (0.5, 0.7, 1.4, 0.4)),
         ("5 the work", "CAM_S08", (0.5, 0.6, 1.4, 0.8)),
         ("5 the work (wide)", "CAM_S10", (0.5, 0.6, 1.4, 0.8)),
         ("6 the lamp", "CAM_S12", (0.0, 0.1, 0.3, 2.5))]
base = {n: bpy.data.objects[n].data.energy for n in LIGHTS if n in bpy.data.objects}
missing = [n for n in LIGHTS if n not in base]
if missing: print("beat_grade: lights not found, skipped:", missing)

# fog card: big plane behind the set, facing the default camera axis, gradient alpha (thicker low, thinner high)
if a.fog > 0:
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 18, 6), rotation=(1.5708, 0, 0))
    fog = bpy.context.active_object; fog.name = "FOG_card"
    m = bpy.data.materials.new("FOG_gradient"); m.use_nodes = True
    if hasattr(m, "surface_render_method"): m.surface_render_method = "BLENDED"
    nt = m.node_tree; N, L = nt.nodes, nt.links
    for n in list(N): N.remove(n)
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = N.new("ShaderNodeValToRGB")                  # Y of the card: 0 bottom .. 1 top
    ramp.color_ramp.elements[0].color = (a.fog, a.fog, a.fog, 1)
    ramp.color_ramp.elements[1].position = 0.6; ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    L.new(sep.outputs["Y"], ramp.inputs["Fac"])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.498, 0.576, 0.722, 1)   # #7F93B8
    tr = N.new("ShaderNodeBsdfTransparent"); mix = N.new("ShaderNodeMixShader")
    L.new(ramp.outputs["Color"], mix.inputs["Fac"]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    o = N.new("ShaderNodeOutputMaterial"); L.new(mix.outputs[0], o.inputs["Surface"])
    fog.data.materials.append(m)

eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = a.engine or ("BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE")
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 268, 100
sc.render.image_settings.file_format = "PNG"

tiles = []
for label, cam_name, mult in BEATS:
    cam = bpy.data.objects.get(cam_name)
    if not cam: print("beat_grade: no camera", cam_name); continue
    sc.camera = cam
    if a.fog > 0:   # keep the fog card behind the subject, square to this camera
        fog.rotation_euler = cam.rotation_euler
    for n, k in zip(LIGHTS, mult):
        if n in base: bpy.data.objects[n].data.energy = base[n] * k
    path = os.path.join(out, f"{cam_name}_colour.png")
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    px = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
    lum = px[..., 0] * 0.2126 + px[..., 1] * 0.7152 + px[..., 2] * 0.0722
    grey = np.dstack([lum, lum, lum, np.ones_like(lum)])
    tiles.append((px, grey)); bpy.data.images.remove(img)
    print(f"beat_grade: {label}: mean value {lum.mean():.2f}, brightest 5% at {np.percentile(lum, 95):.2f}")

for n in base: bpy.data.objects[n].data.energy = base[n]   # restore (file is not saved anyway)
if tiles:
    top = np.concatenate([t[0] for t in tiles], axis=1); bot = np.concatenate([t[1] for t in tiles], axis=1)
    sheet = np.concatenate([bot, top], axis=0)              # Blender pixel rows go bottom-up: colour ends on top
    h, w = sheet.shape[:2]
    im = bpy.data.images.new("beat_sheet", w, h); im.pixels = sheet.ravel().tolist()
    im.filepath_raw = os.path.join(out, "beat_sheet.png"); im.file_format = "PNG"; im.save()
    print("beat_grade: wrote", im.filepath_raw)
