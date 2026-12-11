"""Small standalone architecture: lamp tower, village / ashram well, tulsi altar.

  DeepaStambha_Sand   5.2 m stone lamp tower: moulded square base, tapering octagonal shaft ringed with
                      projecting lamp brackets (rows of small cups), brass crown lamp.
  Well_Stone          round stepped well: stone kerb ring 2.0 m across with a coping, dark water disc inside,
                      sal-timber A-frame with a turned pulley, rope and a terracotta pot on the kerb.
  TulsiVrindavan      tulsi altar: moulded plinth and a small four-sided stone planter with niches for lamps,
                      a stylised tulsi shrub (foliage clusters) and a terracotta lamp.

    python3 gen_misc.py [out_dir] [--only NAME,...] [--no-render]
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


def deepa_stambha(v):
    st, tr = "sandstone", "sandstone_lt"
    A.moulded_plinth("base", 1.6, 0.9, st)
    A.plathe("ped", [(0.55, 0.9), (0.55, 1.3), (0.6, 1.35), (0.6, 1.45), (0.45, 1.5)], 4, st)
    H0, H1 = 1.5, 4.7
    A.plathe("shaft", [(0.34, H0), (0.2, H1)], 8, st)
    # rows of lamp brackets: each a short sloping arm ending in a cup
    rows = 7
    for k in range(rows):
        z = H0 + 0.3 + k * (H1 - H0 - 0.5) / (rows - 1)
        r = 0.34 + (0.2 - 0.34) * (z - H0) / (H1 - H0)
        n = 8 if k % 2 == 0 else 8
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n
            arm = ipk.box(f"arm{k}_{i}", (0.06, 0.22, 0.05), (0, 0, 0), st)
            arm.location = ((r + 0.08) * math.cos(a), (r + 0.08) * math.sin(a), z - 0.03)
            arm.rotation_euler = (0, 0, a - math.pi / 2)
            A.rlathe(f"cup{k}_{i}", [(0, 0), (0.03, 0), (0.06, 0.03), (0.065, 0.05), (0.0, 0.035)], tr,
                     loc=((r + 0.2) * math.cos(a), (r + 0.2) * math.sin(a), z), segs=10)
        A.rlathe(f"band{k}", [(0, z - 0.05), (r + 0.04, z - 0.05), (r + 0.06, z - 0.02), (r + 0.04, z), (0, z)], tr,
                 segs=16)
    # crown: lotus capital and brass lamp
    A.rlathe("cap", [(0, H1), (0.24, H1), (0.3, H1 + 0.1), (0.34, H1 + 0.18), (0.18, H1 + 0.24), (0, H1 + 0.24)], st,
             segs=24)
    A.petal_ring("cp", 12, 0.15, H1 + 0.02, 0.24, 0.12, 40, tr, thick=0.3)
    A.rlathe("lamp", [(0, H1 + 0.24), (0.08, H1 + 0.24), (0.05, H1 + 0.3), (0.05, H1 + 0.36), (0.18, H1 + 0.42),
                      (0.2, H1 + 0.46), (0.0, H1 + 0.43)], "brass", segs=24)
    A.rlathe("flame", [(0, H1 + 0.44), (0.03, H1 + 0.47), (0.0, H1 + 0.56)], "ghee_flame", segs=8)
    return ipk.finish(v["name"])


def well(v):
    R0, R1, Hk = 1.0, 0.72, 0.75
    rng = random.Random(3)
    # platform
    A.plathe("plat", [(1.6, 0), (1.6, 0.15), (1.55, 0.18)], 12, "sandstone_md")
    # kerb ring of dressed blocks
    nb = 16
    for i in range(nb):
        a0, a1 = 2 * math.pi * i / nb + 0.004, 2 * math.pi * (i + 1) / nb - 0.004
        A.ring_wall(f"kb{i}", R1, R0, 0.18, 0.18 + Hk - 0.1, a0, a1,
                    rng.choice(["sandstone", "sandstone", "sandstone_md", "sandstone_lt"]), segs=96)
    A.ring_wall("cope", R1 - 0.04, R0 + 0.05, 0.18 + Hk - 0.1, 0.18 + Hk, 0, 2 * math.pi, "sandstone_lt", segs=48)
    # inner shaft (dark) and water
    A.ring_wall("shaft", R1 - 0.05, R1, 0.0, 0.18, 0, 2 * math.pi, "sandstone_wet", segs=32)
    A.rlathe("water", [(0, 0.17), (R1 - 0.01, 0.17), (R1 - 0.01, 0.19), (0, 0.19)], "clay_black", segs=32)
    # timber A-frame with pulley
    zt = 0.18 + Hk
    top = zt + 1.7
    for sx in (-1, 1):
        for sy in (-1, 1):
            ipk.smooth(ipk.tube(f"leg{sx}{sy}", [(sx * (R0 - 0.08), sy * 0.35, zt - 0.02), (sx * 0.55, sy * 0.05, top)],
                                0.06, "sal_wood", segs=8), 50)
    ipk.smooth(ipk.cyl("axle", 0.05, 1.3, (-0.65, 0, top - 0.05), "sal_wood", segs=10, rot=(0, math.pi / 2, 0)), 50)
    A.rlathe("pulley", [(0, -0.07), (0.16, -0.07), (0.16, -0.05), (0.12, -0.03), (0.12, 0.03), (0.16, 0.05),
                        (0.16, 0.07), (0, 0.07)], "teak", segs=24).rotation_euler = (0, math.pi / 2, 0)
    pul = [o for o in ipk.bpy.context.scene.objects if o.name == "pulley"][0]
    pul.location = (0, 0, top - 0.05 + 0.0)
    # rope over the pulley down into the shaft, and a hanging pot
    ipk.tube("rope1", [(0, -0.13, top - 0.05), (0, -0.13, 0.4), (0, -0.13, 0.1)], 0.012, "rope", segs=6)
    ipk.tube("rope2", [(0, 0.13, top - 0.05), (0.15, 0.6, zt + 0.3), (0.3, R0 + 0.15, zt)], 0.012, "rope", segs=6)
    A.rlathe("pot", [(0, 0), (0.08, 0.01), (0.16, 0.08), (0.18, 0.15), (0.14, 0.24), (0.07, 0.28), (0.08, 0.31),
                     (0.06, 0.32), (0.0, 0.3)], "terracotta", loc=(0.55, -1.2, 0.18), segs=20)
    return ipk.finish(v["name"])


def tulsi(v):
    st, tr = "sandstone", "sandstone_lt"
    A.moulded_plinth("pl", 1.1, 0.35, st)
    A.plathe("body", [(0.38, 0.35), (0.38, 0.45), (0.34, 0.5), (0.34, 0.95), (0.4, 1.0), (0.42, 1.08), (0.36, 1.12)],
             4, st)
    # lamp niches on four faces (dark arched recess)
    for side in range(4):
        a = side * math.pi / 2 - math.pi / 2
        c, s = math.cos(a), math.sin(a)
        sz = (0.2, 0.03, 0.24) if side % 2 == 0 else (0.03, 0.2, 0.24)
        ipk.box(f"n{side}", sz, (0.345 * c, 0.345 * s, 0.6), "lacquer_blk")
        A.kalash(f"nk{side}", 0.36 * c, 0.36 * s, 0.86, 0.12, tr)
    # corner horn finials
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.rlathe(f"h{sx}{sy}", [(0, 0), (0.07, 0), (0.05, 0.1), (0.02, 0.2), (0, 0.24)], st,
                     loc=(sx * 0.32, sy * 0.32, 1.12), segs=10)
    ipk.box("soil", (0.5, 0.5, 0.03), (0, 0, 1.11), "mud")
    # tulsi shrub: stems and leaf clusters
    rng = random.Random(5)
    ipk.smooth(ipk.cyl("stem", 0.025, 0.45, (0, 0, 1.1), "sal_wood", segs=6), 60)
    for i in range(40):
        a = rng.uniform(0, 2 * math.pi)
        z = 1.22 + rng.uniform(0, 0.48)
        r = rng.uniform(0.03, 0.2) * (1.2 - (z - 1.22))
        sc = rng.uniform(0.04, 0.065)
        sp = ipk.sphere(f"lf{i}", 1.0, (r * math.cos(a), r * math.sin(a), z), "foliage", segs=8, rings=5,
                        scale=(sc, sc, sc * 0.8))
        ipk.smooth(sp, 80)
    for i in range(6):
        a = 2 * math.pi * i / 6
        sp = ipk.sphere(f"fl{i}", 0.025, (0.08 * math.cos(a), 0.08 * math.sin(a), 1.72), "silk_saffron" if i % 2 else
                        "flower_mari", segs=6, rings=4)
        del sp
    # terracotta lamp in the front niche
    A.rlathe("diya", [(0, 0), (0.04, 0), (0.06, 0.025), (0.055, 0.03), (0, 0.02)], "terracotta", loc=(0, -0.33, 0.48),
             segs=12)
    A.rlathe("dflame", [(0, 0.02), (0.012, 0.035), (0, 0.07)], "ghee_flame", loc=(0, -0.33, 0.48), segs=6)
    return ipk.finish(v["name"])


B = {
    "IPK_Arch_DeepaStambha_Sand": (deepa_stambha, {"name": "IPK_Arch_DeepaStambha_Sand"},
                                   "Stone lamp tower (deepa stambha) 5.2 m: moulded square base and pedestal, tapering octagonal shaft with seven rings of eight lamp brackets and cups, lotus capital, brass crown lamp with a ghee flame (emissive). For ghats, temple and palace courts."),
    "IPK_Arch_Well_Stone": (well, {"name": "IPK_Arch_Well_Stone"},
                            "Round stone well for ashram or village: 12-sided platform, kerb of 16 dressed blocks (2.0 m across) with coping, dark shaft mouth (the module stops at ground level; sink it into terrain or add a shaft), sal A-frame with a turned pulley, rope and a terracotta pot."),
    "IPK_Arch_TulsiVrindavan": (tulsi, {"name": "IPK_Arch_TulsiVrindavan"},
                                "Tulsi altar (vrindavan) 1.1 m square, 1.75 m high: moulded plinth, planter with four dark lamp niches and kalash marks, horn finials, stylised tulsi shrub with marigold flowers, lit terracotta diya in the front niche."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
