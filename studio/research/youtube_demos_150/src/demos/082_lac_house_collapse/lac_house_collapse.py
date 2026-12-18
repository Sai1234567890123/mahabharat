"""House of lac collapse: arrays -> applied parts -> rigid bodies with timed burn-through, for E06-07-05.
Blender 5.x: blender -b -P lac_house_collapse.py -- --out <dir> [--render] [--save] [--gravity -14]
Not run in the study container (no Blender here)."""
import bpy, sys, os, math, argparse, random

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//e06_07_05")
ap.add_argument("--gravity", type=float, default=-14.0, help="real scale needs only a mild boost (video used -30 at 10x scale)")
ap.add_argument("--render", action="store_true")
ap.add_argument("--save", action="store_true")
a = ap.parse_args(argv)
out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 240

def mat(name, rgb, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb + (1,)
    p.inputs["Roughness"].default_value = 0.85
    if emit:
        p.inputs["Emission Color"].default_value = emit + (1,); p.inputs["Emission Strength"].default_value = 0.0
    return m

WOOD = mat("Lac_Wood", (0.36, 0.20, 0.10), emit=(1.0, 0.38, 0.08))
THATCH = mat("Thatch", (0.45, 0.36, 0.20))
EARTH = mat("Ground", (0.16, 0.12, 0.09))

def arrayed(name, size, loc, counts_offsets, m):
    """One cube + stacked Array modifiers (the video's 26:47 step), applied and split into loose parts."""
    if bpy.context.object and bpy.context.object.mode != "OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.active_object; ob.name = name; ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    ob.data.materials.append(m)
    for count, off in counts_offsets:
        md = ob.modifiers.new(f"Array{count}", "ARRAY")
        md.count = count; md.use_relative_offset = False; md.use_constant_offset = True
        md.constant_offset_displace = off
    for md in list(ob.modifiers):   # apply (video 35:16: rigid bodies need applied geometry)
        bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT")
    parts = [o for o in bpy.context.selected_objects]
    for o in parts:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    return parts

L, W, H = 12.0, 8.0, 3.2
bpy.ops.mesh.primitive_plane_add(size=60); ground = bpy.context.active_object; ground.name = "Ground"
ground.data.materials.append(EARTH)

posts = arrayed("Post", (0.3, 0.3, H), (-L / 2, -W / 2, H / 2), [(7, (L / 6, 0, 0)), (2, (0, W, 0))], WOOD)
beams = arrayed("Beam", (L + 0.6, 0.3, 0.3), (0, -W / 2, H + 0.15), [(2, (0, W, 0))], WOOD)
joists = arrayed("Joist", (0.25, W + 0.6, 0.25), (-L / 2, 0, H + 0.45), [(13, (L / 12, 0, 0))], WOOD)
planks = arrayed("Roof", (L / 24 - 0.02, W + 1.2, 0.12), (-L / 2 + L / 48, 0, H + 0.65), [(24, (L / 24, 0, 0))], THATCH)
walls = arrayed("Panel", (L / 6 - 0.35, 0.12, 1.0), (-L / 2 + L / 12, -W / 2, 0.55), [(6, (L / 6, 0, 0)), (2, (0, 0, 1.05))], WOOD)

def rb(ob, kind="ACTIVE", mass=1.0, kinematic=False):
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    if not ob.rigid_body: bpy.ops.rigidbody.object_add(type=kind)
    ob.rigid_body.mass = mass; ob.rigid_body.collision_shape = "BOX"
    ob.rigid_body.friction, ob.rigid_body.linear_damping = 0.8, 0.2
    ob.rigid_body.kinematic = kinematic
    ob.select_set(False)

if not sc.rigidbody_world: bpy.ops.rigidbody.world_add()
sc.rigidbody_world.point_cache.frame_start, sc.rigidbody_world.point_cache.frame_end = 1, 240
sc.gravity = (0, 0, a.gravity)                                    # video 36:04, milder at real scale
rb(ground, "PASSIVE")
for p in planks: rb(p, mass=8)
for j in joists: rb(j, mass=15)
for w in walls: rb(w, mass=10)
for b in beams: rb(b, mass=60, kinematic=True)

# burn order: door side (x = -L/2, front row y < 0) first, then around (video's "sabotage", but timed)
def burn_frame(o):
    x, y = o.location.x, o.location.y
    t = (x + L / 2) / L                                           # 0 near door end, 1 far end
    return int(40 + t * 110 + (0 if y < 0 else 25) + random.uniform(-6, 6))

for o in posts:
    rb(o, mass=25, kinematic=True)
    f = burn_frame(o)
    o.rigid_body.kinematic = True;  o.rigid_body.keyframe_insert("kinematic", frame=f)
    o.rigid_body.kinematic = False; o.rigid_body.keyframe_insert("kinematic", frame=f + 1)
    # ember glow ramps up before the post fails (per-object copy of the wood material)
    m = WOOD.copy(); o.data.materials[0] = m
    es = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    es.default_value = 0.0; es.keyframe_insert("default_value", frame=max(1, f - 40))
    es.default_value = 6.0; es.keyframe_insert("default_value", frame=f)
    if abs(o.location.x) > L / 2 - 0.1 and o.location.y > 0:     # two far corner posts survive (canon-neutral)
        o.rigid_body.keyframe_delete("kinematic", frame=f + 1); o.rigid_body.kinematic = True
for b in beams:                                                    # beams let go once the first posts have burnt
    b.rigid_body.kinematic = True;  b.rigid_body.keyframe_insert("kinematic", frame=70)
    b.rigid_body.kinematic = False; b.rigid_body.keyframe_insert("kinematic", frame=71)

# camera: E06-07-05, extreme wide 24mm, slow push-in; night world with cool blue fill (bible shadow colour)
cam = bpy.data.objects.new("CAM_E06_07_05", bpy.data.cameras.new("CAM_E06_07_05")); sc.collection.objects.link(cam)
cam.data.lens = 24; sc.camera = cam
for f, d in ((1, 30.0), (240, 26.0)):
    cam.location = (-d * 0.55, -d * 0.8, 5.0)
    cam.rotation_euler = (cam.location * -1 + type(cam.location)((0, 0, 2.0))).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
sc.world = bpy.data.worlds.new("Night"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.243 * 0.15, 0.353 * 0.15, 0.525 * 0.15, 1)
moon = bpy.data.objects.new("Moon", bpy.data.lights.new("Moon", "SUN")); sc.collection.objects.link(moon)
moon.data.color = (0.5, 0.6, 0.85); moon.data.energy = 0.3; moon.rotation_euler = (math.radians(60), 0, math.radians(140))
fire = bpy.data.objects.new("FireGlow", bpy.data.lights.new("FireGlow", "AREA")); sc.collection.objects.link(fire)
fire.data.size = 10; fire.data.color = (1.0, 0.45, 0.12); fire.location = (0, 0, 1.5)
for f, e in ((1, 0), (40, 800), (150, 4000), (240, 2500)):
    fire.data.energy = e; fire.data.keyframe_insert("energy", frame=f)

eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
ee = sc.eevee
for k, v in (("use_gtao", True), ("gtao_distance", 1.5), ("use_bloom", True), ("bloom_intensity", 0.4)):
    if hasattr(ee, k): setattr(ee, k, v)     # AO/bloom (video 31:32); EEVEE Next does these differently
sc.render.resolution_x, sc.render.resolution_y = 960, 540

with bpy.context.temp_override(scene=sc, point_cache=sc.rigidbody_world.point_cache):
    bpy.ops.ptcache.bake(bake=True)
print("lac_house_collapse: baked", len(bpy.data.objects), "objects")
if a.render:
    sc.render.filepath = os.path.join(out, "e06_07_05_"); bpy.ops.render.render(animation=True)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "lac_house_collapse.blend"))
