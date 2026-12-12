"""Production pass for KARNA'S CHARIOT: the existing kit chariot (krk_rank_chariot) refined, textured and rigged.

  python3 -I chariot_refine.py before KIT.blend      before sheet of the kit as built (4 views, fixed camera)
  python3 -I chariot_refine.py build [--tex 4096] [--cloth-tex 2048] [--bake-threads 3]
  python3 -I chariot_refine.py after PROD.blend      after sheet, before/after sheet, texture close-ups
  python3 -I chariot_refine.py video PROD.blend      480 px MP4 of the test action (8 samples, every 2nd frame)

Input: the kit itself. `before` reads the kit .blend that world/kurukshetra/hero/build_hero.py writes
(SM_krk_rank_chariot.blend). `build` runs the same kit code (chariot.build("rank", light=True), the source of
assets.rank_chariot) so it can start from the parts before the kit's lossy 30k collapse-decimate:
  * crew: the kit driver and bowman are built exactly as assets.rank_chariot places them, then the loose parts
    that karna_chariot.cut_kit_driver's two tests (_front, _archer, copied here) pick are counted and every crew
    part is dropped, so the car is empty for the Karna and Shalya rigs. The tests also pick the two front lions,
    the dash and the rein rail of the car; those stay (the reference image shows the lions).
  * standard: Karna's elephant's-rope banner from banners.py, mounted on a mast clamped to the rear right corner
    of the archer's deck (the teaser hung it loose behind the car), cloth flying toward +X.
  * bake source <NAME>_high: the kit parts at full detail (lions re-voxelled at 18 mm) with procedural materials.
  * low <NAME>_mesh: the same parts rebuilt with ring counts set by size (about one segment per 5 cm, at least
    8), no bevel rings on tiny boxes, the voxel lions retopologised with QuadriFlow; welded, degenerate,
    duplicate and interior faces removed, n-gons triangulated, triangles joined into quads, smooth by angle with
    weighted normals. Smart UVs in two sets (body 4K, cloth 2K).
  * textures: Cycles CPU bakes from the high mesh (base colour, roughness / metal, wear masks, tangent normals
    with rounded edges from the Bevel node, AO), then combined in numpy: wood grain and plank seams, hammered
    gold with edge wear, lacquer crackle, rusty iron, cloth weave, cavity dirt from AO, battle grime and dust
    on the lower body and wheels. Files textures/<name>_{BC,N,ORM}.png and <name>_cloth_{BC,N,ORM}.png.
  * rig <NAME>_rig: root (travel, local Y = forward), body (bounce), wheel.L/.R and wheel_front.L/.R (drivers roll
    them from the root's travel), pole, yoke, standard, flag.001-.004 (the banner), pennant.001-.003 (the
    umbrella pennant), and two non-deform marker bones: karna_stand at KARNA_AT (karna_chariot.py) and
    shalya_seat at the teaser's Shalya place. Action prop_chariot_roll, frames 1-48.

Outputs (OUT = /mnt/project-files/production_assets/karna_chariot/, env PROD_OUT changes the root):
  OUT/karna_chariot_prod.blend  OUT/karna_chariot_prod.glb (wheel drivers baked to keys)  OUT/karna_chariot_prod.json
  OUT/textures/*.png  OUT/checks/karna_chariot_{before,after,before_after,closeup}.jpg  OUT/checks/karna_chariot_roll.mp4
Never writes over an existing file (adds _v2, _v3 ...). Renders: Cycles CPU, 3 threads, <= 16 samples.
"""
import argparse, inspect, json, math, os, pathlib, shutil, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
HERO = REPO / "world/kurukshetra/hero"
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERO))
sys.path.append(str(HERE.parent))                       # banners.py
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector

import common

NAME, IDENT = "karna_chariot", "KARNA_CHARIOT"
KARNA_AT = (0.0, 0.35, 1.07)            # karna_chariot.KARNA_AT, the kit archer's place on the raised rear floor
SHALYA_AT = (0.0, -1.0, 0.84)           # karna_chariot.build: Shalya's rig on the driver's footboard
MAST = (0.80, 2.14, 0.85)               # foot of the standard's mast, behind the right end of the seat back
MAST_H = 6.75
FOCUS = (Vector((-1.6, -4.6, 0.3)), Vector((2.4, 2.6, 6.2)))   # one framing for before and after
VIEWS = (0, 45, 90, 180)
THREADS = 3
T0 = time.time()
TIMES, WARN = {}, []


def log(*a):
    print(f"[chariot {time.time() - T0:6.1f}s]", *a, flush=True)


def lin(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def threads(sc, n=THREADS):
    sc.render.threads_mode = "FIXED"; sc.render.threads = n


# ---- the kit's crew tests (karna_chariot._front / _archer, copied so this file needs no rig modules) -----------------
def _front(c, size):
    return abs(c.x) < 1.2 and -2.2 < c.y < -0.3 and 0.9 < c.z < 3.0 and size < 2.2


def _archer(c, size):
    return abs(c.x) < 0.5 and -0.3 < c.y < 0.65 and 1.0 < c.z < 2.95 and size < 1.7


def loose_stats(o, dz=0.0):
    """centre and size of every loose part of a mesh object (world space, z shifted by dz)"""
    me = o.data; n = len(me.vertices)
    co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    co = co @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]; co[:, 2] += dz
    e = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2)
    lab = np.arange(n)
    while len(e):
        a, b = lab[e[:, 0]], lab[e[:, 1]]
        if (a == b).all():
            break
        m = np.minimum(a, b); np.minimum.at(lab, e[:, 0], m); np.minimum.at(lab, e[:, 1], m)
        lab = lab[lab]
    out = []
    for k in np.unique(lab):
        p = co[lab == k]
        out.append((Vector(p.mean(0)), float((p.max(0) - p.min(0)).max())))
    return out


# ---- low-poly variants of the kit primitives --------------------------------------------------------------------------
EDGE = 0.065


def _segs(n, r, lo=8):
    """about one segment per EDGE of circumference, at least lo, never more than the kit, at most 40 on big rings"""
    return int(min(n, 40 if r > 0.3 else n, max(lo, round(2 * math.pi * r / EDGE))))


def make_low_wrappers(H):
    orig = dict(lathe=H.lathe, tube=H.tube, sphere=H.sphere, box=H.box, blob=H.blob)
    sig = {k: inspect.signature(f) for k, f in orig.items()}

    def bind(k, a, kw):
        b = sig[k].bind(*a, **kw); b.apply_defaults(); return b.arguments

    def lathe(*a, **kw):
        g = bind("lathe", a, kw)
        r = max(abs(p[0]) for p in g["profile"])
        g["segs"] = _segs(g["segs"], r, lo=min(8, g["segs"]))
        return orig["lathe"](**g)

    def tube(*a, **kw):
        g = bind("tube", a, kw)
        rad = g["radius"]; r = max(rad) if isinstance(rad, (list, tuple)) else rad
        g["segs"] = _segs(g["segs"], r, lo=min(8, g["segs"]))
        return orig["tube"](**g)

    def sphere(*a, **kw):
        g = bind("sphere", a, kw)
        r = g["r"] * max(g["scale"])
        g["seg"] = _segs(g["seg"], r, lo=min(8, g["seg"]))
        return orig["sphere"](**g)

    def box(*a, **kw):
        g = bind("box", a, kw)
        if min(g["size"]) < 0.03:
            g["bevel"] = 0.0                                   # rim inlays: the bevel comes back in the normal map
        return orig["box"](**g)

    def blob(*a, **kw):
        o = orig["blob"](*a, **kw)
        n = len(o.data.polygons)
        quadriflow(o, max(600, int(n * 0.22)))
        return o
    return orig, dict(lathe=lathe, tube=tube, sphere=sphere, box=box, blob=blob)


