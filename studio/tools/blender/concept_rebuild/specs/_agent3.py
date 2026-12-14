"""Agent 3 helpers.

similarity.sheet_cells assumes 9:16 cells, so landscape (16:9 source) contact sheets split into ~4 tall rows that
each straddle 2-3 real frame rows. These helpers crop / score with an explicit row count instead (look only; crops go
to /home/user/scratch/cells).

    python3 specs/_agent3.py crop SHEET ROWS R C OUT
    python3 specs/_agent3.py score OURS.png SHEET ROWS R C
"""
import math
import sys
import random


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


# ----------------------------------------------------------------------------------------------- wave 5 helpers
def noise_emission_mat(name, c1, c2, strength=2.0, scale=2.0, alpha=1.0, detail=8.0, lo=0.35, hi=0.75):
    """emissive cloudy noise (nebula plates, cosmic body): noise -> ramp(c1..c2) -> emission, mixed with transparency
    by the same noise when alpha < 1"""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    rp = nt.nodes.new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].position, e[0].color = lo, (*c1, 1)
    e[1].position, e[1].color = hi, (*c2, 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(rp.outputs["Color"], em.inputs["Color"])
    if alpha >= 1.0:
        nt.links.new(em.outputs[0], out.inputs[0])
        return m
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = lo - 0.1
    mr.inputs["From Max"].default_value = hi + 0.1
    mr.inputs["To Max"].default_value = alpha
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def checker_mat(name, c1, c2, scale=10.0, rough=0.8):
    """flat checkerboard (animation test course)"""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = (*c1, 1)
    ck.inputs["Color2"].default_value = (*c2, 1)
    nt.links.new(ck.outputs["Color"], b.inputs["Base Color"])
    return m


def feather_wing(k, root, side, span=3.0, m=None, n=11, seed=0, tatter=0.3, name="wing", a0=-25, a1=75):
    """tattered feathered wing: a fan of long tapered feather ribbons from root, spreading outward (side=+1 -> +X) and
    up/back; random feathers shortened or missing (tatter)"""
    import random
    from mathutils import Vector
    rnd = random.Random(seed)
    root = Vector(root)
    P = []
    for i in range(n):
        t = i / (n - 1)
        a = math.radians(a0 + (a1 - a0) * t)             # from drooping outward to raised high
        L = span * (0.5 + 0.5 * t ** 0.7)
        if rnd.random() < tatter:
            L *= rnd.uniform(0.45, 0.8)
        d = Vector((side * math.cos(a), 0.45, math.sin(a))).normalized()
        base = root + Vector((side * 0.15 * t, 0.05 * t, 0.25 * t))
        pts = [base + d * L * s + Vector((0, 0.15 * s * s, -0.12 * s * s)) for s in (0, 0.3, 0.65, 1.0)]
        P.append(k.ribbon(f"{name}{side}_{i}", pts, [w * span / 3.0 for w in (0.35, 0.55, 0.45, 0.04)], m, up=(0, 1, 0.2)))
    o = k.join(P, f"{name}{side}")
    return o


def strata_mat(name, c1, c2, c3=None, scale=1.2, distort=6.0, rough=0.9, bump=0.4, axis="Z"):
    """striated sandstone: wave-texture bands along axis, broken up by noise (Badami cliffs)"""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = axis
    wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = distort
    wv.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*c1, 1)
    r.color_ramp.elements[1].color = (*c2, 1)
    if c3 is not None:
        e = r.color_ramp.elements.new(0.5); e.color = (*c3, 1)
    nt.links.new(wv.outputs["Fac"], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def rockcut_pillar(k, loc, h=4.0, w=0.7, m=None, name="rcp"):
    """Chalukyan rock-cut pillar: square plinth, square shaft with an octagonal mid band, fluted cushion capital,
    flaring bracket arms under the beam. loc = base centre."""
    x, y, z = loc
    P = [k.box(name + "_plinth", (w * 1.25, w * 1.25, h * 0.12), (x, y, z + h * 0.06), m),
         k.box(name + "_shaft_lo", (w, w, h * 0.3), (x, y, z + h * 0.27), m),
         k.cyl(name + "_band", w * 0.6, h * 0.16, (x, y, z + h * 0.42), m, seg=8),
         k.box(name + "_shaft_hi", (w * 0.9, w * 0.9, h * 0.14), (x, y, z + h * 0.65), m),
         k.sphere(name + "_cushion", w * 0.62, (x, y, z + h * 0.79), m, seg=16, scale=(1, 1, 0.55)),
         k.box(name + "_abacus", (w * 1.1, w * 1.1, h * 0.05), (x, y, z + h * 0.87), m)]
    for i in range(8):
        a = i * math.pi / 4
        P.append(k.cyl(f"{name}_flute{i}", w * 0.08, h * 0.1, (x + math.cos(a) * w * 0.55, y + math.sin(a) * w * 0.55, z + h * 0.74),
                       m, seg=6))
    for sx in (-1, 1):
        br = k.box(f"{name}_br{sx}", (w * 1.0, w * 0.6, h * 0.08), (x + sx * w * 0.6, y, z + h * 0.92), m)
        br.rotation_euler = (0, math.radians(sx * -18), 0)
        P.append(br)
    return k.join(P, name)


def lathe(k, loc, profile, m, seg=32, name="lathe"):
    """lathe-turned column from a list of (z, r) points: stacked tapered cylinders (Hoysala pillars)"""
    x, y, z0 = loc
    P = []
    for i in range(len(profile) - 1):
        (za, ra), (zb, rb) = profile[i], profile[i + 1]
        P.append(k.cyl(f"{name}_{i}", ra, max(zb - za, 0.005), (x, y, z0 + za), m, seg=seg, r2=rb))
    return k.join(P, name)


# ----------------------------------------------------------------------------------------------- wave 9 helpers
def flame_shape(k, name, base, h, w, m, sway=0.25, freq=2.2, phase=0.0, seg=40, lean=0.0, y=0.0):
    """flat cel flame tongue in the XZ plane (faces -Y): teardrop outline with a wavy licking sway toward the tip.
    base = (x, z) of the bottom centre; returns the mesh object"""
    import bmesh
    bm = bmesh.new()
    L, R = [], []
    for i in range(seg + 1):
        u = i / seg
        wid = w * math.sin(math.pi * min(1.0, u * 1.15 + 0.02)) ** 0.6 * (1 - u) ** 0.35 * 0.5
        cx = base[0] + (sway * math.sin(freq * math.pi * u + phase) + lean) * u ** 1.3 * h * 0.3
        z = base[1] + u * h
        L.append(bm.verts.new((cx - wid, y, z)))
        R.append(bm.verts.new((cx + wid, y, z)))
    for i in range(seg):
        bm.faces.new((L[i], R[i], R[i + 1], L[i + 1]))
    o = k.mesh_obj(name, bm, m)
    o.visible_shadow = False
    return o


def triangles(k, center, spread, n, size, m, seed=0, name="tris", y=0.0):
    """detached flat triangle flecks in the XZ plane (cel embers)"""
    import bmesh
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        cx = center[0] + rnd.uniform(-spread[0], spread[0])
        cz = center[1] + rnd.uniform(-spread[1], spread[1])
        s = rnd.uniform(*size)
        a = rnd.uniform(0, 2 * math.pi)
        vs = [bm.verts.new((cx + math.cos(a + j * 2.094) * s * (1.6 if j == 0 else 1), y - 0.001 * i,
                            cz + math.sin(a + j * 2.094) * s * (1.6 if j == 0 else 1))) for j in range(3)]
        bm.faces.new(vs)
    o = k.mesh_obj(name, bm, m)
    o.visible_shadow = False
    return o


def mannequin(k, J, m, name="mannequin", s=1.0):
    """posable blocking mannequin from joint points J (dict: pelvis, chest, head, and for each side L/R: sh, el, wr,
    hip, kn, ft). Spheres at joints, tapered tubes for limbs."""
    import _agent4 as D
    P = [k.sphere(name + "_pelvis", 0.17 * s, J["pelvis"], m, seg=16, scale=(1.2, 0.9, 0.8)),
         k.sphere(name + "_chest", 0.23 * s, J["chest"], m, seg=18, scale=(1.15, 0.8, 1.1)),
         k.sphere(name + "_head", 0.12 * s, J["head"], m, seg=16, scale=(0.9, 1.0, 1.15)),
         D.tube(k, [J["pelvis"], J["chest"]], 0.13 * s, 0.17 * s, m, name=name + "_spine"),
         D.tube(k, [J["chest"], J["head"]], 0.06 * s, 0.05 * s, m, name=name + "_neck")]
    for sd in ("L", "R"):
        P.append(D.tube(k, [J[sd + "sh"], J[sd + "el"], J[sd + "wr"]], 0.06 * s, 0.045 * s, m, name=f"{name}_arm{sd}"))
        P.append(D.tube(k, [J[sd + "hip"], J[sd + "kn"], J[sd + "ft"]], 0.09 * s, 0.06 * s, m, name=f"{name}_leg{sd}"))
        P.append(k.sphere(f"{name}_fist{sd}", 0.07 * s, J[sd + "wr"], m, seg=12))
        for j in ("sh", "el", "kn"):
            P.append(k.sphere(f"{name}_{j}{sd}", 0.07 * s, J[sd + j], m, seg=10))
    return k.join(P, name)


def starburst(k, center, n, r=(0.4, 1.6), w=0.12, m=None, cam=(0, -10, 1), seed=0, name="burst"):
    """radial impact-frame spikes around center, flat to the camera"""
    from mathutils import Vector
    rnd = random.Random(seed)
    c = Vector(center)
    fwd = (Vector(cam) - c).normalized()
    a1 = fwd.orthogonal().normalized()
    a2 = fwd.cross(a1).normalized()
    P = []
    for i in range(n):
        a = 2 * math.pi * (i + rnd.uniform(-0.3, 0.3)) / n
        d = a1 * math.cos(a) + a2 * math.sin(a)
        L = rnd.uniform(*r)
        P.append(k.ribbon(f"{name}{i}", [c + d * 0.15, c + d * L * 0.4, c + d * L], [w, w * 0.7, 0.0], m, up=tuple(fwd)))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def sigil(k, center, r, m, face_to=None, spokes=8, poly=6, name="sigil"):
    """line-art sacred-geometry sigil (no filled disc): three thin rings, an inscribed star polygon and spokes,
    built in the XZ plane then turned to face face_to"""
    from mathutils import Vector
    P = []
    for i, f in enumerate((1.0, 0.78, 0.36)):
        P.append(k.torus(f"{name}_ring{i}", r * f, r * (0.045 if i == 0 else 0.028), (0, 0, 0), m, rot=(90, 0, 0), seg=96, minor=6))
    pts = [(math.cos(2 * math.pi * i / poly + math.pi / 2) * r * 0.78, 0, math.sin(2 * math.pi * i / poly + math.pi / 2) * r * 0.78)
           for i in range(poly)]
    for i in range(poly):                       # star polygon: join every second vertex
        a, b = pts[i], pts[(i + 2) % poly]
        P.append(k.ribbon(f"{name}_star{i}", [a, b], [r * 0.035, r * 0.035], m, up=(0, 1, 0)))
    for i in range(spokes):
        a = 2 * math.pi * (i + 0.5) / spokes
        P.append(k.ribbon(f"{name}_spoke{i}", [(math.cos(a) * r * 0.36, 0, math.sin(a) * r * 0.36),
                                                (math.cos(a) * r * 1.12, 0, math.sin(a) * r * 1.12)],
                          [r * 0.03, r * 0.008], m, up=(0, 1, 0)))
    o = k.join(P, name)
    o.location = center
    if face_to is not None:
        o.rotation_euler = (Vector(face_to) - Vector(center)).to_track_quat("-Y", "Z").to_euler()
    o.visible_shadow = False
    return o


def birds(k, center, spread, n, size, m, face_to, seed=0, name="birds"):
    """flock of flat white V-shaped bird silhouettes facing the camera"""
    import random
    from mathutils import Vector
    rnd = random.Random(seed)
    P = []
    c = Vector(center)
    for i in range(n):
        s = size * rnd.uniform(0.6, 1.3)
        p = c + Vector([rnd.uniform(-a, a) for a in spread])
        up = rnd.uniform(0.15, 0.5)
        pts = [(-s, 0, s * up), (-s * 0.35, 0, s * 0.12), (0, 0, 0), (s * 0.35, 0, s * 0.12), (s, 0, s * up)]
        b = k.ribbon(f"{name}{i}", pts, [s * 0.04, s * 0.2, s * 0.28, s * 0.2, s * 0.04], m, up=(0, 1, 0))
        b.location = p
        b.rotation_euler = (Vector(face_to) - p).to_track_quat("-Y", "Z").to_euler()
        P.append(b)
    o = k.join(P, name)
    o.visible_shadow = False
    return o


# ------------------------------------------------------------------ wave 13 helpers (REF-0340..0345)
def tint_hero(h, color, fac=0.6, blend="COLOR", skip=("FACE_",)):
    """copy of _agent1.tint_hero: mix a hue into every Principled Base Color of a rigged hero (baked skin+costume)"""
    done = set()
    for o in h.rig.children_recursive:
        if o.type != "MESH":
            continue
        for sl in o.material_slots:
            m = sl.material
            if m is None or m.name in done or any(m.name.startswith(s) for s in skip) or not m.use_nodes:
                continue
            done.add(m.name)
            nt = m.node_tree
            for n in list(nt.nodes):
                if n.type != "BSDF_PRINCIPLED":
                    continue
                inp = n.inputs["Base Color"]
                mx = nt.nodes.new("ShaderNodeMix")
                mx.data_type = "RGBA"
                mx.blend_type = blend
                mx.inputs["Factor"].default_value = fac
                mx.inputs["B"].default_value = (*color[:3], 1)
                if inp.is_linked:
                    nt.links.new(inp.links[0].from_socket, mx.inputs["A"])
                else:
                    mx.inputs["A"].default_value = inp.default_value
                nt.links.new(mx.outputs["Result"], inp)
    return sorted(done)


def crag(k, loc, scale, m, seed=0, strength=0.25, size=0.6, name="crag"):
    """cliff/peak: dense sphere with its scale baked in, then displaced (wave-9 tip)"""
    import bpy
    o = k.sphere(name, 1.0, (0, 0, 0), m, seg=48, scale=scale)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.select_set(False)
    o.location = loc
    k.displace(o, strength * max(scale), size * max(scale), seed)
    return o


def waterfall(k, top, bottom_z, w, m, n=7, seed=0, name="falls"):
    """thin falling-water sheet: a few tapered vertical ribbons (faces -Y) from top down to bottom_z"""
    rnd = random.Random(seed)
    P = []
    for i in range(n):
        x = top[0] + (i / max(1, n - 1) - 0.5) * w
        P.append(k.ribbon(f"{name}{i}", [(x, top[1], top[2]), (x + rnd.uniform(-0.3, 0.3) * w, top[1] - 0.5, bottom_z)],
                          [w / n * 1.3, w / n * 2.0], m, up=(0, 1, 0)))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


# ------------------------------------------------------------------ copies of _agent1 helpers (wave 15)
try:
    from mathutils import Vector
except ImportError:   # CLI use outside Blender
    Vector = None


def open_rays(k, apex, target, n=12, length=60, spread=8.0, width=(0.5, 4.0), color=(1, 0.8, 0.4), strength=3.0, seed=0,
              name="rays"):
    """like k.light_rays but open-ended cones (no cap disc at the wide end, which reads as a flat disc facing the camera)"""
    import bmesh
    from mathutils import Matrix
    rnd = random.Random(seed)
    apex, target = Vector(apex), Vector(target)
    axis = (target - apex).normalized()
    m = k.glow_falloff(name + "_m", color, strength, 2.5)
    out = []
    for i in range(n):
        d = (axis + Vector([rnd.uniform(-1, 1) for _ in range(3)]) * math.tan(math.radians(spread))).normalized()
        L = length * rnd.uniform(0.6, 1.0)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=16, radius1=rnd.uniform(*width), radius2=0.02,
                              depth=L, matrix=Matrix.Translation((0, 0, L / 2)))
        o = k.mesh_obj(f"{name}{i}", bm, m, smooth=True)
        o.location = apex + d * L
        o.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler()
        o.visible_shadow = False
        out.append(o)
    return out



