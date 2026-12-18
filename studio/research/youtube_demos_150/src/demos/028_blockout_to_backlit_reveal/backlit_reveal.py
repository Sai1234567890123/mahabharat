"""Backlit reveal for S1E01 sc01 S03 'brahma_appears' (study 028: same blockout, lit for a hero frame).
Blender 5.x, headless:
  blender -b world/hermitage/hermitage_set.blend -P backlit_reveal.py -- [--cam CAM_S03_brahma_appears] [--out //reveal]
Renders a 'before' still, then adds: a soft gold glow disc behind Brahma's lotus seat, a thin world volume for
light shafts, two gold uplights at the banyan / altar base, and dims the key so the sky gap reads as the brightest
area; renders 'after'. Does not save the .blend. Not run in the study container (no Blender there)."""
import bpy, sys, os, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--cam", default="CAM_S03_brahma_appears")
ap.add_argument("--out", default="//reveal")
ap.add_argument("--res", default="960x540")
a = ap.parse_args(argv)

GOLD = (1.0, 0.761, 0.478)      # #FFC27A bible key
BLUE = (0.243, 0.353, 0.525)    # #3E5A86 bible shadow
SEAT = Vector((0.0, 1.8, 1.58)) # S03 camera target = Brahma lotus seat (sc01/set_cameras.md)

sc = bpy.context.scene
sc.camera = bpy.data.objects[a.cam]
w, h = (int(v) for v in a.res.split("x"))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)

def render(name):
    sc.render.filepath = os.path.join(out, name)
    bpy.ops.render.render(write_still=True)

render("S03_before.png")

coll = bpy.data.collections.new("REVEAL_028")
sc.collection.children.link(coll)

# 1 glow disc: emissive, faces the camera, sits 2.5 m behind the seat
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.4, fill_type="NGON", location=SEAT + Vector((0, 2.5, 0.3)))
disc = bpy.context.active_object; disc.name = "REVEAL_glow_disc"
for c in disc.users_collection: c.objects.unlink(disc)
coll.objects.link(disc)
disc.rotation_euler = (1.5708, 0, 0)
m = bpy.data.materials.new("M_reveal_glow"); m.use_nodes = True
nt = m.node_tree; nt.nodes.clear()
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*GOLD, 1); em.inputs["Strength"].default_value = 25
o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs["Surface"])
disc.data.materials.append(m)

# 2 a real light at the disc so the glow lights the set (rim on banyan roots and Vyasa)
ld = bpy.data.lights.new("REVEAL_back_sun", "SPOT"); ld.energy = 2500; ld.color = GOLD
ld.spot_size = 1.2; ld.spot_blend = 0.6; ld.shadow_soft_size = 0.8
lo = bpy.data.objects.new("REVEAL_back_sun", ld); lo.location = disc.location
lo.rotation_euler = (sc.camera.location - lo.location).to_track_quat("-Z", "Y").to_euler()
coll.objects.link(lo)

# 3 uplights at the base, like the warm pillar-base lights in his corridor
for x in (-1.6, 1.6):
    ud = bpy.data.lights.new(f"REVEAL_up_{x:+.0f}", "POINT"); ud.energy = 80; ud.color = GOLD; ud.shadow_soft_size = 0.3
    uo = bpy.data.objects.new(ud.name, ud); uo.location = (x, 0.9, 0.15); coll.objects.link(uo)

# 4 thin world volume for shafts (EEVEE volumetrics)
world = sc.world
if world and world.use_nodes:
    wn = world.node_tree
    vol = wn.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = 0.015
    vol.inputs["Color"].default_value = (*BLUE, 1)
    wout = next(n for n in wn.nodes if n.type == "OUTPUT_WORLD")
    wn.links.new(vol.outputs[0], wout.inputs["Volume"])

# 5 dim the existing key lights so the reveal is the brightest thing in frame
for ob in sc.objects:
    if ob.type == "LIGHT" and not ob.name.startswith("REVEAL_"):
        ob.data.energy *= 0.55
try:
    sc.view_settings.look = "AgX - Medium High Contrast"   # more punch in the glow; ignored if absent
except TypeError:
    pass

render("S03_after.png")
print("[028] wrote", out)
