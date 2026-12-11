"""REF-0015 rebuild (9:16): rear chase behind Garuda in high-speed flight, threading between two colossal Dravidian
gopurams through levitating storm boulders under a slate storm sky; cyan lightning forks in the clouds, fire embers
stream past, and a golden ring portal with a sunrise beam waits beyond over the jungle valley.
Mahabharata use: aerial scale contrast for Garuda / celestial flight. Garuda from primitives (no rig)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Garuda flight between the storm gopurams"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tiny flying hero seen from behind (Garuda)", src="start_beats / shot_scale", tags=["garuda"], min=0.015),
    dict(item="Two colossal gopuram towers dwarfing him", src="middle_beats / blender_tasks", tags=["gopuram"], min=0.12),
    dict(item="Floating storm boulders", src="start_beats / vfx_elements (asteroid debris)", tags=["boulders"], min=0.01),
    dict(item="Cyan lightning in the storm clouds", src="lighting / vfx_elements", tags=["lightning"], min=0.002),
    dict(item="Golden ring portal with sunrise beam ahead", src="end_beats / vfx_elements", tags=["portal"], min=0.004),
    dict(item="Lush jungle valley below", src="start_beats / palette", tags=["jungle"], min=0.04),
    dict(item="High-speed rear chase camera behind the hero", src="camera_angle / camera_movement", cam=dict(lens_max=40, pitch_min=-25, pitch_max=5)),
    dict(item="Storm slate-grey diffuse light with gold, fire-orange and cyan accents", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: slate storm sky, cyan lightning forks, a gold ring portal with sunrise beam and orange embers all read; the frame is murky and dim overall, the jungle is dark blob canopy, boulders are lumpy and Garuda is a stiff primitive bird seen from behind"}


def build(k):
    import random
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(15)
    k.render_setup(samples=20, style="3d", exposure=0.1)
    sd = Vector((0.0, 1.0, 0.08)).normalized()
    k.world_sky(zenith=(0.16, 0.19, 0.23), horizon=(0.42, 0.45, 0.48), ground=(0.12, 0.15, 0.12), strength=1.0, sun_dir=sd,
                sun_color=(1.0, 0.7, 0.35), sun_glow=2.0, glow_size=0.02)
    k.sun(azimuth=170, elevation=20, color=(0.75, 0.8, 0.9), strength=1.6)
    J = [k.ground(c1=(0.04, 0.12, 0.04), c2=(0.12, 0.22, 0.08), scale=0.08, bump=0.6)]
    canopy = k.mat_noise("canopy", (0.03, 0.1, 0.03), (0.1, 0.22, 0.07), scale=0.5, rough=0.9, bump=0.5)
    for j in range(60):
        x, y = rnd.uniform(-70, 70), rnd.uniform(10, 260)
        if abs(x) < 26 and 45 < y < 75:
            continue
        r = rnd.uniform(3, 7)
        J.append(k.sphere(f"canopy{j}", r, (x, y, r * 0.3), canopy, seg=12, scale=(1, 1, 0.6)))
    for o in J:
        k.tag(o, "jungle")
    mtn = k.mountains((0, 300), 500, 90, depth=30, m=k.mat("far_ridge", (0.16, 0.2, 0.2), 0.9), seed=3)
    k.tag(mtn, "mountains")

    sand = k.mat_noise("gopuram_stone", (0.3, 0.3, 0.26), (0.52, 0.5, 0.42), scale=1.2, rough=0.85, bump=0.5)
    moss = k.mat_noise("gopuram_moss", (0.08, 0.1, 0.07), (0.18, 0.2, 0.14), scale=2.0, rough=0.9, bump=0.5)
    for sx in (-1, 1):
        g = A.gopuram(k, (sx * 17, 62, 0), w=16, d=10, h=58, tiers=10, m=sand, m_dark=moss, face=sx * -8, name=f"gopuram{sx}",
                      seed=sx)
        k.tag(g, "gopuram")

    rock = k.mat_noise("boulder", (0.12, 0.11, 0.1), (0.3, 0.28, 0.24), scale=2, rough=0.9, bump=0.8)
    for j in range(16):
        p = (rnd.uniform(-14, 14), rnd.uniform(22, 90), rnd.uniform(12, 40))
        if abs(p[0]) < 3 and p[1] < 40:
            continue
        b = k.sphere(f"boulder{j}", rnd.uniform(0.6, 2.4), p, rock, seg=16, scale=(1.2, 1, 0.8))
        k.displace(b, strength=0.4, size=0.8, seed=j)
        k.tag(b, "boulders")

    ga = A.garuda(k, (0, 31, 23), span=9, face=-4, pitch=6, bank=12, flap=0.2)
    k.tag(ga, "garuda")
    k.light("POINT", (0, 27, 27), color=(1.0, 0.8, 0.5), energy=1500, size=1.0)   # gold specular on crown and collar

    lm = k.emission("lightning_m", (0.45, 0.9, 1.0), 7.0)
    for j, (a, b) in enumerate((((-30, 150, 85), (-18, 150, 42)), ((26, 180, 95), (34, 180, 50)))):
        k.tag(A.bolt(k, a, b, lm, width=0.6, jag=0.1, seed=j + 2, branches=4, name=f"lightning{j}", up=(0, 1, 0)), "lightning")

    gold = k.emission("portal_gold", (1.0, 0.72, 0.25), 6.0)
    P = [k.torus("portal_ring", 7, 0.5, (0, 130, 30), gold, rot=(90, 0, 0), seg=96, minor=10),
         k.disc("portal_core", 6.6, (0, 130.5, 30), k.glow_falloff("portal_core_m", (1.0, 0.78, 0.4), 1.2, 1.5), rot=(90, 0, 0))]
    for o in P:
        o.visible_shadow = False
        k.tag(o, "portal")
    for o in A.open_rays(k, (0, 135, 50), (0, 125, 0), n=5, length=60, spread=5, width=(2, 6), color=(1.0, 0.75, 0.35),
                         strength=0.5, seed=4, name="sun_beam"):
        k.tag(o, "beam")
    k.tag(A.embers(k, (0, 40, 22), (14, 18, 8), n=90, strength=10, seed=5, length=(0.4, 1.2), width=(0.05, 0.12),
                   dir=(0, -1, 0.3), up=(0, 0, 1)), "embers")
    k.tag(A.cloud_cards(k, (0, 170, 70), (120, 30, 15), 12, r=(25, 45), c1=(0.25, 0.28, 0.32), c2=(0.45, 0.48, 0.52),
                        strength=0.35, seed=6, squash=0.4, power=2.5)[0], "clouds")

    k.camera((1.5, 14, 29), (0, 70, 19), lens=30)
    k.post(mist=(40, 220, (0.45, 0.5, 0.55), 0.5), bloom=0.6, bloom_threshold=1.0, vignette=0.3, saturation=1.05, contrast=10)
