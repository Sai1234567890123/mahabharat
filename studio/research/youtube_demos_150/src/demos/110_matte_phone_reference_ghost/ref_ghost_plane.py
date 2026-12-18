"""Put a matted reference sequence in front of a shot camera as a viewport-only ghost. Blender 5.x.

Used after key_phone_ref.py: the animator blocks the hero on twos with sai's acting visible at 35% behind the rig,
seen only through the shot camera and never rendered.

  blender <shot.blend> -P ref_ghost_plane.py -- --seq refs\\s02_ghost\\ref_0001.png --camera CAM_S02_vyasa_cu
          [--start 145] [--depth 2.5] [--opacity 0.35]
"""
import os, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

cam = bpy.data.objects[opt("--camera")]
DEPTH, OPAC, START = float(opt("--depth", 2.5)), float(opt("--opacity", 0.35)), int(opt("--start", 1))
img = bpy.data.images.load(os.path.abspath(opt("--seq"))); img.source = "SEQUENCE"
n = len([f for f in os.listdir(os.path.dirname(os.path.abspath(opt("--seq")))) if f.endswith(".png")])

# plane sized to fill the camera frame at DEPTH
sc = bpy.context.scene
aspect = sc.render.resolution_x / sc.render.resolution_y
w = DEPTH * cam.data.sensor_width / cam.data.lens; h = w / aspect
bpy.ops.mesh.primitive_plane_add(size=1)
pl = bpy.context.object; pl.name = f"REF_GHOST_{cam.name}"
pl.parent = cam; pl.matrix_parent_inverse.identity()
pl.location = (0, 0, -DEPTH); pl.rotation_euler = (0, 0, 0); pl.scale = (w, h, 1)
pl.hide_render = True                                   # viewport only
pl.display_type = "TEXTURED"; pl.hide_select = True

m = bpy.data.materials.new("REF_GHOST_mat"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
tex.image_user.frame_duration = n; tex.image_user.frame_start = START; tex.image_user.use_auto_refresh = True
emit = nt.nodes.new("ShaderNodeEmission"); mix = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = OPAC
out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
nt.links.new(tex.outputs["Alpha"], mul.inputs[0]); nt.links.new(mul.outputs[0], mix.inputs["Fac"])
nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(emit.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs["Surface"])
if hasattr(m, "surface_render_method"): m.surface_render_method = "BLENDED"
pl.data.materials.append(m)
print(f"ghost plane {pl.name}: {n} frames from frame {START}, {OPAC:.0%} opacity, hidden from render")
