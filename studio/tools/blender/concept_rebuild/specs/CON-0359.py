"""CON-0359 Rain-drenched Kurukshetra climax duel (Matrix Revolutions storm look): symmetrical silent army rows
lining a wet obsidian duel corridor under desaturated teal-green storm light, two warriors clashing inside a
radial rain-parting shockwave explosion and multi-tiered backlit silver rain streaks."""
import math
import random

TITLE = "Rain-swept Kurukshetra duel: silent army rows, wet corridor & radial shockwave"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two warriors clashing at the center of the storm corridor", src="description / animation", tags=["duelist"], min=0.03),
    dict(item="Symmetrical silent bystander army rows flanking the duel corridor", src="required_assets / description", tags=["army_rows"], min=0.10),
    dict(item="Wet obsidian stone duel corridor reflecting storm highlights", src="lighting / required_assets", tags=["wet_corridor"], min=0.18, where="bottom"),
    dict(item="Radial rain-parting shockwave ring and water spray burst", src="vfx / palette", tags=["shockwave"], min=0.02),
    dict(item="Backlit silver-white diagonal rain streaks across the storm", src="vfx / palette", tags=["rain_fx"], min=0.01),
    dict(item="Eye-level street/corridor duel framing", src="camera", cam=dict(z_min=1.0, z_max=2.4, pitch_min=-5, pitch_max=8)),
    dict(item="Desaturated teal-green storm key with razor-sharp white specular rims on wet armor and rain", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=-0.05)
    k.world_sky(zenith=(0.03, 0.08, 0.07), horizon=(0.12, 0.24, 0.22), ground=(0.02, 0.04, 0.04), strength=0.8)
    k.sun(azimuth=160, elevation=32, color=(0.75, 0.96, 0.90), strength=3.4)

    # Wet obsidian stone corridor floor & flanking dark storm battlements
    wet_obs = k.mat_noise("wet_obsidian", (0.015, 0.025, 0.025), (0.04, 0.07, 0.065), scale=1.5, rough=0.10, bump=0.25)
    dark_wall = k.mat_noise("storm_wall", (0.03, 0.045, 0.045), (0.07, 0.10, 0.095), scale=2.0, rough=0.45, bump=0.4)
    corridor = k.plane("wet_corridor", 32.0, 70.0, (0.0, 18.0, 0.0), wet_obs)
    k.tag(corridor, "wet_corridor")
    for sx in (-1, 1):
        w = k.box(f"flank_wall{sx}", (2.5, 65.0, 8.0), (sx * 10.5, 18.0, 4.0), dark_wall)
        k.tag(w, "wet_corridor")

    # Symmetrical motionless bystander army rows flanking the duel
    wet_armor = k.mat("wet_armor", (0.04, 0.05, 0.055), rough=0.20, metal=0.75)
    for sx, face in ((-1, 90), (1, -90)):
        for row_x in (3.4, 5.0):
            src = k.kit("krk_kaurava_soldier", (sx * row_x, -1.0, 0.0), face, scale=1.0, m=wet_armor)
            k.tag(src, "army_rows")
            for yi in range(1, 9):
                inst = k.instance(src, (sx * row_x, -1.0 + yi * 2.2, 0.0), face, scale=1.0)
                k.tag(inst, "army_rows")

    # Center duelists: Arjuna vs Karna/opponent
    ar = k.hero("arjuna", (-0.9, 3.2, 0.0), -82, "sword_draw", tag_name="duelist", silhouette=wet_armor)
    A.slim(ar, 1)
    opp = k.kit("krk_kaurava_soldier_b", (1.1, 3.4, 0.0), 95, scale=1.04, m=wet_armor)
    k.tag(opp, "duelist")

    # Radial rain-parting shockwave ring & water splash burst
    for sr in k.shock_rings((0.1, 3.3, 1.35), [1.8, 3.1], color=(0.78, 0.98, 0.95), strength=10.0, thick=0.06, name="rain_shock"):
        sr.rotation_euler = (math.radians(90), 0, 0)
        k.tag(sr, "shockwave")
    spray_m = k.mat("water_spray", (0.85, 0.96, 0.95), rough=0.35, emit=(0.6, 0.9, 0.85), emit_strength=1.2)
    k.tag(A.blobs(k, "splash_ring", (0.1, 3.3, 0.25), (2.2, 1.2, 0.35), 14, (0.12, 0.32), spray_m, seed=59), "shockwave")
    k.tag(k.motes((0.1, 3.3, 1.4), (2.6, 1.5, 1.4), 90, (0.015, 0.04), (0.85, 1.0, 0.96), 8.0, seed=12, name="droplets"), "shockwave")

    # Multi-tiered silver-white diagonal rain streaks
    rain_m = k.emission("silver_rain", (0.85, 0.96, 0.94), 3.6, alpha=0.75)
    rnd = random.Random(59)
    for ri in range(160):
        rx = rnd.uniform(-6.5, 6.5)
        ry = rnd.uniform(-3.0, 14.0)
        rz = rnd.uniform(0.6, 6.5)
        rn = k.box(f"rain{ri}", (0.014, 0.014, rnd.uniform(0.55, 1.15)), (rx, ry, rz), rain_m, rot=(0, 8, 0))
        rn.visible_shadow = False
        k.tag(rn, "rain_fx")

    k.light("AREA", (0.0, 12.0, 8.0), (0.65, 0.95, 0.88), 3200, 6.0, target=(0.0, 3.2, 1.2))
    k.light("POINT", (0.1, 3.3, 1.6), (0.75, 1.0, 0.95), 450, 0.6)

    k.camera((0.0, -8.5, 1.45), (0.0, 10.0, 1.8), lens=30)
    k.post(mist=(12, 55, (0.10, 0.22, 0.20), 0.42), bloom=0.55, contrast=10, saturation=0.85, vignette=0.30)