def bone_pt(h, names, end="head"):
    """world position of the first pose bone found in names (head or tail)"""
    import bpy
    bpy.context.view_layer.update()
    for n in names:
        pb = h.pb.get(n) if hasattr(h.pb, "get") else None
        if pb is not None:
            return h.rig.matrix_world @ (pb.head if end == "head" else pb.tail)
    return None



def cloud_cards(k, center, spread, n, r=(4, 10), c1=(0.9, 0.6, 0.5), c2=(1.0, 0.85, 0.7), strength=0.6, seed=0,
                name="clouds", squash=0.35, power=1.6):
    """cheap cloud banks: flattened soft-glow spheres (no volume)"""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        p = Vector(center) + Vector([rnd.uniform(-x, x) for x in spread])
        rr = rnd.uniform(*r)
        t = rnd.random()
        col = tuple(c1[j] * (1 - t) + c2[j] * t for j in range(3))
        s = k.sphere(f"{name}{i}", rr, tuple(p), k.glow_falloff(f"{name}_m{i}", col, strength, power), seg=20,
                     scale=(1.0, 1.0, squash))
        s.visible_shadow = False
        out.append(s)
    return out



def flute_pose(h):
    """Krishna's venu pose: both hands raised to the mouth, flute held out to his right (world -x for face=0).
    Call after k.hero(..., pose_name="stand"); keys the pose."""
    import bpy
    from moves import arm
    arm(h, "L", (0.25, -0.55, -0.75), (-0.75, -0.55, 0.45), (-0.9, -0.3, 0.1))
    arm(h, "R", (0.55, -0.25, -0.75), (0.35, -0.75, 0.6), (0.8, -0.35, 0.1))
    h.fingers("L", 25, spread=8); h.fingers("R", 25, spread=8)
    h.turn("head", "Z", -10)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()