def quadriflow(o, target):
    mats = list(o.data.materials)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    n0 = len(o.data.polygons)
    try:
        r = bpy.ops.object.quadriflow_remesh(target_faces=int(target), mode="FACES", use_mesh_symmetry=False,
                                             use_preserve_sharp=False, use_preserve_boundary=False,
                                             preserve_attributes=False, smooth_normals=False, seed=0)
        ok = "FINISHED" in r and len(o.data.polygons) > 0.3 * target
    except RuntimeError as ex:
        ok = False; log("quadriflow error", ex)
    if not ok:
        WARN.append(f"QuadriFlow failed on a lion ({n0} faces): collapse-decimated instead")
        d = o.modifiers.new("d", "DECIMATE"); d.ratio = target / n0
        bpy.ops.object.modifier_apply(modifier="d")
    o.data.materials.clear()
    for m in mats:
        o.data.materials.append(m)
    log(f"lion retopo {n0} -> {len(o.data.polygons)} faces ({'quadriflow' if ok else 'decimate'})")


def patch(modules, funcs):
    for m in modules:
        for k, f in funcs.items():
            if hasattr(m, k):
                setattr(m, k, f)


# ---- parts, tags and the standard -------------------------------------------------------------------------------------
def build_parts(C, P, H, hi):
    """kit chariot parts (wheels first), lions at 18 mm voxels for the high set"""
    if hi:
        lion0 = P.lion
        P.lion = lambda *a, **kw: lion0(*a, **dict(kw, voxel=0.018))
        try:
            wheels, parts = C.build("rank", light=True, as_parts=True)
        finally:
            P.lion = lion0
    else:
        wheels, parts = C.build("rank", light=True, as_parts=True)
    return wheels, parts


def build_standard(hi):
    """banners.make elephant_rope, flattened into chariot space; returns [(obj, kind)]"""
    import banners
    root = banners.make("elephant_rope", height=MAST_H)
    root.location = MAST
    bpy.context.view_layer.update()
    out = []
    for c in list(root.children):
        if c.type != "MESH":
            continue
        if c.modifiers:
            dg = bpy.context.evaluated_depsgraph_get()
            me = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); c.modifiers.clear(); c.data = me
        mw = c.matrix_world.copy()
        c.parent = None; c.data.transform(mw); c.matrix_world = Matrix.Identity(4)
        out.append((c, "banner" if c.name.endswith("_cloth") else "standard"))
    for c in list(root.children_recursive):
        if c.type != "MESH":
            bpy.data.objects.remove(c)
    bpy.data.objects.remove(root)
    # clamps: two straps from the mast to the seat back, with collars on the mast
    import hero_lib as H
    for z in (1.35, 1.95):
        s = H.box((0.05, 0.12, 0.05), (MAST[0], 2.08, z), "MAT_GoldDark", bevel=0.006)
        out.append((s, "standard"))
        r = H.lathe([(0.045, -0.03), (0.06, -0.015), (0.06, 0.015), (0.045, 0.03)], "MAT_Gold", 16 if hi else 12,
                    H.T(MAST[0], MAST[1], z))
        out.append((r, "standard"))
    out.append((H.lathe([(0.045, 0.0), (0.075, 0.02), (0.07, 0.10), (0.045, 0.12)], "MAT_Gold", 16 if hi else 12,
                        H.T(*MAST)), "standard"))
    return out


def surface_of(mat, c, ext, wheel, role):
    """surface type of one material slot of one part"""
    dirty = "_w" if wheel else ""
    if role == "banner":
        return "banner"
    if role == "pole_tube":
        return "wood"
    n = mat.name.split(".")[0] if mat else "MAT_Gold"
    if n == "MAT_Wood":
        return "deck" if ext.z < 0.12 and ext.x > 1.0 else "wood"
    if n == "MAT_Red":
        if c.y < -4.3:
            return "collar"
        if c.y > 1.2 and c.z > 1.38 and ext.z < 0.14:
            return "cushion"
        return "red" + dirty
    if n == "MAT_Saffron":
        return "cloth"
    return {"MAT_Gold": "gold", "MAT_GoldDark": "golddark", "MAT_Iron": "iron", "MAT_Black": "black",
            "MAT_White": "ivory"}.get(n, "gold") + dirty


CLOTH_SURF = {"cloth", "cushion", "collar", "banner"}


def tag_parts(wheels, parts, std):
    """[(obj, bone, role)] for wheels, car parts and the standard"""
    out = []
    for w in wheels:
        lo, hi = common.bbox([w]); c = (lo + hi) / 2
        side = "L" if c.x > 0 else "R"
        out.append((w, f"wheel.{side}" if c.y > 0 else f"wheel_front.{side}", "wheel"))
    for p in parts:
        lo, hi = common.bbox([p]); c = (lo + hi) / 2; ext = hi - lo
        mat = p.data.materials[0].name.split(".")[0] if p.data.materials else ""
        role, bone = "part", "body"
        if c.y < -2.0:
            bone = "yoke" if c.y < -4.3 else "pole"
            if ext.y > 2.5 or (c.y < -4.3 and ext.x > 2.5):
                role = "pole_tube"
        elif mat == "MAT_Saffron" and c.z > 4.0:
            bone, role = "pennant", "pennant"
        out.append((p, bone, role))
    for o, kind in std:
        out.append((o, "flag" if kind == "banner" else "standard", kind))
    return out


# ---- procedural materials for the bake source -------------------------------------------------------------------------
SURF = {
    "gold": dict(kind="metal", col=(0.83, 0.61, 0.16), col2=(0.72, 0.47, 0.12), rough=(0.20, 0.36), hammer=1.0, patina=0.0),
    "golddark": dict(kind="metal", col=(0.62, 0.43, 0.13), col2=(0.46, 0.30, 0.09), rough=(0.30, 0.48), hammer=0.8, patina=0.35),
    "iron": dict(kind="iron", col=(0.18, 0.17, 0.16), rough=(0.45, 0.65)),
    "red": dict(kind="paint", col=(0.40, 0.045, 0.06), col2=(0.27, 0.025, 0.035), rough=(0.38, 0.55)),
    "black": dict(kind="paint", col=(0.045, 0.04, 0.038), col2=(0.08, 0.06, 0.045), rough=(0.30, 0.45)),
    "ivory": dict(kind="paint", col=(0.88, 0.83, 0.70), col2=(0.76, 0.68, 0.53), rough=(0.40, 0.55)),
    "wood": dict(kind="wood", col=(0.46, 0.29, 0.15), col2=(0.24, 0.13, 0.06), rough=(0.55, 0.80), planks=False),
    "deck": dict(kind="wood", col=(0.50, 0.33, 0.18), col2=(0.27, 0.15, 0.07), rough=(0.60, 0.85), planks=True),
    "cloth": dict(kind="cloth", col=(0.48, 0.07, 0.085), col2=(0.34, 0.045, 0.06), rough=(0.72, 0.90), period=0.009),
    "cushion": dict(kind="cloth", col=(0.55, 0.09, 0.06), col2=(0.40, 0.05, 0.04), rough=(0.70, 0.88), period=0.006),
    "collar": dict(kind="cloth", col=(0.42, 0.07, 0.05), col2=(0.30, 0.05, 0.035), rough=(0.65, 0.85), period=0.007),
    "banner": dict(kind="banner", rough=(0.72, 0.88), period=0.009),
}


