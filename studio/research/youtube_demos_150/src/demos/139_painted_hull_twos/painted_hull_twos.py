"""Inverted-hull outline + painted gold/blue light ramp + stepped twos preview on a hero rig.
Blender 5.x: blender -b <rig.blend> -P painted_hull_twos.py -- --collection ALL --out <dir>
Not run in the study container (no Blender there)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--collection", default="ALL")
ap.add_argument("--hull", type=float, default=0.004, help="outline thickness, metres at 1.8 m figure height")
ap.add_argument("--no-twos", action="store_true")
ap.add_argument("--ones-frames", default="", help="e.g. 120-126 keeps this range on ones")
ap.add_argument("--out", default="//hull_test")
a = ap.parse_args(argv)

def hexrgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)

OUTLINE, SHADOW, COOL, WARM, KEY = map(hexrgb, ("#14110E", "#3E5A86", "#7F93B8", "#E9CF9A", "#FFC27A"))
SKIP = ("eye", "teeth", "tongue", "lash")

objs = [o for o in (bpy.data.objects if a.collection == "ALL" else bpy.data.collections[a.collection].all_objects)
        if o.type == "MESH" and not any(s in o.name.lower() for s in SKIP)]

# 1. outline material: emission dark umber, backface culling so only the inverted shell's back shows
om = bpy.data.materials.get("MB_outline") or bpy.data.materials.new("MB_outline")
om.use_nodes = True; om.use_backface_culling = True
nt = om.node_tree; nt.nodes.clear()
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = OUTLINE
out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs[0])

for o in objs:
    if "MB_hull" in o.modifiers:
        continue
    o.data.materials.append(om)
    m = o.modifiers.new("MB_hull", "SOLIDIFY")
    m.thickness = -a.hull * max(1.0, max(o.dimensions) / 1.8) ** 0.5   # thicker on big props, never thinner
    m.use_flip_normals = True; m.use_rim = False
    m.material_offset = len(o.data.materials) - 1

# 2. painted light ramp over each material's base colour (soft, wide, blue shadows; not a cel band)
done = set()
for o in objs:
    for slot in o.material_slots:
        mat = slot.material
        if not mat or mat in done or mat == om or not mat.use_nodes:
            continue
        done.add(mat); t = mat.node_tree
        bsdf = next((n for n in t.nodes if n.type == "BSDF_PRINCIPLED"), None)
        mo = next((n for n in t.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if not bsdf or not mo:
            continue
        s2r = t.nodes.new("ShaderNodeShaderToRGB")
        ramp = t.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp; cr.interpolation = "EASE"
        cr.elements[0].position, cr.elements[0].color = 0.0, SHADOW
        cr.elements[1].position, cr.elements[1].color = 1.0, KEY
        cr.elements.new(0.30).color = COOL
        cr.elements.new(0.55).color = WARM
        # base colour (texture or value) feeds a mix that multiplies the ramp
        mul = t.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        base_in = bsdf.inputs["Base Color"]
        if base_in.is_linked:
            t.links.new(base_in.links[0].from_socket, mul.inputs["A"])
        else:
            mul.inputs["A"].default_value = base_in.default_value
        bw = t.nodes.new("ShaderNodeRGBToBW")
        t.links.new(bsdf.outputs[0], s2r.inputs[0]); t.links.new(s2r.outputs["Color"], bw.inputs[0])
        t.links.new(bw.outputs[0], ramp.inputs["Fac"]); t.links.new(ramp.outputs["Color"], mul.inputs["B"])
        emit = t.nodes.new("ShaderNodeEmission"); t.links.new(mul.outputs["Result"], emit.inputs["Color"])
        t.links.new(emit.outputs[0], mo.inputs["Surface"])

# 3. twos: stepped F-curve modifier on armature actions; optional range on ones
if not a.no_twos:
    lo, hi = (int(x) for x in a.ones_frames.split("-")) if a.ones_frames else (None, None)
    for arm in [o for o in bpy.data.objects if o.type == "ARMATURE" and o.animation_data and o.animation_data.action]:
        act = arm.animation_data.action
        curves = getattr(act, "fcurves", None) or [fc for layer in getattr(act, "layers", [])
                                                  for strip in layer.strips for bag in strip.channelbags
                                                  for fc in bag.fcurves]   # Blender 5 slotted actions
        for fc in curves:
            if lo is None:
                st = fc.modifiers.new("STEPPED"); st.frame_step = 2
                continue
            # twos before the ones range and after it; the range itself stays on ones
            before = fc.modifiers.new("STEPPED"); before.frame_step = 2
            before.use_frame_end = True; before.frame_end = lo - 1
            after = fc.modifiers.new("STEPPED"); after.frame_step = 2
            after.use_frame_start = True; after.frame_start = hi + 1

# 4. preview still + save copy
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng; break
    except TypeError:
        pass
sc.render.resolution_x, sc.render.resolution_y = 960, 540
outdir = bpy.path.abspath(a.out); os.makedirs(outdir, exist_ok=True)
if sc.camera:
    sc.render.filepath = os.path.join(outdir, "painted_hull.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, os.path.basename(bpy.data.filepath or "rig.blend")
                                                  .replace(".blend", "_painted_hull.blend")), copy=True)
print("hull on", len(objs), "meshes; ramp on", len(done), "materials")