def flute(k, h, m, extra=0.18, name="flute"):
    """bamboo flute through both hands, extended past the right hand; returns the object"""
    l = bone_pt(h, ["hand_fk.L"], "tail") or bone_pt(h, ["hand.L"], "tail")
    r = bone_pt(h, ["hand_fk.R"], "tail") or bone_pt(h, ["hand.R"], "tail")
    if l is None or r is None:
        return None
    d = (r - l).normalized()
    p0, p1 = l - d * 0.12, r + d * extra
    o = k.cyl(name, 0.014, (p1 - p0).length, (0, 0, 0), m, seg=10)
    o.location = p0
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def serpent_neck(k, pts, radii, m, name="neck", seg=14):
    """thick tapered serpent body through pts (list of Vectors) with radii per point: cones + joint spheres, joined"""
    P = []
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        d = b - a
        c = k.cyl(f"{name}_s{i}", radii[i], d.length, (0, 0, 0), m, seg=seg, r2=radii[i + 1])
        c.location = a
        c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        P.append(c)
        P.append(k.sphere(f"{name}_j{i}", radii[i + 1], tuple(b), m, seg=seg))
    return k.join(P, name)


def naga_hood(k, base, top, r, m, belly_m, eye_m, face_to, name="hood", seed=0):
    """one cobra head: neck from base to top (Vectors), a wide flat hood fanned behind the head, a pale belly plate
    on the front, a blunt head leaning forward with two glowing slit eyes. Faces face_to. Returns (body, eyes)."""
    base, top = Vector(base), Vector(top)
    neck = serpent_neck(k, [base, base.lerp(top, 0.35) + Vector((0, 0.3 * r, 0)), base.lerp(top, 0.75), top],
                        [r * 0.8, r * 0.7, r * 0.6, r * 0.55], m, name=name + "_neck")
    fwd = (Vector(face_to) - top)
    fwd.z = 0
    fwd = fwd.normalized()
    hood = k.sphere(name + "_hood", 1.0, (0, 0, 0), m, seg=24, scale=(r * 1.8, r * 0.3, r * 2.1))
    belly = k.sphere(name + "_belly", 1.0, (0, 0, 0), belly_m, seg=16, scale=(r * 0.7, r * 0.2, r * 1.5))
    head = k.sphere(name + "_head", 1.0, (0, 0, 0), m, seg=18, scale=(r * 0.95, r * 1.5, r * 0.6))
    rot = fwd.to_track_quat("-Y", "Z")
    hood.location = top + Vector((0, 0, r * 1.3)) - fwd * r * 0.3
    hood.rotation_euler = rot.to_euler()
    belly.location = top + Vector((0, 0, r * 0.9)) + fwd * r * 0.05
    belly.rotation_euler = rot.to_euler()
    hc = top + Vector((0, 0, r * 2.5)) + fwd * r * 0.9
    head.location = hc
    head.rotation_euler = rot.to_euler()
    side = fwd.cross(Vector((0, 0, 1))).normalized()
    eyes = []
    for sx in (-1, 1):
        e = k.sphere(f"{name}_eye{sx}", r * 0.16, tuple(hc + side * sx * r * 0.5 + fwd * r * 0.9 + Vector((0, 0, r * 0.4))),
                     eye_m, seg=10, scale=(1.0, 0.6, 0.45))
        eyes.append(e)
    body = k.join([neck, hood, belly, head], name)
    return body, k.join(eyes, name + "_eyes")


