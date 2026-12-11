"""Vedic gurukul / ashram huts: round and rectangular, mud-plaster walls on a raised mud plinth,
sal-timber and bamboo frame, layered thatch roofs with deep overhangs. Door toward -Y.

    python3 gen_ashram.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402

ipk.PALETTE.setdefault("thatch_dk", ((0.45, 0.35, 0.18), 0.95, 0.0))
ipk.PALETTE.setdefault("mud_wash", ((0.70, 0.58, 0.42), 0.95, 0.0))   # lime-washed mud band


def jitter(ob, amount, seed=1, zmin=-1e9):
    """Randomly push vertices radially (in XY) to roughen thatch silhouettes."""
    import random
    rng = random.Random(seed)
    for vtx in ob.data.vertices:
        co = vtx.co
        if co.z < zmin:
            continue
        r = math.hypot(co.x, co.y)
        if r < 0.05:
            continue
        f = 1 + rng.uniform(-amount, amount) / max(r, 0.5)
        co.x *= f
        co.y *= f
        co.z += rng.uniform(-amount, amount) * 0.5
    return ob


def straw_fringe(name, r, z, n=110, length=0.22, mat="thatch_dk", seed=2):
    """Ring of short hanging straw tufts (thin cones) along an eave of radius r."""
    import random
    rng = random.Random(seed)
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / n
        L = length * rng.uniform(0.6, 1.2)
        rr = r + rng.uniform(-0.04, 0.03)
        ipk.cyl(f"{name}{i}", 0.05, L, (rr * math.cos(a), rr * math.sin(a), z), mat, segs=4, r2=0.0,
                rot=(math.pi, 0, a))


def thatch_cone(name, r0, z0, z_apex, layers=4, thick=0.22, droop=0.12, mat="thatch"):
    """Layered conical thatch: each layer is a lathe band with a thick ragged lip."""
    prof = []
    # underside (inside the hut): straight cone
    prof.append((0.0, z_apex - thick * 2.2))
    prof.append((r0 - 0.05, z0 - droop + 0.02))
    # outer surface from eave up to apex in stepped layers
    for k in range(layers):
        t0 = k / layers
        t1 = (k + 1) / layers
        ra = r0 * (1 - t0)
        rb = r0 * (1 - t1)
        za = z0 - droop + (z_apex - z0) * t0
        zb = z0 + (z_apex - z0) * t1
        prof += [(ra, za - 0.03 if k == 0 else za), (ra + 0.06, za + thick * 0.45), (rb + (ra - rb) * 0.2, zb - thick * 0.1),
                 (rb + 0.06, zb - thick * 0.02)]
    prof.append((0.0, z_apex + 0.05))
    ob = A.rlathe(name, prof, mat, segs=96, angle=50)
    combed(ob, seed=layers)
    jitter(ob, 0.05, seed=layers)
    return ob


def combed(ob, amp=0.03, ridges=56, seed=1):
    """Fine radial ridges (combed straw bundles) on a lathed thatch: push the outer surface in and out with
    angle, with the phase wandering by height so bundles do not line up like a gear."""
    import random
    rng = random.Random(seed)
    ph = [rng.uniform(0, 6.28) for _ in range(8)]
    for vtx in ob.data.vertices:
        co = vtx.co
        r = math.hypot(co.x, co.y)
        if r < 0.15:
            continue
        th = math.atan2(co.y, co.x)
        f = 1 + amp * (math.sin(ridges * th + 2.5 * co.z + ph[0]) * 0.7 + math.sin(ridges * 1.7 * th + ph[1]) * 0.3) \
            * min(1.0, r / 0.8)
        co.x *= f
        co.y *= f


def round_hut(v):
    R = v.get("r", 2.6)
    Hw = v.get("wall_h", 2.1)
    # mud plinth with rounded edge and a front step
    A.rlathe("plinth", [(0, 0), (R + 0.55, 0), (R + 0.6, 0.15), (R + 0.55, 0.3), (R + 0.45, 0.35), (0, 0.35)], "mud", segs=48)
    ipk.box("step", (1.4, 0.6, 0.18), (0, -(R + 0.75), 0), "mud", bevel=0.04)
    z0 = 0.35
    gap = math.radians(26)              # door opening (~1.2 m at this radius)
    a_door = -math.pi / 2
    A.ring_wall("wall", R - 0.25, R, z0, z0 + Hw, a_door + gap / 2, a_door + 2 * math.pi - gap / 2, "mud", segs=64)
    A.ring_wall("overdoor", R - 0.25, R, z0 + 1.75, z0 + Hw, a_door - gap / 2, a_door + gap / 2, "mud", segs=64)
    # lime-washed dado band and painted border band outside
    A.ring_wall("dado", R, R + 0.015, z0, z0 + 0.45, a_door + gap / 2, a_door + 2 * math.pi - gap / 2, "mud_wash", segs=64)
    A.ring_wall("band", R, R + 0.015, z0 + 1.55, z0 + 1.65, a_door + gap / 2, a_door + 2 * math.pi - gap / 2, "terracotta",
                segs=64)
    # door frame: sal posts and lintel
    dx = math.sin(gap / 2) * R
    for sx in (-1, 1):
        ipk.box(f"jamb{sx}", (0.12, 0.32, 1.75), (sx * (dx - 0.04), -(R - 0.12), z0), "sal_wood", bevel=0.01)
    ipk.box("lintel", (2 * dx + 0.4, 0.34, 0.14), (0, -(R - 0.12), z0 + 1.72), "sal_wood", bevel=0.01)
    ipk.box("sill", (2 * dx, 0.34, 0.06), (0, -(R - 0.12), z0), "sal_wood")
    # wall-plate ring and rafters (bamboo) radiating to the apex, visible under the eave
    zt = z0 + Hw
    A.ring_wall("plate", R - 0.3, R + 0.05, zt, zt + 0.12, 0, 2 * math.pi, "sal_wood", segs=48)
    apex = zt + v.get("roof_h", 2.5)
    r_eave = R + 0.95
    for i in range(16):
        a = 2 * math.pi * i / 16 + math.pi / 16
        p0 = (math.cos(a) * (r_eave - 0.05), math.sin(a) * (r_eave - 0.05), zt - 0.12)
        p1 = (math.cos(a) * 0.2, math.sin(a) * 0.2, apex - 0.55)
        ipk.smooth(ipk.tube(f"raft{i}", [p0, p1], 0.045, "bamboo", segs=6), 60)
    # thatch roof with rope bands and a bound top-knot
    thatch_cone("roof", r_eave, zt + 0.05, apex, layers=v.get("layers", 5), thick=0.28, droop=0.18)
    straw_fringe("fr", r_eave + 0.02, zt + 0.05 - 0.18 + 0.02, n=int(r_eave * 30))
    for k, t in enumerate((0.5, 0.75)):
        rr = r_eave * (1 - t)
        zz = zt + 0.05 + (apex - zt - 0.05) * t + 0.02
        ipk.smooth(ipk.torus(f"rope{k}", rr + 0.09, 0.035, (0, 0, zz), "rope", segs=40, rsegs=6), 80)
    A.rlathe("knot", [(0, apex - 0.1), (0.24, apex - 0.1), (0.2, apex + 0.15), (0.13, apex + 0.3), (0.18, apex + 0.42),
                      (0.05, apex + 0.6), (0, apex + 0.62)], "thatch_dk", segs=16, angle=50)
    ipk.smooth(ipk.torus("knotrope", 0.15, 0.03, (0, 0, apex + 0.22), "rope", segs=20, rsegs=6), 80)
    # wooden plank door, slightly open
    d = ipk.box("door", (2 * dx - 0.2, 0.06, 1.65), (0, 0, 0), "teak", bevel=0.008)
    d.location = (-(dx - 0.12) + (2 * dx - 0.2) / 2 * math.cos(math.radians(35)),
                  -(R - 0.3) + (2 * dx - 0.2) / 2 * math.sin(math.radians(35)), z0 + 0.04)
    d.rotation_euler = (0, 0, math.radians(35))
    for k in range(3):
        b = ipk.box(f"batten{k}", (2 * dx - 0.25, 0.03, 0.08), (0, 0, 0), "teak_dark")
        b.location = d.location + ipk.Vector((0.04 * math.sin(math.radians(35)), -0.04 * math.cos(math.radians(35)), 0.2 + k * 0.6))
        b.rotation_euler = d.rotation_euler
    return ipk.finish(v["name"])


def rect_hut(v):
    L, Wd, Hw = v.get("l", 6.0), v.get("w", 4.2), 2.2
    # plinth with a front veranda strip
    ver = 1.4
    ipk.box("plinth", (L + 0.9, Wd + 0.9 + ver, 0.4), (0, -ver / 2, 0), "mud", bevel=0.06)
    for i in range(2):
        ipk.box(f"step{i}", (1.6, 0.35, 0.27 - 0.13 * i), (0, -(Wd / 2 + 0.45 + ver + 0.17 + 0.35 * i), 0), "mud", bevel=0.04)
    z0 = 0.4
    t = 0.25
    # walls with door (front) and windows (sides)
    dw, dh = 1.1, 1.85
    fy = -Wd / 2 + t / 2
    ipk.box("wF_l", ((L - dw) / 2, t, Hw), (-(L + dw) / 4, fy, z0), "mud")
    ipk.box("wF_r", ((L - dw) / 2, t, Hw), ((L + dw) / 4, fy, z0), "mud")
    ipk.box("wF_t", (dw, t, Hw - dh), (0, fy, z0 + dh), "mud")
    ipk.box("wB", (L, t, Hw), (0, Wd / 2 - t / 2, z0), "mud")
    wwin, hwin, zwin = 0.7, 0.6, 1.0
    for sx in (-1, 1):
        x = sx * (L / 2 - t / 2)
        side = Wd - 2 * t
        ipk.box(f"wS{sx}_a", (t, (side - wwin) / 2, Hw), (x, -(side + wwin) / 4, z0), "mud")
        ipk.box(f"wS{sx}_b", (t, (side - wwin) / 2, Hw), (x, (side + wwin) / 4, z0), "mud")
        ipk.box(f"wS{sx}_c", (t, wwin, zwin), (x, 0, z0), "mud")
        ipk.box(f"wS{sx}_d", (t, wwin, Hw - zwin - hwin), (x, 0, z0 + zwin + hwin), "mud")
        for k in range(4):
            ipk.smooth(ipk.cyl(f"bar{sx}{k}", 0.02, hwin, (x, -wwin / 2 + (k + 0.5) * wwin / 4, z0 + zwin), "bamboo", segs=6), 60)
        ipk.box(f"wl{sx}", (t + 0.06, wwin + 0.3, 0.1), (x, 0, z0 + zwin + hwin), "sal_wood")
    # lime-wash dado all round (thin skin on the outside faces)
    ipk.box("dadoB", (L + 0.02, 0.02, 0.45), (0, Wd / 2 + 0.01, z0), "mud_wash")
    for sx in (-1, 1):
        ipk.box(f"dadoS{sx}", (0.02, Wd + 0.02, 0.45), (sx * (L / 2 + 0.01), 0, z0), "mud_wash")
        ipk.box(f"dadoF{sx}", ((L - dw) / 2, 0.02, 0.45), (sx * (L + dw) / 4, -Wd / 2 - 0.01, z0), "mud_wash")
    # door frame
    for sx in (-1, 1):
        ipk.box(f"jamb{sx}", (0.12, t + 0.06, dh), (sx * (dw / 2 - 0.06), fy, z0), "sal_wood")
    ipk.box("lintel", (dw + 0.5, t + 0.08, 0.14), (0, fy, z0 + dh), "sal_wood")
    # timber frame: corner posts, wall plates, king posts and ridge
    zt = z0 + Hw
    for sx in (-1, 1):
        for sy in (-1, 1):
            ipk.box(f"post{sx}{sy}", (0.18, 0.18, Hw + 0.12), (sx * (L / 2 - 0.05), sy * (Wd / 2 - 0.05), z0), "sal_wood")
    for sy in (-1, 1):
        ipk.box(f"plate{sy}", (L + 0.4, 0.2, 0.16), (0, sy * (Wd / 2 - 0.05), zt), "sal_wood")
    ridge_z = zt + 1.9
    for sx in (-1, 1):
        ipk.box(f"king{sx}", (0.16, 0.16, ridge_z - zt), (sx * (L / 2 - 0.05), 0, zt), "sal_wood")
    ipk.smooth(ipk.cyl("ridge", 0.1, L + 1.6, (-(L + 1.6) / 2, 0, ridge_z - 0.05), "sal_wood", segs=10, rot=(0, math.pi / 2, 0)), 50)
    # front veranda posts carrying the extended front slope
    for sx in (-1, 1):
        ipk.smooth(ipk.cyl(f"vpost{sx}", 0.08, 1.8, (sx * (L / 2 - 0.4), -(Wd / 2 + ver - 0.1), z0), "bamboo", segs=10), 60)
    ipk.box("vbeam", (L + 0.4, 0.16, 0.14), (0, -(Wd / 2 + ver - 0.1), z0 + 1.76), "sal_wood")
    # rafters (bamboo) from ridge to eaves, both slopes, visible in the overhang
    over = 0.8
    run_b = Wd / 2 + over
    run_f = Wd / 2 + ver + 0.35
    for i in range(9):
        x = -L / 2 - 0.3 + i * (L + 0.6) / 8
        for sy, run in ((1, run_b), (-1, run_f)):
            p0 = (x, 0, ridge_z - 0.3)
            drop = (ridge_z - zt) * run / (Wd / 2) if sy > 0 else (ridge_z - (z0 + 2.08)) * run / (Wd / 2 + ver - 0.1)
            p1 = (x, sy * run * 0.97, ridge_z - 0.3 - drop)
            ipk.smooth(ipk.tube(f"raft{i}{sy}", [p0, p1], 0.04, "bamboo", segs=6), 60)
    # thatch: two layered slopes (profile in Y-Z, extruded along X), ridge bundle
    for sy, run in ((1, run_b), (-1, run_f)):
        slope = (ridge_z - zt) / (Wd / 2) if sy > 0 else (ridge_z - (z0 + 2.08)) / (Wd / 2 + ver - 0.1)
        pts = [(0.0, ridge_z + 0.05)]
        n = 4
        for k in range(1, n + 1):
            yk = run * k / n
            zk = ridge_z + 0.05 - slope * yk
            pts += [(yk - 0.03, zk + 0.07), (yk + 0.06, zk - 0.16)]
        pts += [(run + 0.04, ridge_z - slope * run - 0.22), (run - 0.1, ridge_z - slope * run - 0.24), (0.0, ridge_z - 0.2)]
        pts = [(sy * y, z) for y, z in pts]
        if sy < 0:
            pts = list(reversed(pts))
        # one extrusion, cut into 0.08 m slices along the ridge so the surface can be combed into straw bundles
        import bmesh
        Lr = L + 1.6
        nz = math.cos(math.atan(slope))
        ny = sy * math.sin(math.atan(slope))
        sl = ipk.extrude_profile(f"thatch{sy}", pts, Lr, "thatch", loc=(0, 0, 0), rot=(0, 0, math.pi / 2))
        bm = bmesh.new()
        bm.from_mesh(sl.data)
        nsl = 96
        for q in range(1, nsl):
            yc = -Lr / 2 + Lr * q / nsl
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, yc, 0),
                                   plane_no=(0, 1, 0))
        for vtx in bm.verts:
            xw = -vtx.co.y                      # local y -> world -x after the +90 deg turn
            d = 0.02 * (0.5 * math.sin(2 * math.pi * xw / 0.47 + 0.3) + 0.3 * math.sin(2 * math.pi * xw / 0.29 + 1.1)
                        + 0.2 * math.sin(2 * math.pi * xw / 0.19 + 2.0))
            vtx.co.z += d * nz
            vtx.co.x += d * ny
        bm.to_mesh(sl.data)
        bm.free()
        ipk.smooth(sl, 40)
        ob = None
        # straw tufts hanging along the eave line
        import random
        rng = random.Random(7 + sy)
        ye = sy * (run + 0.02)
        ze = ridge_z - slope * run - 0.2
        for i in range(int((L + 1.6) / 0.07)):
            xx = -(L + 1.6) / 2 + (i + 0.5) * 0.07 + rng.uniform(-0.02, 0.02)
            ipk.cyl(f"tuft{sy}{i}", 0.045, 0.2 * rng.uniform(0.6, 1.2), (xx, ye, ze), "thatch_dk", segs=4, r2=0.0,
                    rot=(math.pi, 0, 0))
        # extrude_profile's x is our y after rotating +90 about Z (x -> y)
        del ob
    ipk.smooth(ipk.cyl("ridgecap", 0.2, L + 1.7, (-(L + 1.7) / 2, 0, ridge_z + 0.02), "thatch_dk", segs=12, rot=(0, math.pi / 2, 0)), 50)
    for k in range(5):
        x = -L / 2 + k * L / 4
        ipk.smooth(ipk.torus(f"tie{k}", 0.21, 0.025, (x, 0, ridge_z + 0.02), "rope", segs=16, rsegs=6, rot=(0, math.pi / 2, 0)), 80)
    # gable infill (wattle and mud triangles)
    for sx in (-1, 1):
        tri = [(-Wd / 2, zt + 0.15), (Wd / 2, zt + 0.15), (0.0, ridge_z - 0.12)]
        ob = ipk.extrude_profile(f"gable{sx}", tri, 0.12, "mud_wash", loc=(sx * (L / 2 - 0.05), 0, 0), rot=(0, 0, math.pi / 2))
        del ob
    return ipk.finish(v["name"])


B = {
    "IPK_Arch_AshramHut_Round": (round_hut, {"name": "IPK_Arch_AshramHut_Round"},
                                 "Round gurukul hut: 2.6 m radius mud-plaster wall on a raised mud plinth, lime-wash dado and terracotta band, sal door frame and half-open plank door, bamboo rafters on a wall plate, four-layer conical thatch with combed straw ridges and 0.95 m overhang, rope bands and bound top-knot."),
    "IPK_Arch_AshramHut_Rect": (rect_hut, {"name": "IPK_Arch_AshramHut_Rect"},
                                "Rectangular ashram hut 6.0 x 4.2 m: mud walls with door and barred side windows, sal post-and-plate frame, ridge on king posts, bamboo rafters, layered gable thatch extended over a front veranda on bamboo posts, ridge bundle with rope ties, wattle gables."),
    "IPK_Arch_AshramHut_RoundSmall": (round_hut, {"name": "IPK_Arch_AshramHut_RoundSmall", "r": 1.7, "wall_h": 1.8,
                                                  "roof_h": 3.0, "layers": 4},
                                      "Small round kutir (1.7 m radius, 1.8 m walls) with a steeper four-layer thatch cone: a student's or hermit's hut."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
