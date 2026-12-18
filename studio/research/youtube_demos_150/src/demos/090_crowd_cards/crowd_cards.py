"""Crowd cards (study 090, FxForge "How I made this viking battle in blender").

Three depth bands, as in the video: hero rigs near camera, low-res instances next, 2D cards behind.
This script does the two card steps in Blender 5.x:

  bake  : render each soldier model (several yaw angles, optional action frames) from an orthographic
          camera with transparent film -> one PNG per card in <out>/cards/
  place : in the shot file, scatter camera-facing image planes in a band between --near and --far metres
          from the shot camera, using the baked PNGs, with size and tint jitter.

  blender -b soldiers.blend -P crowd_cards.py -- bake  --objects krk_kaurava_soldier,krk_pandava_archer --out C:/.../cards
  blender -b shot_A02.blend -P crowd_cards.py -- place --cards C:/.../cards --camera CAM_A02 --near 60 --far 220 --count 600
"""
import argparse
import glob
import math
import os
import random
import sys

import bpy
from mathutils import Vector


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["bake", "place"])
    p.add_argument("--objects", default="", help="bake: comma list of soldier object or collection names")
    p.add_argument("--yaws", default="0,25,-25,160,200", help="bake: yaw angles in degrees per soldier")
    p.add_argument("--frames", default="", help="bake: comma list of action frames (empty = current frame)")
    p.add_argument("--out", default="//crowd_cards", help="bake: output folder")
    p.add_argument("--px", type=int, default=256, help="bake: card height in pixels (cards are far away)")
    p.add_argument("--cards", default="//crowd_cards/cards", help="place: folder of PNG cards")
    p.add_argument("--camera", default="", help="place: shot camera name (default scene camera)")
    p.add_argument("--near", type=float, default=60.0)
    p.add_argument("--far", type=float, default=220.0)
    p.add_argument("--count", type=int, default=400)
    p.add_argument("--height", type=float, default=1.75, help="place: card height in metres")
    p.add_argument("--seed", type=int, default=21)
    return p.parse_args(argv)


# ---------------------------------------------------------------- bake
def bounds(ob):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def bake(a):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    out = bpy.path.abspath(a.out)
    os.makedirs(os.path.join(out, "cards"), exist_ok=True)

    cam_data = bpy.data.cameras.new("CardCam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("CardCam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    # Flat side light so cards sit in any shot: gold key from camera-left, blue sky fill (bible).
    key = bpy.data.objects.new("CardKey", bpy.data.lights.new("CardKey", "SUN"))
    key.data.color, key.data.energy = (1.0, 0.76, 0.48), 3.0
    key.rotation_euler = (math.radians(50), 0, math.radians(-60))
    sc.collection.objects.link(key)

    frames = [int(f) for f in a.frames.split(",") if f] or [sc.frame_current]
    names = [n for n in a.objects.split(",") if n]
    for name in names:
        obs = list(bpy.data.collections[name].all_objects) if name in bpy.data.collections else [bpy.data.objects[name]]
        root = obs[0]
        for ob in bpy.data.objects:  # render only this soldier
            if ob.type in {"MESH", "CURVE", "ARMATURE"}:
                ob.hide_render = ob not in obs and ob.parent not in obs
        base_yaw = root.rotation_euler.z
        for yaw in (float(y) for y in a.yaws.split(",")):
            root.rotation_euler.z = base_yaw + math.radians(yaw)
            for f in frames:
                sc.frame_set(f)
                lo, hi = bounds(root)
                for ob in obs[1:]:
                    l2, h2 = bounds(ob)
                    lo = Vector(map(min, lo, l2)); hi = Vector(map(max, hi, h2))
                size = hi - lo
                cam_data.ortho_scale = max(size.x, size.z) * 1.1
                sc.render.resolution_y = a.px
                sc.render.resolution_x = max(16, int(a.px * size.x / max(size.z, 1e-3)))
                mid = (lo + hi) / 2
                cam.location = (mid.x, lo.y - 20, mid.z)  # side-on, looking +Y
                cam.rotation_euler = (math.radians(90), 0, 0)
                sc.render.filepath = os.path.join(out, "cards", f"{name}_y{int(yaw):+04d}_f{f:04d}.png")
                bpy.ops.render.render(write_still=True)
        root.rotation_euler.z = base_yaw
    print("cards written to", os.path.join(out, "cards"))


# ---------------------------------------------------------------- place
def card_material(path):
    img = bpy.data.images.load(path, check_existing=True)
    mat = bpy.data.materials.new("CARD_" + os.path.basename(path))
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "DITHERED"  # EEVEE Next: cheap, sorts fine
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
    hsv = nt.nodes.new("ShaderNodeHueSaturation")  # per-card tint jitter via object random
    info = nt.nodes.new("ShaderNodeObjectInfo")
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["To Min"].default_value, rng.inputs["To Max"].default_value = 0.8, 1.1
    nt.links.new(info.outputs["Random"], rng.inputs["Value"])
    nt.links.new(rng.outputs["Result"], hsv.inputs["Value"])
    nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 0.9
    return mat, img.size[0] / max(img.size[1], 1)


def place(a):
    sc = bpy.context.scene
    cam = bpy.data.objects[a.camera] if a.camera else sc.camera
    files = sorted(glob.glob(os.path.join(bpy.path.abspath(a.cards), "*.png")))
    if not files:
        raise SystemExit("no PNG cards in " + a.cards)
    mats = [card_material(f) for f in files]
    col = bpy.data.collections.new("CrowdCards")
    sc.collection.children.link(col)
    rnd = random.Random(a.seed)
    fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    fwd.z = 0; fwd.normalize()
    side = Vector((-fwd.y, fwd.x, 0))
    half_fov = cam.data.angle_x / 2
    for i in range(a.count):
        d = rnd.uniform(a.near, a.far)
        x = rnd.uniform(-1, 1) * d * math.tan(half_fov) * 1.1  # only inside the frustum (dress what the lens sees)
        pos = cam.matrix_world.translation + fwd * d + side * x
        mat, aspect = rnd.choice(mats)
        h = a.height * rnd.uniform(0.93, 1.07)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(pos.x, pos.y, 0))
        ob = bpy.context.active_object
        ob.name = f"card_{i:04d}"
        ob.scale = (h * aspect, h, 1)
        ob.rotation_euler = (math.radians(90), 0, 0)
        ob.data.materials.append(mat)
        bpy.ops.object.transform_apply(rotation=True, scale=True)
        ob.location.z = h / 2  # TODO on sai's PC: snap to terrain_heights.json for Kurukshetra
        con = ob.constraints.new("LOCKED_TRACK")  # turn to face the camera, stay upright
        con.target, con.track_axis, con.lock_axis = cam, "TRACK_NEGATIVE_Y", "LOCK_Z"
        for c in ob.users_collection:
            c.objects.unlink(ob)
        col.objects.link(ob)
    print(f"placed {a.count} cards between {a.near} and {a.far} m")
    if bpy.data.filepath:
        bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath.replace(".blend", "_cards.blend"), copy=True)


a = parse()
bake(a) if a.mode == "bake" else place(a)
