"""CON-0160 OTS silhouette over moonlit cloud-sea: Arjuna gazing toward distant glowing Dwaraka (painterly).
TARGET_CELL is in the true 10 x 10 grid of the landscape sheet (see specs/_agent3.py)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Over-the-Shoulder Arjuna Above the Moonlit Cloud-Sea, Dwaraka Glowing Far Off"
TARGET_CELL = (9, 6)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Hero seen over the shoulder from behind, big in the left foreground", src="description / camera", tags=["arjuna"], min=0.12, where="left"),
    dict(item="Sea of turquoise-teal moonlit clouds below and beyond", src="description / palette", tags=["clouds"], min=0.2),
    dict(item="Distant island city glowing warm amber", src="lighting / description", tags=["island"], min=0.004, where="right"),
    dict(item="Full moon in the night sky", src="description / lighting", tags=["moon"], min=0.002, where="upper_half"),
    dict(item="Slight low-angle OTS camera", src="camera", cam=dict(z_max=1.7, pitch_min=-3)),
    dict(item="Cool silver moon rim on shoulders/crown vs warm amber distant glow", src="lighting", visual=True),
    dict(item="Midnight indigo / teal / bronze-gold palette, painterly finish", src="palette / style", visual=True),
]
VISUAL = {5: "partial: cool moon rim on crown/quiver and warm amber city read; back is lit flat grey-blue, not a crisp silver rim",
          6: "partial: indigo/teal/bronze palette matches; clouds read as smooth teal dunes, not billowing; kuwahara is mild"}


def build(k):
    import bpy
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.012, 0.05), horizon=(0.02, 0.07, 0.1), ground=(0.01, 0.04, 0.05), strength=1.0, stars=0.5)
    # moon: upper left, behind the hero (back/rim light)
    moon_p = Vector((-30, 120, 36))
    moon = k.sphere("moon", 4, moon_p, k.emission("moon_m", (0.92, 0.95, 1.0), 12), seg=32)
    k.tag(moon, "moon")
    k.sun(azimuth=195, elevation=20, color=(0.7, 0.82, 1.0), strength=3.0)
    # cloud sea: flattened displaced blobs, teal, below the cliff top
    cm = k.mat("cloud", (0.2, 0.62, 0.64), 1.0, spec=0.1, emit=(0.08, 0.3, 0.33), emit_strength=0.25)
    cm.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.0
    rnd = random.Random(7)
    C = []
    for i in range(160):
        x, y = rnd.uniform(-90, 90), rnd.uniform(6, 150)
        r = rnd.uniform(3, 8) * (1 + y / 90)
        C.append(k.sphere(f"cl{i}", r, (x, y, -7 + rnd.uniform(-3, 2) + y * 0.03), cm, seg=14, scale=(1.3, 1.0, 0.6)))
    clouds = k.join(C, "clouds")
    k.displace(clouds, 1.6, 3.0, 2)
    k.tag(clouds, "clouds")
    # distant island city: dark peak with amber lit tiers
    isl = k.mountains((30, 140, 2), 40, 30, depth=4, m=k.mat("isl", (0.03, 0.04, 0.06), 0.9), seed=3, peaks=4)
    k.tag(isl, "island")
    amber = k.emission("city_lights", (1.0, 0.55, 0.18), 14)
    rnd = random.Random(3)
    L = []
    for i in range(60):
        a = rnd.uniform(-1, 1)
        L.append(k.box(f"cityL{i}", (rnd.uniform(0.6, 2.2), 0.5, rnd.uniform(0.4, 1.2)),
                       (30 + a * 13, 124 + rnd.uniform(-3, 3), 7 + (1 - abs(a)) * 16 * rnd.uniform(0.3, 1.0)), amber))
    lights = k.join(L, "city_lights")
    k.tag(lights, "island")
    k.light("POINT", (30, 122, 12), color=(1.0, 0.55, 0.2), energy=60000, size=6)
    # cliff under the hero
    rock = k.mat_noise("rock", (0.03, 0.035, 0.05), (0.08, 0.09, 0.1), scale=2, rough=0.9, bump=0.6)
    cliff = k.cyl("cliff", 3.0, 8, (0, 0.5, -8), rock, seg=9, r2=1.6, smooth=False)
    k.displace(cliff, 0.6, 1.0, 4)
    # hero from behind, facing +Y toward the city
    h = k.hero("arjuna", (0, 0, 0), face=180, pose_name="stand")
    # warm rim from the island side and soft cool key so the back is not pure black
    k.light("AREA", (6, 8, 3), color=(1.0, 0.6, 0.3), energy=300, size=2, target=(0, 0, 1.4))
    k.light("AREA", (-4, 4, 4), color=(0.6, 0.75, 1.0), energy=600, size=2, target=(0, 0, 1.5))
    k.light("AREA", (1, -4, 1.5), color=(0.3, 0.4, 0.6), energy=60, size=3, target=(0, 0, 1.3))
    import _agent3; _agent3.no_hero_subsurf()
    k.camera((0.55, -1.25, 1.42), (-2.5, 20, 3.2), lens=32)
    k.post(mist=(40, 220, (0.03, 0.08, 0.14), 0.3), bloom=0.8, bloom_threshold=0.8, kuwahara=5, vignette=0.35, saturation=1.1)
