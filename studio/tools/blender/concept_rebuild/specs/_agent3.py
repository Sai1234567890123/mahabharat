"""Agent 3 helpers.

similarity.sheet_cells assumes 9:16 cells, so landscape (16:9 source) contact sheets split into ~4 tall rows that
each straddle 2-3 real frame rows. These helpers crop / score with an explicit row count instead (look only; crops go
to /home/user/scratch/cells).

    python3 specs/_agent3.py crop SHEET ROWS R C OUT
    python3 specs/_agent3.py score OURS.png SHEET ROWS R C
"""
import math
import sys


def cells(sheet_path, rows, cols=10):
    from PIL import Image
    im = Image.open(sheet_path)
    W, H = im.size
    cw, ch = W / cols, H / rows
    return {(r, c): im.crop((int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch)))
            for r in range(rows) for c in range(cols)}


def crop(sheet_path, rows, rc, out, height=480):
    from PIL import Image
    cell = cells(sheet_path, rows)[tuple(rc)]
    w, h = cell.size
    cell.resize((int(w * height / h), height), Image.LANCZOS).save(out)
    return out


def score(ours, sheet_path, rows, rc):
    from PIL import Image
    import similarity as s
    o = Image.open(ours)
    a = o.size[0] / o.size[1]
    return s.compare(s.features(o, a), s.features(cells(sheet_path, rows)[tuple(rc)], a))


def disc_fan(k, center, r, n, m, rot=(0, 0, 0), name="fan"):
    """n thin flat discs laid as a ring of overlapping petals (mandala / plate stacks)"""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        out.append(k.disc(f"{name}{i}", r, (center[0] + math.cos(a) * r * 0.9, center[1] + math.sin(a) * r * 0.9,
                                             center[2] + 0.002 * i), m, rot=rot, seg=32))
    return out


if __name__ == "__main__":
    import pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
    cmd = sys.argv[1]
    if cmd == "crop":
        print(crop(sys.argv[2], int(sys.argv[3]), (int(sys.argv[4]), int(sys.argv[5])), sys.argv[6]))
    elif cmd == "score":
        print(score(sys.argv[2], sys.argv[3], int(sys.argv[4]), (int(sys.argv[5]), int(sys.argv[6]))))


def no_hero_subsurf():
    """hero bodies carry a render-level-1 subsurf that pushes a 2-hero scene past ~8 GB at render (OOM next to other
    agents); without it the same scene peaks ~1.4 GB. Fine for mid/wide shots."""
    import bpy
    for o in bpy.data.objects:
        for md in getattr(o, "modifiers", []):
            if md.type == "SUBSURF" and o.name.split("_")[0] in ("ARJUNA", "KARNA", "KRISHNA"):
                md.render_levels = 0


def score_rot(ours, sheet_path, rc, angle=90, cols=10):
    """some portrait reel sheets hold landscape frames turned on their side: score against the cell turned upright"""
    from PIL import Image
    import similarity as s
    o = Image.open(ours)
    a = o.size[0] / o.size[1]
    cell = dict(s.sheet_cells(Image.open(sheet_path), cols))[tuple(rc)].rotate(angle, expand=True)
    return s.compare(s.features(o, a), s.features(cell, a))


def pine(k, loc, h=14.0, r=2.6, bark=None, needle=None, snow=None, seed=0, name="pine", tiers=6):
    """snowy conifer: tall trunk with stacked needle cones, each capped with a white snow cone"""
    rnd = __import__("random").Random(seed)
    x, y, z = loc
    P = [k.cyl(name + "_trunk", 0.32 * h / 14, h, (0, 0, 0), bark, seg=10, r2=0.12 * h / 14)]
    S = []
    for i in range(tiers):
        f = i / tiers
        zz = h * (0.38 + 0.58 * f)
        rr = r * (1 - 0.8 * f) * rnd.uniform(0.85, 1.1)
        P.append(k.cyl(f"{name}_n{i}", rr, h * 0.16, (0, 0, zz), needle, seg=9, r2=rr * 0.15))
        if snow is not None:
            S.append(k.cyl(f"{name}_s{i}", rr * 0.85, h * 0.07, (0, 0, zz + h * 0.07), snow, seg=9, r2=rr * 0.12))
    t = k.join(P + S, name)
    t.location = loc
    return t


