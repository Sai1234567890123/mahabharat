"""CON-0029 Kurukshetra Ill-Omen Vulture Swarm: wide upward slow pan past battlefield chariot spears into hundreds
of layered crow/vulture silhouettes spiraling in hazy rose-amber clouds. 3D Lookdev."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kurukshetra Ill-Omen Vulture Swarm"
CHECKLIST = [
    dict(item="Layered silhouettes of spiraling vultures/crows filling the sky", src="description / assets", tags=["vultures"], min=0.04, where="upper_half"),
    dict(item="Chariot spears and banners rising from Kurukshetra below", src="description / assets", tags=["spears"], min=0.03, where="bottom"),
    dict(item="Hazy rose-amber cloud banks separating flock depth", src="description / lighting", tags=["clouds"], min=0.08),
    dict(item="Wide upward camera tilt", src="camera", cam=dict(lens_max=30, pitch_min=10)),
    dict(item="Atmospheric rose-amber haze layering flock depth cleanly", src="lighting / palette", visual=True),
    dict(item="Ominous ill-omen sky scale above battlefield", src="story / vfx", visual=True),
]
TARGET_CELL = (4, 5)
VISUAL = {
    4: "pending: ready for L4 render",
    5: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    sun_dir = Vector((-0.15, 1.0, 0.2)).normalized()
    k.world_sky(
        zenith=(0.34, 0.16, 0.16),
        horizon=(0.92, 0.58, 0.40),
        ground=(0.24, 0.12, 0.10),
        strength=0.95,
        sun_dir=sun_dir,
        sun_color=(1.0, 0.70, 0.46),
        sun_glow=5.0,
        glow_size=0.18,
    )
    k.sun(azimuth=188, elevation=12, color=(1.0, 0.65, 0.42), strength=4.0)
    k.ground(c1=(0.06, 0.035, 0.03), c2=(0.12, 0.07, 0.05), scale=0.6)

    # Battlefield silhouettes below: chariots + dense bristle of upright spears & banners
    sil = k.silhouette_mat("krk_sil", (0.015, 0.01, 0.01))
    spear_parts = []
    rnd = random.Random(29)
    for i in range(48):
        sx = rnd.uniform(-18, 18)
        sy = rnd.uniform(-5, 18)
        sh = rnd.uniform(3.2, 5.8)
        tilt = rnd.uniform(-10, 10)
        spear_parts.append(k.cyl(f"spear{i}", 0.028, sh, (sx, sy, 0.0), sil, seg=6, r2=0.005, rot=(tilt, rnd.uniform(-6, 6), 0)))
        if i % 6 == 0:
            spear_parts.append(k.ribbon(f"pennant{i}", [(sx, sy, sh * 0.9), (sx + 0.8, sy + 0.3, sh * 0.85)], [0.22, 0.0], sil, up=(0, 0, 1)))
    k.tag(k.join(spear_parts, "chariot_spears"), "spears")

    ch1 = k.kit("krk_rank_chariot", (-5.5, 4.0, 0.0), face=15, scale=1.0, m=sil)
    ch2 = k.kit("krk_rank_chariot", (6.5, 7.0, 0.0), face=-20, scale=1.0, m=sil)
    ban = k.kit("krk_ape_banner", (0.5, 6.0, 0.0), face=10, scale=1.2, m=sil)
    k.tag(ch1, "spears"); k.tag(ch2, "spears"); k.tag(ban, "spears")

    # 150 layered vulture silhouettes spiraling in depth bands (near dark -> mid hazy -> far)
    bird_m = k.silhouette_mat("vulture_sil", (0.025, 0.015, 0.015))
    bands = [[], [], []]
    for i in range(150):
        layer = i % 3
        t = i / 150.0
        ang = t * math.pi * 10.0 + rnd.uniform(-0.3, 0.3)
        rad = 5.0 + 18.0 * (1.0 - 0.5 * t) + layer * 4.0
        bx = math.cos(ang) * rad * 1.25
        by = 16.0 + layer * 18.0 + math.sin(ang) * rad * 0.55 + rnd.uniform(-2, 2)
        bz = 7.5 + t * 22.0 + layer * 3.0 + rnd.uniform(-1.2, 1.2)
        span = rnd.uniform(0.95, 1.65) * (1.0 + 0.15 * layer)
        rot_z = math.degrees(ang) + 90
        b = a1.bird_silhouette(k, (bx, by, bz), span=span, m=bird_m,
                               rot=(rnd.uniform(-14, 14), rnd.uniform(-22, 22), rot_z),
                               flap=rnd.uniform(-0.35, 0.65), name=f"vult{i}")
        bands[layer].append(b)
    for l_idx, b_list in enumerate(bands):
        k.tag(k.join(b_list, f"vulture_band{l_idx}"), "vultures")

    # Hazy rose-amber cloud banks separating flock depth
    haze_m = k.glow_falloff("omen_haze", (0.88, 0.52, 0.36), 0.75, 1.8)
    for i, (cx, cy, cz, sx, sz) in enumerate((
        (-12, 26, 9, 14, 3.0), (14, 32, 12, 16, 3.5), (0, 46, 16, 28, 5.0), (-18, 58, 22, 22, 5.5), (18, 62, 24, 24, 6.0)
    )):
        c = k.sphere(f"omen_cl{i}", 1.0, (cx, cy, cz), haze_m, seg=14, scale=(sx, 3.0, sz))
        c.visible_shadow = False
        k.tag(c, "clouds")

    k.camera((0.0, -14.0, 1.4), (0.0, 32.0, 13.5), lens=24)
    k.post(mist=(12, 85, (0.82, 0.50, 0.36), 0.62), bloom=0.5, bloom_threshold=0.9, vignette=0.35, contrast=8)
