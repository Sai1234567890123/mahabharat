"""CON-0080 Ground-Spike Radial Knockback Beat (Kurukshetra, ChariotDuel). Greyblock pre-vis look of REF-0027."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ground-Spike Radial Knockback Beat"
TARGET_CELL = (2, 3)
CHECKLIST = [
    dict(item="4-6 foot soldiers launched radially airborne", src="description", tags=["soldiers"], min=0.015),
    dict(item="Jagged low-poly earth-shatter spikes around the impact", src="description / assets", tags=["spikes"], min=0.04),
    dict(item="Heavy hero at the centre of the mace strike", src="description", tags=["hero"], min=0.015, where="center"),
    dict(item="Mace driven into the ground", src="description", tags=["mace"], min=0.001),
    dict(item="Low wide 24 mm push", src="camera", cam=dict(lens_max=26, z_max=1.3)),
    dict(item="2D black/white debris shards and radial shatter lines", src="style vfx", tags=["debris", "cracks"], min=0.002),
    dict(item="Crisp airborne pose arcs read against the sky; spikes act as ground blockers", src="lighting", visual=True),
    dict(item="Neutral greyblock palette with glossy obsidian hero", src="palette / style", visual=True),
]
VISUAL = {6: "partial: flung soldiers read as dark tumbling silhouettes against pale blocks, spikes frame the hero; "
               "hero pose reads more as a stand than a slam follow-through",
          7: "pass: matte grey blockout city, dark glossy hero, white 2D shards; no yellow accents"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.62, 0.63, 0.65), horizon=(0.78, 0.78, 0.79), ground=(0.4, 0.4, 0.4), strength=1.2)
    k.sun(azimuth=35, elevation=45, color=(1, 1, 1), strength=3.0)
    k.ground(c1=(0.16, 0.16, 0.17), c2=(0.24, 0.24, 0.25), scale=0.3, bump=0.05)
    A.greyblock_city(center=(0, 55), extent=(70, 22), n=110, h=(10, 45), seed=4, grey=(0.55, 0.55, 0.56))
    A.greyblock_city(center=(-40, 20), extent=(10, 25), n=20, h=(8, 30), seed=7, name="cityL")
    A.greyblock_city(center=(42, 20), extent=(10, 25), n=20, h=(8, 30), seed=8, name="cityR")

    obsidian = k.mat("obsidian", (0.012, 0.012, 0.014), rough=0.18, spec=0.8)
    hero = k.hero("karna", (0, 0, 0), face=-10, pose_name="mace_slam", scale=1.5, tag_name="hero", silhouette=obsidian)
    hp, _ = A.hand_pos(hero, "R")
    hp2, _ = A.hand_pos(hero, "L")
    grip = (hp + hp2) / 2
    steel = k.mat("mace_m", (0.08, 0.08, 0.09), rough=0.3, metal=0.9)
    mc = A.mace(grip, Vector((0.1, -1.9, 0.25)), steel)
    k.tag(mc, "mace")

    dark = k.mat("spike_m", (0.03, 0.03, 0.035), rough=0.5)
    sp = A.spikes((0.0, -0.6, 0), n=46, r=(1.6, 7.0), length=(1.4, 4.2), thick=(0.15, 0.5), m=dark, seed=3, skip=(252, 288), tilt=(30, 65))
    k.tag(sp, "spikes")
    sl = A.slabs((0.1, -1.9, 0), n=16, r=(0.8, 4.0), size=(0.3, 1.0), m=k.mat("slab_m", (0.12, 0.12, 0.13), rough=0.9), seed=2)
    k.tag(sl, "spikes")

    grey_sold = k.mat("soldier_m", (0.06, 0.06, 0.065), rough=0.5)
    flung = [((-3.6, -2.6, 2.6), (40, -60, 20)), ((-2.0, -3.2, 4.4), (-30, 70, 0)), ((2.4, -3.4, 4.0), (60, 30, 90)),
             ((4.0, -2.0, 2.2), (-20, 80, 30)), ((-4.6, 0.5, 4.2), (90, 10, -40)), ((3.4, 0.8, 5.0), (120, -30, 10))]
    for i, (p, r) in enumerate(flung):
        kind = "krk_pandava_archer" if i % 2 else "krk_kaurava_soldier"
        s = A.airborne(kind, p, r, scale=0.85 if kind == "krk_kaurava_soldier" else 1.15, m=grey_sold)
        k.tag(s, "soldiers")

    white = k.emission("crack_w", (1, 1, 1), 3.0)
    cr = A.radial_lines((0.1, -1.9, 0), n=18, r0=0.4, r1=9.0, width=0.3, m=white, seed=1)
    k.tag(cr, "cracks")
    rnd = random.Random(9)
    deb = []
    for i in range(60):
        c = Vector((0.1, -1.9, 0)) + Vector((rnd.uniform(-6, 6), rnd.uniform(-5, 4), rnd.uniform(0.3, 6)))
        mm = white if i % 3 else dark
        d = (c - Vector((0.1, -1.9, 0))).normalized()
        deb.append(k.ribbon(f"deb{i}", [c, c + d * rnd.uniform(0.3, 0.9)], [rnd.uniform(0.06, 0.16), 0.0], mm, up=(0, 1, 0)))
    dj = k.join(deb, "debris"); dj.visible_shadow = False
    k.tag(dj, "debris")

    k.camera((0.8, -7.6, 0.8), (0, -1, 2.5), lens=24)
    k.post(mist=(30, 150, (0.75, 0.75, 0.76), 0.5), saturation=0.15, contrast=8, vignette=0.15)
