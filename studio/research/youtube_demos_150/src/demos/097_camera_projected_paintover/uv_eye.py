"""Study 097 demo: 2D pupil moved in UV space by an empty (Blender 5.x, run in the UI on a character .blend).
Select the eye/face mesh first. Needs a pupil image with alpha (black dot on transparent) at //paintover/pupil.png.
Moving D097_eye_ctrl in local X/Y slides the pupil; scale Z = blink squash."""
import bpy, os

obj = bpy.context.active_object
mat = obj.active_material
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type in ("BSDF_PRINCIPLED", "BSDF_TOON", "BSDF_DIFFUSE"))
ctrl = bpy.data.objects.get("D097_eye_ctrl") or bpy.data.objects.new("D097_eye_ctrl", None)
if ctrl.name not in bpy.context.scene.collection.objects:
    bpy.context.scene.collection.objects.link(ctrl)
ctrl.empty_display_type = "CIRCLE"; ctrl.empty_display_size = 0.02
ctrl.parent = obj; ctrl.location = (0, 0, 0)

uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-900, -300)
mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-700, -300); mp.label = "D097_eye_map"
pupil = nt.nodes.new("ShaderNodeTexImage"); pupil.location = (-500, -300); pupil.extension = "CLIP"
pupil.image = bpy.data.images.load(bpy.path.abspath("//paintover/pupil.png"), check_existing=True)
base_link = bsdf.inputs[0].links[0] if bsdf.inputs[0].links else None
mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.location = (-250, -150)
nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
nt.links.new(mp.outputs["Vector"], pupil.inputs["Vector"])
nt.links.new(pupil.outputs["Alpha"], mix.inputs["Factor"])
if base_link:
    nt.links.new(base_link.from_socket, mix.inputs["A"])
mix.inputs["B"].default_value = (0.02, 0.015, 0.012, 1)
nt.links.new(mix.outputs["Result"], bsdf.inputs[0])

# Drivers: empty X/Y -> mapping location (negative, texture moves opposite to coordinates)
for i, axis in enumerate("XY"):
    fc = mp.inputs["Location"].driver_add("default_value", i)
    var = fc.driver.variables.new(); var.name = "v"; var.type = "TRANSFORMS"
    var.targets[0].id = ctrl; var.targets[0].transform_type = f"LOC_{axis}"; var.targets[0].transform_space = "LOCAL_SPACE"
    fc.driver.expression = "-v * 2.0"
fc = mp.inputs["Scale"].driver_add("default_value", 1)   # V scale from empty scale Z: blink squash
var = fc.driver.variables.new(); var.name = "s"; var.type = "TRANSFORMS"
var.targets[0].id = ctrl; var.targets[0].transform_type = "SCALE_Z"
fc.driver.expression = "1.0 / max(s, 0.05)"
print("[D097] eye control ready: move D097_eye_ctrl")
