"""More gurukul / ashram pieces: open thatched yajna-shala (teaching and fire-ritual pavilion) and
bamboo fence modules.

  AshramPavilion_Open  5 x 5 m open pavilion: low mud platform, 8 sal posts, four-sided layered thatch
                       (eave 2.5 m, apex ~5 m), central stepped brick fire altar (havan kund). Front toward -Y.
  Fence_Bamboo         3.0 m fence module (X), stakes lashed to three split-bamboo rails, posts at the ends.
  Fence_BambooGate     3.0 m module with a 1.4 m lashed gate leaf between taller gate posts with a bamboo lintel.

    python3 gen_ashram2.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402
import gen_ashram as AS  # noqa: E402


def thatch_pyramid(name, a0, z0, z_apex, layers=4, thick=0.22, droop=0.12, mat="thatch"):
    """Four-sided layered thatch (apothem a0 at the eave)."""
    prof = [(0.0, z_apex - thick * 2.2), (a0 - 0.05, z0 - droop + 0.02)]
    for k in range(layers):
        t0, t1 = k / layers, (k + 1) / layers
        ra, rb = a0 * (1 - t0), a0 * (1 - t1)
        za = z0 - droop + (z_apex - z0) * t0
        zb = z0 + (z_apex - z0) * t1
        prof += [(ra, za - 0.03 if k == 0 else za), (ra + 0.06, za + thick * 0.45),
                 (rb + (ra - rb) * 0.2, zb - thick * 0.1), (rb + 0.06, zb - thick * 0.02)]
    prof.append((0.0, z_apex + 0.05))
    # dense round lathe mapped onto a square (so the straw combing has vertices to work with)
    ob = A.rlathe(name, prof, mat, segs=96, angle=50)
    for vtx in ob.data.vertices:
        co = vtx.co
        th = math.atan2(co.y, co.x)
        k = 1 / max(abs(math.cos(th)), abs(math.sin(th)))
        co.x *= k
        co.y *= k
    AS.combed(ob, seed=layers)
    return ob


def pavilion(v):
    S = 5.0
    # platform
    ipk.box("plat", (S + 1.0, S + 1.0, 0.3), (0, 0, 0), "mud", bevel=0.06)
    ipk.box("platw", (S + 1.02, S + 1.02, 0.12), (0, 0, 0.0), "mud_wash", bevel=0.03)
    for i in range(2):
        ipk.box(f"st{i}", (1.6, 0.35, 0.2 - 0.1 * i), (0, -(S / 2 + 0.5 + 0.17 + 0.35 * i), 0), "mud", bevel=0.03)
    z0 = 0.3
    H = 2.4
    a = S / 2 - 0.1
    posts = [(sx * a, sy * a) for sx in (-1, 1) for sy in (-1, 1)] + [(0, a), (0, -a), (a, 0), (-a, 0)]
    for i, (x, y) in enumerate(posts):
        ipk.box(f"pb{i}", (0.34, 0.34, 0.12), (x, y, z0), "sandstone_lt" if "sandstone_lt" in ipk.PALETTE else "mud",
                bevel=0.02)
        ipk.smooth(ipk.cyl(f"p{i}", 0.11, H, (x, y, z0 + 0.12), "sal_wood", segs=10, r2=0.095), 50)
    zt = z0 + 0.12 + H
    for sy in (-1, 1):
        ipk.box(f"bx{sy}", (S + 0.3, 0.18, 0.2), (0, sy * a, zt), "sal_wood", bevel=0.01)
        ipk.box(f"by{sy}", (0.18, S - 0.1, 0.2), (sy * a, 0, zt + 0.2), "sal_wood", bevel=0.01)
    # cross ties and a central king post
    ipk.box("tie", (0.16, S - 0.1, 0.16), (0, 0, zt + 0.4), "sal_wood")
    apex = zt + 2.5
    ipk.box("king", (0.14, 0.14, apex - zt - 0.6), (0, 0, zt + 0.56), "sal_wood")
    # bamboo hip rafters from the apex to the corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            ipk.smooth(ipk.tube(f"hr{sx}{sy}", [(0, 0, apex - 0.15), (sx * (a + 0.9), sy * (a + 0.9), zt - 0.1)], 0.05,
                                "bamboo", segs=6), 60)
    th = thatch_pyramid("roof", a + 0.95, zt + 0.05, apex, layers=4)
    AS.jitter(th, 0.04, seed=5)
    # ragged straw fringe along the four eaves
    rng = random.Random(3)
    e = a + 0.97
    ze = zt + 0.05 - 0.12 - 0.02
    k = 0
    for side in range(4):
        for i in range(int(2 * e / 0.08)):
            u = -e + (i + 0.5) * 0.08 + rng.uniform(-0.02, 0.02)
            x, y = [(u, -e), (e, u), (u, e), (-e, u)][side]
            ipk.cyl(f"tf{k}", 0.045, 0.2 * rng.uniform(0.6, 1.2), (x, y, ze), "thatch_dk", segs=4, r2=0.0, rot=(math.pi, 0, 0))
            k += 1
    # rope binding bands on the roof
    ipk.smooth(ipk.cyl("knot", 0.2, 0.45, (0, 0, apex - 0.1), "thatch_dk", segs=10, r2=0.06), 50)
    ipk.smooth(ipk.torus("knotr", 0.17, 0.03, (0, 0, apex), "rope", segs=16, rsegs=6), 80)
    # central havan kund: stepped square brick altar with a sunken pit (three tiers)
    for i, (w, h) in enumerate(((1.2, 0.12), (0.95, 0.12), (0.7, 0.12))):
        zz = z0 + 0.12 * i
        for sx in (-1, 1):
            ipk.box(f"hk{i}x{sx}", (0.12, w, h), (sx * (w / 2 - 0.06), 0, zz), "terracotta", bevel=0.01)
            ipk.box(f"hk{i}y{sx}", (w - 0.24, 0.12, h), (0, sx * (w / 2 - 0.06), zz), "terracotta", bevel=0.01)
    ipk.box("pit", (0.46, 0.46, 0.05), (0, 0, z0), "ash")
    # a few kusha-grass mats (asana) around the fire for students
    for i, ang in enumerate((-90, 30, 150, -30, 210)):
        r = 1.5
        m = ipk.box(f"mat{i}", (0.75, 0.55, 0.025), (r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang)), z0),
                    "palm_leaf", bevel=0.008)
        m.rotation_euler = (0, 0, math.radians(ang + 90))
    return ipk.finish(v["name"])


def fence(v):
    L = 3.0
    rng = random.Random(v.get("seed", 4))
    gate = v.get("gate", False)
    Hf = 1.3
    # end posts
    for sx in (-1, 1):
        hp = Hf + (0.55 if gate else 0.15)
        x = sx * (L / 2 - 0.06)
        ipk.smooth(ipk.cyl(f"post{sx}", 0.07, hp, (x, 0, 0), "sal_wood", segs=8, r2=0.06), 50)
    gap = (-0.7, 0.7) if gate else None
    # rails (split bamboo, half-round as flattened cylinders) on the -Y face
    for k, z in enumerate((0.25, 0.7, 1.15)):
        for (x0, x1) in (((-L / 2, gap[0]), (gap[1], L / 2)) if gate else ((-L / 2, L / 2),)):
            r = ipk.cyl(f"rail{k}{x0}", 0.035, x1 - x0, (x0, -0.05, z), "bamboo", segs=8, rot=(0, math.pi / 2, 0))
            r.scale = (1, 0.6, 1)
            ipk.smooth(r, 60)
    # stakes
    x = -L / 2 + 0.12
    i = 0
    while x < L / 2 - 0.1:
        if not (gate and gap[0] - 0.02 < x < gap[1] + 0.02):
            h = Hf + rng.uniform(-0.08, 0.06)
            s = ipk.cyl(f"stk{i}", 0.025, h, (x, 0.0, 0), "bamboo", segs=6, r2=0.02)
            s.rotation_euler = (rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), 0)
            ipk.smooth(s, 60)
        x += 0.075 + rng.uniform(-0.01, 0.01)
        i += 1
    # lashing knots at the rails on every 4th stake
    if gate:
        # gate posts lintel and leaf
        ipk.smooth(ipk.cyl("lintel", 0.06, L - 0.1, (-(L - 0.1) / 2, 0, Hf + 0.5), "bamboo", segs=8,
                           rot=(0, math.pi / 2, 0)), 60)
        for sx in (-1, 1):
            ipk.smooth(ipk.cyl(f"gp{sx}", 0.065, Hf + 0.5, (sx * 0.74, 0, 0), "sal_wood", segs=8), 50)
        # leaf: frame + diagonal brace + stakes, standing slightly open (rotated 20 deg about the left post)
        leaf = []
        Wl = 1.38
        for z in (0.2, 1.1):
            leaf.append(ipk.box(f"lr{z}", (Wl, 0.06, 0.08), (Wl / 2, 0, z), "sal_wood"))
        for k in range(14):
            leaf.append(ipk.cyl(f"ls{k}", 0.022, 1.15, (0.06 + k * (Wl - 0.12) / 13, 0.05, 0.1), "bamboo", segs=6))
        br = ipk.box("lbr", (math.hypot(Wl, 0.9), 0.05, 0.07), (0, 0, 0), "sal_wood")
        br.location = (Wl / 2, -0.04, 0.65 - 0.035)
        br.rotation_euler = (0, -math.atan2(0.9, Wl), 0)
        leaf.append(br)
        piv = ipk.bpy.data.objects.new("pivot", None)
        ipk._link(piv)
        piv.location = (-0.68, 0, 0)
        piv.rotation_euler = (0, 0, math.radians(-25))
        for o in leaf:
            o.parent = piv
        ipk.bpy.context.view_layer.update()
        for o in leaf:
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
        ipk.bpy.data.objects.remove(piv)
    return ipk.finish(v["name"])


B = {
    "IPK_Arch_AshramPavilion_Open": (pavilion, {"name": "IPK_Arch_AshramPavilion_Open"},
                                     "Open gurukul pavilion (yajna-shala / teaching shed) 5 x 5 m: low mud platform with lime-wash skirt, 8 sal posts on stone pads, timber plates and tie, bamboo hip rafters, four-sided layered thatch (combed straw ridges) with straw fringe and bound top-knot, central three-tier brick havan kund with ash pit, palm-leaf mats for students."),
    "IPK_Arch_Fence_Bamboo": (fence, {"name": "IPK_Arch_Fence_Bamboo"},
                              "Ashram bamboo fence module 3.0 m (X), 1.3 m high: close-set bamboo stakes on three split-bamboo rails, sal end posts. Tiles along X."),
    "IPK_Arch_Fence_BambooGate": (fence, {"name": "IPK_Arch_Fence_BambooGate", "gate": True, "seed": 9},
                                  "Fence module with a 1.4 m gate: tall sal gate posts, bamboo lintel, braced lashed leaf standing ajar. Same 3.0 m length as Fence_Bamboo."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