class NB:
    """tiny node-graph helper"""
    def __init__(self, m):
        self.nt = m.node_tree; self.N = self.nt.nodes; self.L = self.nt.links

    def new(self, t, **props):
        n = self.N.new(t)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def set(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.L.new(v, sock)
        elif v is not None:
            sock.default_value = v

    def math(self, op, a, b=None, clamp=False):
        n = self.new("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.set(n.inputs[0], a)
        if b is not None:
            self.set(n.inputs[1], b)
        return n.outputs[0]

    def mr(self, v, f0, f1, t0=0.0, t1=1.0):
        n = self.new("ShaderNodeMapRange", clamp=True)
        self.set(n.inputs["Value"], v)
        for k, x in (("From Min", f0), ("From Max", f1), ("To Min", t0), ("To Max", t1)):
            self.set(n.inputs[k], x)
        return n.outputs[0]

    def mix(self, fac, a, b):
        n = self.new("ShaderNodeMix", data_type="RGBA", clamp_factor=True)
        self.set(n.inputs[0], fac)
        self.set(n.inputs[6], a if isinstance(a, bpy.types.NodeSocket) else (*a, 1.0))
        self.set(n.inputs[7], b if isinstance(b, bpy.types.NodeSocket) else (*b, 1.0))
        return n.outputs[2]

    def mulc(self, a, f):
        n = self.new("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", clamp_factor=True)
        n.inputs[0].default_value = 1.0
        self.set(n.inputs[6], a)
        fc = self.new("ShaderNodeCombineColor")
        for i in range(3):
            self.set(fc.inputs[i], f)
        self.L.new(fc.outputs[0], n.inputs[7])
        return n.outputs[2]

    def noise(self, vec, scale, detail=4.0, rough=0.55):
        n = self.new("ShaderNodeTexNoise")
        self.set(n.inputs["Vector"], vec); n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
        return n.outputs["Fac"]

    def voronoi(self, vec, scale, feature="F1"):
        n = self.new("ShaderNodeTexVoronoi", feature=feature)
        self.set(n.inputs["Vector"], vec); n.inputs["Scale"].default_value = scale
        return n.outputs["Distance"]

    def combine(self, a, b, c):
        n = self.new("ShaderNodeCombineColor")
        for i, v in enumerate((a, b, c)):
            self.set(n.inputs[i], v)
        return n.outputs[0]


def high_material(key, emblem_png):
    base = key[:-2] if key.endswith("_w") else key
    S = SURF[base]; dirt_base = 0.30 if key.endswith("_w") else 0.0
    m = bpy.data.materials.new(f"HI_{key}"); m.use_nodes = True
    g = NB(m)
    bsdf = next(n for n in g.N if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in g.N if n.type == "OUTPUT_MATERIAL")
    P = g.new("ShaderNodeTexCoord").outputs["Object"]
    xyz = g.new("ShaderNodeSeparateXYZ"); g.L.new(P, xyz.inputs[0])
    n_large = g.noise(P, 1.6, 4)
    n_mid = g.noise(P, 7.0, 6)
    n_fine = g.noise(P, 55.0, 3)
    # wear masks: edges (bevelled normal against the true one), grime by height, dust patches
    bev = g.new("ShaderNodeBevel", samples=8); bev.inputs["Radius"].default_value = 0.012
    geo = g.new("ShaderNodeNewGeometry")
    dot = g.new("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    g.L.new(bev.outputs["Normal"], dot.inputs[0]); g.L.new(geo.outputs["Normal"], dot.inputs[1])
    edge = g.mr(dot.outputs["Value"], 0.80, 0.995, 1.0, 0.0)
    gz = g.mr(xyz.outputs["Z"], 0.05, 1.05, 1.0, 0.0)
    grime = g.math("ADD", g.math("MULTIPLY", gz, g.math("ADD", n_large, 0.15)),
                   g.math("MULTIPLY", dirt_base, g.math("ADD", n_mid, 0.1)), clamp=True)
    dust = g.mr(g.noise(P, 3.2, 5), 0.38, 0.68)
    k = S["kind"]; r0, r1 = S["rough"]
    bump_s, bump_d, use_bevel = 0.25, 0.002, True
    if k == "metal":
        vor = g.voronoi(P, 48.0 * S["hammer"])
        dimple = g.math("POWER", g.math("MINIMUM", vor, 1.0), 0.5)
        col = g.mix(g.mr(n_mid, 0.30, 0.70), lin(S["col2"]), lin(S["col"]))
        if S["patina"]:
            col = g.mix(g.math("MULTIPLY", g.mr(n_large, 0.52, 0.66), S["patina"]), col, lin((0.16, 0.14, 0.07)))
        rough = g.math("ADD", r0, g.math("MULTIPLY", r1 - r0,
                                         g.math("ADD", g.math("MULTIPLY", n_mid, 0.6), g.math("MULTIPLY", dimple, 0.4))))
        metal = 1.0
        height = g.math("ADD", g.math("MULTIPLY", dimple, 0.7), g.math("MULTIPLY", n_fine, 0.3))
        bump_s, bump_d = 0.30, 0.0025
    elif k == "iron":
        rust = g.mr(n_mid, 0.50, 0.68)
        col = g.mix(rust, lin(S["col"]), lin((0.32, 0.14, 0.06)))
        rough = g.mix(rust, (r0, r0, r0), (0.85, 0.85, 0.85))
        metal = g.math("SUBTRACT", 1.0, g.math("MULTIPLY", rust, 0.9))
        height = g.math("ADD", g.math("MULTIPLY", n_fine, 0.5), g.math("MULTIPLY", rust, 0.5))
        bump_s = 0.35
    elif k == "paint":
        crack = g.mr(g.voronoi(P, 26.0, "DISTANCE_TO_EDGE"), 0.0, 0.035, 1.0, 0.0)
        col = g.mix(g.mr(n_mid, 0.3, 0.7), lin(S["col2"]), lin(S["col"]))
        col = g.mulc(col, g.math("SUBTRACT", 1.0, g.math("MULTIPLY", crack, 0.45)))
        rough = g.math("ADD", r0, g.math("MULTIPLY", r1 - r0, g.math("ADD", g.math("MULTIPLY", n_fine, 0.7),
                                                                        g.math("MULTIPLY", crack, 0.3))))
        metal = 0.0
        height = g.math("SUBTRACT", g.math("MULTIPLY", n_fine, 0.25), g.math("MULTIPLY", crack, 0.6))
        bump_s, bump_d = 0.18, 0.0015
    elif k == "wood":
        wave = g.new("ShaderNodeTexWave", wave_type="RINGS", rings_direction="Y")
        g.L.new(P, wave.inputs["Vector"]); wave.inputs["Scale"].default_value = 6.0
        wave.inputs["Distortion"].default_value = 2.5; wave.inputs["Detail"].default_value = 3.0
        mp = g.new("ShaderNodeMapping"); g.L.new(P, mp.inputs["Vector"]); mp.inputs["Scale"].default_value = (1.0, 0.035, 1.0)
        streak = g.noise(mp.outputs[0], 90.0, 4, 0.6)
        t = g.math("ADD", g.math("MULTIPLY", wave.outputs["Fac"], 0.55), g.math("MULTIPLY", streak, 0.45))
        ramp = g.new("ShaderNodeValToRGB"); g.L.new(t, ramp.inputs[0])
        ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[0].color = (*lin(S["col2"]), 1)
        ramp.color_ramp.elements[1].position = 0.80; ramp.color_ramp.elements[1].color = (*lin(S["col"]), 1)
        col = ramp.outputs[0]
        height = g.math("MULTIPLY", t, 0.5)
        if S["planks"]:
            xs = g.math("MULTIPLY", xyz.outputs["X"], 1 / 0.16)
            fr = g.math("FRACT", xs)
            seam = g.mr(g.math("MINIMUM", fr, g.math("SUBTRACT", 1.0, fr)), 0.0, 0.03, 1.0, 0.0)
            cx = g.new("ShaderNodeCombineXYZ"); g.L.new(g.math("FLOOR", xs), cx.inputs[0])
            tint = g.mr(g.noise(cx.outputs[0], 0.83, 1), 0.3, 0.7, 0.78, 1.18)
            col = g.mulc(col, g.math("MULTIPLY", tint, g.math("SUBTRACT", 1.0, g.math("MULTIPLY", seam, 0.75))))
            height = g.math("SUBTRACT", height, g.math("MULTIPLY", seam, 0.8))
        rough = g.math("ADD", r0, g.math("MULTIPLY", r1 - r0, streak))
        metal = 0.0
        bump_s, bump_d = 0.40, 0.003
    else:                                                       # cloth and the banner: a coarse plain weave
        kk = 2 * math.pi / S["period"]
        sx = g.math("SINE", g.math("MULTIPLY", xyz.outputs["X"], kk))
        sy = g.math("SINE", g.math("MULTIPLY", xyz.outputs["Y"], kk))
        sz = g.math("SINE", g.math("MULTIPLY", xyz.outputs["Z"], kk))
        weave = g.math("ADD", g.math("MULTIPLY", g.math("ADD", g.math("ADD", sx, sy), sz), 0.17), 0.5, clamp=True)
        shade = g.math("ADD", 0.84, g.math("MULTIPLY", weave, 0.16))
        if k == "banner":
            u = g.math("MULTIPLY", g.math("SUBTRACT", xyz.outputs["X"], MAST[0] + 0.05), 1 / 1.6)
            zb = MAST[2] + MAST_H - 0.15 - 2.4
            v = g.math("MULTIPLY", g.math("SUBTRACT", xyz.outputs["Z"], zb), 1 / 2.4)
            uv = g.new("ShaderNodeCombineXYZ"); g.L.new(u, uv.inputs[0]); g.L.new(v, uv.inputs[1])
            tex = g.new("ShaderNodeTexImage", extension="EXTEND"); tex.image = bpy.data.images.load(str(emblem_png))
            g.L.new(uv.outputs[0], tex.inputs["Vector"])
            sep = g.new("ShaderNodeSeparateColor"); g.L.new(tex.outputs["Color"], sep.inputs[0])
            gold = g.mr(sep.outputs["Green"], 0.04, 0.22)
            col = g.mulc(tex.outputs["Color"], shade)
            rough = g.math("SUBTRACT", g.math("ADD", r0, g.math("MULTIPLY", r1 - r0, weave)), g.math("MULTIPLY", gold, 0.3))
            metal = g.math("MULTIPLY", gold, 0.55)
        else:
            col = g.mulc(g.mix(g.mr(n_mid, 0.3, 0.7), lin(S["col2"]), lin(S["col"])), shade)
            rough = g.math("ADD", r0, g.math("MULTIPLY", r1 - r0, weave))
            metal = 0.0
        height = weave
        bump_s, bump_d, use_bevel = 0.22, 0.0012, False
    bump = g.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = bump_s
    bump.inputs["Distance"].default_value = bump_d
    g.set(bump.inputs["Height"], height)
    if use_bevel:
        bn = g.new("ShaderNodeBevel", samples=8); bn.inputs["Radius"].default_value = 0.005
        g.L.new(bn.outputs["Normal"], bump.inputs["Normal"])
    g.set(bsdf.inputs["Base Color"], col)
    g.set(bsdf.inputs["Roughness"], rough)
    g.set(bsdf.inputs["Metallic"], metal)
    g.L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    em = g.new("ShaderNodeEmission")
    chans = {"BC": col, "RM": g.combine(rough, metal, 0.0), "MASK": g.combine(edge, grime, dust)}
    m_sockets[m.name] = (g, out, bsdf, em, chans)
    return m


m_sockets = {}


def set_channel(ch):
    for name, (g, out, bsdf, em, chans) in m_sockets.items():
        for l in list(out.inputs["Surface"].links):
            g.L.remove(l)
        for l in list(em.inputs["Color"].links):
            g.L.remove(l)
        if ch in chans:
            g.L.new(chans[ch], em.inputs["Color"]); g.L.new(em.outputs[0], out.inputs["Surface"])
        else:
            g.L.new(bsdf.outputs[0], out.inputs["Surface"])


# ---- mesh clean-up -----------------------------------------------------------------------------------------------------
def join_objs(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name; o.data.name = name
    return o


def clean_mesh(o, quads=True):
    st = {}
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify()
    n0 = len(bm.verts)
    groups = {}
    for v in bm.verts:                                          # weld inside each bone's parts, never across bones
        key = max(v[dl].items(), key=lambda kv: kv[1])[0] if v[dl] else -1
        groups.setdefault(key, []).append(v)
    for vs in groups.values():
        bmesh.ops.remove_doubles(bm, verts=vs, dist=1e-4)
    st["welded_verts"] = n0 - len(bm.verts)
    f0 = len(bm.faces)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])
    st["degenerate_removed"] = f0 - len(bm.faces)
    seen, dup = set(), []
    for f in bm.faces:
        k = tuple(sorted(v.index for v in f.verts))
        if k in seen:
            dup.append(f)
        seen.add(k)
    bmesh.ops.delete(bm, geom=dup, context="FACES_ONLY")
    st["duplicate_faces_removed"] = len(dup)
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    st["loose_verts_removed"] = len(loose)
    if quads:                                                   # long faces (mast, pole, mouldings): loop cuts every
        n_cut = 0                                               # 0.6 m so their UVs can be cut into packable pieces
        lens = {}
        for e in bm.edges:
            k = math.ceil(e.calc_length() / 0.6) - 1
            if k >= 1:
                lens.setdefault(min(k, 16), []).append(e)
        for k, es in sorted(lens.items()):
            es = [e for e in es if e.is_valid]
            bmesh.ops.subdivide_edges(bm, edges=es, cuts=k, use_grid_fill=True)
            n_cut += len(es)
        st["long_edges_cut"] = n_cut
    ng = [f for f in bm.faces if len(f.verts) > 4]
    bmesh.ops.triangulate(bm, faces=ng, quad_method="BEAUTY", ngon_method="BEAUTY")
    st["ngons_triangulated"] = len(ng)
    if quads:
        tris = [f for f in bm.faces if len(f.verts) == 3]
        bmesh.ops.join_triangles(bm, faces=tris, cmp_materials=True, angle_face_threshold=math.radians(25),
                                 angle_shape_threshold=math.radians(45))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free(); me.update()
    # interior faces (every edge shared by three or more faces)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_mode(type="FACE")
    bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.mesh.select_interior_faces()
    bpy.ops.object.mode_set(mode="OBJECT")
    st["interior_faces_removed"] = sum(1 for p in me.polygons if p.select)
    if st["interior_faces_removed"]:
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="FACE"); bpy.ops.object.mode_set(mode="OBJECT")
    return st


def smooth_normals(o, angle=50):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle), keep_sharp_edges=False)
    for md in list(o.modifiers):                                # 5.x may add a smooth-by-angle modifier
        bpy.ops.object.modifier_apply(modifier=md.name)
    wn = o.modifiers.new("wn", "WEIGHTED_NORMAL"); wn.keep_sharp = True; wn.weight = 50; wn.mode = "FACE_AREA"
    bpy.ops.object.modifier_apply(modifier="wn")