def peacock_feather(k, base, h=0.32, lean=(0.15, 0.05), name="feather"):
    """small emerald/blue peacock feather with an eye, standing up from base (crown)"""
    base = Vector(base)
    tip = base + Vector((lean[0] * h, lean[1] * h, h))
    vane = k.ribbon(name + "_vane", [base, base.lerp(tip, 0.6), tip], [0.01, 0.07, 0.03],
                    k.mat(name + "_vm", (0.05, 0.4, 0.2), 0.4, emit=(0.05, 0.4, 0.2), emit_strength=0.5), up=(0, 1, 0))
    eye = k.sphere(name + "_eye", 0.03, tuple(base.lerp(tip, 0.82) + Vector((0, -0.01, 0))),
                   k.mat(name + "_em", (0.02, 0.1, 0.6), 0.3, emit=(0.05, 0.2, 0.9), emit_strength=1.0), seg=8, scale=(1, 0.4, 1.3))
    return k.join([vane, eye], name)



def charioteer(k, loc, skin, cloth, armor=None, crown=None, s=1.0, fwd=1.0, name="driver"):
    """primitive standing charioteer facing +X (fwd=-1 faces -X), both arms reaching forward-down to the reins.
    Used where the one-rig rule leaves the second hero (e.g. Krishna driving Arjuna) as primitives."""
    import _agent4 as A4
    f = fwd
    J = dict(pelvis=(0, 0, 1.0), chest=(0.04 * f, 0, 1.38), head=(0.08 * f, 0, 1.66),
             sL=(0.04 * f, 0.2, 1.45), eL=(0.26 * f, 0.24, 1.22), hL=(0.52 * f, 0.18, 1.12),
             sR=(0.04 * f, -0.2, 1.45), eR=(0.26 * f, -0.24, 1.22), hR=(0.52 * f, -0.18, 1.12),
             pL=(0, 0.1, 0.95), kL=(0.08 * f, 0.12, 0.5), fL=(0.05 * f, 0.12, 0.05),
             pR=(0, -0.1, 0.95), kR=(-0.02 * f, -0.12, 0.5), fR=(-0.06 * f, -0.12, 0.05))
    body = A4.figure(k, J, skin, cloth=cloth, armor=armor, name=name, s=s)
    P = [body]
    if crown is not None:
        P.append(k.cyl(name + "_crown", 0.1 * s, 0.22 * s, (0.08 * f * s, 0, 1.74 * s), crown, seg=12, r2=0.05 * s))
    o = k.join(P, name) if len(P) > 1 else body
    o.location = loc
    return o


