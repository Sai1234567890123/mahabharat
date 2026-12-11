"""Stone ghat steps: 6 m modules that tile along X.

All modules: 6.0 m wide (X), 6.0 m deep (Y), lowest step at z=0 on the water side (-Y), top at
z=3.0 on the land side (+Y). Ten risers of 0.30 m with 0.60 m treads. Steps are laid as dressed
blocks with staggered joints and bevelled arrises; the lowest two courses are water-stained.

  Straight  - plain flight, tiles side by side along X
  Corner    - outer corner: steps wrap round two sides (-X and -Y), so a run can turn 90 degrees
  Landing   - 6 x 6 m paved landing at the top height (3.0 m) with a moulded water-side edge
  EndCheek  - straight flight with a sloping cheek wall and lamp pillar on its +X end

    python3 gen_ghats.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402

ipk.PALETTE.setdefault("sandstone_md", ((0.56, 0.38, 0.25), 0.88, 0.0))
ipk.PALETTE.setdefault("sandstone_wet", ((0.33, 0.24, 0.17), 0.45, 0.0))

W, D, NR, RISE = 6.0, 6.0, 10, 0.30
RUN = D / NR


def stone(i, rng):
    if i < 2:
        return "sandstone_wet"
    return rng.choice(["sandstone"] * 5 + ["sandstone_md"] * 4 + ["sandstone_lt"])


def course(name, x0, x1, y0, y1, h, i, rng, along="X", block=2.0, offset=0.0):
    """One step course: blocks along `along` from x0..x1 (or y0..y1), full height 0..h."""
    a0, a1 = (x0, x1) if along == "X" else (y0, y1)
    cuts = [a0]
    p = a0 + (block * 0.5 if offset else block)
    while p < a1 - 0.3:
        cuts.append(p)
        p += block
    cuts.append(a1)
    out = []
    for k in range(len(cuts) - 1):
        u0, u1 = cuts[k] + 0.006, cuts[k + 1] - 0.006
        if along == "X":
            sz, loc = (u1 - u0, y1 - y0 - 0.012, h), ((u0 + u1) / 2, (y0 + y1) / 2, 0)
        else:
            sz, loc = (x1 - x0 - 0.012, u1 - u0, h), ((x0 + x1) / 2, (u0 + u1) / 2, 0)
        out.append(ipk.box(f"{name}_{k}", sz, loc, stone(i, rng), bevel=0.025))
    return out


def straight(v):
    rng = random.Random(v.get("seed", 3))
    for i in range(NR):
        y0 = -D / 2 + i * RUN
        course(f"c{i}", -W / 2, W / 2, y0, y0 + RUN, RISE * (i + 1), i, rng, offset=i % 2)
    if v.get("cheek"):
        cheek_and_lamp(rng)
    return ipk.finish(v["name"])


def cheek_and_lamp(rng):
    # sloping cheek wall along the +X edge: profile in (y, z) extruded along X
    t = 0.6
    pts = [(-D / 2 - 0.2, 0), (D / 2, 0), (D / 2, RISE * NR + 0.6), (D / 2 - 0.4, RISE * NR + 0.6),
           (-D / 2 + 0.2, 0.75), (-D / 2 - 0.2, 0.75)]
    ob = ipk.extrude_profile("cheek", [(y, z) for y, z in pts], t, "sandstone", loc=(W / 2 + t / 2, 0, 0),
                             rot=(0, 0, math.pi / 2))
    # rotate so the profile's x runs along -Y... extrude_profile's x is our y; rotation +90 maps x->y
    del ob
    # coping band
    cp = [(-D / 2 - 0.25, 0.75), (-D / 2 + 0.2, 0.75), (D / 2 - 0.4, RISE * NR + 0.6), (D / 2 + 0.05, RISE * NR + 0.6),
          (D / 2 + 0.05, RISE * NR + 0.72), (D / 2 - 0.45, RISE * NR + 0.72), (-D / 2 + 0.15, 0.87), (-D / 2 - 0.25, 0.87)]
    ipk.extrude_profile("coping", cp, t + 0.1, "sandstone_lt", loc=(W / 2 + t / 2, 0, 0), rot=(0, 0, math.pi / 2))
    # lamp pillar (deepa stambha) at the water end of the cheek
    x, y = W / 2 + t / 2, -D / 2 + 0.05
    A.plathe("lp_base", [(0.35, 0.87), (0.35, 1.07), (0.3, 1.12)], 4, "sandstone", loc=(x, y, 0))
    A.plathe("lp_shaft", [(0.16, 1.12), (0.14, 2.3)], 8, "sandstone", loc=(x, y, 0))
    for k in range(3):
        z = 1.4 + k * 0.32
        A.rlathe(f"lp_ring{k}", [(0, z), (0.26, z), (0.28, z + 0.03), (0.2, z + 0.07), (0, z + 0.07)], "sandstone_lt",
                 loc=(x, y, 0), segs=16)
    A.rlathe("lp_cup", [(0, 2.3), (0.12, 2.3), (0.26, 2.42), (0.3, 2.48), (0.22, 2.5), (0, 2.46)], "brass", loc=(x, y, 0),
             segs=20)


def corner(v):
    """Outer corner: course i is an L-shaped band around the inner square, height (i+1)*RISE.
    Steps descend toward -X and -Y; the +X and +Y edges match Straight modules."""
    rng = random.Random(v.get("seed", 5))
    for i in range(NR):
        c0 = -W / 2 + i * RUN      # band inner offset
        h = RISE * (i + 1)
        # band along X (the -Y side of the square c0..W/2)
        course(f"cx{i}", c0, W / 2, c0, c0 + RUN, h, i, rng, along="X", offset=i % 2)
        # band along Y (the -X side), excluding the corner square already laid
        course(f"cy{i}", c0, c0 + RUN, c0 + RUN, D / 2, h, i, rng, along="Y", offset=(i + 1) % 2)
    return ipk.finish(v["name"])


def inner_corner(v):
    """Inner (concave) corner, for tanks: course i is an L-shaped band whose height follows max(x, y), so the
    steps descend toward -X and -Y into the corner. The -X edge matches a Straight module (rotated 0) and the
    -Y edge a Straight module turned 90 degrees (descending toward -X)."""
    rng = random.Random(v.get("seed", 6))
    for i in range(NR):
        c0 = -W / 2 + i * RUN
        c1 = c0 + RUN
        h = RISE * (i + 1)
        course(f"ix{i}", c0, c1, -D / 2, c1, h, i, rng, along="Y", offset=i % 2)
        if c0 > -W / 2 + 1e-6:
            course(f"iy{i}", -W / 2, c0, c0, c1, h, i, rng, along="X", offset=(i + 1) % 2)
    return ipk.finish(v["name"])


def landing(v):
    rng = random.Random(v.get("seed", 9))
    top = RISE * NR
    # core block, then paving slabs in a running-bond grid, moulded edge on the -Y side
    ipk.box("core", (W - 0.02, D - 0.02, top - 0.12), (0, 0, 0), "sandstone_md")
    slab = 1.0
    for r in range(int(D / slab)):
        y0 = -D / 2 + r * slab
        off = 0.5 if r % 2 else 0.0
        x = -W / 2
        k = 0
        while x < W / 2 - 1e-6:
            w = slab * (1.5 if (k + r) % 3 == 0 else 1.0)
            if k == 0 and off:
                w = off
            x1 = min(W / 2, x + w)
            ipk.box(f"pv{r}_{k}", (x1 - x - 0.012, slab - 0.012, 0.12), ((x + x1) / 2, y0 + slab / 2, top - 0.12),
                    rng.choice(["sandstone"] * 4 + ["sandstone_md"] * 3 + ["sandstone_lt"]), bevel=0.01)
            x = x1
            k += 1
    # moulded edge band on the water side (bullnose + recessed fillet) and the riser below it
    edge = A.moulding_run("edge", W, [(0.0, top - 0.5), (0.06, top - 0.48), (0.06, top - 0.36), (0.02, top - 0.32),
                                      (0.02, top - 0.24), (0.08, top - 0.2), (0.09, top - 0.1), (0.07, top),
                                      (0.0, top)], "sandstone_lt", loc=(0, -D / 2, 0))
    del edge
    # two mooring / lamp bollards at the water edge
    for sx in (-1, 1):
        A.rlathe(f"boll{sx}", [(0, 0), (0.18, 0), (0.18, 0.08), (0.14, 0.12), (0.13, 0.5), (0.17, 0.56), (0.12, 0.62),
                               (0, 0.64)], "sandstone_lt", loc=(sx * 2.2, -D / 2 + 0.4, top), segs=16)
    return ipk.finish(v["name"])


B = {
    "IPK_Arch_Ghat_Straight": (straight, {"name": "IPK_Arch_Ghat_Straight"},
                               "Ghat flight module 6 x 6 m, 10 risers x 0.3 m (top 3.0 m), 0.6 m treads; staggered dressed sandstone blocks with bevelled arrises, water-stained lowest two courses. Tiles along X."),
    "IPK_Arch_Ghat_Corner": (corner, {"name": "IPK_Arch_Ghat_Corner"},
                             "Outer-corner ghat module 6 x 6 m: steps wrap round the -X and -Y sides, matching Straight modules on +X/+Y."),
    "IPK_Arch_Ghat_InnerCorner": (inner_corner, {"name": "IPK_Arch_Ghat_InnerCorner"},
                                  "Inner (concave) corner for ghats round a tank: 6 x 6 m, the same 10 courses as Straight but L-shaped so the steps fall toward -X and -Y into the corner; joins a Straight run on its -X side and a 90-degree turned run on its -Y side."),
    "IPK_Arch_Ghat_Landing": (landing, {"name": "IPK_Arch_Ghat_Landing"},
                              "Paved ghat landing 6 x 6 m at 3.0 m with running-bond slabs, moulded water-side edge and two bollards; fits behind or between flights."),
    "IPK_Arch_Ghat_EndCheek": (straight, {"name": "IPK_Arch_Ghat_EndCheek", "cheek": True, "seed": 4},
                               "Straight ghat module with a sloping cheek wall, coping and a brass-cupped lamp pillar on the +X end (end of a run)."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
