"""CON-0136 Stri Parva / Day 18 aftermath: lone survivor on devastated muddy Kurukshetra battlefield. Photorealistic
UE5 atmospheric war cinematography: bleak desaturated charcoal mud, ruined cliff/chariot mass on left, tiny lone
survivor silhouette against a vast overcast silver-grey cloudscape pierced by a bright horizon sun-break."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Day 18 Stri Parva Lone Survivor Aftermath Panorama"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone survivor warrior silhouette standing on the devastated field", src="original_shot_description / story_purpose", tags=["survivor"], min=0.008),  # tiny lone figure per research; 0.02 forces a medium shot
    dict(item="Dark ruined rock outcrop and shattered chariot wreckage on the left", src="style camera_angle", tags=["ruins"], min=0.06, where="left"),
    dict(item="Broken spears and battlefield debris embedded in charcoal mud", src="description", tags=["debris"], min=0.005),
    dict(item="Heavy overcast storm clouds with silver-white horizon break and mist", src="lighting_plan / vfx_elements", tags=["mist"], min=0.08),
    dict(item="Ultra-wide low-to-eye-level horizon framing", src="camera_plan / style", cam=dict(lens_max=28, z_max=1.8)),
    dict(item="Desaturated charcoal mud, gunmetal grey, and harsh silver-white backlit cloud break", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: "pass: near-monochrome charcoal mud and cliff, gunmetal storm deck, silver-white sun-break behind the lone silhouette with long shadows; storm clouds read as heavy solid masses, survivor is mid-size rather than tiny",
}


def build(k):
    import random
    import _agent2 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.07, 0.08, 0.1), horizon=(0.76, 0.78, 0.8), ground=(0.04, 0.04, 0.045), strength=1.0,
                sun_dir=(0.1, 1.0, 0.05), sun_color=(0.95, 0.96, 1.0), sun_glow=2.2, glow_size=0.014)
    k.sun(azimuth=174, elevation=5, color=(0.92, 0.95, 1.0), strength=4.8, angle=3.0)

    k.ground(size=400, c1=(0.045, 0.045, 0.05), c2=(0.11, 0.1, 0.1), scale=0.45, rough=0.72, bump=0.55)

    # Lone survivor silhouette (facing away/across toward horizon break)
    sil = k.silhouette_mat("survivor_sil", (0.02, 0.02, 0.024))
    k.hero("karna", (1.2, 3.2, 0.0), face=155, pose_name="stand", scale=1.0, silhouette=sil, tag_name="survivor")

    # Dark cliff / shattered chariot wreckage mass on the left
    wet_rock = k.mat_noise("wet_charcoal", (0.04, 0.042, 0.048), (0.09, 0.095, 0.1), scale=0.6, rough=0.45, bump=0.7)
    RU = [
        A.cliff_wall((-6.8, 6.5, 2.2), size=(5.5, 6.0, 5.5), m=wet_rock, seed=136, name="left_ruin", strength=1.8, noise=2.5),
        k.kit("krk_chariot_wreck", (-2.6, 4.2, 0.0), face=42, scale=1.0, m=sil),
    ]
    for o in RU:
        k.tag(o, "ruins")

    # Broken spears, arrows & wheels embedded in muddy foreground
    rnd = random.Random(136)
    DB = [k.wheel((-1.2, 2.8, 0.2), r=0.8, spokes=10, m=sil, face=65, name="mud_wheel")]
    DB[-1].rotation_euler[0] = math.radians(65)
    for i in range(18):
        px, py = rnd.uniform(-4.5, 5.5), rnd.uniform(-1.5, 9.0)
        DB.append(k.arrow((px, py, 0.0), (px + rnd.uniform(-0.3, 0.3), py + rnd.uniform(-0.2, 0.2), rnd.uniform(0.6, 1.3)),
                          r=0.014, m=sil, head_m=sil, name=f"spear_{i}"))
    for o in DB:
        k.tag(o, "debris")

    # Heavy overcast storm clouds + silver-white horizon mist shaft
    sc = A.solid_clouds((0.0, 26.0, 10.5), (22.0, 5.0, 2.2), n=14, r=(2.8, 5.5), c1=(0.09, 0.1, 0.12),
                        c2=(0.24, 0.25, 0.28), seed=136, emit=0.42, name="storm_deck")
    # shafts fall from the cloud break onto the far field (aimed at the camera they blew out into a white blob)
    rays = k.light_rays((4.0, 40.0, 16.0), (1.5, 16.0, 0.0), n=6, length=30, spread=5.0, width=(0.25, 0.9),
                        color=(0.88, 0.92, 0.98), strength=1.2, seed=4)
    hz = A.haze_card("aftermath_mist", (0.5, 14.0, 1.8), (32.0, 5.0), color=(0.68, 0.72, 0.76), alpha=0.26, rot=(90, 0, 0), strength=0.9)
    for o in [sc, hz] + rays:
        k.tag(o, "mist")

    k.light("AREA", (0.0, -5.0, 3.0), color=(0.55, 0.6, 0.68), energy=90, size=3.5, target=(1.2, 3.2, 1.0))
    k.camera((0.0, -4.6, 1.15), (0.3, 4.5, 1.65), lens=24)
    k.post(mist=(12, 95, (0.56, 0.6, 0.64), 0.45), bloom=0.55, contrast=14, saturation=0.22, vignette=0.35)