# ----------------------------------------------------------------------------------------------- wave 17 helpers
def theyyam(k, loc, skin, skirt, gold, halo_m=None, eye_m=None, fire_m=None, s=1.0, arms="wide", cam=None,
            halo_r=0.95, name="theyyam", fire_scale=1.0):
    """primitive Theyyam performer facing -Y: flared red skirt, painted torso, gold breastplate, tall crown and a big
    circular mudi halo of thin rings + spokes behind the head (never a filled disc), optional chest fire tongue and
    glowing eyes. arms: wide | up | dance. Returns dict(body, halo, fire, eyes) of object lists (world placed)."""
    import _agent4 as A4
    from mathutils import Vector
    if arms == "up":
        aL, aR = ((0.32, 0, 1.75), (0.42, 0, 2.15)), ((-0.32, 0, 1.75), (-0.42, 0, 2.15))
    elif arms == "dance":
        aL, aR = ((0.45, -0.05, 1.3), (0.72, -0.1, 1.55)), ((-0.35, -0.1, 1.2), (-0.2, -0.25, 1.45))
    else:
        aL, aR = ((0.48, 0, 1.28), (0.82, -0.05, 1.32)), ((-0.48, 0, 1.28), (-0.82, -0.05, 1.32))
    J = dict(pelvis=(0, 0, 0.98), chest=(0, 0, 1.36), head=(0, 0, 1.66), sL=(0.2, 0, 1.45), eL=aL[0], hL=aL[1],
             sR=(-0.2, 0, 1.45), eR=aR[0], hR=aR[1], pL=(0.1, 0, 0.95), kL=(0.14, 0, 0.5), fL=(0.15, -0.05, 0.05),
             pR=(-0.1, 0, 0.95), kR=(-0.14, 0, 0.5), fR=(-0.15, -0.05, 0.05))
    x, y, z = loc
    body = [A4.figure(k, J, skin, cloth=skirt, armor=gold, name=name + "_fig", s=s)]
    body.append(k.cyl(name + "_skirt", 0.62 * s, 0.62 * s, (0, 0, 0.42 * s), skirt, seg=24, r2=0.2 * s))
    body.append(k.cyl(name + "_crown", 0.13 * s, 0.38 * s, (0, 0, 1.74 * s), gold, seg=12, r2=0.05 * s))
    b = k.join(body, name)
    b.location = loc
    out = dict(body=[b], halo=[], fire=[], eyes=[])
    face_to = cam if cam is not None else (x, y - 10, z + 1.7 * s)
    hc = (x, y + 0.2 * s, z + 1.8 * s)
    if halo_m is not None:
        out["halo"].append(sigil(k, hc, halo_r * s, halo_m, face_to=face_to, spokes=18, poly=9, name=name + "_halo"))
    if fire_m is not None:
        f = flame_shape(k, name + "_fire", (0, 0), 0.42 * s * fire_scale, 0.22 * s * fire_scale, fire_m)
        f.location = (x, y - 0.24 * s, z + 1.18 * s)
        f.visible_shadow = False
        out["fire"].append(f)
    if eye_m is not None:
        for sx in (-1, 1):
            e = k.sphere(name + f"_eye{sx}", 0.025 * s, (x + sx * 0.045 * s, y - 0.11 * s, z + 1.69 * s), eye_m, seg=8,
                         scale=(1.4, 0.5, 0.8))
            e.visible_shadow = False
            out["eyes"].append(e)
    return out


