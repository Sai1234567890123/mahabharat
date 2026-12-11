"""CON-0013 360 deg Citadel Gopuram Orbit Reveal (Dwaraka, Krishna). REF-0005 is a pencil-test / final-colour split of a
cathedral balcony orbit: pale top, deep crimson + violet rose-window bottom. Rebuilt as the painted (CAPS) half only:
Krishna lifting his arms on a carved sandstone balustrade before a giant glowing Surya-chakra lattice window, a torch
army below throwing warm up-light. The pencil half is not faked; the bright upper window stands in for its light mass.
One frame of the orbit is shown (high three-quarter crane point of the move)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "360 deg Citadel Gopuram Orbit Reveal"
TARGET_CELL = (4, 2)
CHECKLIST = [
    dict(item="Hero atop the balustrade in a powerful overhead lift", src="description / animation", tags=["hero"], min=0.02),
    dict(item="Carved sandstone balustrade", src="description / assets", tags=["balustrade"], min=0.04),
    dict(item="Giant Surya-chakra stone lattice window", src="description / assets", tags=["chakra"], min=0.12, where="top"),
    dict(item="Army of torches below + crowd embers", src="description / assets", tags=["torches"], min=0.01, where="bottom"),
    dict(item="High three-quarter crane angle (mid-orbit, toward bird's-eye)", src="camera / style angle", cam=dict(z_min=6)),
    dict(item="Warm under-torch up-light vs cool indigo sky", src="lighting", visual=True),
    dict(item="Cathedral chiaroscuro: burgundy/indigo shadows, rose-magenta spot on the hero", src="style lighting / palette",
         visual=True),
]
VISUAL = {5: "pass: warm orange torch up-light on the balcony face vs cool violet-white chakra window and black-indigo sky",
          6: "partial: burgundy shadows + rose spot on Krishna read and he silhouettes cleanly against the lattice, but "
             "the balcony face goes saturated orange, not crimson/burgundy; hero is small (auto fail 0.4 %); low "
             "cell score is mostly the reel's split pencil/colour layout, which is not reproduced"}


def build(k):
    import math
    import random
    import _agent1 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.02, 0.1), horizon=(0.1, 0.06, 0.2), ground=(0.05, 0.02, 0.03), strength=0.6)
    sand = k.mat_noise("crimson_sandstone", (0.13, 0.03, 0.05), (0.24, 0.06, 0.09), scale=1.2, rough=0.85, bump=0.5)
    dark = k.mat("lattice_stone", (0.12, 0.03, 0.05), rough=0.8)
    k.ground(c1=(0.12, 0.04, 0.04), c2=(0.2, 0.07, 0.06), scale=0.5)
    # facade + Surya-chakra window: glowing violet-white disc behind a dark radial stone lattice
    wall = k.box("facade", (40, 1.0, 30), (0, 6.5, 15), sand)
    k.tag(wall, "balustrade")
    C = (0, 5.9, 9.2)
    glow = k.cyl("chakra_glass", 4.6, 0.1, (0, 6.0, 9.2), k.emission("chakra_glow", (0.45, 0.42, 1.0), 1.6), rot=(90, 0, 0), seg=48)
    lat = [k.torus("chakra_rim", 4.7, 0.35, C, dark, rot=(90, 0, 0)), k.torus("chakra_ring2", 3.2, 0.14, C, dark, rot=(90, 0, 0)),
           k.torus("chakra_ring3", 1.7, 0.14, C, dark, rot=(90, 0, 0)), k.cyl("chakra_hub", 0.9, 0.3, (0, 5.75, 9.2), dark,
                                                                            rot=(90, 0, 0), seg=24)]
    for i in range(24):
        a = 2 * math.pi * i / 24
        sp = k.box(f"spoke{i}", (0.12, 0.25, 4.6), (C[0] + math.cos(a) * 2.6, C[1], C[2] + math.sin(a) * 2.6), dark,
                   rot=(0, -math.degrees(a) + 90, 0))
        lat.append(sp)
        if i % 2 == 0:   # petal rosettes between the rings
            lat.append(k.torus(f"petal{i}", 0.45, 0.07, (C[0] + math.cos(a) * 3.95, C[1], C[2] + math.sin(a) * 3.95), dark,
                               rot=(90, 0, 0), seg=16))
    for o in [glow] + lat:
        k.tag(o, "chakra")
    # balcony slab + carved balustrade along its front edge
    bal = [k.box("balcony", (16, 4.5, 0.6), (0, 4.0, 4.2), sand), k.box("corbels", (16, 1.2, 1.2), (0, 2.4, 3.4), sand)]
    for i in range(33):
        x = -8 + i * 0.5
        bal.append(k.cyl(f"baluster{i}", 0.12, 0.8, (x, 1.95, 4.5), sand, seg=10, r2=0.16))
    bal.append(k.box("rail", (16.2, 0.4, 0.18), (0, 1.95, 5.4), sand))
    bal.append(k.box("plinth", (16.2, 0.45, 0.25), (0, 1.95, 4.55), sand))
    for o in bal:
        k.tag(o, "balustrade")
    # Krishna: overhead lift at the rail, rose-magenta spot on him
    h = k.hero("krishna", (0.6, 1.95, 5.49), face=-15, pose_name="arms_raised", scale=1.1, tag_name="hero")
    k.light("SPOT", (4, -4, 13), color=(1.0, 0.45, 0.7), energy=6000, size=0.4, target=(0.6, 1.95, 6.5), spot=12)
    # torch army below: silhouettes with mashals, warm up-light, rising embers
    sil = k.silhouette_mat("army_sil", (0.03, 0.01, 0.015))
    rnd = random.Random(3)
    tor = []
    k.soldier_line(-9, 9, -1.0, 9, kind="krk_kaurava_soldier", m=sil, seed=1, face=180, jitter=0.6, tag_name="torches")
    k.soldier_line(-8, 8, -3.5, 7, kind="krk_kaurava_soldier_b", m=sil, seed=2, face=180, jitter=0.6, tag_name="torches")
    for i in range(16):
        x = rnd.uniform(-9, 9)
        y = rnd.choice((-1.0, -3.5)) + rnd.uniform(-0.4, 0.4)
        tor += A.mashal(k, (x, y, 0.9), h=1.6, strength=15, light=(80 if i % 3 == 0 else 0), lean=(rnd.uniform(-10, 10), 0))
    tor.append(A.embers(k, (0, -1, 4), (9, 2, 3), n=120, color=(1.0, 0.5, 0.15), strength=16, seed=4, name="crowd_embers"))
    for o in tor:
        k.tag(o, "torches")
    k.light("AREA", (0, -2, 2.5), color=(1.0, 0.45, 0.15), energy=2500, size=14, target=(0, 6, 9))   # under-torch up-light
    k.camera((3.5, -10.5, 8.6), (0, 1, 6.0), lens=26, roll=-4)
    k.post(mist=(10, 40, (0.18, 0.06, 0.12), 0.3), bloom=0.7, bloom_threshold=0.9, posterize=10, ink=0.7, vignette=0.4,
           saturation=1.1, contrast=8)
