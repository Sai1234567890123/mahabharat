"""Onion-skin ghosts of a rig's key poses, rendered as one still and as a key strip (study 014).
Blender 5.x:  blender -b <shot.blend> -P onion_sheet.py -- --mesh <posed mesh> --keys 1,25,49 [--camera CAM] [--out dir/name]
Not run in the study container (no Blender there)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--mesh", required=True, help="the skinned mesh object to ghost")
ap.add_argument("--keys", required=True, help="key frames, comma separated")
ap.add_argument("--camera", default="")
ap.add_argument("--out", default="//onion/shot")
ap.add_argument("--keep", action="store_true")
a = ap.parse_args(argv)

scene = bpy.context.scene
src = bpy.data.objects[a.mesh]
keys = [int(k) for k in a.keys.split(",")]
if a.camera:
    scene.camera = bpy.data.objects[a.camera]
BLUE, GOLD = (0.22, 0.30, 0.52), (0.86, 0.62, 0.25)      # bible: blue shadow -> gold key
out = bpy.path.abspath(a.out)
os.makedirs(os.path.dirname(out), exist_ok=True)
try:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError:
    scene.render.engine = "BLENDER_EEVEE"
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False

coll = bpy.data.collections.new("ONION")
scene.collection.children.link(coll)


def ghost_mat(i, n):
    t = i / max(1, n - 1)
    col = tuple(BLUE[c] + (GOLD[c] - BLUE[c]) * t for c in range(3))
    alpha = 1.0 if i == n - 1 else 0.25 + 0.35 * t
    m = bpy.data.materials.new(f"onion_{i}")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader"); mix.inputs["Fac"].default_value = alpha
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], outn.inputs["Surface"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"                  # EEVEE Next transparency
    return m


# 1. bake one posed copy per key frame
ghosts = []
for i, f in enumerate(keys):
    scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(dg), depsgraph=dg)
    me.materials.clear(); me.materials.append(ghost_mat(i, len(keys)))
    g = bpy.data.objects.new(f"onion_f{f:04d}", me)
    g.matrix_world = src.matrix_world.copy()
    coll.objects.link(g); ghosts.append(g)

# 2. all ghosts at once, from the shot camera, original hidden
src.hide_render = True
scene.frame_set(keys[-1])
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.render.filepath = out + "_onion.png"
bpy.ops.render.render(write_still=True)

# 3. key strip: one ghost visible per tile, tiles joined side by side
W, H = 320, 180
scene.render.resolution_x, scene.render.resolution_y = W, H
tiles = []
for g in ghosts:
    for o in ghosts:
        o.hide_render = o is not g
    p = f"{out}_tile_{g.name}.png"
    scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    tiles.append((p, g.name.split("_f")[1]))

strip = bpy.data.images.new("key_strip", W * len(tiles), H)
px = [0.0] * (W * len(tiles) * H * 4)
for ti, (p, _) in enumerate(tiles):
    im = bpy.data.images.load(p)
    src_px = list(im.pixels)
    for y in range(H):
        row = src_px[y * W * 4:(y + 1) * W * 4]
        start = (y * W * len(tiles) + ti * W) * 4
        px[start:start + W * 4] = row
strip.pixels = px
strip.filepath_raw = out + "_keys.png"; strip.file_format = "PNG"; strip.save()
print("key strip frames:", [f for _, f in tiles], "(labels: frame numbers are in the tile file names)")

# 4. tidy up
src.hide_render = False
if not a.keep:
    for g in ghosts:
        bpy.data.objects.remove(g, do_unlink=True)
    bpy.data.collections.remove(coll)
print("wrote", out + "_onion.png", out + "_keys.png")