# ----------------------------------------------------------------------------------------------- redo helpers
def register_receive(k):
    """pose 'receive': standing, both forearms held forward at chest height, palms up (taking a mantra / astra)"""
    def _p_receive(h):
        from moves import arm
        arm(h, "L", (0.25, -0.45, -0.85), (0.15, -0.95, 0.2), (0.0, -1.0, 0.1), palm=(0, 0, 1))
        arm(h, "R", (0.25, -0.45, -0.85), (0.15, -0.95, 0.2), (0.0, -1.0, 0.1), palm=(0, 0, 1))
        h.fingers("L", 20); h.fingers("R", 20)
        h.turn("head", "X", 10)
    k.POSES["receive"] = _p_receive


def arc_bolts(k, p0s, p1, m, n=8, jag=0.035, w=0.008, seed=0, name="arc"):
    """thin jagged energy filaments from each point in p0s to p1 (ribbons in 3D, never a disc)"""
    from mathutils import Vector
    rnd = random.Random(seed)
    out = []
    for j, p0 in enumerate(p0s):
        a, b = Vector(p0), Vector(p1)
        for s in range(2):
            pts = []
            for i in range(n + 1):
                t = i / n
                p = a.lerp(b, t)
                if 0 < i < n:
                    p += Vector((rnd.uniform(-jag, jag), rnd.uniform(-jag, jag), rnd.uniform(-jag, jag)))
                pts.append(tuple(p))
            out.append(k.ribbon(f"{name}{j}_{s}", pts, [w] * len(pts), m, up=(0, 1, 0)))
    return out