def unwrap(o, mat_index_sets, px=4096):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    for idx in mat_index_sets:
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_mode(type="FACE")
        bm = bmesh.from_edit_mesh(me)
        for v in bm.verts:
            v.select_set(False)
        for f in bm.faces:
            f.select_set(f.material_index in idx)
        bm.select_flush_mode(); bmesh.update_edit_mesh(me)
        sel = np.array([f.material_index in idx for f in bm.faces])
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
        nsl = slice_sparse_islands(me, idx)
        t = time.time()
        fill = shelf_pack(me, idx, px[min(idx)] if isinstance(px, dict) else px)
        log(f"uv set {sorted(idx)}: {int(sel.sum())} faces, {nsl} rings / long strips sliced, shelf-packed ({fill:.0%} of the square) in {time.time() - t:.0f}s")
        bpy.ops.object.mode_set(mode="OBJECT")


def slice_sparse_islands(me, idx, n=12, fill=0.3, max_len=0.8):
    """smart project turns lathe rings into UV annuli and long tubes into metre-long strips; both pack badly.
    Rings are cut into n arcs, strips into pieces no longer than max_len metres."""
    from bpy_extras import bmesh_utils
    bm = bmesh.from_edit_mesh(me); uvl = bm.loops.layers.uv.verify()
    cut = 0
    for isl in bmesh_utils.bmesh_linked_uv_islands(bm, uvl):
        if isl[0].material_index not in idx or len(isl) < 4:
            continue
        uvs = np.array([l[uvl].uv[:] for f in isl for l in f.loops])
        lo, hi = uvs.min(0), uvs.max(0); box = float(np.prod(hi - lo))
        area = a3 = 0.0
        for f in isl:
            p = np.array([l[uvl].uv[:] for l in f.loops])
            area += 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], 1)) - np.dot(p[:, 1], np.roll(p[:, 0], 1)))
            a3 += f.calc_area()
        if box <= 0 or area <= 0:
            continue
        m_per_uv = math.sqrt(a3 / area)
        c = uvs.mean(0)
        if area / box < fill and len(isl) >= 6:
            key = lambda fc: int((math.atan2(fc[1], fc[0]) + math.pi) / (2 * math.pi) * n) % n
        else:
            d = uvs - c
            w, v = np.linalg.eigh(d.T @ d); ax = v[:, -1]
            t = d @ ax; L = float(t.max() - t.min()) * m_per_uv
            if L <= max_len:
                continue
            k = math.ceil(L / max_len); t0 = float(t.min()); span = float(t.max() - t.min())
            key = lambda fc, ax=ax, t0=t0, span=span, k=k: min(k - 1, int((float(fc @ ax) - t0) / span * k))
        cut += 1
        for f in isl:
            fc = np.array([l[uvl].uv[:] for l in f.loops]).mean(0) - c
            j = key(fc)
            for l in f.loops:
                l[uvl].uv = (l[uvl].uv.x + 4.0 * j, l[uvl].uv.y)
    bmesh.update_edit_mesh(me)
    return cut


