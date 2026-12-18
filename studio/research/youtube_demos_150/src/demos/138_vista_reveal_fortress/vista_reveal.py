"""Study 138 (why everyone loves Elden Ring, off-topic): the 'vista reveal'. A narrow dark passage opens onto a
huge ruined Kurukshetra fortress on a ridge, lit from behind, with a single warm focal light (a beacon) that the
eye goes to first. 96 frames: push through the passage, hold on the vista. Renders frames 1, 60, 96.
blender -b --factory-startup -P vista_reveal.py -- --out <dir>"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import scene_kit as K
A = K.args(); OUT = bpy.path.abspath(A.get("out", "//out")); os.makedirs(OUT, exist_ok=True)
K.clear(); random.seed(8)
ST, DK = K.mat("M_stone", (0.45, 0.4, 0.36), r=0.9), K.mat("M_dark", (0.08, 0.07, 0.07), r=1)
for s in (-1, 1): K.box(f"Passage_wall_{s}", (s * 2.2, 10, 4), (1.5, 20, 8), DK)
K.box("Passage_roof", (0, 10, 8.5), (6, 20, 1), DK)
K.box("Passage_floor", (0, 25, -0.1), (8, 50, 0.2), DK)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 160, -4)); g = bpy.context.object; g.scale = (320, 220, 1)   # starts past the passage mouth
sub = g.modifiers.new("s", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = 6
d = g.modifiers.new("d", "DISPLACE"); tex = bpy.data.textures.new("ridge", "CLOUDS"); tex.noise_scale = 1.2; d.texture = tex; d.strength = 14
g.data.materials.append(K.mat("M_ground", (0.3, 0.24, 0.18)))
for i in range(14):                                       # broken towers and wall on the ridge
    x = -60 + i * 9; h = random.uniform(10, 32) * (0.4 if i % 4 == 3 else 1)
    K.box(f"Fort_tower_{i}", (x, 150 + random.uniform(-3, 3), 14 + h / 2), (6, 6, h), ST)
    K.box(f"Fort_wall_{i}", (x + 4.5, 150, 18), (5, 2, 9 * random.uniform(0.5, 1)), ST)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.2, location=(8, 150, 48)); bpy.context.object.data.materials.append(K.mat("M_beacon", (1, 0.6, 0.25), e=40))
bl = bpy.data.objects.new("Beacon", bpy.data.lights.new("Beacon", "POINT")); bpy.context.scene.collection.objects.link(bl)
bl.location = (8, 150, 48); bl.data.energy = 200000; bl.data.color = (1, 0.6, 0.3)
K.bible_light(sky=(0.32, 0.4, 0.55), sun_el=12, sun_az=180, energy=3)          # backlight: sun behind the fort
cam = K.look((0, -2, 2.0), (0, 150, 30), lens=28); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 96
cam.keyframe_insert("location", frame=1); cam.location = (0, 24, 3.5); cam.keyframe_insert("location", frame=60)
for f in (1, 60, 96): K.render(os.path.join(OUT, f"vista_{f:03d}.png"), frame=f)
