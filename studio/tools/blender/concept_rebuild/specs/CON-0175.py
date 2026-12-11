"""CON-0175 Naga-loka sanctuary look-dev: twin colossal moss-draped serpent-head monoliths pour narrow turquoise-white
waterfalls into mist; dark mossy foreground ledges with red mushrooms; warm god-rays from the upper-left canopy.
Painterly 2D look (kuwahara). TARGET_CELL is in build.py's 9:16 grid (a strip over ~2.5 landscape frames, rough);
true 10-row grid cell (3, 0) via specs/_agent3.py score."""
import math
import random
TITLE = "Naga-loka sanctuary: twin serpent-head monoliths and turquoise falls"
TARGET_CELL = (1, 0)
CHECKLIST = [
    dict(item="Twin colossal carved serpent-head stone monoliths", src="description", tags=["monolith"], min=0.08),
    dict(item="Narrow turquoise-white waterfalls pouring from the monoliths", src="description / vfx", tags=["waterfall"], min=0.008),
    dict(item="Dark mossy foreground ledges", src="description / palette", tags=["ledge"], min=0.08, where="bottom"),
    dict(item="Red toadstool mushrooms on the ledges", src="description / palette", tags=["mushroom"], min=0.0008),
    dict(item="Warm god-ray shafts from the upper-left canopy", src="lighting", tags=["rays"], min=0.01, where="left"),
    dict(item="Foreground fern / trunk silhouettes framing the shot", src="style camera", tags=["fern"], min=0.03),
    dict(item="Slight low-angle wide establishing frame", src="camera", cam=dict(z_max=3.0, pitch_min=0, lens_max=35)),
    dict(item="Celadon-teal mist, mossy greens, lime-gold sun, pine-charcoal foreground, crimson accents", src="lighting / palette", visual=True),
    dict(item="Lush painterly Ghibli-like brushwork with atmospheric perspective", src="style", visual=True),
]
VISUAL = {7: "partial: celadon-teal mist, mossy greens, warm gold shafts from upper-left, near-black fern/trunk/ledge foreground and red caps all read; rays read creamy-pink rather than lime-gold and the frame is flatter/greyer than the reel's saturated emerald",
          8: "partial: kuwahara gives soft painted masses and atmospheric depth, but the serpent heads are blobby primitives (carving detail lost) and there is no brush texture; 9:16 grid cell is a strip over ~2.5 frames (true-grid (3,0) score 32.9)"}


def naga_head(k, x, y, base_h, stone, moss, eye, s=1.0, face=0.0, name="naga"):
    """stacked stone plinth + carved serpent head (snout forward -Y) with moss drapes; returns (objs, mouth point)"""
    P = [k.box(name + "_plinth", (5 * s, 5 * s, base_h), (0, 0, base_h / 2), stone),
         k.box(name + "_cap", (5.8 * s, 5.8 * s, 1.0 * s), (0, 0, base_h + 0.5 * s), stone)]
    hz = base_h + 3.2 * s
    P += [k.sphere(name + "_skull", 2.9 * s, (0, 0.3 * s, hz), stone, seg=20, scale=(1.0, 1.15, 0.85)),
          k.sphere(name + "_snout", 2.0 * s, (0, -2.4 * s, hz - 0.6 * s), stone, seg=18, scale=(0.9, 1.1, 0.6)),
          k.sphere(name + "_hood", 3.8 * s, (0, 1.6 * s, hz + 0.6 * s), stone, seg=20, scale=(1.15, 0.45, 1.05)),
          k.box(name + "_jaw", (3.0 * s, 3.2 * s, 0.7 * s), (0, -1.8 * s, hz - 1.8 * s), stone)]
    for sx in (-1, 1):
        P.append(k.box(f"{name}_brow{sx}", (1.2 * s, 0.6 * s, 0.4 * s), (sx * 1.1 * s, -1.9 * s, hz + 1.1 * s), stone))
    st = k.join(P, name + "_stone")
    k.displace(st, strength=0.35 * s, size=0.8, seed=int(x))
    out = [st]
    for sx in (-1, 1):
        out.append(k.sphere(f"{name}_eye{sx}", 0.28 * s, (sx * 1.1 * s, -2.3 * s, hz + 0.6 * s), eye, seg=10))
    rnd = random.Random(int(x * 7))
    M = []
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        M.append(k.sphere(f"{name}_moss{i}", rnd.uniform(0.6, 1.4) * s,
                          (math.cos(a) * 2.6 * s, math.sin(a) * 2.4 * s + 0.4 * s, hz + rnd.uniform(0.8, 2.6) * s),
                          moss, seg=10, scale=(1.2, 1.2, 0.6)))
    for i in range(10):   # hanging moss drapes down the plinth
        a = rnd.uniform(0, 2 * math.pi)
        M.append(k.cyl(f"{name}_drape{i}", rnd.uniform(0.25, 0.5) * s, rnd.uniform(2, 5) * s,
                       (math.cos(a) * 2.6 * s, math.sin(a) * 2.6 * s, base_h - rnd.uniform(2, 4) * s), moss, seg=8,
                       r2=0.05))
    out.append(k.join(M, name + "_moss"))
    for o in out:
        o.location.x += x
        o.location.y += y
    mouth = (x, y - 3.6 * s, hz - 1.4 * s)
    return out, mouth


