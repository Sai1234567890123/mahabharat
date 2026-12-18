"""Sculpt-ready part file for a mythic creature, after study 122 (David P, Leviathan sculpt timelapse).

His habits visible in the timelapse: one silhouette blob first; separate objects per part (body, eyes, teeth,
tongue) so each gets its own resolution; multires on the body; hard accents as low-poly meshes, not sculpt;
scale pattern stamped with an image brush. Target: @karkotaka, the Naga prince (S4E12 sc10; no model yet),
but the same file layout works for any creature or a hero head repair.

Run (Blender 5.x):  blender -b -P sculpt_parts_setup.py -- --out C:\\Users\\dharm\\MahabharatBuild\\cast\\karkotaka\\karkotaka_sculpt_v1.blend
"""
import bpy, sys, math, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", default="//karkotaka_sculpt_v1.blend")
a = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
col = bpy.data.collections.new("SCULPT"); bpy.context.scene.collection.children.link(col)

def link(ob):
    for c in ob.users_collection: c.objects.unlink(ob)
    col.objects.link(ob); return ob

# 1. Body: a curved tube (coil + raised hood neck) as one silhouette mesh, then remesh to an even base.
curve = bpy.data.curves.new("KK_body_path", "CURVE"); curve.dimensions = "3D"
spl = curve.splines.new("BEZIER"); pts = [(0, 0, 0.2), (0.9, 0.3, 0.2), (0.6, -0.8, 0.25), (-0.5, -0.5, 0.3),
                                          (-0.4, 0.4, 0.6), (0.0, 0.5, 1.3), (0.1, 0.35, 1.8)]
spl.bezier_points.add(len(pts) - 1)
for bp, p in zip(spl.bezier_points, pts):
    bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
curve.bevel_depth, curve.bevel_resolution, curve.resolution_u = 0.16, 6, 24
path = link(bpy.data.objects.new("KK_body_path", curve))
bpy.context.view_layer.objects.active = path; path.select_set(True)
bpy.ops.object.convert(target="MESH")
body = bpy.context.object; body.name = "KK_body"
rm = body.modifiers.new("remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = 0.02
bpy.ops.object.modifier_apply(modifier="remesh")
mr = body.modifiers.new("multires", "MULTIRES")   # subdivide in the UI when sculpting: 4 levels is his level
body.data["note"] = "sculpt silhouette first, then hood flare, then scales with an image brush"

# 2. Separate parts, each its own object (eyes, fangs, tongue), parented to the body.
def part(name, op, loc, **kw):
    op(location=loc, **kw); ob = bpy.context.object; ob.name = name; link(ob); ob.parent = body; return ob
for side in (-1, 1):
    part(f"KK_eye_{'L' if side < 0 else 'R'}", bpy.ops.mesh.primitive_uv_sphere_add, (0.1 + side * 0.08, 0.22, 1.82), radius=0.03)
    part(f"KK_fang_{'L' if side < 0 else 'R'}", bpy.ops.mesh.primitive_cone_add, (0.1 + side * 0.05, 0.25, 1.72),
         radius1=0.012, depth=0.08, rotation=(math.pi, 0, 0))
part("KK_tongue", bpy.ops.mesh.primitive_cylinder_add, (0.1, 0.3, 1.74), radius=0.008, depth=0.12, rotation=(math.radians(80), 0, 0))

# 3. Hard accents as low-poly meshes along the hood (his crystal plates), mirrored on X.
hood = []
for i, z in enumerate((1.45, 1.55, 1.65, 1.75)):
    hood.append(part(f"KK_hood_plate_{i}", bpy.ops.mesh.primitive_ico_sphere_add, (0.28, 0.32, z), subdivisions=1, radius=0.05))
for h in hood:
    m = h.modifiers.new("mirror", "MIRROR"); m.mirror_object = body; m.use_axis[0] = True

# 4. Scale brush: an image-texture brush ready for a scale alpha (add your CC0 or self-made alpha image).
tex = bpy.data.textures.new("KK_scale_alpha", "IMAGE")
print("[sculpt] parts:", [o.name for o in col.objects], "| set KK_scale_alpha.image to a scale alpha before sculpting")
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(a.out))
