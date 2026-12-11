"""CON-0247 carved temple facade sweep: niches, jali screens, deep eaves, low Dutch angle, golden raking sun."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import _agent4 as a4

TITLE = "103 Years of Patience: Carved Facade Sweep at Golden Hour"
TARGET_CELL = (1, 1)
CHECKLIST = [
    dict(item="Row of niches housing carved deity figures", src="description", tags=["niches"], min=0.06),
    dict(item="Pierced jali screens on the upper storey", src="description", tags=["jali"], min=0.04),
    dict(item="Deep overhanging eaves (chajja) casting shadow", src="description", tags=["eaves"], min=0.03),
    dict(item="Ornate tiered wall fills the frame, rising diagonally", src="camera", tags=["facade"], min=0.15),
    dict(item="Dramatic low angle tilted upward, wide lens", src="camera", cam=dict(pitch_min=10, lens_max=35, z_max=2.0)),
    dict(item="Golden-hour sun raking across carvings, cool slate eave shadows", src="lighting", visual=True),
    dict(item="Burnished sandstone, slate-charcoal shadows, pale azure sky wedge", src="palette", visual=True),
]
VISUAL = {
    5: "pass: low warm sun rakes the pilasters and jali bars, deep slate shadow under both chajjas",
    6: "partial: burnished sandstone + charcoal recesses + azure sky, but the sky wedge is larger than the reel cell (set-back tiers hide behind the parapet)",
}


def build(k):
    rnd = random.Random(247)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.18, 0.38, 0.8), horizon=(0.6, 0.72, 0.88), strength=1.0)
    stone = k.mat_noise("sandstone", (0.16, 0.11, 0.07), (0.42, 0.3, 0.17), scale=9, rough=0.8, bump=1.0, detail=10)
    dark = k.mat("recess", (0.02, 0.018, 0.016), rough=0.9)
    L = 46.0
    x0 = -6.0
    xc = x0 + L / 2
    fac, nic, jal, eav = [], [], [], []
    # back wall
    fac.append(k.box("wall", (L, 1.0, 12), (xc, 0.5, 6), stone))
    # plinth bands with figure frieze
    for i, (z, d, h) in enumerate([(0.15, 1.6, 0.3), (0.45, 1.4, 0.3), (0.8, 1.25, 0.25), (1.1, 1.15, 0.2)]):
        fac.append(k.box(f"plinth{i}", (L, d, h), (xc, -d / 2, z), stone))
    P = []
    x = x0 + 0.3
    while x < x0 + L:
        P += a4.figurine(k, (x, -1.2, 0.3), 0.45, stone, rnd, name=f"frz{int(x * 10)}")
        x += 0.42
    fac.append(k.join(P, "frieze"))
    # niche storey: pilasters + niche pavilions with deities
    sp = 2.2
    n = int(L / sp)
    for i in range(n):
        x = x0 + 0.6 + i * sp
        fac.append(k.box(f"pil{i}", (0.45, 0.9, 3.1), (x, -0.45, 2.75), stone))
        fac.append(k.box(f"pilcap{i}", (0.7, 1.0, 0.2), (x, -0.5, 4.3), stone))
        nx = x + sp / 2
        q = [k.box(f"nrec{i}", (1.2, 0.3, 1.9), (nx, -0.1, 2.35), dark),
             k.box(f"nbase{i}", (1.4, 0.8, 0.25), (nx, -0.4, 1.32), stone),
             k.box(f"ncan{i}", (1.5, 0.8, 0.3), (nx, -0.4, 3.45), stone),
             k.cyl(f"nspire{i}", 0.5, 0.6, (nx, -0.4, 3.6), stone, seg=4, r2=0.05)]
        for sx in (-1, 1):
            q.append(k.cyl(f"ncol{i}{sx}", 0.08, 2.0, (nx + sx * 0.62, -0.6, 1.45), stone, seg=8))
        q += a4.figurine(k, (nx, -0.35, 1.45), 1.7, stone, rnd, name=f"deity{i}")
        nic.append(k.join(q, f"niche{i}"))
    # deep eave (chajja) with beaded fringe
    e = [k.box("chajja", (L, 2.0, 0.25), (xc, -0.9, 4.55), stone),
         k.box("chajja_lip", (L, 0.25, 0.5), (xc, -1.9, 4.35), stone)]
    x = x0
    while x < x0 + L:
        e.append(k.sphere(f"bead{int(x * 10)}", 0.09, (x, -1.95, 4.0), stone, seg=8))
        x += 0.3
    eav.append(k.join(e, "eave1"))
    # upper storey: jali screens between piers
    for i in range(n):
        x = x0 + 0.6 + i * sp
        fac.append(k.box(f"upier{i}", (0.4, 0.7, 3.4), (x, -0.35, 6.4), stone))
        jx = x + sp / 2
        bars = [k.box(f"jrec{i}", (1.7, 0.2, 3.0), (jx, -0.05, 6.4), dark)]
        for r in range(9):
            bars.append(k.box(f"jh{i}_{r}", (1.75, 0.18, 0.12), (jx, -0.25, 5.0 + r * 0.35), stone))
        for c in range(7):
            bars.append(k.box(f"jv{i}_{c}", (0.1, 0.18, 3.0), (jx - 0.8 + c * 0.267, -0.25, 6.4), stone))
        jal.append(k.join(bars, f"jali{i}"))
    e2 = [k.box("chajja2", (L, 1.8, 0.22), (xc, -0.8, 8.3), stone),
          k.box("parapet", (L, 0.8, 1.0), (xc, -0.2, 8.9), stone)]
    for i in range(n):
        e2.append(k.cyl(f"kuta{i}", 0.45, 0.9, (x0 + 1.7 + i * sp, -0.4, 9.4), stone, seg=4, r2=0.05))
    eav.append(k.join(e2, "eave2"))
    # third tier: set-back storey with sculpted bands and a final cornice (vertical height)
    for j, (z, h, yb) in enumerate([(10.4, 2.0, 1.2), (12.6, 1.8, 2.2), (14.6, 1.6, 3.2)]):
        fac.append(k.box(f"tier{j}", (L, 1.0, h), (xc, yb, z), stone))
        fac.append(k.box(f"tierc{j}", (L, 1.6, 0.25), (xc, yb - 0.5, z + h / 2 + 0.1), stone))
        for i in range(int(L / 1.1)):
            fac.append(k.box(f"tb{j}_{i}", (0.5, 0.3, h * 0.7), (x0 + 0.5 + i * 1.1, yb - 0.6, z), dark if i % 2 else stone))
    for o in fac + nic + jal + eav:
        k.tag(o, "facade")
    for o in nic:
        k.tag(o, "niches")
    for o in jal:
        k.tag(o, "jali")
    for o in eav:
        k.tag(o, "eaves")
    k.ground(size=200, c1=(0.25, 0.2, 0.15), c2=(0.38, 0.3, 0.22))
    k.sun(azimuth=-62, elevation=14, color=(1.0, 0.7, 0.4), strength=5.0, angle=1.0)
    k.motes((4, -3, 3), (6, 2, 3), n=40, r=(0.006, 0.012), color=(1, 0.8, 0.5), strength=1.5)
    k.camera((0.0, -7.0, 0.8), (11, 0, 7.5), lens=20, roll=-12)
    k.post(vignette=0.3, contrast=12, saturation=1.05, bloom=0.2)
