"""S04 cosmic flashes block-in: flat emissive card stacks with parallax and glow.
Blender 5.x: blender -b -P glow_montage.py -- --out <dir> [--render]
Not run here (no Blender in the study container)."""
import bpy, sys, math, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", default="//s04_cosmic/"); ap.add_argument("--render", action="store_true")
a = ap.parse_args(argv)

GOLD, BLUE, DEEP, RED = (1.0, 0.76, 0.48), (0.243, 0.353, 0.525), (0.02, 0.03, 0.08), (0.75, 0.18, 0.08)
FPS, LEN = 24, 36  # 1.5 s per flash

# work in the startup scene (operators add objects to the active scene); clear the default cube/light/camera
scene = bpy.context.scene; scene.name = "S04_COSMIC"
for o in list(scene.objects): bpy.data.objects.remove(o)
scene.render.fps = FPS; scene.frame_start, scene.frame_end = 1, LEN * 3
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
try: scene.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: scene.render.engine = "BLENDER_EEVEE"
world = bpy.data.worlds.new("S04_world"); world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (*DEEP, 1); scene.world = world

def mat(name, rgb, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*rgb, 1); em.inputs[1].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs[0]); return m

def card(kind, name, loc, size, m, verts=64):
    if kind == "disc":
        bpy.ops.mesh.primitive_circle_add(vertices=verts, radius=size, fill_type="NGON", location=loc)
    elif kind == "ring":
        bpy.ops.mesh.primitive_torus_add(major_radius=size, minor_radius=size * 0.03, location=loc)
    else:
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc); bpy.context.object.scale = (size[0], size[1], 1)
    o = bpy.context.object; o.name = name; o.rotation_euler = (math.radians(90), 0, 0); o.data.materials.append(m)
    return o

mg, mb, mr, mdim = mat("gold", GOLD, 6), mat("blue", BLUE, 2), mat("red", RED, 3), mat("gold_dim", GOLD, 0.6)
X = [0, 60, 120]  # each flash lives in its own x slot so one camera can cut between them

# Flash 1: stars (sun disc, rings, specks)
card("disc", "F1_sun", (X[0], 6, 0), 1.2, mg)
for i, r in enumerate((1.8, 2.6, 3.6)): card("ring", f"F1_ring{i}", (X[0], 4 - i, 0), r, mdim)
for i in range(40):
    ang = i * 2.399; rad = 2 + (i % 9) * 0.7
    card("disc", f"F1_star{i}", (X[0] + rad * math.cos(ang), 8, rad * math.sin(ang) * 0.6), 0.04, mg, 8)
# Flash 2: oceans (wave bands, horizon)
card("plane", "F2_horizon", (X[1], 9, 0.4), (14, 0.04), mg)
for i in range(5): card("plane", f"F2_wave{i}", (X[1], 7 - i * 1.4, -0.6 - i * 0.35), (14, 0.5), mb)
# Flash 3: dharma and war (chakra in front of chariot shapes)
card("ring", "F3_chakra", (X[2], 3, 0.3), 1.6, mg)
for k in range(8):
    s = card("plane", f"F3_spoke{k}", (X[2], 3, 0.3), (0.05, 1.6), mg); s.rotation_euler = (math.radians(90), math.radians(k * 22.5), 0)
for i in range(7): card("plane", f"F3_chariot{i}", (X[2] - 6 + i * 2, 9, -1.2), (0.9, 0.5), mr)

cam = bpy.data.objects.new("CAM_S04", bpy.data.cameras.new("CAM_S04")); scene.collection.objects.link(cam)
cam.data.lens = 35; cam.rotation_euler = (math.radians(90), 0, 0); scene.camera = cam
for f, x in enumerate(X):  # push in through each stack, hard cut between flashes
    s, e = 1 + f * LEN, (f + 1) * LEN
    cam.location = (x, -8, 0); cam.keyframe_insert("location", frame=s)
    cam.location = (x, -5.5, 0); cam.keyframe_insert("location", frame=e)
for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

# Glow: compositor Glare (Fog Glow) on the render layer
# Blender 4.x uses scene.node_tree; 5.x moved to scene.compositing_node_group. If this block fails,
# EEVEE still renders the flat emissive cards; add Glare by hand in the Compositor.
try:
    if hasattr(scene, "compositing_node_group"):
        nt = bpy.data.node_groups.new("S04_glow", "CompositorNodeTree"); scene.compositing_node_group = nt
        out_node = nt.nodes.new("NodeGroupOutput"); nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    else:
        scene.use_nodes = True; nt = scene.node_tree; nt.nodes.clear(); out_node = nt.nodes.new("CompositorNodeComposite")
    rl = nt.nodes.new("CompositorNodeRLayers"); gl = nt.nodes.new("CompositorNodeGlare")
    try: gl.glare_type = "FOG_GLOW"
    except Exception: pass
    nt.links.new(rl.outputs[0], gl.inputs[0]); nt.links.new(gl.outputs[0], out_node.inputs[0])
except Exception as err:
    print("glow compositor skipped:", err)

out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(out.rstrip("\\/")), "s04_cosmic_block.blend"))
if a.render:
    scene.render.filepath = os.path.join(out, "s04_"); bpy.ops.render.render(animation=True, scene=scene.name)
print("S04 cosmic block-in built")