def queen_bust(k, loc, face, skin, silk, blouse, gold, pearl, bangle, hair, ruby, name="queen"):
    """primitive royal woman, waist up, facing -Y (before face): sculpted face (jaw, nose, almond eyes, lips, brows),
    centre-parted hair with bun, emerald blouse, crimson pallu over the left shoulder with a gold zari border, a mukuta
    crown of upright gold petals, choker, long haram, maang-tikka, pearl nath, jhumkas, a raised hand with green
    bangles holding the pallu. Returns dict(queen, crown, jewelry) of world-placed objects."""
    from mathutils import Matrix, Vector
    dark = k.mat(name + "_kohl", (0.015, 0.01, 0.01), rough=0.4)
    white = k.mat(name + "_eyewhite", (0.75, 0.7, 0.65), rough=0.3)
    lip = k.mat(name + "_lip", (0.45, 0.06, 0.07), rough=0.35)
    sind = k.mat(name + "_sindoor", (0.75, 0.04, 0.03), rough=0.5)
    Q, C, J = [], [], []
    S = lambda nm, r, p, m, sc=(1, 1, 1), seg=20: k.sphere(f"{name}_{nm}", r, p, m, seg=seg, scale=sc)
    # face and head
    Q += [S("head", 0.1, (0, 0, 1.52), skin, (0.78, 0.9, 1.08), 28), S("jaw", 0.06, (0, -0.035, 1.447), skin, (1.0, 0.95, 0.85)),
          S("nose", 0.018, (0, -0.09, 1.508), skin, (0.65, 1.1, 1.5)), S("lips", 0.02, (0, -0.08, 1.466), lip, (1.4, 0.6, 0.42)),
          S("neck", 0.045, (0, 0.0, 1.4), skin, (1.0, 1.0, 1.6))]
    for sx in (-1, 1):
        Q += [S(f"eye{sx}", 0.016, (sx * 0.033, -0.077, 1.54), white, (1.5, 0.45, 0.62), 14),
              S(f"iris{sx}", 0.0075, (sx * 0.031, -0.084, 1.539), dark, (1, 0.6, 1), 10),
              k.ribbon(f"{name}_lid{sx}", [(sx * 0.01, -0.085, 1.546), (sx * 0.033, -0.087, 1.551), (sx * 0.058, -0.075, 1.546)],
                       [0.004, 0.005, 0.003], dark, up=(0, -1, 0)),
              k.ribbon(f"{name}_brow{sx}", [(sx * 0.014, -0.086, 1.565), (sx * 0.036, -0.087, 1.573), (sx * 0.062, -0.07, 1.566)],
                       [0.005, 0.006, 0.003], dark, up=(0, -1, 0)),
              S(f"ear{sx}", 0.02, (sx * 0.077, 0.0, 1.515), skin, (0.5, 0.8, 1.3), 10)]
    Q += [S("hair_cap", 0.104, (0, 0.03, 1.558), hair, (0.84, 0.9, 1.0), 24), S("bun", 0.062, (0, 0.11, 1.49), hair, (1.1, 0.9, 1.0)),
          S("hair_sides", 0.09, (0, 0.04, 1.46), hair, (0.95, 0.7, 0.9)),
          k.ribbon(f"{name}_parting", [(0, -0.07, 1.62), (0, -0.02, 1.645), (0, 0.03, 1.66)], [0.006, 0.006, 0.006], sind, up=(0, 0, 1)),
          S("bindi", 0.006, (0, -0.088, 1.578), sind, (1, 0.4, 1), 8)]
    # body: shoulders + bust in the emerald blouse, crimson saree below, pallu over the left shoulder
    Q += [S("shoulders", 0.19, (0, 0.0, 1.3), blouse, (1.12, 0.55, 0.42), 24), S("bust", 0.17, (0, -0.02, 1.17), blouse, (1.0, 0.72, 1.0), 24),
          k.cyl(f"{name}_waist", 0.15, 0.34, (0, 0, 0.78), silk, seg=24, r2=0.16)]
    for sx in (-1, 1):
        Q.append(S(f"sleeve{sx}", 0.06, (sx * 0.2, 0.0, 1.22), blouse, (0.9, 0.9, 1.3)))
        Q.append(k.cyl(f"{name}_uarm{sx}", 0.038, 0.26, (sx * 0.21, 0.0, 0.98), skin, seg=12, r2=0.042))
    pallu = [(-0.16, 0.09, 1.38), (-0.15, -0.06, 1.33), (-0.04, -0.13, 1.18), (0.1, -0.13, 1.02), (0.17, -0.08, 0.86)]
    Q.append(k.ribbon(f"{name}_pallu", pallu, [0.16, 0.2, 0.22, 0.22, 0.2], silk, up=(0, -1, 0)))
    edge = [(p[0] + 0.085, p[1] - 0.006, p[2] + 0.06) for p in pallu]
    Q.append(k.ribbon(f"{name}_zari", edge, [0.03] * len(edge), gold, up=(0, -1, 0)))
    Q.append(k.ribbon(f"{name}_zari2", [(p[0] - 0.09, p[1] - 0.006, p[2] - 0.06) for p in pallu], [0.022] * len(edge), gold, up=(0, -1, 0)))
    # raised right hand at the chest holding the pallu edge, green glass bangles
    Q += [k.cyl(f"{name}_farm", 0.032, 0.24, (0.0, 0.0, 0.0), skin, seg=12, r2=0.028)]
    fa = Q[-1]
    p0, p1 = Vector((-0.2, -0.04, 0.98)), Vector((-0.07, -0.16, 1.16))
    fa.location = p0
    fa.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
    Q.append(S("hand", 0.038, (-0.05, -0.17, 1.2), skin, (0.6, 0.45, 1.2), 12))
    for b in range(5):
        p = p0.lerp(p1, 0.72 + b * 0.04)
        t = k.torus(f"{name}_bangle{b}", 0.034, 0.005, tuple(p), bangle, seg=20, minor=5)
        t.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
        J.append(t)
    # mukuta crown: gold band with rubies, tiered cone, upright petals
    C += [k.torus(f"{name}_crown_band", 0.083, 0.012, (0, 0.02, 1.615), gold, seg=32, minor=6),
          k.cyl(f"{name}_crown_cone", 0.07, 0.13, (0, 0.03, 1.615), gold, seg=20, r2=0.02),
          S("crown_finial", 0.016, (0, 0.03, 1.76), gold, (1, 1, 1.6), 10)]
    for j, (x, tilt, h) in enumerate(((0, 0, 1.0), (-0.04, -18, 0.75), (0.04, 18, 0.75), (-0.068, -35, 0.55), (0.068, 35, 0.55))):
        pt = S(f"crown_petal{j}", 0.045, (x, -0.055 + abs(x) * 0.5, 1.64 + 0.03 * h), gold, (0.55, 0.18, 1.3 * h), 14)
        pt.rotation_euler = (math.radians(-10), math.radians(tilt), 0)
        C.append(pt)
        C.append(S(f"crown_ruby{j}", 0.008, (x, -0.066 + abs(x) * 0.5, 1.625 + 0.02 * h), ruby, (1, 0.6, 1), 8))
    # jewellery
    J += [k.torus(f"{name}_choker", 0.05, 0.009, (0, -0.005, 1.375), gold, rot=(14, 0, 0), seg=28, minor=6),
          k.torus(f"{name}_haram", 0.105, 0.01, (0, -0.06, 1.24), gold, rot=(38, 0, 0), seg=32, minor=6),
          S("haram_pendant", 0.022, (0, -0.135, 1.18), ruby, (1, 0.5, 1.3), 10),
          S("tikka", 0.01, (0, -0.088, 1.6), gold, (1, 0.6, 1.3), 10),
          k.torus(f"{name}_nath", 0.02, 0.0028, (0.016, -0.09, 1.488), pearl, rot=(0, 80, 10), seg=20, minor=5),
          S("nath_pearl", 0.006, (0.018, -0.094, 1.47), pearl, (1, 1, 1), 8)]
    for sx in (-1, 1):
        J += [k.cyl(f"{name}_jhumka{sx}", 0.018, 0.028, (sx * 0.08, -0.005, 1.46), gold, seg=12, r2=0.004),
              S(f"jhumka_top{sx}", 0.008, (sx * 0.08, -0.005, 1.497), gold, (1, 1, 1), 8)]
    import bpy
    bpy.context.view_layer.update()   # matrix_world is stale until the view layer updates
    R = Matrix.Rotation(math.radians(face), 4, "Z")
    T = Matrix.Translation(Vector(loc))
    for o in Q + C + J:
        o.matrix_world = T @ R @ o.matrix_world
    return dict(queen=Q, crown=C, jewelry=J)