def shelf_pack(me, idx, px, margin_px=5):
    """pack the islands of these material slots into 0-1: biggest first in rows (shelves), one uniform scale found
    by bisection, margin_px texels around each island. Blender's packer left most of the square empty here
    (thousands of thin tube strips)."""
    from bpy_extras import bmesh_utils
    bm = bmesh.from_edit_mesh(me); uvl = bm.loops.layers.uv.verify()
    isl = []
    for faces in bmesh_utils.bmesh_linked_uv_islands(bm, uvl):
        if faces[0].material_index not in idx:
            continue
        loops = [l for f in faces for l in f.loops]
        uv = np.array([l[uvl].uv[:] for l in loops])
        d = uv - uv.mean(0)
        best = None
        for a in np.linspace(0, math.pi / 2, 19, endpoint=False):  # turn to the smallest bounding box
            rot = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
            q = d @ rot; ar = float(np.prod(q.max(0) - q.min(0)))
            if best is None or ar < best[0]:
                best = (ar, q)
        uv = best[1]; lo, hi = uv.min(0), uv.max(0)
        if hi[1] - lo[1] > hi[0] - lo[0]:                     # lie flat: width >= height
            uv = np.stack([uv[:, 1], -uv[:, 0]], 1); lo, hi = uv.min(0), uv.max(0)
        isl.append((loops, uv - lo, np.maximum(hi - lo, 1e-6)))
    isl.sort(key=lambda t: -t[2][1])
    m = margin_px / px

    def place(s):
        x = y = rowh = 0.0; pos = []
        for _, _, wh in isl:
            W, H = wh[0] * s + 2 * m, wh[1] * s + 2 * m
            if W > 1:
                return None, 9
            if x + W > 1:
                y += rowh; x = 0.0; rowh = 0.0
            pos.append((x + m, y + m)); x += W; rowh = max(rowh, H)
        return pos, y + rowh
    lo_s, hi_s = 1e-4, 1e4
    for _ in range(60):
        mid = math.sqrt(lo_s * hi_s)
        if place(mid)[1] <= 1.0:
            lo_s = mid
        else:
            hi_s = mid
    pos, _ = place(lo_s)
    used = 0.0
    for (loops, uv, wh), p in zip(isl, pos):
        q = uv * lo_s + np.array(p)
        for l, xy in zip(loops, q):
            l[uvl].uv = (float(xy[0]), float(xy[1]))
        used += wh[0] * wh[1] * lo_s * lo_s
    bmesh.update_edit_mesh(me)
    return used


def uv_density(o, mat_ids, px):
    me = o.data
    uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    a3 = a2 = 0.0
    for p in me.polygons:
        if p.material_index not in mat_ids:
            continue
        a3 += p.area
        ls = list(p.loop_indices); pts = uv[ls]
        x, y = pts[:, 0], pts[:, 1]
        a2 += 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
    return round(px * math.sqrt(a2 / max(a3, 1e-9)), 1), round(a2, 3), round(a3, 2)


# ---- bake and texture set -----------------------------------------------------------------------------------------------
def bake_textures(low, high, sets, tdir, bake_threads, report):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; threads(sc, bake_threads)
    if not sc.world:
        sc.world = bpy.data.worlds.new("W")
    sc.world.light_settings.distance = 0.35
    imgs = {s: {} for s in sets}
    for l in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(low, l, False)
    plan = (("BC", "EMIT", 4), ("RM", "EMIT", 2), ("MASK", "EMIT", 6), ("N", "NORMAL", 6), ("AO", "AO", 16))
    for ch, kind, spp in plan:
        t = time.time()
        for s, (mat, px) in sets.items():
            im = bpy.data.images.new(f"bake_{s}_{ch}", px, px, alpha=False, float_buffer=True)
            im.colorspace_settings.name = "Non-Color"
            node = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.name == "bake")
            node.image = im; mat.node_tree.nodes.active = node
            imgs[s][ch] = im
        set_channel(ch if kind == "EMIT" else None)
        sc.cycles.samples = spp
        bpy.ops.object.select_all(action="DESELECT")
        high.hide_set(False); high.hide_render = False; high.select_set(True)
        low.select_set(True); bpy.context.view_layer.objects.active = low
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=0.03, max_ray_distance=0.08,
                            margin=6, margin_type="EXTEND", use_clear=True, normal_space="TANGENT",
                            target="IMAGE_TEXTURES")
        TIMES[f"bake_{ch}"] = round(time.time() - t, 1)
        log(f"baked {ch} ({kind}, {spp} spp) in {TIMES[f'bake_{ch}']}s")
    set_channel(None)
    for l in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(low, l, True)
    high.hide_set(True); high.hide_render = True
    files = {}
    for s in sets:
        files[s] = compose(imgs[s], tdir, NAME if s == "body" else f"{NAME}_{s}", report.setdefault("texture_stats", {}))
        for im in imgs[s].values():
            bpy.data.images.remove(im)
    return files


def arr(im):
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)


def to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def save_png(a, path, cs):
    h, w = a.shape[:2]
    im = bpy.data.images.new(pathlib.Path(path).stem, w, h, alpha=False)
    im.colorspace_settings.name = cs
    im.pixels.foreach_set(np.ascontiguousarray(a, np.float32).ravel())
    im.filepath_raw = str(path); im.file_format = "PNG"; im.save()
    bpy.data.images.remove(im)
    return str(path)


