"""Free matte for sai's phone reference clips: Blender compositor Keying -> RGBA PNG sequence. Blender 5.x, headless.

Study 110 (Alex Villabon, LTX 2.5 Alpha Gen LoRA): an AI model now pulls stable mattes from any video, but it needs a
large GPU (sai's GTX 1650 has 4 GB) and we never film plates for finals. Our real need is smaller: step 8 uses phone
video of sai acting a move as reference. Shot against a plain green or blue cloth, Blender's own Keying node gives a
good enough matte for free; the matted clip then sits in the shot camera as a ghost (ref_ghost_plane.py).

  blender -b -P key_phone_ref.py -- --clip sai_vyasa_s02.mp4 --out refs\\s02_ghost\\ [--screen 0.1,0.6,0.2] [--frames 1-121]
Frame counts: keep reference clips to 8n+1 frames (97, 121, 145) so the same clip can also go to an AI matte later.
"""
import os, sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

CLIP, OUT = opt("--clip"), opt("--out")
SCREEN = [float(x) for x in opt("--screen", "0.1,0.6,0.2").split(",")] + [1.0]
os.makedirs(OUT, exist_ok=True)

sc = bpy.context.scene
clip = bpy.data.movieclips.load(os.path.abspath(CLIP))
sc.frame_start = 1
sc.frame_end = clip.frame_duration
if opt("--frames"):
    a, b = opt("--frames").split("-"); sc.frame_start, sc.frame_end = int(a), int(b)
sc.render.resolution_x, sc.render.resolution_y = clip.size[0], clip.size[1]
sc.render.fps = int(round(clip.fps)) if clip.fps else 30

# Blender 5.x keeps the compositor in a node group; 4.x used scene.node_tree
if hasattr(sc, "compositing_node_group"):
    nt = bpy.data.node_groups.new("ref_key", "CompositorNodeTree"); sc.compositing_node_group = nt
    nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    out = nt.nodes.new("NodeGroupOutput")
else:
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); out = nt.nodes.new("CompositorNodeComposite")
src = nt.nodes.new("CompositorNodeMovieClip"); src.clip = clip
key = nt.nodes.new("CompositorNodeKeying")
for name, val in (("Key Color", SCREEN),):
    if name in key.inputs: key.inputs[name].default_value = val
    elif hasattr(key, "key_color"): key.key_color = val
# soften the edge and kill spill a little; values are a start, tune per clip
for attr, val in (("clip_black", 0.15), ("clip_white", 0.85), ("edge_kernel_radius", 3), ("despill_factor", 1.0)):
    if hasattr(key, attr): setattr(key, attr, val)
nt.links.new(src.outputs["Image"], key.inputs["Image"])
nt.links.new(key.outputs["Image"], out.inputs[0])

sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = os.path.join(OUT, "ref_")
sc.render.use_compositing = True; sc.render.use_sequencer = False
bpy.ops.render.render(animation=True)
print(f"keyed {sc.frame_end - sc.frame_start + 1} frames -> {OUT}")
