"""Build test fixtures for the YouTube demos: fx_hero.blend (Krishna rig + 72-frame bow action, ground, camera)
and fx_shot.blend (hermitage set + the same animated hero on Vyasa's mat).
blender -b [hermitage_set.blend] -P build_fixtures.py -- <hero|shot> <out.blend>"""
import bpy, sys, math, os
sys.path.insert(0, r"C:\Users\dharm\MahabharatBuild\youtube_demos\repo\studio\tools\blender")
from anim_lib import Hero
import moves
mode, out = sys.argv[sys.argv.index("--") + 1:][:2]
RIG = r"C:\Users\dharm\MahabharatBuild\agy-import-wt\studio\cast\krishna\model\rig\krishna_hero_v3.blend"
sc = bpy.context.scene
if mode == "hero":
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
loc = (0, 0, 0)
if mode == "shot":
    mats = [o for o in bpy.data.objects if "mat" in o.name.lower() and "vyasa" in o.name.lower()]
    if mats: loc = tuple(mats[0].matrix_world.translation)
    print("hero at", loc, [m.name for m in mats])
h = Hero.load(RIG, "KRISHNA", loc=loc, face=0)
sc.frame_start, sc.frame_end, sc.render.fps = 1, 72, 24
for f in range(1, 73):
    t = (f - 1) / 24
    h.reset() if hasattr(h, "reset") else None
    if t < 1.6: moves.bow_draw(h, t)
    else: moves.bow_release(h, min(t - 1.6, 0.8))
    h.key_all(f)
if h.rig.animation_data and h.rig.animation_data.action:
    h.rig.animation_data.action.name = "MOV_bow_draw_release"
if mode == "hero":
    bpy.ops.mesh.primitive_plane_add(size=12); g = bpy.context.object; g.name = "Ground"
    m = bpy.data.materials.new("MAT_ground"); m.diffuse_color = (0.35, 0.28, 0.2, 1); g.data.materials.append(m)
    cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); sc.collection.objects.link(cam)
    cam.location = (0.6, -5.2, 1.3); cam.rotation_euler = (math.radians(88), 0, math.radians(6)); cam.data.lens = 40
    sc.camera = cam
    sun = bpy.data.objects.new("KEY_sun", bpy.data.lights.new("KEY_sun", "SUN")); sc.collection.objects.link(sun)
    sun.data.energy = 3.5; sun.data.color = (1, 0.76, 0.48); sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.24, 0.35, 0.52, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 360, 100
sc.frame_set(30)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("FIXTURE_OK", out)
