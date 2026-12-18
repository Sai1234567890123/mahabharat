# Blender 5.3: render front / left / back orthographic-ish views of a character FBX on charcoal grey (EEVEE-free, Workbench textured).
# blender -b --factory-startup --python render_views_fbx.py -- <fbx> <out_prefix>
import bpy, sys, math, mathutils
argv = sys.argv[sys.argv.index("--") + 1:]
fbx, out = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
mn = mathutils.Vector((1e9,) * 3); mx = -mn
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ mathutils.Vector(c); mn = mathutils.Vector(map(min, mn, w)); mx = mathutils.Vector(map(max, mx, w))
ctr = (mn + mx) / 2; h = (mx - mn).z
sc = bpy.context.scene
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = h * 1.12
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "TEXTURE"; sh.show_specular_highlight = True
sh.background_type = "VIEWPORT"; sh.background_color = (0.035, 0.037, 0.042)
sc.render.resolution_x, sc.render.resolution_y = 900, 1200
# the Tripo export faces +X/-X or -Y; pick the facing from the wider bbox axis
facing_x = (mx - mn).x < (mx - mn).y
views = {"front": -90 if facing_x else 0, "left": 0 if facing_x else 90, "back": 90 if facing_x else 180}
for name, ang in views.items():
    a = math.radians(ang); d = h * 4
    cam.location = (ctr.x + d * math.sin(a), ctr.y - d * math.cos(a), ctr.z)
    cam.rotation_euler = (math.radians(90), 0, a)
    sc.render.filepath = f"{out}_{name}.png"; bpy.ops.render.render(write_still=True)
print("VIEWS_OK", facing_x)
