"""Our step 10/11 render-and-comp template, built the way a film compositor expects it (study 046, Crafthive:
compositors receive CG broken into layers and AOVs, isolate anything with Cryptomatte, denoise the plate and add
grain back uniformly, then finish with bloom, halation, chromatic aberration, lens dirt and animated grain).

Blender 5.x, inside a shot .blend:
  blender -b <shot.blend> -P aov_photo_stack.py -- --out C:/Users/dharm/MahabharatBuild/renders/S09 [--frames 1-144] [--render]
1 Render setup: view layers CHAR (characters), FX (2D FX planes / particles), PLATE (set and matte paintings) by
  collection name, each with Cryptomatte object + material, Z, Mist, DiffCol, DiffDir, Glossy, Emission, AO, and
  denoising data; multilayer EXR output, one file per frame.
2 Compositor: merges PLATE < CHAR < FX, then the "photography" finishing stack from pipeline step 11:
  Glare fog-glow on energy only (threshold above skin values; bible: glow on energy, sun, fire only),
  halation (blurred bright red channel added back), Lens Distortion dispersion for edge colour offset, an
  Ellipse-mask vignette, and animated grain (noise texture, new seed each frame) applied LAST and uniformly.
Collection names default to CHAR / FX / PLATE; pass --char, --fx, --plate to match the shot. Not run here."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--char", default="CHAR"); ap.add_argument("--fx", default="FX"); ap.add_argument("--plate", default="PLATE")
ap.add_argument("--frames", default="")
ap.add_argument("--glow-threshold", type=float, default=1.6, help="scene-linear; skin and armour stay below")
ap.add_argument("--grain", type=float, default=0.035)
ap.add_argument("--render", action="store_true")
a = ap.parse_args(argv)
sc = bpy.context.scene
if a.frames:
    sc.frame_start, sc.frame_end = (int(x) for x in a.frames.split("-"))

# ---- 1 view layers per element, AOVs, cryptomatte ----------------------------------------------------------------
roles = {"PLATE": a.plate, "CHAR": a.char, "FX": a.fx}
base = sc.view_layers[0]
layers = {}
for role, colname in roles.items():
    vl = sc.view_layers.get(role) or sc.view_layers.new(role)
    for lc in vl.layer_collection.children:                       # only this role's collection renders here,
        own = lc.name == colname                                   # but CHAR and FX keep the plate as a holdout
        hold = role != "PLATE" and lc.name == a.plate              # so set foreground still occludes them
        lc.exclude = not (own or hold)
        lc.holdout = hold
    vl.use_pass_z = vl.use_pass_mist = True
    vl.use_pass_diffuse_color = vl.use_pass_diffuse_direct = True
    vl.use_pass_glossy_direct = vl.use_pass_emit = vl.use_pass_ambient_occlusion = True
    vl.use_pass_cryptomatte_object = vl.use_pass_cryptomatte_material = True
    vl.pass_cryptomatte_depth = 4
    if hasattr(vl, "cycles"):
        vl.cycles.denoising_store_passes = True
    layers[role] = vl
base.use = False                                                    # the three role layers replace the default
sc.render.film_transparent = True
setattr(sc.render.image_settings, "media_type", "MULTI_LAYER_IMAGE") if hasattr(sc.render.image_settings, "media_type") else None; sc.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"
sc.render.image_settings.color_depth = "16"
sc.render.filepath = os.path.join(a.out, "exr", "shot_####")

# ---- 2 compositor ------------------------------------------------------------------------------------------------
if hasattr(sc, "compositing_node_group"):
    tree = bpy.data.node_groups.new("PHOTO_STACK_046", "CompositorNodeTree"); sc.compositing_node_group = tree
else:
    sc.use_nodes = True; tree = sc.node_tree
N, L = tree.nodes, tree.links
N.clear()

def node(*types, **props):
    for t in types:
        try:
            n = N.new(t)
            for k, v in props.items():
                setattr(n, k, v)
            return n
        except (RuntimeError, AttributeError):
            continue
    raise RuntimeError(types)

def over(bg, fg):
    m = node("CompositorNodeAlphaOver")
    L.new(bg, m.inputs[1]); L.new(fg, m.inputs[2])
    return m.outputs[0]

rl = {}
for role, vl in layers.items():
    r = node("CompositorNodeRLayers"); r.scene = sc; r.layer = vl.name; rl[role] = r
img = over(over(rl["PLATE"].outputs["Image"], rl["CHAR"].outputs["Image"]), rl["FX"].outputs["Image"])

glow = node("CompositorNodeGlare")                     # energy-only bloom: threshold above lit skin/armour
glow.glare_type = "FOG_GLOW"
try:
    glow.threshold, glow.size = a.glow_threshold, 8
except AttributeError:
    glow.inputs["Threshold"].default_value = a.glow_threshold
L.new(img, glow.inputs[0]); img = glow.outputs[0]

sep = node("CompositorNodeSeparateColor"); L.new(img, sep.inputs[0])   # halation: red bleeds around hot spots
blur = node("CompositorNodeBlur"); blur.size_x = blur.size_y = 24
L.new(sep.outputs[0], blur.inputs[0])
hal = node("CompositorNodeMixRGB", "ShaderNodeMix")
try:
    hal.blend_type = "ADD"; hal.inputs[0].default_value = 0.08; L.new(img, hal.inputs[1]); L.new(blur.outputs[0], hal.inputs[2]); img = hal.outputs[0]
except (AttributeError, IndexError, TypeError):
    pass

lens = node("CompositorNodeLensdist")                  # slight colour offset toward the frame edges
try:
    lens.use_fit = True; lens.inputs["Dispersion"].default_value = 0.008
except (AttributeError, KeyError):
    pass
L.new(img, lens.inputs[0]); img = lens.outputs[0]

ell = node("CompositorNodeEllipseMask"); ell.width, ell.height = 1.15, 1.15
vb = node("CompositorNodeBlur"); vb.size_x = vb.size_y = 200; L.new(ell.outputs[0], vb.inputs[0])
vig = node("CompositorNodeMixRGB", "ShaderNodeMix")
try:
    vig.blend_type = "MULTIPLY"; vig.inputs[0].default_value = 0.35; L.new(img, vig.inputs[1]); L.new(vb.outputs[0], vig.inputs[2]); img = vig.outputs[0]
except (AttributeError, IndexError, TypeError):
    pass

tex = bpy.data.textures.get("GRAIN_046") or bpy.data.textures.new("GRAIN_046", "NOISE")   # animated grain, last
try:
    gt = node("CompositorNodeTexture"); gt.texture = tex
    gt.inputs["Offset"].driver_add("default_value", 0).driver.expression = "frame * 7.31"
    gr = node("CompositorNodeMixRGB", "ShaderNodeMix"); gr.blend_type = "OVERLAY"; gr.inputs[0].default_value = a.grain
    L.new(img, gr.inputs[1]); L.new(gt.outputs[1], gr.inputs[2]); img = gr.outputs[0]
except Exception as e:
    print("[046] grain skipped:", e)

try:
    comp = node("CompositorNodeComposite"); L.new(img, comp.inputs[0])
except RuntimeError:
    go = node("NodeGroupOutput"); tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); L.new(img, go.inputs[0])
print("[046] view layers %s, EXR to %s, photo stack built" % (list(layers), sc.render.filepath))
if a.render:
    bpy.ops.render.render(animation=True)