def build(k):
    rnd = random.Random(175)
    k.render_setup(samples=20, style="painterly", exposure=-0.2)
    k.world_sky(zenith=(0.16, 0.3, 0.26), horizon=(0.55, 0.72, 0.6), ground=(0.08, 0.12, 0.09), strength=0.8)
    k.sun(150, 38, (1.0, 0.92, 0.6), 3.5)
    stone = k.mat_noise("naga_stone", (0.16, 0.2, 0.16), (0.32, 0.36, 0.28), scale=2.0, rough=0.9, bump=0.6)
    moss = k.mat_noise("moss", (0.12, 0.28, 0.06), (0.35, 0.5, 0.12), scale=6, rough=0.95, bump=0.4)
    eye = k.emission("naga_eye", (0.5, 1.0, 0.8), 3)
    dark = k.mat_noise("ledge", (0.01, 0.025, 0.015), (0.04, 0.07, 0.035), scale=3, rough=0.95)
    water = k.emission("water", (0.5, 0.9, 0.85), 1.3)
    spray = k.mat("spray", (0.8, 0.95, 0.92), 0.9, emit=(0.6, 0.85, 0.8), emit_strength=0.9, alpha=0.45)
    # pool / valley floor
    k.ground(size=300, c1=(0.08, 0.16, 0.12), c2=(0.18, 0.3, 0.24), scale=0.3)
    # twin monoliths
    for i, (x, y, bh, s) in enumerate([(-1.0, 28, 8, 1.35), (9.5, 31, 11, 1.4)]):
        objs, mouth = naga_head(k, x, y, bh, stone, moss, eye, s=s, name=f"naga{i}")
        for o in objs:
            k.tag(o, "monolith")
        mx, my, mz = mouth
        k.tag(k.box(f"fall{i}", (0.9, 0.15, mz), (mx, my, mz / 2), water), "waterfall")
        S = [k.sphere(f"spray{i}_{j}", rnd.uniform(1.5, 3.0), (mx + rnd.uniform(-3, 3), my + rnd.uniform(-1, 1),
                                                               rnd.uniform(0, 1.5)), spray, seg=12, scale=(1.4, 1, 0.6))
             for j in range(7)]
        k.join(S, f"spray{i}")
    # distant bright waterfall at left + far cliffs and forest
    k.tag(k.box("fall_far", (3.0, 0.2, 30), (-17, 55, 15), k.emission("water_far", (0.85, 1.0, 0.92), 3.0)), "waterfall")
    cliff = k.mat_noise("cliff", (0.2, 0.3, 0.25), (0.36, 0.48, 0.38), scale=1, rough=0.9)
    for i, x in enumerate((-28, -8, 12, 30)):
        c = k.box(f"cliff{i}", (16, 8, rnd.uniform(28, 40)), (x, 62 + rnd.uniform(-4, 4), 16), cliff)
        k.displace(c, strength=2.0, size=3.0, seed=i)
    bark = k.mat("bark", (0.04, 0.06, 0.04), 0.9)
    leaf = k.mat_noise("canopy", (0.05, 0.14, 0.05), (0.2, 0.38, 0.1), scale=3, rough=0.9)
    for i, (x, y) in enumerate([(-22, 40), (24, 44), (-12, 50), (18, 26)]):
        k.tree((x, y, 0), h=26, trunk_r=1.4, canopy_r=10, bark=bark, leaf=leaf, seed=i, roots=12, name=f"tree{i}")
    # foreground: dark trunk left + mossy ledges with mushrooms + ferns
    k.tag(k.cyl("fg_trunk", 0.8, 30, (-4.6, 4.5, -1), dark, seg=12, r2=0.7, rot=(0, -4, 0)), "fern")
    L = []
    for i, (x, y, z, sx) in enumerate([(-5, 6, 0.4, 7), (0.5, 7.5, 0.0, 5), (6, 6.5, 0.6, 8), (2, 12, 0.6, 2.2)]):
        L.append(k.box(f"ledge{i}", (sx, 3.0, 1.4 + z), (x, y, z), dark))
    led = k.join(L, "ledges")
    k.displace(led, strength=0.5, size=0.7, seed=3)
    k.tag(led, "ledge")
    mossfg = k.mat("moss_fg", (0.06, 0.16, 0.03), 0.95)
    G = [k.sphere(f"fgmoss{i}", rnd.uniform(0.3, 0.7), (rnd.uniform(-8, 10), rnd.uniform(5.5, 7.5), rnd.uniform(1.2, 1.9)),
                  mossfg, seg=8, scale=(1.4, 1, 0.5)) for i in range(30)]
    k.tag(k.join(G, "fg_moss"), "ledge")
    red = k.mat("toadstool", (0.75, 0.05, 0.03), 0.5)
    stem = k.mat("stem", (0.8, 0.75, 0.6), 0.7)
    for i, (x, y, z) in enumerate([(-3.2, 5.6, 1.6), (-2.6, 5.9, 1.6), (-3.8, 6.1, 1.55), (5.0, 5.4, 1.8), (5.6, 5.8, 1.75)]):
        sc = rnd.uniform(0.7, 1.2)
        k.tag(k.cyl(f"mstem{i}", 0.05 * sc, 0.25 * sc, (x, y, z), stem, seg=8), "mushroom")
        k.tag(k.sphere(f"mcap{i}", 0.18 * sc, (x, y, z + 0.27 * sc), red, seg=12, scale=(1, 1, 0.55)), "mushroom")
    fernm = k.mat("fern_dark", (0.01, 0.02, 0.012), 0.9)
    for i, (x, y, s) in enumerate([(-3.4, 3.6, 3.0), (4.2, 3.4, 3.4), (-0.8, 4.0, 2.0), (2.0, 4.2, 2.2)]):
        k.tag(k.fern_card((x, y, 1.3), size=s, m=fernm, seed=i, name=f"fern{i}"), "fern")
    # god rays from upper-left canopy + motes
    for r in k.light_rays((-30, 50, 45), (5, 30, 0), n=10, length=80, spread=10, width=(1.0, 4.0),
                          color=(1.0, 0.9, 0.55), strength=0.9, seed=2):
        k.tag(r, "rays")
    k.motes((2, 20, 6), (20, 15, 6), n=160, color=(0.9, 1.0, 0.6), strength=6, seed=4)
    k.plane("sun_gap", 40, 40, (-30, 70, 30), k.emission("sun_gap", (0.95, 1.0, 0.75), 4.0), rot=(90, 0, 20))
    k.camera((0.5, -4.0, 2.2), (0.0, 30, 9.5), lens=26)
    k.post(mist=(14, 70, (0.5, 0.72, 0.64), 0.45), bloom=0.7, kuwahara=6, saturation=1.1, contrast=6, vignette=0.25)
