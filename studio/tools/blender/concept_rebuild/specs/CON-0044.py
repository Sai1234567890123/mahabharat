"""CON-0044 Gopuram Corridor Earthquake Flight: banked chase camera behind Hanuman (primitives: no rig) flying flat
out with his golden gada at his side, weaving between two rows of towering carved sandstone shikharas. The earth below
is split by glowing fissures; uprooted stones hover and streams of debris rise between the towers under slate
thunderclouds with cyan lightning. Overcast slate key, bronze kalasha crowns catching specular glints."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Gopuram Corridor Earthquake Flight"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Towering carved sandstone shikharas lining a corridor", src="description / assets (shikhara kit)", tags=["shikhara"], min=0.18),
    dict(item="Hanuman in horizontal flight gripping a golden gada at his side", src="animation_requirements / hero_focus", tags=["hanuman"], min=0.006),
    dict(item="Uprooted stones hovering in the air", src="description / assets (debris rocks)", tags=["boulders"], min=0.015),
    dict(item="Streams of small debris rising between the towers", src="description / vfx_elements (asteroid debris)", tags=["debris"], min=0.003),
    dict(item="Slate thunderclouds with cyan lightning", src="description / style lighting", tags=["lightning"], min=0.002),
    dict(item="Dynamic banked chase camera behind the hero", src="camera_plan / style camera_angle", cam=dict(lens_max=35)),
    dict(item="Overcast slate key with bronze crown speculars and orange fire accents", src="lighting_plan / palette", visual=True),
    dict(item="Exhilarating speed, monumental temple scale, tectonic upheaval", src="story_purpose / vfx_requirements", visual=True),
]
VISUAL = {6: "partial: slate sky, cyan lightning, orange fissures and embers read, but the sandstone towers dominate warm and the bronze crowns are barely seen",
          7: "pass: banked chase down a towering spire corridor with hovering boulders, debris streams and split earth; Hanuman is primitives (no rig)"}


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(44)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.12, 0.14, 0.17), horizon=(0.42, 0.45, 0.48), ground=(0.12, 0.12, 0.11), strength=1.2,
                sun_dir=Vector((-0.2, 1.0, 0.12)).normalized(), sun_color=(1.0, 0.68, 0.35), sun_glow=1.2, glow_size=0.012)
    k.sun(azimuth=200, elevation=35, color=(0.8, 0.85, 0.95), strength=2.5)
    k.tag(k.ground(c1=(0.12, 0.1, 0.08), c2=(0.24, 0.2, 0.15), scale=0.15, bump=0.7), "ground")
    fire = k.emission("fissure_m", (1.0, 0.4, 0.08), 7.0)
    for j, (x, y) in enumerate(((0, 40), (-4, 85), (5, 130))):
        k.tag(A.cracks(k, (x, y, 0), n=7, r=22, m=fire, z=0.05, seed=j, width=0.5, name=f"fissure{j}"), "fissures")
        k.light("POINT", (x, y, 2), color=(1.0, 0.45, 0.12), energy=6000, size=3)

    sand = k.mat_noise("sandstone", (0.42, 0.3, 0.2), (0.66, 0.5, 0.34), scale=1.5, rough=0.8, bump=0.6)
    bronze = k.mat("bronze_crown", (0.75, 0.45, 0.15), 0.22, metal=1.0)
    for sx in (-1, 1):
        for i in range(6):
            y = 18 + i * 24 + (12 if sx > 0 else 0)
            x = sx * (17 + rnd.uniform(-2, 3))
            h = rnd.uniform(42, 60)
            sp = k.spire((x, y, 0), h=h, r=rnd.uniform(5.5, 7), m=sand, tiers=11, name=f"shik{sx}_{i}")
            k.tag(sp, "shikhara")
            top = h * 0.92 + 1.0
            kal = [k.sphere(f"kal{sx}{i}", 1.4, (x, y, top + 1.0), bronze, seg=16, scale=(1, 1, 1.2)),
                   k.cyl(f"kalf{sx}{i}", 0.4, 3.5, (x, y, top + 2.2), bronze, seg=10, r2=0.0)]
            for o in kal:
                k.tag(o, "crowns")
    rock = k.mat_noise("rock", (0.15, 0.13, 0.11), (0.35, 0.3, 0.25), scale=2, rough=0.9, bump=0.8)
    for j in range(14):
        p = Vector((rnd.uniform(-11, 11), rnd.uniform(36, 110), rnd.uniform(8, 34)))
        if abs(p.x) < 4 and p.y < 40 and 9 < p.z < 20:
            continue
        sz = rnd.uniform(1.2, 2.8)
        b = A.boulder(k, tuple(p), (sz * 1.2, sz, sz * 0.8), rock if j % 3 else sand, seed=j, name=f"boulder{j}")
        b.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), 0)
        k.tag(b, "boulders")
        # trailing dust under the floating stone (uprooted)
    D = []
    for s in range(5):
        base = Vector((rnd.uniform(-10, 10), rnd.uniform(25, 90), 0))
        for i in range(22):
            t = i / 21
            p = base + Vector((math.sin(t * 4 + s) * 2, t * 8, t * 32 + rnd.uniform(-1, 1)))
            D.append(k.box(f"deb{s}_{i}", tuple(rnd.uniform(0.2, 0.6) for _ in range(3)), tuple(p), rock,
                           rot=tuple(rnd.uniform(0, 90) for _ in range(3))))
    k.tag(k.join(D, "debris"), "debris")
    k.tag(A.embers(k, (0, 50, 10), (12, 30, 10), n=80, strength=10, seed=3, length=(0.3, 0.9), width=(0.04, 0.1),
                   dir=(0, -1, 0.5), up=(0, 0, 1)), "embers")

    k.tag(A.cloud_cards(k, (0, 125, 62), (110, 30, 14), 14, r=(25, 45), c1=(0.14, 0.16, 0.19), c2=(0.3, 0.33, 0.37),
                        strength=0.35, seed=6, squash=0.4, power=2.5)[0], "clouds")
    lm = k.emission("lightning_m", (0.45, 0.9, 1.0), 12.0)
    for j, (a, b) in enumerate((((-7, 100, 62), (-2, 100, 26)), ((9, 112, 66), (5, 112, 30)))):
        k.tag(A.bolt(k, a, b, lm, width=0.9, jag=0.11, seed=j + 4, branches=4, name=f"lightning{j}"), "lightning")

    hb, hg = A.flying_hanuman(k, (1.2, 18.0, 16.2), s=2.0, face=8, pitch=-6, bank=-28)
    k.tag(hb, "hanuman"); k.tag(hg, "hanuman")
    k.light("POINT", (-1.5, 14.5, 19.5), color=(1.0, 0.82, 0.6), energy=600, size=0.8)

    k.camera((-2.5, 8.0, 18.5), (2.0, 60, 19), lens=28, roll=-14)
    k.post(mist=(40, 200, (0.42, 0.45, 0.48), 0.35), bloom=0.5, bloom_threshold=1.0, vignette=0.3, saturation=1.05, contrast=12)
