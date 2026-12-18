"""Clay base pass: render any of our layout shots as a white, low-detail 'motion base' (study 118, Atomic Gains).

The video keeps a library of plain white 3D-render animations (product spins, fights, drives) and restyles them
later. We do not restyle with AI video, but the same white base is what Krita paintovers (pipeline step 3) and
the colour script want: form, motion and camera without texture noise. This script makes that pass from any
.blend that already has a camera and animation.

Run (Blender 5.x, headless), for example on the S1E01 layout or the Kurukshetra set:
  blender -b C:\\Users\\dharm\\MahabharatBuild\\hermitage\\hermitage_set.blend -P clay_base_pass.py -- --name S06 --camera CAM_S06_ganesha_arrives --frames 1-144
Output: <blend folder>\\clay_library\\<name>\\clay_####.png at 480x270, plus a clay_<name>.json card.
"""
import bpy, sys, os, json, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
ap.add_argument("--camera", default="")
ap.add_argument("--frames", default="")
ap.add_argument("--res", default="480x270")
a = ap.parse_args(argv)

sc = bpy.context.scene
if a.camera:
    sc.camera = bpy.data.objects[a.camera]
if a.frames:
    f0, f1 = (int(x) for x in a.frames.split("-")); sc.frame_start, sc.frame_end = f0, f1

# 1. One white matte material overrides everything (the 'very little detail, flat white' rule from the prompt).
clay = bpy.data.materials.get("CLAY_WHITE") or bpy.data.materials.new("CLAY_WHITE")
clay.use_nodes = True
bsdf = clay.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.82, 0.80, 0.77, 1)
bsdf.inputs["Roughness"].default_value = 0.65
sc.view_layers[0].material_override = clay

# 2. Neutral grey world, one soft key from our gold-key direction so form still reads in the house light angle.
world = sc.world or bpy.data.worlds.new("CLAY_WORLD"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.43, 0.45, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8

# 3. Hide FX/emissive helpers that would flash white anyway (names starting with FX_ or GP_).
for ob in bpy.data.objects:
    if ob.name.startswith(("FX_", "GP_")):
        ob.hide_render = True

# 4. Cheap draft settings.
w, h = (int(x) for x in a.res.split("x"))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
try: sc.eevee.taa_render_samples = 8
except AttributeError: pass

out = os.path.join(os.path.dirname(bpy.data.filepath) or os.getcwd(), "clay_library", a.name)
os.makedirs(out, exist_ok=True)
sc.render.filepath = os.path.join(out, "clay_")
sc.render.image_settings.file_format = "PNG"
card = {"name": a.name, "source": bpy.data.filepath, "camera": sc.camera.name if sc.camera else None,
        "frames": [sc.frame_start, sc.frame_end], "fps": sc.render.fps, "use": "paintover / colour script / motion reuse"}
json.dump(card, open(os.path.join(out, f"clay_{a.name}.json"), "w"), indent=2)
print("[clay] rendering", card)
bpy.ops.render.render(animation=True)
