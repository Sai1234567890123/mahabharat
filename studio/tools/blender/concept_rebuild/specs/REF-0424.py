"""REF-0424 glossy monument lookdev reel as a Mahabharata frame (9:16): the Kala-chakra court of Maya's Sabha at
Indraprastha. A radial octagonal stepped platform of white marble with polished gold trim rises from a green lawn; on top
stands a tall gold astrolabe arch of nested chakra rings around a golden bindu, ringed by hovering golden yantra orbs.
High-key midday sun, saturated royal-blue sky, crisp shadows and specular glints; sweeping low-angle hero view."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Maya Sabha: the Kala-chakra court"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Central white-and-gold astrolabe arch of nested rings", src="start_beats / blender_tasks", tags=["arch"], min=0.04, where="center"),
    dict(item="Octagonal stepped white marble platform with gold trim", src="middle_beats / blender_tasks", tags=["platform"], min=0.08),
    dict(item="Hovering golden spheres around the monument", src="vfx_elements / start_beats", tags=["orbs"], min=0.01),
    dict(item="Deep emerald lawn and courtyard foliage", src="middle_beats / palette", tags=["lawn"], min=0.04),
    dict(item="Sweeping low-angle upward hero view", src="camera_angle", cam=dict(z_max=2.0, pitch_min=8, lens_max=30)),
    dict(item="Crisp white marble, saturated royal blue sky, gleaming gold, emerald foliage", src="palette", visual=True),
    dict(item="Bright high-key midday sun: crisp shadows, specular glints, sun flare and bloom", src="lighting / vfx_elements", visual=True),
]
VISUAL = {5: "pass: crisp white marble steps, saturated royal-blue sky and gleaming gold rings and orbs, emerald lawn",
          6: "partial: bright high-key sun with crisp shadows and specular glints on the gold; the sun glow is a plain white disc at the right edge, no flare streaks, and the low camera hides the octagonal courtyard and hedges"}


def build(k):
    import math
    import random
    rnd = random.Random(424)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.08, 0.6), horizon=(0.25, 0.5, 0.95), ground=(0.2, 0.22, 0.15), strength=1.0,
                sun_dir=(0.3, 0.78, 0.55), sun_color=(1.0, 0.95, 0.85), sun_glow=1.5, glow_size=0.003)
    k.sun(azimuth=-35, elevation=55, color=(1.0, 0.96, 0.9), strength=4.0, angle=1.0)
    marble = k.mat("marble", (0.9, 0.89, 0.86), 0.15)
    gold = k.mat("gold", (0.95, 0.58, 0.12), 0.25, 1.0)
    lawn = k.mat_noise("lawn_m", (0.03, 0.2, 0.04), (0.06, 0.32, 0.07), scale=2, rough=0.9)
    k.tag(k.plane("lawn", 300, 300, (0, 0, 0.0), lawn), "lawn")
    # hedges ringing the court
    hedge = k.mat_noise("hedge_m", (0.01, 0.1, 0.02), (0.03, 0.18, 0.04), scale=4, rough=0.9)
    for i in range(16):
        a = 2 * math.pi * i / 16
        b = k.box(f"hedge{i}", (6.5, 1.4, 1.6), (math.cos(a) * 26, math.sin(a) * 26, 0.8), hedge)
        b.rotation_euler = (0, 0, a + math.pi / 2)
        k.tag(b, "lawn")
    for i in range(8):   # cypress cones
        a = 2 * math.pi * (i + 0.5) / 8
        k.tag(k.cyl(f"cypress{i}", 1.2, 7, (math.cos(a) * 30, math.sin(a) * 30, 0), hedge, seg=12, r2=0.1), "lawn")
    # octagonal stepped platform with gold edge trim and radial paving
    z = 0.0
    for i, (r, hgt) in enumerate(((16, 0.6), (13, 0.6), (10, 0.6), (7, 1.0))):
        p = k.cyl(f"step{i}", r, hgt, (0, 0, z), marble, seg=8, smooth=False)
        p.rotation_euler = (0, 0, math.radians(22.5))
        k.tag(p, "platform")
        t = k.torus(f"trim{i}", r * 1.0, 0.09, (0, 0, z + hgt), gold, seg=8, minor=6)
        t.rotation_euler = (0, 0, math.radians(22.5))
        k.tag(t, "platform")
        z += hgt
    for i in range(8):   # gold radial inlay strips on the lowest step
        a = 2 * math.pi * i / 8
        s = k.box(f"inlay{i}", (6, 0.18, 0.02), (math.cos(a) * 13, math.sin(a) * 13, 0.61), gold)
        s.rotation_euler = (0, 0, a)
        k.tag(s, "platform")
    top = z
    # astrolabe arch: pedestal, two white piers, nested gold rings, gold bindu
    k.tag(k.cyl("pedestal", 2.4, 1.2, (0, 0, top), marble, seg=8), "arch")
    for sx in (-1, 1):
        k.tag(k.box(f"pier{sx}", (1.0, 1.2, 9), (sx * 5.2, 0, top + 4.5), marble), "arch")
        k.tag(k.sphere(f"pier_cap{sx}", 0.7, (sx * 5.2, 0, top + 9.5), gold), "arch")
    c = (0, 0, top + 6.6)
    k.tag(k.torus("ring_outer", 5.0, 0.35, c, gold, rot=(90, 0, 0)), "arch")
    k.tag(k.torus("ring_white", 4.4, 0.25, c, marble, rot=(90, 0, 0)), "arch")
    k.tag(k.torus("ring_tilt1", 3.5, 0.16, c, gold, rot=(90, 0, 35)), "arch")
    k.tag(k.torus("ring_tilt2", 3.5, 0.16, c, gold, rot=(25, 0, -20)), "arch")
    k.tag(k.torus("ring_inner", 2.3, 0.14, c, gold, rot=(60, 30, 0)), "arch")
    for i in range(12):   # hour spokes on the outer ring
        a = 2 * math.pi * i / 12
        k.tag(k.sphere(f"hour{i}", 0.3, (math.cos(a) * 5.0, -0.2, c[2] + math.sin(a) * 5.0), marble, seg=10), "arch")
    k.tag(k.sphere("bindu", 1.1, c, gold, seg=32), "arch")
    k.tag(k.box("arch_beam", (11.4, 1.4, 0.8), (0, 0, top + 9.2), marble), "arch")
    # hovering golden yantra orbs
    for i in range(14):
        a = 2 * math.pi * i / 14 + rnd.uniform(-0.15, 0.15)
        r = rnd.uniform(8, 12)
        k.tag(k.sphere(f"orb{i}", rnd.uniform(0.6, 1.2), (math.cos(a) * r, math.sin(a) * r, top + rnd.uniform(2.5, 9)), gold,
                       seg=32), "orbs")
    k.camera((3, -23, 1.2), (0, 0, 7.5), lens=22)
    k.post(bloom=0.6, bloom_threshold=1.2, vignette=0.15, saturation=1.2, contrast=10)
