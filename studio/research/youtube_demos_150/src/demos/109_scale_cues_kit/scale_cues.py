"""Add the 'epic scale' cues from study 109 around a big subject in any of our sets, and lint relative scale. Blender 5.x.

Critical Giants, "How To Create EPIC Scale In Art": contrast of size, low camera, deliberate crop, tapering, relative
scale, repetition, detail/roughness, atmosphere that settles low, recognisable scale (people, birds), effects that
change with size. This script does the parts a script can do, all as separate SCALE_* objects so they can be deleted:

  --subject NAME   the big thing (palace block, Kurukshetra standard, a cliff); its height H drives everything
  1. SCALE_people    1.75 m figure proxies (cone + sphere) at the subject's foot, in a loose row (recognisable scale)
  2. SCALE_repeat    N copies of --repeat OBJ (pillar, chariot, standard) receding on a line away from camera (repetition)
  3. SCALE_birds     a small flock of V shapes at 0.5-0.9 H (birds for scale)
  4. SCALE_haze      a volume box with density falling with height (dust settles low; top of the subject stays clear)
  5. SCALE_CAM       eye height 1.6 m, looking up so the subject's top crosses the frame edge (low angle + crop)
  6. lint: objects named door / window / step / rail must stay human-sized (relative scale) whatever the subject size

  blender -b <set.blend> -P scale_cues.py -- --subject <obj> [--repeat <obj>] [--n 9] [--render out.png] [--save out.blend]
"""
import math, random, re, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

sc = bpy.context.scene
subj = bpy.data.objects[opt("--subject")]
rep = bpy.data.objects.get(opt("--repeat", "")) if opt("--repeat") else None
N = int(opt("--n", 9)); RENDER, SAVE = opt("--render"), opt("--save")
random.seed(109)

bb = [subj.matrix_world @ Vector(c) for c in subj.bound_box]
lo = Vector((min(p.x for p in bb), min(p.y for p in bb), min(p.z for p in bb)))
hi = Vector((max(p.x for p in bb), max(p.y for p in bb), max(p.z for p in bb)))
H = hi.z - lo.z; foot = Vector(((lo.x + hi.x) / 2, lo.y, lo.z))     # front foot (camera side is -Y in our sets)
coll = bpy.data.collections.get("SCALE_CUES") or bpy.data.collections.new("SCALE_CUES")
if coll.name not in sc.collection.children: sc.collection.children.link(coll)
def link(o): coll.objects.link(o); return o

def mat(name, rgba):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.diffuse_color = rgba; return m
CLAY = mat("SCALE_clay", (0.42, 0.33, 0.25, 1))

# 1. people
for i in range(7):
    x = foot.x + (i - 3) * 0.9 + random.uniform(-0.3, 0.3); y = foot.y - 3.0 - random.uniform(0, 4)
    bpy.ops.mesh.primitive_cone_add(radius1=0.24, radius2=0.12, depth=1.5, location=(x, y, lo.z + 0.75))
    body = bpy.context.object; body.data.materials.append(CLAY)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(x, y, lo.z + 1.63))
    head = bpy.context.object; head.data.materials.append(CLAY)
    for o in (body, head):
        o.name = f"SCALE_person_{i}"; sc.collection.objects.unlink(o); link(o)

# 2. repetition
if rep:
    for i in range(1, N + 1):
        c = rep.copy(); c.data = rep.data; c.name = f"SCALE_repeat_{i}"
        c.location = rep.location + Vector((0, i * max(rep.dimensions.y, 2.0) * 2.2, 0)); link(c)

# 3. birds: 12 flat V shapes
for i in range(12):
    z = lo.z + H * random.uniform(0.5, 0.9); x = foot.x + random.uniform(-0.6, 0.6) * (hi.x - lo.x)
    y = foot.y + random.uniform(-2, 2)
    me = bpy.data.meshes.new("SCALE_bird"); s = 0.45
    me.from_pydata([(-s, 0, s * 0.25), (0, 0, 0), (s, 0, s * 0.25), (0, 0.08, 0)], [], [(0, 1, 3), (1, 2, 3)])
    b = link(bpy.data.objects.new(f"SCALE_bird_{i}", me)); b.location = (x, y, z)
    b.rotation_euler.z = random.uniform(-0.6, 0.6); b.data.materials.append(mat("SCALE_bird_ink", (0.08, 0.08, 0.12, 1)))

# 4. low haze: volume whose density fades with height (gradient on Z)
bpy.ops.mesh.primitive_cube_add(location=((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + H * 0.35))
hz = bpy.context.object; hz.name = "SCALE_haze"; sc.collection.objects.unlink(hz); link(hz)
hz.scale = ((hi.x - lo.x) * 3, (hi.y - lo.y) * 3 + 60, H * 0.35)
m = bpy.data.materials.new("SCALE_haze_mat"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); vol = nt.nodes.new("ShaderNodeVolumePrincipled")
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -1.0, 1.0      # object coords -1 (floor) .. 1 (top)
mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.06, 0.0
vol.inputs["Color"].default_value = (0.62, 0.72, 0.95, 1)                                   # bible: blue shadow side
nt.links.new(tc.outputs["Object"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
nt.links.new(mr.outputs["Result"], vol.inputs["Density"]); nt.links.new(vol.outputs[0], out.inputs["Volume"])
hz.data.materials.append(m)

# 5. low camera with the top cut by the frame
cam = link(bpy.data.objects.new("SCALE_CAM", bpy.data.cameras.new("SCALE_CAM")))
cam.data.lens = 24
cam.location = Vector((foot.x - H * 0.15, foot.y - max(H * 0.9, 8), lo.z + 1.6))
aim = Vector((foot.x, (lo.y + hi.y) / 2, lo.z + H * 0.62))                                  # aim above centre: top crops
cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam

# 6. relative-scale lint
HUMAN = {"door": (1.9, 3.2), "window": (0.6, 2.2), "step": (0.12, 0.25), "rail": (0.8, 1.2)}
for o in sc.objects:
    for key, (a, b) in HUMAN.items():
        if re.search(key, o.name, re.I) and o.type == "MESH":
            h = o.dimensions.z
            if not a <= h <= b:
                print(f"RELATIVE SCALE: {o.name} is {h:.2f} m tall; a {key} reads human-sized at {a}-{b} m")
print(f"subject {subj.name}: H = {H:.1f} m = {H/1.75:.0f} people tall; cues in collection SCALE_CUES")

if RENDER:
    sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.render.filepath = RENDER
    bpy.ops.render.render(write_still=True)
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=SAVE)
