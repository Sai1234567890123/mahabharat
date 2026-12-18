"""Motivated fire light with F-curve noise + halation grade, for S1E01 sc01 S11/S12 (study 029, tinynocky).
Blender 5.x, headless:
  blender -b world/hermitage/hermitage_set.blend -P fire_flicker_and_halation.py -- [--cam CAM_S11_the_lamp] [--frames 1-48] [--out //flicker/S11_]
1 Adds FX_fire_light (point light at the homa altar) and a FX_diya_light (open diya, S12), keys one value each and
  puts a Noise F-modifier on energy and on the flame objects' Z scale (his bike-stand wiggle trick, used as flicker).
2 Builds a 'halation_grade' compositor: glow blended in soft light (milky highlight roll-off), red-orange
  halation from blurred highlights, warmth offset, two grain layers (fine overlay + coarse low strength).
Renders the frame range as PNGs. Does not save the .blend. Not run in the study container (no Blender there)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--cam", default="CAM_S11_the_lamp")
ap.add_argument("--frames", default="1-48")
ap.add_argument("--out", default="//flicker/S11_")
ap.add_argument("--res", default="960x540")
a = ap.parse_args(argv)
sc = bpy.context.scene
GOLD = (1.0, 0.761, 0.478)

def noise(fcurve, scale, strength, phase):
    m = fcurve.modifiers.new("NOISE")
    m.scale, m.strength, m.phase, m.blend_type = scale, strength, phase, "ADD"
    return m

# ---- 1 motivated lights with noise -------------------------------------------------------
lights = {"FX_fire_light": ((0.0, 0.35, 0.45), 120.0), "FX_diya_light": ((0.48, -0.68, 0.12), 8.0)}  # set_cameras.md
for name, (loc, energy) in lights.items():
    ld = bpy.data.lights.get(name) or bpy.data.lights.new(name, "POINT")
    ld.color, ld.energy, ld.shadow_soft_size = GOLD, energy, 0.15
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, ld)
    if ob.name not in sc.collection.objects:
        sc.collection.objects.link(ob)
    ob.location = loc
    ld.keyframe_insert("energy", frame=1)
    fc = ld.animation_data.action.fcurves.find("energy") if hasattr(ld.animation_data.action, "fcurves") else None
    if fc is None:   # Blender 5.x layered actions: walk the channelbag
        for layer in ld.animation_data.action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    fc = cb.fcurves.find("energy") or fc
    noise(fc, scale=3.0, strength=energy * 0.35, phase=1.0)          # fast flicker
    noise(fc, scale=18.0, strength=energy * 0.15, phase=7.0)         # slow breathing on top
    print(f"[029] {name}: noise flicker on energy")

# flame meshes (names from build_hermitage.py may differ; anything with 'flame' in the name)
for ob in [o for o in bpy.data.objects if "flame" in o.name.lower() and o.type == "MESH"]:
    ob.keyframe_insert("scale", index=2, frame=1)
    act = ob.animation_data.action
    fcs = getattr(act, "fcurves", None)
    if fcs is None:
        fcs = [fc for layer in act.layers for s in layer.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        if fc.data_path == "scale" and fc.array_index == 2:
            noise(fc, scale=2.0, strength=0.18 * ob.scale.z, phase=hash(ob.name) % 50)
    print(f"[029] flame wiggle on {ob.name}")

# ---- 2 halation grade (his DaVinci steps rebuilt in the compositor) -----------------------
if hasattr(sc, "compositing_node_group"):            # Blender 5.x
    ct = bpy.data.node_groups.new("halation_grade", "CompositorNodeTree")
    sc.compositing_node_group = ct
    ct.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    out_node = ct.nodes.new("NodeGroupOutput")
else:                                                # 4.x fallback
    sc.use_nodes = True; ct = sc.node_tree; ct.nodes.clear()
    out_node = ct.nodes.new("CompositorNodeComposite")
N, L = ct.nodes.new, ct.links.new

def mix(blend, fac):
    """Colour mix node that exists in both 4.x (MixRGB) and 5.x (ShaderNodeMix in compositor)."""
    try:
        m = N("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = blend
        m.inputs["Factor"].default_value = fac
        return m, m.inputs[6], m.inputs[7], m.outputs[2]
    except RuntimeError:
        m = N("CompositorNodeMixRGB"); m.blend_type = blend; m.inputs[0].default_value = fac
        return m, m.inputs[1], m.inputs[2], m.outputs[0]

def setv(node, **kw):
    for k, v in kw.items():
        if k in node.inputs: node.inputs[k].default_value = v
        elif hasattr(node, k.lower()): setattr(node, k.lower(), v)

rl = N("CompositorNodeRLayers")
glow = N("CompositorNodeGlare")                      # glow with low threshold, wide spread
if hasattr(glow, "glare_type"): glow.glare_type = "FOG_GLOW"
setv(glow, Threshold=0.6, Size=0.8)
_, g_a, g_b, g_out = mix("SOFT_LIGHT", 0.55)         # soft light, not add: milky roll-off
L(rl.outputs["Image"], g_a); L(glow.outputs["Image"], g_b); L(rl.outputs["Image"], glow.inputs["Image"])

hl = N("CompositorNodeGlare")                        # halation: highlights only, blurred, tinted red-orange
if hasattr(hl, "glare_type"): hl.glare_type = "BLOOM" if "BLOOM" in [i.identifier for i in hl.bl_rna.properties["glare_type"].enum_items] else "FOG_GLOW"
setv(hl, Threshold=1.0, Size=0.5)
L(rl.outputs["Image"], hl.inputs["Image"])
_, t_a, t_b, t_out = mix("MULTIPLY", 1.0); t_b.default_value = (1.0, 0.35, 0.18, 1.0)
L(hl.outputs["Image"], t_a)
_, h_a, h_b, h_out = mix("SCREEN", 0.18); L(g_out, h_a); L(t_out, h_b)

_, w_a, w_b, w_out = mix("SOFT_LIGHT", 0.12); w_b.default_value = (*GOLD, 1.0)   # warmth offset
L(h_out, w_a)

# grain: two noise textures if the texture node exists in this build
last = w_out
if hasattr(bpy.types, "CompositorNodeTexture"):
    for nm, size, blend, fac in (("grain_fine", 0.02, "OVERLAY", 0.08), ("grain_coarse", 0.08, "LINEAR_LIGHT", 0.03)):
        tex = bpy.data.textures.get(nm) or bpy.data.textures.new(nm, "NOISE")
        tn = N("CompositorNodeTexture"); tn.texture = tex
        if "Scale" in tn.inputs: tn.inputs["Scale"].default_value = (1 / size,) * 3
        _, a_, b_, o_ = mix(blend, fac); L(last, a_); L(tn.outputs["Color"], b_); last = o_
L(last, out_node.inputs[0])
print("[029] halation_grade compositor built")

# ---- render ---------------------------------------------------------------------------
sc.camera = bpy.data.objects[a.cam]
w, h = (int(v) for v in a.res.split("x"))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
f0, f1 = (int(v) for v in a.frames.split("-"))
sc.frame_start, sc.frame_end = f0, f1
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = a.out
os.makedirs(os.path.dirname(bpy.path.abspath(a.out)), exist_ok=True)
bpy.ops.render.render(animation=True)
print("[029] rendered", f1 - f0 + 1, "frames to", a.out)
