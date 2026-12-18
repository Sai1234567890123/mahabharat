"""Study 096 demo: derive bump/normal, roughness and an emission mask from each material's colour map.
Blender 5.x.  blender -b file.blend -P colour_to_maps.py -- [--strength 0.35] [--emit-hue 0.11] [--save out.blend]
Adds nodes labelled D096_*; re-running replaces them. Procedural only (no new images); bake later if needed."""
import os, sys, argparse, bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--strength", type=float, default=0.35)   # bump strength; painted look wants soft relief
ap.add_argument("--emit-hue", type=float, default=None)   # 0..1 hue to glow (0.11 ~ gold), off by default
ap.add_argument("--emit-strength", type=float, default=1.5)
ap.add_argument("--save", default=None)
a = ap.parse_args(argv)

def principled_with_image(mat):
    if not mat or not mat.use_nodes:
        return None, None
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            link = n.inputs["Base Color"].links
            if link and link[0].from_node.type == "TEX_IMAGE":
                return n, link[0].from_node
    return None, None

done = 0
for mat in bpy.data.materials:
    bsdf, tex = principled_with_image(mat)
    if not bsdf:
        continue
    nt = mat.node_tree
    for n in [n for n in nt.nodes if n.label.startswith("D096_")]:
        nt.nodes.remove(n)
    x, y = tex.location
    def add(kind, label, dx, dy):
        n = nt.nodes.new(kind); n.label = label; n.location = (x + dx, y + dy); return n
    # 1. luminance of the colour map drives everything (the video's "maps from colour" idea)
    grey = add("ShaderNodeRGBToBW", "D096_grey", 300, -300)
    nt.links.new(tex.outputs["Color"], grey.inputs[0])
    # 2. bump: brighter = higher (same convention as the agent in the video)
    bump = add("ShaderNodeBump", "D096_bump", 500, -300)
    bump.inputs["Strength"].default_value = a.strength
    bump.inputs["Distance"].default_value = 0.01
    nt.links.new(grey.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    # 3. roughness: dark creases rougher (0.92), bright raised areas smoother (0.55)
    rmap = add("ShaderNodeMapRange", "D096_rough", 500, -520)
    rmap.inputs["To Min"].default_value = 0.92
    rmap.inputs["To Max"].default_value = 0.55
    nt.links.new(grey.outputs[0], rmap.inputs["Value"])
    if not bsdf.inputs["Roughness"].links:
        nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    # 4. optional emission mask by hue (embers / gold ornaments)
    if a.emit_hue is not None:
        sep = add("ShaderNodeSeparateColor", "D096_hsv", 300, -760)
        sep.mode = "HSV"
        nt.links.new(tex.outputs["Color"], sep.inputs[0])
        dist = add("ShaderNodeMath", "D096_huedist", 500, -760)
        dist.operation = "PINGPONG"  # cheap |h - target| style band
        dist.inputs[1].default_value = 0.5
        sub = add("ShaderNodeMath", "D096_hueoff", 400, -900)
        sub.operation = "SUBTRACT"; sub.inputs[1].default_value = a.emit_hue
        nt.links.new(sep.outputs[0], sub.inputs[0])
        nt.links.new(sub.outputs[0], dist.inputs[0])
        mask = add("ShaderNodeMapRange", "D096_mask", 700, -760)
        mask.inputs["From Min"].default_value = 0.04   # within ~0.04 hue = full glow
        mask.inputs["From Max"].default_value = 0.0
        nt.links.new(dist.outputs[0], mask.inputs["Value"])
        mul = add("ShaderNodeMath", "D096_emit", 900, -760)
        mul.operation = "MULTIPLY"; mul.inputs[1].default_value = a.emit_strength
        nt.links.new(mask.outputs["Result"], mul.inputs[0])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        nt.links.new(mul.outputs[0], bsdf.inputs["Emission Strength"])
    done += 1
    print(f"[D096] {mat.name}: bump/rough{' + emission' if a.emit_hue is not None else ''}")

print(f"[D096] materials updated: {done}")
if a.save:
    out = a.save if os.path.isabs(a.save) else bpy.path.abspath("//" + a.save)
    bpy.ops.wm.save_as_mainfile(filepath=out)
