"""Grease Pencil sketch layer + remeshed primitive figures + relit thumbnails on a set blockout.
Blender 5.x: blender -b hermitage_set.blend -P gp_sketch_setup.py -- --out <dir> [--thumbs-only]
Not run in the study container (no Blender there). Positions from sc01/set_cameras.md."""
import bpy, sys, os, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//gp_thumbs")
ap.add_argument("--cams", default="CAM_S01_hermitage_dawn,CAM_S06_ganesha_arrives,CAM_S10_the_knots,CAM_S11_the_lamp")
ap.add_argument("--thumbs-only", action="store_true")
a = ap.parse_args(argv)
sc = bpy.context.scene
OUT = bpy.path.abspath(a.out); os.makedirs(OUT, exist_ok=True)

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c]

def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children:
        sc.collection.children.link(c)
    return c

def grease_pencil():
    """GP object with layers and Surface placement (offset 0.02) ready for drawing."""
    if "GP_SKETCH" in bpy.data.objects:
        return
    gp_data = bpy.data.grease_pencils.new("GP_SKETCH")          # Blender 4.3+ / 5.x Grease Pencil v3
    ob = bpy.data.objects.new("GP_SKETCH", gp_data); coll("SKETCH").objects.link(ob)
    for name in ("tone", "ink_set", "ink_figures", "ink_fx"):
        gp_data.layers.new(name)
    for name, hexc, fill in (("ink_umber", "#14110E", False), ("tone_blue", "#3E5A86", True)):
        m = bpy.data.materials.new(name); bpy.data.materials.create_gpencil_data(m)
        m.grease_pencil.color = srgb(hexc) + [1.0]
        m.grease_pencil.show_fill = fill
        if fill:
            m.grease_pencil.fill_color = srgb(hexc) + [0.35]
        gp_data.materials.append(m)
    ts = sc.tool_settings
    ts.gpencil_stroke_placement_view3d = "SURFACE"
    ts.gpencil_surface_offset = 0.02          # the video's tip: strokes sit just above the mesh

def primitive_man(name, base, head_r=0.13, belly=0.0):
    """Seated figure from primitives, joined and voxel-remeshed into one silhouette (no rig)."""
    if name in bpy.data.objects:
        return
    parts = []
    def add(op, **kw):
        op(**kw); parts.append(bpy.context.active_object)
    b = Vector(base)
    add(bpy.ops.mesh.primitive_cylinder_add, radius=0.32, depth=0.16, location=b + Vector((0, 0, 0.08)))       # crossed legs
    add(bpy.ops.mesh.primitive_cylinder_add, radius=0.17 + belly, depth=0.48, location=b + Vector((0, 0, 0.38)))  # torso
    add(bpy.ops.mesh.primitive_uv_sphere_add, radius=head_r, location=b + Vector((0, -0.02, 0.72 + head_r * 0.6)))
    for side in (-1, 1):
        add(bpy.ops.mesh.primitive_cylinder_add, radius=0.045, depth=0.42,
            location=b + Vector((side * 0.2, -0.08, 0.36)), rotation=(math.radians(55), 0, side * math.radians(15)))
    if belly:
        add(bpy.ops.mesh.primitive_uv_sphere_add, radius=0.2 + belly, location=b + Vector((0, -0.08, 0.3)))
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    ob = bpy.context.active_object; ob.name = name
    r = ob.modifiers.new("remesh", "REMESH"); r.mode = "VOXEL"; r.voxel_size = 0.025
    ob.modifiers.new("smooth", "CORRECTIVE_SMOOTH")
    bpy.ops.object.modifier_apply(modifier="remesh")
    for c in ob.users_collection:
        c.objects.unlink(ob)
    coll("SILHOUETTES").objects.link(ob)

def presets():
    """Three relights as functions (they change the sun and world strength only)."""
    sun = bpy.data.objects.get("SKETCH_SUN")
    if not sun:
        sun = bpy.data.objects.new("SKETCH_SUN", bpy.data.lights.new("SKETCH_SUN", "SUN")); coll("SKETCH").objects.link(sun)
    fire = bpy.data.objects.get("SKETCH_FIRE")
    if not fire:
        fire = bpy.data.objects.new("SKETCH_FIRE", bpy.data.lights.new("SKETCH_FIRE", "POINT"))
        fire.location = (0.0, 0.35, 0.45); coll("SKETCH").objects.link(fire)
    world_bg = sc.world.node_tree.nodes.get("Background") if sc.world and sc.world.use_nodes else None
    def set_(sun_e, sun_rot, sun_col, fire_e, world_e):
        sun.data.energy, sun.rotation_euler, sun.data.color = sun_e, sun_rot, srgb(sun_col)
        fire.data.energy, fire.data.color = fire_e, srgb("#FF8A1E")
        if world_bg:
            world_bg.inputs["Strength"].default_value = world_e
    return {
        "dawn_gold": lambda: set_(3.0, (math.radians(80), 0, math.radians(-60)), "#FFC27A", 40, 0.6),
        "noon_flat": lambda: set_(4.0, (math.radians(20), 0, 0), "#FFFFFF", 0, 1.0),
        "night_fire": lambda: set_(0.0, (0, 0, 0), "#FFFFFF", 120, 0.03),
    }

if not a.thumbs_only:
    grease_pencil()
    primitive_man("SIL_vyasa", (-1.45, 0.08, 0.03))
    primitive_man("SIL_ganesha", (1.45, 0.08, 0.03), head_r=0.2, belly=0.08)

for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng; break
    except TypeError:
        pass
sc.render.resolution_x, sc.render.resolution_y = 480, 270
for preset, apply in presets().items():
    apply()
    for cname in a.cams.split(","):
        cam = bpy.data.objects.get(cname)
        if not cam:
            print("missing camera", cname); continue
        sc.camera = cam
        sc.render.filepath = os.path.join(OUT, f"{cname.split('_')[1]}_{preset}.png")
        bpy.ops.render.render(write_still=True)
base = os.path.basename(bpy.data.filepath or "set.blend").replace(".blend", "")
if not base.endswith("_gp_sketch"):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, base + "_gp_sketch.blend"), copy=True)
