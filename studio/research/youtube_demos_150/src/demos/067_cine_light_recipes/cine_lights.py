"""Study 067 demo: light a CG shot the way a cinematographer lights a set, with three named recipes.

The video's main claim: images look cinematic because of real-world lighting knowledge, and in Blender the big
sources that cost a fortune on set are free. This script adds one recipe at a time to a COPY of the hermitage set,
aims it at a subject point, renders the given camera, and removes nothing from the file (it never saves).

  blender -b C:\\Users\\dharm\\MahabharatBuild\\world\\hermitage\\hermitage_set.blend -P cine_lights.py -- ^
      --camera CAM_S02_vyasa_cu --target -1.42,0.08,0.36 --recipes book,rim_haze,practical ^
      --out C:\\Users\\dharm\\MahabharatBuild\\youtube-study\\demos\\067_cine_light_recipes\\out

Recipes (all in our palette: gold key, blue shadow):
  book       big soft gold source bounced from camera-left-high (1.8 m area light, like a bounce into a 4x4 frame)
             + a black "negative fill" card on the right to deepen the shadow side.
  rim_haze   hard gold backlight behind the subject + thin volumetric haze so the light has shape, low blue fill.
  practical  the scene's own diya (0.48,-0.68) as the key: small warm point light, plus a soft blue sky fill from the
             river side (+Y), as if moonlight came through the trees.
Options: --solo (hide the set's own lights), --diya x,y,z  --samples 64  --size 960x540.  Writes <recipe>.png and recipes.md into --out.
"""
import argparse
import math
import pathlib
import sys

import bpy
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--camera", required=True)
ap.add_argument("--target", default="-1.42,0.08,0.36")
ap.add_argument("--diya", default="0.48,-0.68,0.10")
ap.add_argument("--recipes", default="book,rim_haze,practical")
ap.add_argument("--out", required=True)
ap.add_argument("--samples", type=int, default=64)
ap.add_argument("--size", default="960x540")
ap.add_argument("--solo", action="store_true", help="switch off the set's own lights so only the recipe shows")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

vec = lambda s: Vector(float(v) for v in s.split(","))
scene = bpy.context.scene
cam = bpy.data.objects[a.camera]
target = vec(a.target)
diya = vec(a.diya)
out = pathlib.Path(a.out)
out.mkdir(parents=True, exist_ok=True)

GOLD = (1.0, 0.72, 0.38)
BLUE = (0.42, 0.58, 1.0)

for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        continue
w, h = (int(v) for v in a.size.split("x"))
scene.render.resolution_x, scene.render.resolution_y = w, h
scene.camera = cam
if hasattr(scene, "eevee"):
    scene.eevee.taa_render_samples = a.samples
    if hasattr(scene.eevee, "use_volumetric_shadows"):
        scene.eevee.use_volumetric_shadows = True

# camera frame: right and forward vectors on the ground plane, used to place lights "camera-left", "behind" etc.
fwd = (target - cam.location)
fwd.z = 0
fwd.normalize()
right = Vector((fwd.y, -fwd.x, 0))


def aim(ob, at):
    ob.rotation_euler = (at - ob.location).to_track_quat("-Z", "Y").to_euler()


def area(coll, name, loc, size, energy, colour, at):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape, ld.size, ld.energy, ld.color = "SQUARE", size, energy, colour
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    coll.objects.link(ob)
    aim(ob, at)
    return ob


def point(coll, name, loc, radius, energy, colour):
    ld = bpy.data.lights.new(name, "POINT")
    ld.shadow_soft_size, ld.energy, ld.color = radius, energy, colour
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    coll.objects.link(ob)
    return ob


def card(coll, name, loc, size, at):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc)
    ob = bpy.context.active_object
    for c in ob.users_collection:
        c.objects.unlink(ob)
    coll.objects.link(ob)
    ob.name = name
    aim(ob, at)
    mat = bpy.data.materials.new(name + "_black")
    mat.diffuse_color = (0, 0, 0, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
        bsdf.inputs["Roughness"].default_value = 1.0
    ob.data.materials.append(mat)
    ob.visible_camera = False          # blocks light, never seen
    return ob


def haze(coll, density):
    bpy.ops.mesh.primitive_cube_add(size=1, location=target + Vector((0, 0, 1.0)))
    ob = bpy.context.active_object
    for c in ob.users_collection:
        c.objects.unlink(ob)
    coll.objects.link(ob)
    ob.name = "CINE_haze"
    ob.scale = (8, 8, 3)
    mat = bpy.data.materials.new("CINE_haze")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = (*BLUE, 1)
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(vol.outputs[0], outn.inputs["Volume"])
    ob.data.materials.append(mat)


def recipe_book(coll):
    key_loc = target - right * 1.6 - fwd * 0.6 + Vector((0, 0, 1.4))
    area(coll, "CINE_book_key", key_loc, 1.8, 400, GOLD, target)
    card(coll, "CINE_negative_fill", target + right * 0.9 + Vector((0, 0, 0.4)), 1.2, target)
    return "1.8 m gold area light camera-left-high, 400 W; black 1.2 m card camera-right (negative fill)"


def recipe_rim_haze(coll):
    rim_loc = target + fwd * 2.2 + right * 0.6 + Vector((0, 0, 1.6))
    area(coll, "CINE_rim", rim_loc, 0.3, 600, GOLD, target)
    area(coll, "CINE_low_fill", cam.location + Vector((0, 0, -0.2)), 1.0, 25, BLUE, target)
    haze(coll, 0.02)
    return "0.3 m hard gold backlight behind-right, 600 W; 1 m blue fill at camera, 25 W; haze density 0.02"


def recipe_practical(coll):
    point(coll, "CINE_diya", diya + Vector((0, 0, 0.06)), 0.02, 15, (1.0, 0.6, 0.25))
    area(coll, "CINE_sky_fill", target + Vector((0, 4.0, 2.5)), 3.0, 120, BLUE, target)
    return "diya point light 15 W r=2 cm at the lamp; 3 m blue area fill from the river side, 120 W"


if a.solo:
    for ob in scene.objects:
        if ob.type == "LIGHT":
            ob.hide_render = True

RECIPES = {"book": recipe_book, "rim_haze": recipe_rim_haze, "practical": recipe_practical}
notes = [f"# Cine light recipes on {a.camera} (target {tuple(round(v, 2) for v in target)})", ""]
for name in a.recipes.split(","):
    coll = bpy.data.collections.new("CINE_" + name)
    scene.collection.children.link(coll)
    desc = RECIPES[name](coll)
    scene.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    notes.append(f"- **{name}**: {desc} -> {name}.png")
    coll.hide_render = True            # next recipe renders without this one
(out / "recipes.md").write_text("\n".join(notes) + "\n", encoding="utf-8")
print("\n".join(notes))
