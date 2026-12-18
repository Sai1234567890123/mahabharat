"""Palette atlas: many flat MAT_* slots -> one palette image + one material (study 016).
Blender 5.x:  blender -b <kit.blend> -P palette_atlas.py -- [--palette p.json] [--reuse-uv] [--out dir/name]
Not run in the study container (no Blender there)."""
import bpy, bmesh, sys, os, json, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--palette", default="", help="JSON {slot: [r,g,b]}; default = current slot colours")
ap.add_argument("--reuse-uv", action="store_true", help="only rewrite the palette image")
ap.add_argument("--out", default="//palette/kit")
a = ap.parse_args(argv)

GRID, CELL = 16, 16                                     # 16x16 swatches of 16 px = 256 px image
out = bpy.path.abspath(a.out)
os.makedirs(os.path.dirname(out), exist_ok=True)

# 1. palette: from JSON, else from the existing MAT_* base colours
if a.palette:
    pal = json.load(open(bpy.path.abspath(a.palette)))
    name = pal.pop("name", "custom")
else:
    name = "kit"
    pal = {}
    for m in bpy.data.materials:
        if m.name.startswith("MAT_") and m.use_nodes:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b:
                pal[m.name] = list(b.inputs["Base Color"].default_value)[:3]
    pal.setdefault("KEY_Gold", [0.86, 0.62, 0.25]); pal.setdefault("SHADOW_Blue", [0.22, 0.30, 0.52])
slots = sorted(pal)
index = {s: i for i, s in enumerate(slots)}
size = GRID * CELL
img = bpy.data.images.get("PaletteAtlas") or bpy.data.images.new("PaletteAtlas", size, size)
px = [0.0] * (size * size * 4)
for s, i in index.items():
    cx, cy = i % GRID, i // GRID
    r, g, b = pal[s]
    for y in range(cy * CELL, (cy + 1) * CELL):
        for x in range(cx * CELL, (cx + 1) * CELL):
            k = (y * size + x) * 4
            px[k:k + 4] = (r, g, b, 1.0)
img.pixels = px
img_path = os.path.join(os.path.dirname(out), f"palette_{name}.png")
img.filepath_raw = img_path; img.file_format = "PNG"; img.save()
print("palette", img_path, len(slots), "swatches")


def swatch_uv(i):
    return ((i % GRID + 0.5) / GRID, (i // GRID + 0.5) / GRID)


# one shared material: Image (Closest) -> Base Color
pm = bpy.data.materials.get("MAT_Palette") or bpy.data.materials.new("MAT_Palette")
pm.use_nodes = True
nt = pm.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
tex.image = img; tex.interpolation = "Closest"
uvn = next((n for n in nt.nodes if n.type == "UVMAP"), None) or nt.nodes.new("ShaderNodeUVMap")
uvn.uv_map = "PaletteUV"
nt.links.new(uvn.outputs["UV"], tex.inputs["Vector"])
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.8

if a.reuse_uv:
    bpy.ops.wm.save_as_mainfile(filepath=out + "_palette.blend", copy=True)
    raise SystemExit

# 2. per mesh: PaletteUV on swatch centres, slot_id attribute, one material
before = {m.name for o in bpy.data.objects if o.type == "MESH" for m in o.data.materials if m}
converted = skipped = 0
for me in {o.data for o in bpy.data.objects if o.type == "MESH"}:
    names = [m.name if m else "" for m in me.materials]
    if not names or any(n not in index for n in names):
        skipped += 1                                    # unknown slot (hero, TRELLIS prop): leave alone
        continue
    bm = bmesh.new(); bm.from_mesh(me)
    uv = bm.loops.layers.uv.get("PaletteUV") or bm.loops.layers.uv.new("PaletteUV")
    sid = bm.faces.layers.int.get("slot_id") or bm.faces.layers.int.new("slot_id")
    for f in bm.faces:
        i = index[names[f.material_index]]
        f[sid] = i
        u = swatch_uv(i)
        for l in f.loops:
            l[uv].uv = u                                # the video's "scale UVs to 0, drop on the swatch"
        f.material_index = 0
    bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(pm)
    converted += 1

bpy.ops.wm.save_as_mainfile(filepath=out + "_palette.blend", copy=True)
print(f"meshes converted {converted}, skipped {skipped}; materials {len(before)} -> 1 (MAT_Palette)")
