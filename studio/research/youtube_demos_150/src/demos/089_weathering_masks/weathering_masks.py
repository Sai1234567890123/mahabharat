"""Weathering masks on an existing PBR material (study 089, Blender Guru "How to Texture in Blender").

Rebuilds the video's layer stack on one of our hermitage props without touching the source textures:
  1. AO map multiplied into base colour (only if an AO image is found)
  2. displacement map drives height through "Displacement and Bump"; a normal map on the same
     material is unplugged so the detail is not counted twice
  3. noise-masked hue/value shift to break tiling repetition
  4. painted masks (colour attributes) sharpened by the texture's own height with a Color Burn mix:
       soot  -> dark soot in the crevices (around the fire)
       ash   -> pale ash / lime bloom on the raised parts (the video's efflorescence)
       wet   -> lower roughness (the video's leak pattern; ghee and water spills here)
     soot also subtracts a little height (the video's spalling trick)
Masks start black, so the look is unchanged until sai paints them in Vertex Paint mode.

  blender -b hermitage_set.blend -P weathering_masks.py -- --object Homa_Kunda [--subdiv 3]
Blender 5.x. Saves <file>_weathered.blend next to the input.
"""
import argparse
import sys

import bpy

MASKS = ("soot", "ash", "wet")


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--object", default="", help="object name or part of it (default: first mesh with 'kunda' or 'altar' in its name)")
    p.add_argument("--subdiv", type=int, default=3, help="simple subdivision levels so vertex paint has resolution")
    return p.parse_args(argv)


def find_object(name):
    keys = [name.lower()] if name else ["kunda", "altar"]
    for ob in bpy.data.objects:
        if ob.type == "MESH" and any(k in ob.name.lower() for k in keys):
            return ob
    raise SystemExit(f"no mesh object matching {keys}")


def mix(nt, blend, fac=1.0):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    n.blend_type = blend
    n.inputs[0].default_value = fac
    return n  # inputs[6]=A, inputs[7]=B, outputs[2]=Result


def image_by_hint(nt, hints):
    for n in nt.nodes:
        if n.type == "TEX_IMAGE" and n.image and any(h in n.image.name.lower() for h in hints):
            return n
    return None


def ensure_masks(ob, levels):
    me = ob.data
    for m in MASKS:
        if m not in me.color_attributes:
            me.color_attributes.new(m, "BYTE_COLOR", "POINT")  # starts black = no effect
    if levels and not any(md.type == "SUBSURF" for md in ob.modifiers):
        md = ob.modifiers.new("weather_res", "SUBSURF")
        md.subdivision_type = "SIMPLE"  # keep the shape, just add vertices to paint on
        md.levels = md.render_levels = levels


def build(mat):
    nt = mat.node_tree
    L = nt.links.new
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    base_in, rough_in = bsdf.inputs["Base Color"], bsdf.inputs["Roughness"]
    base_src = base_in.links[0].from_socket if base_in.is_linked else None
    if base_src is None:  # flat colour: feed it through an RGB node so the stack still works
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = base_in.default_value
        base_src = rgb.outputs[0]

    # 1. AO multiply (non-colour data, factor 1).
    ao = image_by_hint(nt, ("_ao", "ambient", "occlusion"))
    col = base_src
    if ao:
        ao.image.colorspace_settings.name = "Non-Color"
        m = mix(nt, "MULTIPLY")
        L(col, m.inputs[6]); L(ao.outputs[0], m.inputs[7]); col = m.outputs[2]

    # 2. Height: displacement map only; drop the normal map so detail is not doubled.
    disp_img = image_by_hint(nt, ("disp", "height"))
    height = None
    if disp_img:
        disp_img.image.colorspace_settings.name = "Non-Color"
        height = disp_img.outputs[0]
        for link in list(bsdf.inputs["Normal"].links):
            nt.links.remove(link)
        mat.displacement_method = "BOTH"  # true displacement + bump for the fine detail

    # 3. Break repetition: big soft noise drives a small hue/value shift.
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.45, 0.6  # handles = mask feather
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Hue"].default_value = 0.52  # a touch warmer
    hsv.inputs["Value"].default_value = 0.85
    L(noise.outputs["Fac"], ramp.inputs[0]); L(ramp.outputs[0], hsv.inputs["Fac"]); L(col, hsv.inputs["Color"])
    col = hsv.outputs[0]

    def painted(name, invert_height=False):
        """Colour attribute mask, edge-broken by the texture's own height (Color Burn trick)."""
        attr = nt.nodes.new("ShaderNodeVertexColor")
        attr.layer_name = name
        if height is None:
            return attr.outputs[0]
        burn = mix(nt, "BURN")
        src = height
        if invert_height:  # crevices = low height
            inv = nt.nodes.new("ShaderNodeInvert")
            L(height, inv.inputs[1]); src = inv.outputs[0]
        L(attr.outputs[0], burn.inputs[6]); L(src, burn.inputs[7])
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.35, 0.55
        L(burn.outputs[2], r.inputs[0])
        return r.outputs[0]

    # 4a. Soot in the crevices.
    soot = painted("soot", invert_height=True)
    m = mix(nt, "MIX"); m.inputs[7].default_value = (0.03, 0.025, 0.02, 1)
    L(soot, m.inputs[0]); L(col, m.inputs[6]); col = m.outputs[2]
    # 4b. Ash / lime bloom on the high points.
    ash = painted("ash")
    m = mix(nt, "SCREEN"); m.inputs[7].default_value = (0.85, 0.82, 0.76, 1)
    L(ash, m.inputs[0]); L(col, m.inputs[6]); col = m.outputs[2]
    L(col, base_in)

    # 4c. Wet / ghee: pull roughness down where painted.
    wet = painted("wet")
    r_mix = mix(nt, "MIX"); r_mix.inputs[7].default_value = (0.15, 0.15, 0.15, 1)
    if rough_in.is_linked:
        L(rough_in.links[0].from_socket, r_mix.inputs[6])
    else:
        r_mix.inputs[6].default_value = (rough_in.default_value,) * 3 + (1,)
    L(wet, r_mix.inputs[0]); L(r_mix.outputs[2], rough_in)

    # 4d. Spalling: soot areas sink a little.
    if height is not None:
        sub = mix(nt, "SUBTRACT", 0.3)
        L(height, sub.inputs[6]); L(soot, sub.inputs[7])
        disp = nt.nodes.new("ShaderNodeDisplacement")
        disp.inputs["Scale"].default_value = 0.02  # metres; tune per prop
        L(sub.outputs[2], disp.inputs["Height"]); L(disp.outputs[0], out.inputs["Displacement"])


def main():
    a = args()
    ob = find_object(a.object)
    ensure_masks(ob, a.subdiv)
    done = set()
    for slot in ob.material_slots:
        mat = slot.material
        if mat and mat.use_nodes and mat.name not in done:
            # work on a copy so other props sharing the material stay clean
            slot.material = mat.copy(); slot.material.name = mat.name + "_weathered"
            build(slot.material); done.add(mat.name)
    print("weathered", ob.name, sorted(done))
    if bpy.data.filepath:
        path = bpy.data.filepath.replace(".blend", "_weathered.blend")
        bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)
        print("saved", path)


main()
