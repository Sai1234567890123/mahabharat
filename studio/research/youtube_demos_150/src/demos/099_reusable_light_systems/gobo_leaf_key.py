"""Study 099 demo: leaf-gobo key light so the dawn rim is broken by banyan leaves (Blender 5.x, EEVEE/Cycles).
blender -b file.blend -P gobo_leaf_key.py -- [--target x,y,z] [--size 6] [--render S02] [--save out.blend]"""
import os, sys, math, argparse, bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--target", default="-1.45,0.08,0.55")   # Vyasa's mat, sc01/set_cameras.md
ap.add_argument("--size", type=float, default=6.0)       # leaf pattern scale; bigger = smaller leaves
ap.add_argument("--render", default=None)                # shot id, e.g. S02 -> uses CAM_S02_*
ap.add_argument("--save", default=None)
a = ap.parse_args(argv)
tgt = Vector(map(float, a.target.split(",")))

ld = bpy.data.lights.get("D099_LeafGobo") or bpy.data.lights.new("D099_LeafGobo", "SPOT")
ld.energy = 350; ld.spot_size = math.radians(35); ld.spot_blend = 0.4
ld.color = (1.0, 0.76, 0.48)                              # gold key #FFC27A
ld.use_nodes = True
nt = ld.node_tree; nt.nodes.clear()
coord = nt.nodes.new("ShaderNodeTexCoord")
vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = a.size
vor.feature = "SMOOTH_F1"; vor.inputs["Randomness"].default_value = 1.0
noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = a.size * 0.5
mixv = nt.nodes.new("ShaderNodeMath"); mixv.operation = "MULTIPLY"
ramp = nt.nodes.new("ShaderNodeValToRGB")                 # gaps between leaves let light through
ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
ramp.color_ramp.elements[1].position = 0.55; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
emis = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputLight")
nt.links.new(coord.outputs["Normal"], vor.inputs["Vector"])   # spot-light normal coords = projected gobo
nt.links.new(coord.outputs["Normal"], noise.inputs["Vector"])
nt.links.new(vor.outputs["Distance"], mixv.inputs[0]); nt.links.new(noise.outputs["Fac"], mixv.inputs[1])
nt.links.new(mixv.outputs[0], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], emis.inputs["Color"]); nt.links.new(emis.outputs[0], out.inputs["Surface"])

ob = bpy.data.objects.get("D099_LeafGobo") or bpy.data.objects.new("D099_LeafGobo", ld)
if ob.name not in bpy.context.scene.objects:
    bpy.context.scene.collection.objects.link(ob)
ob.location = tgt + Vector((2.5, 3.5, 4.0))               # from the banyan side, low dawn angle
ob.rotation_euler = (tgt - ob.location).to_track_quat("-Z", "Y").to_euler()
print("[D099] leaf gobo aimed at", tuple(tgt), "(EEVEE ignores light nodes: Cycles preview shows the gobo)")

sc = bpy.context.scene
if a.render:
    cam = next((o for o in sc.objects if o.type == "CAMERA" and o.name.startswith(f"CAM_{a.render}")), None)
    if cam:
        sc.camera = cam; sc.render.engine = "CYCLES"; sc.cycles.samples = 64
        sc.render.resolution_x, sc.render.resolution_y = 960, 540
        sc.render.filepath = os.path.abspath(f"D099_{a.render}_leafgobo.png")
        bpy.ops.render.render(write_still=True)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=a.save if os.path.isabs(a.save) else os.path.abspath(a.save))