def boar(k, loc, face=0.0, m=None, s=1.0, name="boar"):
    """dark charging boar from primitives (faces -Y before face)"""
    P = [k.sphere(name + "_body", 0.55 * s, (0, 0, 0.75 * s), m, seg=14, scale=(0.75, 1.5, 0.85)),
         k.sphere(name + "_hump", 0.45 * s, (0, -0.35 * s, 1.0 * s), m, seg=12, scale=(0.8, 1.1, 0.8)),
         k.sphere(name + "_head", 0.32 * s, (0, -0.95 * s, 0.72 * s), m, seg=12, scale=(0.8, 1.3, 0.9)),
         k.cyl(name + "_snout", 0.13 * s, 0.25 * s, (0, -1.25 * s, 0.62 * s), m, seg=8, rot=(80, 0, 0))]
    for sx in (-1, 1):
        for sy in (-0.45, 0.45):
            P.append(k.cyl(f"{name}_leg{sx}{sy}", 0.08 * s, 0.5 * s, (sx * 0.22 * s, sy * s, 0.05 * s), m, seg=6,
                           rot=(25 * (1 if sy < 0 else -1), 0, 0)))
    b = k.join(P, name)
    b.location = loc
    b.rotation_euler = (0, 0, math.radians(face))
    return b


def boat(k, loc, length=4.2, beam=1.3, face=0.0, wood=None, rim=None, deck=None, name="boat"):
    """small open wooden boat along +X (before face): bowl hull (lower half ellipsoid, solidified), floorboard deck at
    z=0.15, gunwale ring at z=0.55, raised prow and stern posts. Seat people at z=0.15."""
    import bmesh
    L, B = length, beam
    h = k.sphere(name + "_hull", 1.0, (0, 0, 0.55), wood, seg=32, scale=(L / 2, B / 2, 0.75))
    bm = bmesh.new(); bm.from_mesh(h.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.001], context="VERTS")
    bm.to_mesh(h.data); bm.free()
    sd = h.modifiers.new("solid", "SOLIDIFY"); sd.thickness = 0.06
    dk = k.disc(name + "_deck", 1.0, (0, 0, 0.15), deck or wood, seg=48)
    dk.scale = (L / 2 * 0.84, B / 2 * 0.84, 1)
    P = [h, dk, k.torus(name + "_rim", 1.0, 0.045, (0, 0, 0.55), rim or wood, seg=48, minor=6, scale=(L / 2, B / 2, 1))]
    for sx in (-1, 1):
        P.append(k.cyl(f"{name}_post{sx}", 0.07, 0.9, (sx * L * 0.47, 0, 0.85), wood, seg=8, r2=0.03, rot=(0, -sx * 28, 0)))
    import bpy
    for o in P:
        bpy.context.view_layer.objects.active = o
    out = []
    for o in P:
        o.location = (o.location.x, o.location.y, o.location.z)
    root = bpy.data.objects.new(name, None); k.link(root)
    for o in P:
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(face))
    return root


def streak(k, name, pts, widths, m, cam):
    """ribbon through pts turned to face the camera (light trails, arrow streaks)"""
    from mathutils import Vector
    c = sum((Vector(p) for p in pts), Vector()) / len(pts)
    return k.ribbon(name, pts, widths, m, up=tuple(Vector(cam) - c))


def rocks(k, center, spread, n, r=(0.6, 1.6), m=None, seed=0, name="rock", flat=0.6):
    """displaced boulders half-buried around center"""
    import random
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        rr = rnd.uniform(*r)
        p = (center[0] + rnd.uniform(-spread[0], spread[0]), center[1] + rnd.uniform(-spread[1], spread[1]), center[2])
        o = k.sphere(f"{name}{i}", rr, p, m, seg=12, scale=(1, rnd.uniform(0.7, 1.2), flat))
        k.displace(o, rr * 0.35, rr * 0.8, seed + i)
        out.append(o)
    return out


def figures(k, x0, x1, y0, y1, n, m, seed=0, h=(1.55, 1.8), name="pilgrim"):
    """cheap robed standing people (tapered robe + shoulders + head) scattered in a box: crowd silhouettes"""
    import random
    rnd = random.Random(seed)
    P = []
    for i in range(n):
        x, y, hh = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(*h)
        P.append(k.cyl(f"{name}{i}_robe", 0.26 * hh / 1.7, hh * 0.82, (x, y, 0), m, seg=8, r2=0.17 * hh / 1.7))
        P.append(k.sphere(f"{name}{i}_head", 0.11 * hh / 1.7, (x, y, hh * 0.9), m, seg=8))
    return k.join(P, name)


