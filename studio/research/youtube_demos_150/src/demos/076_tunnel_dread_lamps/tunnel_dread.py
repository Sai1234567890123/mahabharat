"""S2E06 tunnel dread: lamp pairs snuffed far-to-near, fire glow overhead, 28mm crawl-height push.
Blender 5.x headless: blender -b -P tunnel_dread.py -- --out <dir> [--still 120] [--ground <png>] [--save]
Not run in the study container (no Blender here)."""
import bpy, sys, os, math, argparse, random

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//e06_tunnel")
ap.add_argument("--still", type=int, default=0)
ap.add_argument("--ground", default="")
ap.add_argument("--pairs", type=int, default=8)
ap.add_argument("--save", action="store_true")
a = ap.parse_args(argv)
out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)
random.seed(6)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 192

def mat(name, rgb, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = rgb + (1,); p.inputs["Roughness"].default_value = 0.95
    if emit:
        p.inputs["Emission Color"].default_value = rgb + (1,); p.inputs["Emission Strength"].default_value = emit
    return m

earth = mat("Earth", (0.23, 0.16, 0.11))
if a.ground and os.path.exists(a.ground):
    nt = earth.node_tree; img = nt.nodes.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(a.ground)
    nt.links.new(img.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])

# tunnel: half-cylinder shell along +Y, 30 m long, 1.4 m wide, 1.1 m high (they crawl/stoop)
L = 30.0
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.75, depth=L, location=(0, L / 2, 0.35),
                                    rotation=(math.radians(90), 0, 0))
tun = bpy.context.active_object; tun.name = "Tunnel"
tun.data.materials.append(earth)
bpy.ops.object.modifier_add(type="SOLIDIFY"); tun.modifiers[-1].thickness = 0.3
bpy.ops.object.shade_smooth()
d = tun.modifiers.new("Rough", "DISPLACE"); d.strength = 0.08
d.texture = bpy.data.textures.new("Clods", "CLOUDS"); d.texture.noise_scale = 0.35
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, L / 2, -0.25)); fl = bpy.context.active_object
fl.scale = (1.4, L, 1); fl.data.materials.append(earth)

# plank shoring every 3 m
wood = mat("Plank", (0.33, 0.22, 0.13))
for i in range(1, int(L / 3)):
    for x in (-0.62, 0.62):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, i * 3, 0.3)); p = bpy.context.active_object
        p.scale = (0.06, 0.08, 1.1); p.data.materials.append(wood)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, i * 3, 0.88)); p = bpy.context.active_object
    p.scale = (1.3, 0.08, 0.06); p.data.materials.append(wood)

# lamp pairs: clay diya + small point light; keyed off far-to-near
clay, flame = mat("Clay", (0.42, 0.22, 0.12)), mat("Flame", (1.0, 0.62, 0.25), emit=30)
for k in range(a.pairs):
    y = L - 2 - k * (L - 4) / max(1, a.pairs - 1)      # k = 0 is the farthest pair
    off = 24 + k * 18                                     # one pair goes dark every 18 frames
    for x in (-0.58, 0.58):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(x, y, 0.35)); diya = bpy.context.active_object
        diya.scale = (1, 1, 0.45); diya.data.materials.append(clay)
        bpy.ops.mesh.primitive_cone_add(radius1=0.015, depth=0.05, location=(x, y, 0.4)); f = bpy.context.active_object
        f.data.materials.append(flame)
        lt = bpy.data.objects.new(f"Lamp_{k}_{'L' if x < 0 else 'R'}", bpy.data.lights.new(f"Lamp_{k}{x}", "POINT"))
        sc.collection.objects.link(lt); lt.location = (x * 0.9, y, 0.45)
        lt.data.color = (1.0, 0.66, 0.35); lt.data.shadow_soft_size = 0.03
        for fr, e in ((1, 12), (off, 12), (off + 3, 0)):   # 3-frame snuff, no fade: it is sudden in the video
            lt.data.energy = e; lt.data.keyframe_insert("energy", frame=fr)
        f.hide_render = False; f.keyframe_insert("hide_render", frame=off)
        f.hide_render = True;  f.keyframe_insert("hide_render", frame=off + 3)

# fire overhead at the entry end (behind camera): pulsing orange area light through the planks
fire = bpy.data.objects.new("HouseFire", bpy.data.lights.new("HouseFire", "AREA")); sc.collection.objects.link(fire)
fire.location = (0, -0.5, 1.6); fire.rotation_euler = (math.radians(200), 0, 0)
fire.data.size = 1.5; fire.data.color = (1.0, 0.45, 0.15)
for fr in range(1, 193, 4):
    fire.data.energy = 300 + random.uniform(-120, 160); fire.data.keyframe_insert("energy", frame=fr)

# cool blue fill (bible shadow colour) so the dark is blue, not black
sc.world = bpy.data.worlds.new("TunnelWorld"); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.243, 0.353, 0.525, 1); bg.inputs[1].default_value = 0.03

# dust: particles from the ceiling
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 6, 0.95)); em = bpy.context.active_object
em.scale = (1.0, 12, 1); em.hide_render = True
ps = em.modifiers.new("Dust", "PARTICLE_SYSTEM").particle_system.settings
ps.count, ps.frame_start, ps.frame_end, ps.lifetime = 600, 1, 192, 120
ps.normal_factor, ps.effector_weights.gravity = -0.02, 0.02
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.004); mote = bpy.context.active_object
mote.data.materials.append(mat("Dust", (0.8, 0.7, 0.55))); mote.location = (0, -50, 0)
ps.render_type, ps.instance_object = "OBJECT", mote

# camera: 28mm, crawl height, slow push 3 m over 8 s
cam = bpy.data.objects.new("CAM_E06_08_01", bpy.data.cameras.new("CAM_E06_08_01")); sc.collection.objects.link(cam)
cam.data.lens = 28; sc.camera = cam; cam.rotation_euler = (math.radians(88), 0, 0)
for fr, y in ((1, 1.0), (192, 4.0)):
    cam.location = (0.05, y, 0.25); cam.keyframe_insert("location", frame=fr)

eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 960, 540
if a.still:
    sc.frame_set(a.still); sc.render.filepath = os.path.join(out, f"e06_tunnel_f{a.still:03d}.png")
    bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(out, "e06_tunnel_"); bpy.ops.render.render(animation=True)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "tunnel_dread.blend"))
print("tunnel_dread: done ->", out)