def compose(I, tdir, stem, stats):
    """base colour, roughness / metal, masks and AO into BC, ORM and N"""
    bc = arr(I["BC"])[..., :3]
    rm = arr(I["RM"]); rough, metal = rm[..., 0].copy(), rm[..., 1].copy(); del rm
    mk = arr(I["MASK"]); edge, grime, dust = mk[..., 0].copy(), mk[..., 1].copy(), mk[..., 2].copy(); del mk
    ao = np.clip(arr(I["AO"])[..., 0], 0, 1)
    ismetal = np.clip((metal - 0.3) / 0.4, 0, 1)[..., None]
    # cavity dirt from AO
    cav = np.clip((1.0 - ao) * 1.5, 0, 1)[..., None]
    dirt = np.array(lin((0.10, 0.075, 0.05)), np.float32)
    bc = bc * (1 - 0.55 * cav) + dirt * 0.55 * cav * 0.5
    rough = rough + 0.15 * cav[..., 0]
    # edge wear: polished, brighter gold on metal; paint rubbed paler on lacquer and wood
    ew = (edge * (0.55 + 0.45 * dust))[..., None] * (1 - cav)
    bc = bc * (1 + ew * (0.40 * ismetal + 0.12 * (1 - ismetal)))
    rough = rough - 0.12 * ew[..., 0] * ismetal[..., 0]
    # battle grime and dust: lower body, wheels, patches
    gd = np.clip(grime * (0.35 + 0.8 * dust), 0, 1) * 0.7
    dust_col = np.array(lin((0.50, 0.42, 0.32)), np.float32)
    k = (gd * 0.5)[..., None]
    bc = bc * (1 - k) + dust_col * k
    rough = rough * (1 - gd * 0.7) + 0.92 * gd * 0.7
    metal = metal * (1 - 0.55 * gd)
    bca = np.ones(bc.shape[:2] + (4,), np.float32); bca[..., :3] = to_srgb(bc)
    orm = np.ones_like(bca); orm[..., 0] = ao; orm[..., 1] = np.clip(rough, 0.04, 1); orm[..., 2] = np.clip(metal, 0, 1)
    n = arr(I["N"]); n[..., 3] = 1
    out = {"BC": common.no_overwrite(tdir / f"{stem}_BC.png"), "ORM": common.no_overwrite(tdir / f"{stem}_ORM.png"),
           "N": common.no_overwrite(tdir / f"{stem}_N.png")}
    save_png(bca, out["BC"], "sRGB"); save_png(orm, out["ORM"], "Non-Color"); save_png(n, out["N"], "Non-Color")
    stats[stem] = dict(size=bc.shape[0], ao_mean=round(float(ao.mean()), 3), grime_mean=round(float(gd.mean()), 3),
                       edge_mean=round(float(edge.mean()), 3))
    return {k: str(v) for k, v in out.items()}