def soft_shaft(k, name, top, bottom, w0, w1, color=(0.6, 1.0, 0.9), strength=1.5, alpha=0.35, cam=(0, -10, 1),
               power=1.6, fade_top=0.08, fade_end=1.0, seg=8, add=False):
    """camera-facing light shaft with soft edges: alpha falls off across the width (power) and fades toward the
    bottom, so it reads as a beam, not a solid bar. UV u = across, v = top->bottom. add=True: fully transparent plus
    additive emission (strength * alpha * falloff), so it writes nothing to the normal/mist passes: use it under post ink,
    where a mixed see-through shaft turns into a speckled dark spike."""
    import bpy
    from mathutils import Vector
    t, b, c = Vector(top), Vector(bottom), Vector(cam)
    d = (b - t).normalized()
    side = d.cross(c - (t + b) * 0.5).normalized()
    verts, uvs = [], []
    for i in range(seg + 1):
        f = i / seg
        p = t.lerp(b, f)
        w = (w0 + (w1 - w0) * f) * 0.5
        verts += [tuple(p - side * w), tuple(p + side * w)]
        uvs += [(0.0, f), (1.0, f)]
    faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(seg)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    o = bpy.data.objects.new(name, me)
    k.link(o)
    m = bpy.data.materials.new(name + "_m")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    uv = nt.nodes.new("ShaderNodeUVMap")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs[0])
    # across: 1 - |2u - 1|, ^power
    a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "MULTIPLY_ADD"; a1.inputs[1].default_value = 2.0; a1.inputs[2].default_value = -1.0
    nt.links.new(sep.outputs["X"], a1.inputs[0])
    a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = "ABSOLUTE"; nt.links.new(a1.outputs[0], a2.inputs[0])
    a3 = nt.nodes.new("ShaderNodeMath"); a3.operation = "SUBTRACT"; a3.inputs[0].default_value = 1.0; nt.links.new(a2.outputs[0], a3.inputs[1])
    a4 = nt.nodes.new("ShaderNodeMath"); a4.operation = "POWER"; a4.inputs[1].default_value = power; nt.links.new(a3.outputs[0], a4.inputs[0])
    # along: fade in over fade_top, fade out toward fade_end
    fi = nt.nodes.new("ShaderNodeMapRange"); fi.inputs["From Min"].default_value = 0.0; fi.inputs["From Max"].default_value = max(fade_top, 1e-3)
    nt.links.new(sep.outputs["Y"], fi.inputs["Value"])
    fo = nt.nodes.new("ShaderNodeMapRange"); fo.inputs["From Min"].default_value = fade_end; fo.inputs["From Max"].default_value = 0.0
    nt.links.new(sep.outputs["Y"], fo.inputs["Value"])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; nt.links.new(fi.outputs["Result"], m1.inputs[0]); nt.links.new(fo.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(a4.outputs[0], m2.inputs[1])
    fa = nt.nodes.new("ShaderNodeMath"); fa.operation = "MULTIPLY"; fa.inputs[1].default_value = alpha; fa.use_clamp = True
    nt.links.new(m2.outputs[0], fa.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color[:3], 1); em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    if add:
        st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = strength
        nt.links.new(fa.outputs[0], st.inputs[0]); nt.links.new(st.outputs[0], em.inputs["Strength"])
        mix = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(tr.outputs[0], mix.inputs[0]); nt.links.new(em.outputs[0], mix.inputs[1])
    else:
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(fa.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except AttributeError:
        pass
    o.data.materials.append(m)
    o.visible_shadow = False
    return o


def mirror_baked(meshes, loc, name="mirror", tint=None, fac=0.6, blend="COLOR"):
    """place baked hero meshes (_agent2.bake_hero) mirrored in X at loc (a facing partner for a symmetric two-shot,
    still one rig). tint: per-object material copies with a Mix(blend) before each Principled Base Color, so the
    original rig keeps its colours. Returns the child objects."""
    import bpy
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    out, cache = [], {}
    for i, me in enumerate(meshes):
        o = bpy.data.objects.new(f"{name}_{i}", me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = root
        if tint is not None:
            for sl in o.material_slots:
                m = sl.material
                if m is None or not m.use_nodes:
                    continue
                if m.name not in cache:
                    m2 = m.copy()
                    nt = m2.node_tree
                    for n in list(nt.nodes):
                        if n.type != "BSDF_PRINCIPLED":
                            continue
                        inp = n.inputs["Base Color"]
                        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = blend
                        mx.inputs["Factor"].default_value = fac
                        mx.inputs["B"].default_value = (*tint[:3], 1)
                        if inp.is_linked:
                            nt.links.new(inp.links[0].from_socket, mx.inputs["A"])
                        else:
                            mx.inputs["A"].default_value = inp.default_value
                        nt.links.new(mx.outputs["Result"], inp)
                    cache[m.name] = m2
                sl.link = "OBJECT"
                sl.material = cache[m.name]
        out.append(o)
    root.location = loc
    root.scale = (-1, 1, 1)
    return out
