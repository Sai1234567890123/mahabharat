"""CON-0250 Swargarohana cloud inversion: high dawn aerial of a lone hilltop temple rising as an island out of a
sea of cloud, whitewashed courtyard walls and gilded gopuram spires catching soft light, dark pine silhouettes."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Temple above the Cloud Sea: Swargarohana Dawn Aerial"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sea of cloud blanketing everything below (cloud inversion)", src="description / vfx", tags=["clouds"], min=0.35),
    dict(item="Lone forested hilltop emerging as an island above the clouds", src="description", tags=["hill"], min=0.03),
    dict(item="Whitewashed temple courtyard walls", src="lighting / assets (stone_temple_kit)", tags=["courtyard"], min=0.006),
    dict(item="Gilded gopuram spires catching the light", src="lighting / palette", tags=["gopuram"], min=0.004),
    dict(item="Dark pine and palm silhouettes on the hill", src="palette", tags=["trees"], min=0.004),
    dict(item="High-altitude drone aerial skimming above the cloud blanket", src="camera_plan", cam=dict(z_min=40, pitch_max=-3, pitch_min=-35)),
    dict(item="Soft diffused dawn: silver-lavender mist, pale cloud white, warm metallic gold towers", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: soft diffuse light, pale cloud white, gold gopurams and dark pines read; dawn sky is washed near-white with only a hint of lavender and warm horizon, cloud sea a little faceted"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(50)
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.32, 0.36, 0.55), horizon=(1.0, 0.78, 0.62), strength=1.4, sun_dir=(-0.7, 0.7, 0.08),
                sun_color=(1.0, 0.8, 0.55), sun_glow=2.0, glow_size=0.25)
    k.sun(azimuth=-135, elevation=10, color=(1.0, 0.8, 0.6), strength=2.8, angle=4)
    # cloud sea: one huge finely displaced blanket, lavender-white, plus a few soft rolling swells
    cloud = k.mat_noise("cloud_sea", (0.55, 0.53, 0.62), (0.92, 0.9, 0.93), scale=0.015, rough=1.0, bump=0.4)
    sea = k.plane("cloud_sea", 3000, 3000, (0, 1200, 0), cloud)
    k.displace(sea, strength=9, size=40, seed=3)
    sea.modifiers["sub"].levels = sea.modifiers["sub"].render_levels = 7
    sea.modifiers["sub"].subdivision_type = "SIMPLE"
    k.tag(sea, "clouds")
    # the hill: forested dome rising out of the clouds
    forest = k.mat_noise("pine_forest", (0.01, 0.03, 0.02), (0.04, 0.08, 0.04), scale=0.3, rough=0.95, bump=0.8)
    hill = k.sphere("hill", 60, (0, 0, -18), forest, seg=48, scale=(1.0, 0.9, 0.62))
    k.displace(hill, strength=4, size=8, seed=1)
    hill.modifiers["sub"].levels = hill.modifiers["sub"].render_levels = 3
    k.tag(hill, "hill")
    top = 19.0
    k.tag(k.cyl("summit_terrace", 24, 2.5, (0, 0, top - 2.2), k.mat("terrace", (0.35, 0.3, 0.26), 0.9), seg=48), "hill")
    # whitewashed courtyard: walls round a square court, gate pavilions
    wash = k.mat_noise("whitewash", (0.78, 0.76, 0.72), (0.92, 0.9, 0.86), scale=3, rough=0.8, bump=0.1)
    cw = []
    S = 30.0
    for sx, sy, w, d in ((0, -S / 2, S, 1.0), (0, S / 2, S, 1.0), (-S / 2, 0, 1.0, S), (S / 2, 0, 1.0, S)):
        cw.append(k.box(f"court_wall{sx}_{sy}", (w, d, 3.2), (sx, sy, top + 1.6), wash))
    cw.append(k.box("court_floor", (S, S, 0.3), (0, 0, top + 0.15), k.mat("court_stone", (0.62, 0.58, 0.52), 0.8)))
    cw.append(k.box("mandapa", (10, 7, 4.5), (0, 3, top + 2.25), wash))
    for o in cw:
        k.tag(o, "courtyard")
    # gilded gopurams: two gateway towers on the walls and the vimana over the shrine
    gold = k.mat("gilt", (0.95, 0.66, 0.25), rough=0.25, metal=1.0)
    gp = [k.spire((0, -S / 2, top + 3.0), h=17, r=4.2, m=gold, tiers=9, name="gopuram_s"),
          k.spire((0, S / 2, top + 3.0), h=13, r=3.4, m=gold, tiers=8, name="gopuram_n"),
          k.spire((0, 3, top + 4.5), h=12, r=3.2, m=gold, tiers=7, name="vimana")]
    for o in gp:
        k.tag(o, "gopuram")
    # dark pines and palms on the slopes, outside the courtyard
    tr = []
    pine_m = k.mat("pine", (0.008, 0.02, 0.012), 0.9)
    for i in range(70):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(19, 42)
        x, y = math.cos(a) * r, math.sin(a) * r * 0.9
        z = -18 + 60 * 0.62 * math.sqrt(max(0.0, 1 - (r / 60) ** 2)) - 1.0
        h = rnd.uniform(5, 9)
        tr.append(k.cyl(f"pine{i}", h * 0.22, h, (x, y, z), pine_m, seg=8, r2=0.05))
    for i in range(6):
        a = rnd.uniform(0, 2 * math.pi)
        x, y = math.cos(a) * 17, math.sin(a) * 17
        tr.append(a4.palm(k, (x, y, top - 0.5), h=rnd.uniform(9, 12), m=pine_m, lean=rnd.uniform(-10, 10), seed=i, name=f"palm{i}"))
    for o in tr:
        k.tag(o, "trees")
    # thin mist wisps drifting across the hill's foot
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(48, 75)
        o = k.sphere(f"swell{i}", rnd.uniform(10, 18), (math.cos(a) * r, math.sin(a) * r, rnd.uniform(-4, 0)), cloud, seg=24,
                     scale=(1.6, 1.2, 0.45))
        k.displace(o, strength=4, size=6, seed=i)
        k.tag(o, "clouds")
    k.camera((110, -170, 52), (-10, 20, 22), lens=38)
    k.post(mist=(150, 1500, (0.78, 0.74, 0.86), 0.6), bloom=0.35, bloom_threshold=1.1, vignette=0.2, contrast=6, saturation=1.0,
           tint=(1.0, 0.92, 0.95, 0.06))