def lattice(k, p0, p1, h, m, cell=0.28, bar=0.06, depth=0.12, base=0.0, name="jaali"):
    """carved jaali screen: a grid of square bars between p0 and p1 (x/y floor points), height h, on a solid plinth"""
    from mathutils import Vector
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    ang = math.atan2(p1.y - p0.y, p1.x - p0.x)
    P = []
    nx, nz = max(1, int(L / cell)), max(1, int(h / cell))
    for i in range(nx + 1):
        P.append(k.box(f"{name}_v{i}", (bar, depth, h), (i * L / nx, 0, base + h / 2), m))
    for j in range(nz + 1):
        P.append(k.box(f"{name}_h{j}", (L, depth, bar), (L / 2, 0, base + j * h / nz), m))
    for i in range(nx):                                  # diagonal cross in every other cell (carved look)
        for j in range(nz):
            if (i + j) % 2 == 0:
                P.append(k.box(f"{name}_d{i}_{j}", (cell * 1.2, depth * 0.8, bar * 0.6),
                               ((i + 0.5) * L / nx, 0, base + (j + 0.5) * h / nz), m, rot=(0, 45, 0)))
    if base > 0:
        P.append(k.box(f"{name}_plinth", (L, depth * 2.5, base), (L / 2, 0, base / 2), m))
    o = k.join(P, name)
    o.location = (p0.x, p0.y, 0)
    o.rotation_euler = (0, 0, ang)
    return o


def naga_monolith(k, loc, h=22.0, m=None, face=0.0, seed=0, name="naga"):
    """colossal carved serpent-head monolith: displaced rock column, rising neck, flared hood, snout jutting toward -Y
    (before face). Returns (obj, mouth_world_point) so a waterfall can pour from the mouth."""
    x, y, z = loc
    P = [k.cyl(name + "_base", h * 0.2, h * 0.55, (0, 0, h * 0.27), m, seg=14, r2=h * 0.14),
         k.cyl(name + "_neck", h * 0.11, h * 0.35, (0, -h * 0.03, h * 0.7), m, seg=12, r2=h * 0.09, rot=(-12, 0, 0)),
         k.sphere(name + "_hood", h * 0.2, (0, h * 0.02, h * 0.88), m, seg=16, scale=(1.0, 0.35, 0.8)),
         k.sphere(name + "_head", h * 0.1, (0, -h * 0.1, h * 0.93), m, seg=14, scale=(0.8, 1.4, 0.6)),
         k.sphere(name + "_jaw", h * 0.07, (0, -h * 0.17, h * 0.86), m, seg=12, scale=(0.8, 1.3, 0.45))]
    for sx in (-1, 1):
        P.append(k.sphere(f"{name}_eye{sx}", h * 0.018, (sx * h * 0.055, -h * 0.2, h * 0.96), m, seg=8))
    o = k.join(P, name)
    k.displace(o, h * 0.025, h * 0.08, seed)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    a = math.radians(face)
    mx, my = -math.sin(a) * (-h * 0.24), math.cos(a) * (-h * 0.24)
    return o, (x + mx, y + my, z + h * 0.84)


def mushroom(k, loc, s=1.0, cap=None, stem=None, name="shroom"):
    x, y, z = loc
    return [k.cyl(name + "_st", 0.05 * s, 0.28 * s, (x, y, z + 0.14 * s), stem, seg=8),
            k.sphere(name + "_cap", 0.16 * s, (x, y, z + 0.28 * s), cap, seg=12, scale=(1, 1, 0.55))]


def checker_mat(name, c1, c2, scale=12.0, rough=0.85, spec=0.2):
    """procedural two-color checkerboard / tile material"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = scale
    ch.inputs["Color1"].default_value = (*c1[:3], 1)
    ch.inputs["Color2"].default_value = (*c2[:3], 1)
    nt.links.new(tc.outputs["Object"], ch.inputs["Vector"])
    nt.links.new(ch.outputs["Color"], b.inputs["Base Color"])
    return m


def lightning_bolt(k, p0, p1, width=0.06, jitter=0.22, segs=12, color=(0.4, 0.9, 1.0), strength=14.0,
                   up=(0, -1, 0), seed=0, name="bolt"):
    """jagged branching anime/comic lightning ribbon from p0 to p1"""
    import random
    from mathutils import Vector
    rnd = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    axis = d.normalized()
    u = axis.cross(Vector(up))
    u = u.normalized() if u.length > 1e-4 else Vector((0, 0, 1))
    v = axis.cross(u).normalized()
    pts, ws = [], []
    for i in range(segs + 1):
        t = i / segs
        env = math.sin(math.pi * t)
        off = (u * rnd.uniform(-1, 1) + v * rnd.uniform(-0.6, 0.6)) * jitter * env
        pts.append(tuple(p0 + d * t + off))
        ws.append(width * (0.25 + 0.75 * env))
    m = k.emission(name + "_m", color, strength)
    o = k.ribbon(name, pts, ws, m, up=up)
    o.visible_shadow = False
    return o

