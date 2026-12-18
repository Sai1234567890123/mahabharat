"""Card forest + rim lights for the hermitage set (study 027, "fake far trees with image cards").
Blender 5.x, headless:
  blender -b world/hermitage/hermitage_set.blend -P card_forest.py -- [--count 160] [--rim] [--save out.blend]
Builds a ring of camera-facing tree cards 14-40 m from the altar, tinted toward our blue shadow with distance
(aerial perspective), so wides S01/S03/S06 get a deep forest for almost no render cost.
Not run in the study container (no Blender there)."""
import bpy, sys, math, random, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--count", type=int, default=160)
ap.add_argument("--rmin", type=float, default=14.0)
ap.add_argument("--rmax", type=float, default=40.0)
ap.add_argument("--rim", action="store_true", help="add rim lights behind the Vyasa and Ganesha mats")
ap.add_argument("--save", default="")
ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args(argv)
random.seed(a.seed)

GOLD = (1.0, 0.761, 0.478)      # bible key  #FFC27A
BLUE = (0.243, 0.353, 0.525)    # bible shadow #3E5A86
CENTRE = Vector((0.0, 0.35, 0.0))  # homa altar, sc01/set_cameras.md
OPEN_SKY = (-25, 25)            # keep the sky above/behind the altar clear (deg around +Y) for Brahma (S03, S05)

def make_silhouette(name, size=256, blobs=26):
    """Procedural canopy silhouette: soft circles over a trunk. Replace with a Krita painting later."""
    img = bpy.data.images.get(name) or bpy.data.images.new(name, size, size, alpha=True)
    px = [0.0] * (size * size * 4)
    circles = [(random.uniform(0.25, 0.75) * size, random.uniform(0.45, 0.9) * size,
                random.uniform(0.08, 0.2) * size) for _ in range(blobs)]
    for y in range(size):
        for x in range(size):
            a_ = 0.0
            if abs(x - size / 2) < size * 0.035 and y < size * 0.5:
                a_ = 1.0                                   # trunk
            for cx, cy, r in circles:
                d = math.hypot(x - cx, y - cy)
                if d < r:
                    a_ = max(a_, min(1.0, (r - d) / (r * 0.25)))
            i = (y * size + x) * 4
            shade = 0.55 + 0.45 * (y / size)               # lighter crown, darker base
            px[i:i + 4] = [0.18 * shade, 0.26 * shade, 0.14 * shade, a_]
    img.pixels = px
    img.pack()
    return img

def card_material(img, depth):
    """Emission-free, lit card; colour mixed toward blue shadow with depth 0..1."""
    m = bpy.data.materials.new(f"M_card_d{int(depth*10)}")
    m.use_nodes = True
    try:
        m.surface_render_method = "DITHERED"     # EEVEE (Blender 4.2+) alpha
    except AttributeError:
        m.blend_method = "HASHED"
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.25 + 0.6 * depth
    mix.inputs["B"].default_value = (*BLUE, 1.0)
    nt.links.new(tex.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 1.0
    return m

coll = bpy.data.collections.get("CARD_FOREST") or bpy.data.collections.new("CARD_FOREST")
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)
for ob in list(coll.objects):            # re-run replaces only our own objects
    bpy.data.objects.remove(ob, do_unlink=True)

sils = [make_silhouette(f"IMG_tree_card_{i}") for i in range(3)]
mats = {}
placed = 0
tries = 0
while placed < a.count and tries < a.count * 10:
    tries += 1
    ang = random.uniform(0, 360)
    rel = (ang - 90 + 180) % 360 - 180               # angle measured from +Y
    if OPEN_SKY[0] < rel < OPEN_SKY[1] and random.random() < 0.85:
        continue                                      # thin the trees behind the altar
    r = random.uniform(a.rmin, a.rmax)
    depth = (r - a.rmin) / (a.rmax - a.rmin)
    h = random.uniform(7.0, 14.0)
    pos = CENTRE + Vector((r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang)), 0))
    key = (placed % 3, round(depth, 1))
    if key not in mats:
        mats[key] = card_material(sils[key[0]], key[1])
    me = bpy.data.meshes.new("card")
    w = h * random.uniform(0.7, 1.0)
    me.from_pydata([(-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, h), (-w/2, 0, h)], [], [(0, 1, 2, 3)])
    me.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    me.materials.append(mats[key])
    ob = bpy.data.objects.new(f"CARD_tree_{placed:03d}", me)
    ob.location = pos
    face = (CENTRE - pos); face.z = 0
    ob.rotation_euler = (0, 0, math.atan2(face.y, face.x) - math.pi / 2)   # card faces the altar
    ob.visible_shadow = False                         # far cards cast no shadow (cheap, no flicker)
    coll.objects.link(ob)
    placed += 1
print(f"[027] placed {placed} tree cards in CARD_FOREST")

if a.rim:
    for name, x in (("Vyasa", -1.45), ("Ganesha", 1.45)):
        ld = bpy.data.lights.new(f"LGT_rim_{name}", "AREA")
        ld.energy, ld.size, ld.color = 60.0, 0.6, GOLD
        lo = bpy.data.objects.new(f"LGT_rim_{name}", ld)
        lo.location = (x * 1.25, 1.6, 1.4)            # behind and above the mat
        tgt = Vector((x, 0.08, 0.6))
        lo.rotation_euler = (tgt - lo.location).to_track_quat("-Z", "Y").to_euler()
        coll.objects.link(lo)
    print("[027] rim lights added for Vyasa and Ganesha mats")

if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(a.save), copy=True)
    print("[027] saved", a.save)