def final_material(name, tex, cloth=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    def img(path, cs, loc):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path, check_existing=True)
        n.image.colorspace_settings.name = cs; n.location = loc
        return n
    bc = img(tex["BC"], "sRGB", (-700, 300)); nt.links.new(bc.outputs["Color"], b.inputs["Base Color"])
    orm = img(tex["ORM"], "Non-Color", (-700, 0))
    sep = nt.nodes.new("ShaderNodeSeparateColor"); sep.location = (-400, 0)
    nt.links.new(orm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs["Green"], b.inputs["Roughness"]); nt.links.new(sep.outputs["Blue"], b.inputs["Metallic"])
    nn = img(tex["N"], "Non-Color", (-700, -300))
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.location = (-400, -300)
    nt.links.new(nn.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    if cloth:
        b.inputs["Sheen Weight"].default_value = 0.35; b.inputs["Sheen Roughness"].default_value = 0.4
    return m


# ---- rig ------------------------------------------------------------------------------------------------------------------
def rig(o, wheel_info, flag_axis):
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    def members(gname):
        g = o.vertex_groups.get(gname)
        if not g:
            return np.zeros(0, int)
        gi = g.index
        return np.array([v.index for v in o.data.vertices if any(e.group == gi for e in v.groups)], int)
    arm = bpy.data.objects.new(f"{IDENT}_rig", bpy.data.armatures.new(f"{IDENT}_rig"))
    bpy.context.scene.collection.objects.link(arm); arm.show_in_front = True
    bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    def bone(n, h, t, parent=None, deform=True, roll=0.0):
        e = eb.new(n); e.head, e.tail = Vector(h), Vector(t); e.roll = roll; e.use_deform = deform
        if parent:
            e.parent = eb[parent]
        return e
    bone("root", (0, 0, 0), (0, -1.0, 0))
    bone("body", (0, 0, 0.95), (0, 0, 1.55), "root")
    for nm, c, r in wheel_info:
        s = 1 if c.x > 0 else -1
        bone(nm, c, c + Vector((s * 0.3, 0, 0)), "root")
    pv = co[members("pole")]
    bone("pole", (0, -1.2, 0.66), (0, -4.0, 1.30), "body")
    bone("yoke", (0, -4.75, 1.50), (0, -5.05, 1.50), "pole")
    bone("standard", MAST, (MAST[0], MAST[1], MAST[2] + 3.0), "body")
    fl = members("flag"); fco = co[fl]
    x0, x1 = float(fco[:, 0].min()), float(fco[:, 0].max()); zf = float(np.median(fco[:, 2])); yf = float(np.median(fco[:, 1]))
    flags = []
    for i in range(4):
        e = bone(f"flag.{i + 1:03d}", (x0 + (x1 - x0) * i / 4, yf, zf), (x0 + (x1 - x0) * (i + 1) / 4, yf, zf),
                 flags[-1] if flags else "standard")
        e.use_connect = i > 0; flags.append(e.name)
    pn = members("pennant"); pco = co[pn]
    y0, y1 = float(pco[:, 1].min()), float(pco[:, 1].max()); zp = float(np.median(pco[:, 2])); xp = float(np.median(pco[:, 0]))
    pens = []
    for i in range(3):
        e = bone(f"pennant.{i + 1:03d}", (xp, y0 + (y1 - y0) * i / 3, zp), (xp, y0 + (y1 - y0) * (i + 1) / 3, zp),
                 pens[-1] if pens else "body")
        e.use_connect = i > 0; pens.append(e.name)
    bone("karna_stand", KARNA_AT, (KARNA_AT[0], KARNA_AT[1], KARNA_AT[2] + 0.4), "body", deform=False)
    bone("shalya_seat", SHALYA_AT, (SHALYA_AT[0], SHALYA_AT[1], SHALYA_AT[2] + 0.4), "body", deform=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    # graded weights on the two cloths: the hoist stays on its parent, the fly end follows the chain
    def chain_weights(idx, ax, a0, a1, parent, chain):
        if not len(idx):
            return
        N = len(chain)
        s = (co[idx, ax] - a0) / (a1 - a0) * N
        W = np.zeros((len(idx), N + 1))
        W[:, 0] = np.clip(1 - s / 0.5, 0, 1)
        for i in range(N):
            W[:, i + 1] = np.clip(1 - np.abs(s - (i + 0.5)), 0, 1)
        W[s > N - 0.5, N] = 1
        W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
        for j, nm in enumerate([parent] + chain):
            g = o.vertex_groups.get(nm) or o.vertex_groups.new(name=nm)
            col = np.round(W[:, j], 3)
            for wv in np.unique(col):
                if wv > 1e-3:
                    g.add(idx[col == wv].tolist(), float(wv), "REPLACE")
    chain_weights(fl, 0, x0, x1, "standard", flags)
    chain_weights(pn, 1, y0, y1, "body", pens)
    for gname in ("flag", "pennant"):
        if o.vertex_groups.get(gname):
            o.vertex_groups.remove(o.vertex_groups[gname])
    o.parent = arm
    o.modifiers.new("Armature", "ARMATURE").object = arm
    pb = arm.pose.bones
    for nm, c, r in wheel_info:
        p = pb[nm]; p.rotation_mode = "XYZ"
        dv = p.driver_add("rotation_euler", 1).driver; dv.type = "SCRIPTED"
        v = dv.variables.new(); v.name = "d"; v.type = "TRANSFORMS"
        v.targets[0].id = arm; v.targets[0].bone_target = "root"; v.targets[0].transform_type = "LOC_Y"
        v.targets[0].transform_space = "LOCAL_SPACE"
        dv.expression = f"{1 if c.x > 0 else -1} * d / {r:.4f}"
    # test action: 4 m forward in 2 s, body bounce and pitch, pole nod, both cloths flying
    act = bpy.data.actions.new("prop_chariot_roll")
    arm.animation_data_create(); arm.animation_data.action = act
    for p in pb:
        p.rotation_mode = "XYZ"
    for f in range(1, 49):
        t = (f - 1) / 47
        pb["root"].location = (0, 4.0 * t, 0); pb["root"].keyframe_insert("location", frame=f)
        pb["body"].location = (0, 0.014 * abs(math.sin(math.pi * f / 6.0)), 0)
        pb["body"].rotation_euler = (0.010 * math.sin(2 * math.pi * f / 15.0), 0, 0.004 * math.sin(2 * math.pi * f / 23.0))
        pb["body"].keyframe_insert("location", frame=f); pb["body"].keyframe_insert("rotation_euler", frame=f)
        pb["pole"].rotation_euler = (0.012 * math.sin(2 * math.pi * f / 12.0), 0, 0)
        pb["pole"].keyframe_insert("rotation_euler", frame=f)
        for chain, amp, per in ((flags, 0.20, 16.0), (pens, 0.24, 13.0)):
            for i, nm in enumerate(chain):
                q = pb[nm]
                q.rotation_euler = (0.05 * math.sin(2 * math.pi * (f / per - i * 0.3)), 0,
                                    amp * (i + 1) / len(chain) * math.sin(2 * math.pi * (f / per - i * 0.22)))
                q.keyframe_insert("rotation_euler", frame=f)
    for fc in act.fcurves if hasattr(act, "fcurves") else []:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 48; sc.render.fps = 24
    return arm, flags, pens


def bake_wheel_keys(arm, wheel_info):
    """glTF has no drivers: replace them with one key per frame"""
    pb = arm.pose.bones; sc = bpy.context.scene
    for nm, c, r in wheel_info:
        pb[nm].driver_remove("rotation_euler", 1)
    for f in range(1, 49):
        d = 4.0 * (f - 1) / 47
        for nm, c, r in wheel_info:
            pb[nm].rotation_euler = (0, (1 if c.x > 0 else -1) * d / r, 0)
            pb[nm].keyframe_insert("rotation_euler", frame=f)


# ---- build ---------------------------------------------------------------------------------------------------------------
def tri_count(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def cmd_build(a):
    import hero_lib as H
    import chariot as C
    import parts as P
    import assets as A
    out = common.out_dir(NAME); tdir = common.out_dir(NAME, "textures"); common.out_dir(NAME, "checks")
    rep = dict(name=NAME, ident=IDENT, source="world/kurukshetra/hero chariot.build('rank', light=True) = kit krk_rank_chariot",
               reference=["studio/cast/karna/model/trellis_in/karna_chariot.png", "studio/cast/karna/model/chariot_v1.png",
                          "studio/cast/karna/model/karna_standard_elephant_rope_v1.jpg"])
    bj = out / "checks" / f"{NAME}_before.json"
    if bj.exists():
        rep["before"] = json.loads(bj.read_text())
    H.reset()
    t = time.time()
    # high: the kit parts, the crew (to run the kit's crew tests), the standard
    hw, hp = build_parts(C, P, H, hi=True)
    allp = hw + hp
    minz = min(common.bbox([o])[0].z for o in allp)
    dz = -minz                                                  # the kit grounds the car (H.ground_and_centre)
    driver = A.bowman("pandava", "attention"); H.xform(driver, H.T(0, -0.95, 0.835))
    archer = A.bowman("pandava", "advance"); H.xform(archer, H.T(0.05, 0.40, 1.06) @ H.R(-0.5, "Z"))
    tests = dict(crew_parts=0, crew_parts_cut_by_tests=0, car_parts_cut_by_tests=0)
    for o in (driver, archer):
        for c, size in loose_stats(o, dz):
            tests["crew_parts"] += 1
            tests["crew_parts_cut_by_tests"] += int(_front(c, size) or _archer(c, size))
    picked = []
    for o in allp:
        for c, size in loose_stats(o, dz):
            if _front(c, size) or _archer(c, size):
                picked.append(o.name); break
    tests["car_parts_cut_by_tests"] = len(picked)
    tests["note"] = ("every crew part is removed (built separately, so nothing of the car goes with it); the tests "
                     "also pick car parts (front lions, dash, rein rail, sun boss), which stay")
    for o in (driver, archer):
        bpy.data.objects.remove(o)
    rep["crew_removal"] = tests
    log("crew tests", tests)
    hstd = build_standard(hi=True)
    high_tags = tag_parts(hw, hp, hstd)
    # low: the same parts with sized ring counts and QuadriFlow lions
    orig, low = make_low_wrappers(H)
    patch([H, C, P], low)
    try:
        lw, lp = build_parts(C, P, H, hi=False)
        lstd = build_standard(hi=False)
    finally:
        patch([H, C, P], orig)
    low_tags = tag_parts(lw, lp, lstd)
    assert len(low_tags) == len(high_tags), (len(low_tags), len(high_tags))
    TIMES["build_parts"] = round(time.time() - t, 1)
    for o in hw + hp + lw + lp:                                # car parts to kit coordinates; the standard is already
        H.xform(o, H.T(0, 0, dz))
    # materials per slot
    import banners
    emblem = banners._emblem_png("elephant_rope")
    mat_body = bpy.data.materials.new(f"M_{IDENT}"); mat_cloth = bpy.data.materials.new(f"M_{IDENT}_cloth")
    for m in (mat_body, mat_cloth):
        m.use_nodes = True
        n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.name = "bake"
    hmats = {}
    surf_count = {}
    for (ho, bone_name, role), (lo_, bone2, role2) in zip(high_tags, low_tags):
        for o, is_high in ((ho, True), (lo_, False)):
            lo_b, hi_b = common.bbox([o]); c = (lo_b + hi_b) / 2; ext = hi_b - lo_b
            keys = [surface_of(m, c, ext, role == "wheel", role) for m in o.data.materials] or ["gold"]
            if is_high:
                for kk in keys:
                    surf_count[kk] = surf_count.get(kk, 0) + 1
                    if kk not in hmats:
                        hmats[kk] = high_material(kk, emblem)
                new = [hmats[kk] for kk in keys]
            else:
                new = [mat_cloth if kk in CLOTH_SURF else mat_body for kk in keys]
            if len(o.data.materials):                           # in place: materials.clear() resets the face indices
                for i, m in enumerate(new):
                    o.data.materials[i] = m
            else:
                o.data.materials.append(new[0])
            for vg in list(o.vertex_groups):
                o.vertex_groups.remove(vg)
            g = o.vertex_groups.new(name=bone_name)
            g.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
            for p in o.data.polygons:
                p.use_smooth = True
    rep["surfaces"] = surf_count
    # leftover palette materials and empties
    for ob in list(bpy.context.scene.objects):
        if ob.type != "MESH":
            bpy.data.objects.remove(ob)
    high = join_objs([o for o, *_ in high_tags], f"{IDENT}_high")
    lowo = join_objs([o for o, *_ in low_tags], f"{IDENT}_mesh")
    rep["source_tris_kit_parts_undecimated"] = tri_count(high)
    t = time.time()
    rep["clean_high"] = clean_mesh(high, quads=False); smooth_normals(high)
    rep["clean_low"] = clean_mesh(lowo, quads=True); smooth_normals(lowo)
    TIMES["clean"] = round(time.time() - t, 1)
    rep["low_after_clean"] = common.stats(lowo); rep["high"] = dict(tris=tri_count(high), verts=len(high.data.vertices))
    log("low", rep["low_after_clean"]["tris"], "tris, quad ratio", rep["low_after_clean"]["quad_ratio"], "high", tri_count(high))
    if rep["low_after_clean"]["tris"] > 80000:
        WARN.append(f"low mesh has {rep['low_after_clean']['tris']} triangles, over the 80k budget")
    # UVs: body and cloth sets
    t = time.time()
    mi = {m.name: i for i, m in enumerate(lowo.data.materials)}
    unwrap(lowo, [{mi[mat_body.name]}, {mi[mat_cloth.name]}], {mi[mat_body.name]: a.tex, mi[mat_cloth.name]: a.cloth_tex})
    TIMES["uv"] = round(time.time() - t, 1)
    rep["uv"] = dict(body_px_per_m=uv_density(lowo, {mi[mat_body.name]}, a.tex)[0],
                     cloth_px_per_m=uv_density(lowo, {mi[mat_cloth.name]}, a.cloth_tex)[0])
    log("uv", rep["uv"])
    # bake
    high.hide_set(True); high.hide_render = True
    files = bake_textures(lowo, high, {"body": (mat_body, a.tex), "cloth": (mat_cloth, a.cloth_tex)}, tdir,
                          a.bake_threads, rep)
    # final materials from the files
    fb = final_material(f"M_{IDENT}_body", files["body"]); fc = final_material(f"M_{IDENT}_cloth_tex", files["cloth"], cloth=True)
    lowo.data.materials[mi[mat_body.name]] = fb; lowo.data.materials[mi[mat_cloth.name]] = fc
    for m in (mat_body, mat_cloth):
        bpy.data.materials.remove(m)
    fb.name = f"M_{IDENT}"; fc.name = f"M_{IDENT}_cloth"
    rep["textures"] = files
    # rig
    co = np.empty(len(lowo.data.vertices) * 3); lowo.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    wheel_info = []
    for nm in ("wheel.L", "wheel.R", "wheel_front.L", "wheel_front.R"):
        gi = lowo.vertex_groups[nm].index
        idx = [v.index for v in lowo.data.vertices if any(e.group == gi for e in v.groups)]
        p = co[idx]; c = (p.max(0) + p.min(0)) / 2; r = (p[:, 2].max() - p[:, 2].min()) / 2
        wheel_info.append((nm, Vector((float(p[:, 0].mean()), float(c[1]), float(c[2]))), float(r)))
    arm, flags, pens = rig(lowo, wheel_info, 0)
    rep["rig"] = dict(armature=arm.name, bones=[b.name for b in arm.data.bones],
                      deform_bones=sum(1 for b in arm.data.bones if b.use_deform),
                      wheels=[dict(bone=n, centre=[round(x, 3) for x in c], radius=round(r, 3)) for n, c, r in wheel_info],
                      markers=dict(karna_stand=KARNA_AT, shalya_seat=SHALYA_AT),
                      action="prop_chariot_roll 1-48: 4 m forward, wheels driven by the root's travel, body bounce and "
                             "pitch, pole nod, banner and pennant flying")
    for o in (high, lowo, arm):
        o.select_set(False)
    bpy.context.scene.frame_set(1)
    rep["final"] = common.stats(lowo); rep["final"]["materials"] = [m.name for m in lowo.data.materials]
    rep["timings_s"] = TIMES; rep["warnings"] = WARN
    blend = common.save(out / f"{NAME}_prod.blend")
    rep["blend"] = str(blend)
    bake_wheel_keys(arm, wheel_info)
    rep["glb"] = str(common.export_glb(out / f"{NAME}_prod.glb", [lowo, arm], anim=True))
    common.report(common.no_overwrite(out / f"{NAME}_prod.json"), rep)
    log("done", rep["final"]["tris"], "tris")


# ---- renders -------------------------------------------------------------------------------------------------------------
def render_meshes():
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render and not o.name.endswith("_high")]


def cmd_before(a):
    common.load(a.file)
    sc = bpy.context.scene; threads(sc)
    objs = render_meshes()
    ck = common.out_dir(NAME, "checks")
    pngs = common.camera_views(objs, str(ck / f"{NAME}_before"), angles=VIEWS, size=600, samples=16, focus=FOCUS)
    common.contact_sheet(pngs, common.no_overwrite(ck / f"{NAME}_before.jpg"))
    st = [common.stats(o) for o in objs]
    mats = sorted({m for s in st for m in s["materials"]})
    (ck / f"{NAME}_before.json").write_text(json.dumps(dict(
        file=str(a.file), tris=sum(s["tris"] for s in st), faces=sum(s["faces"] for s in st),
        quad_ratio=round(sum(s["quad_ratio"] * s["faces"] for s in st) / max(1, sum(s["faces"] for s in st)), 3),
        materials=len(mats), material_names=mats, textures=0, bones=0, uv_layers=max(s["uv_layers"] for s in st),
        note="kit as built: crew included, flat material slots, no UVs, no rig"), indent=2))


def open_prod(path, pose="REST"):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    sc = bpy.context.scene; threads(sc)
    for o in sc.objects:
        if o.type == "ARMATURE":
            o.data.pose_position = pose
    sc.frame_set(1)
    return sc


def cmd_after(a):
    sc = open_prod(a.file)
    objs = render_meshes()
    ck = common.out_dir(NAME, "checks")
    pngs = common.camera_views(objs, str(ck / f"{NAME}_after"), angles=VIEWS, size=600, samples=16, focus=FOCUS)
    common.contact_sheet(pngs, common.no_overwrite(ck / f"{NAME}_after.jpg"))
    before = [str(ck / f"{NAME}_before_{v:03d}.png") for v in VIEWS]
    if all(pathlib.Path(p).exists() for p in before):
        common.contact_sheet(before + pngs, common.no_overwrite(ck / f"{NAME}_before_after.jpg"))
    # texture close-ups with the same lights: front lion and wheel, rear wheel hub and side panel, deck and banner
    cam = sc.camera
    sc.render.resolution_x, sc.render.resolution_y = 640, 480
    cam.data.lens = 50
    shots = [((-2.6, -3.2, 1.7), (-0.75, -1.0, 1.0)), ((3.0, 2.2, 1.2), (1.15, 1.2, 0.95)),
             ((2.2, -1.0, 2.6), (0.4, 0.9, 1.4)), ((4.4, -1.5, 6.6), (1.6, 2.14, 6.2))]
    cl = []
    for i, (pos, tgt) in enumerate(shots):
        cam.location = pos; cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        p = str(ck / f"{NAME}_closeup_{i}.png"); sc.render.filepath = p; sc.cycles.samples = 16
        bpy.ops.render.render(write_still=True); cl.append(p)
    common.contact_sheet(cl, common.no_overwrite(ck / f"{NAME}_closeup.jpg"), cols=2)


def cmd_video(a):
    sc = open_prod(a.file, pose="POSE")
    common.studio_scene(size=480, samples=8)
    sc.render.resolution_x, sc.render.resolution_y = 480, 360
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, -4, 0))
    gp = bpy.context.object; gm = bpy.data.materials.new("ground"); gm.use_nodes = True
    nt = gm.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    ch = nt.nodes.new("ShaderNodeTexChecker"); ch.inputs["Scale"].default_value = 30
    ch.inputs["Color1"].default_value = (0.20, 0.16, 0.11, 1); ch.inputs["Color2"].default_value = (0.26, 0.21, 0.15, 1)
    nt.links.new(ch.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9
    gp.data.materials.append(gm)
    cd = bpy.data.cameras.new("vcam"); cd.lens = 32
    cam = bpy.data.objects.new("vcam", cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (11.5, -9.0, 4.2); tgt = Vector((0, -2.6, 2.4))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.cycles.samples = 8; sc.render.use_persistent_data = True
    fdir = pathlib.Path("/tmp/prod/chariot/frames"); shutil.rmtree(fdir, ignore_errors=True); fdir.mkdir(parents=True)
    for i, f in enumerate(range(1, 49, 2)):
        sc.frame_set(f); sc.render.filepath = str(fdir / f"f{i:03d}.png")
        bpy.ops.render.render(write_still=True)
    mp4 = common.no_overwrite(common.out_dir(NAME, "checks") / f"{NAME}_roll.mp4")
    subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", str(fdir / "f%03d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", str(mp4)], check=True)
    print("video", mp4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["before", "build", "after", "video"])
    ap.add_argument("file", nargs="?")
    ap.add_argument("--tex", type=int, default=4096)
    ap.add_argument("--cloth-tex", type=int, default=2048)
    ap.add_argument("--bake-threads", type=int, default=THREADS)
    a = ap.parse_args(common.argv())
    {"before": cmd_before, "build": cmd_build, "after": cmd_after, "video": cmd_video}[a.cmd](a)


if __name__ == "__main__":
    main()
