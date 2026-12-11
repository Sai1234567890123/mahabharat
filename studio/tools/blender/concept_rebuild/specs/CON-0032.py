"""CON-0032 Impact-Frame Starburst Flash: 2-frame jagged radial shockwave mesh flash on divine arrow mid-air collision
before smoke blooms outward. 2D Anime / Cel-Shaded Sakuga."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Impact-Frame Starburst Flash"
CHECKLIST = [
    dict(item="Jagged radial white-cyan starburst shockwave mesh", src="description / assets", tags=["starburst"], min=0.10, where="center"),
    dict(item="Colliding divine arrows meeting at flash center", src="description", tags=["arrows"], min=0.004),
    dict(item="Dark smoke billowing outward behind the flash", src="description", tags=["smoke"], min=0.05),
    dict(item="Silhouetted battlefield warriors below for scale", src="set", tags=["warriors"], min=0.015, where="bottom"),
    dict(item="Snap smash-cut impact wide-medium camera", src="camera", cam=dict(lens_max=36)),
    dict(item="Stark white-cyan high-contrast impact spikes", src="lighting / palette", visual=True),
    dict(item="Razor-sharp sakuga impact-frame euphoria", src="story / style / vfx", visual=True),
]
TARGET_CELL = (7, 1)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.02, 0.04), horizon=(0.04, 0.09, 0.14), ground=(0.01, 0.015, 0.025), strength=0.7)
    k.ground(c1=(0.02, 0.025, 0.04), c2=(0.04, 0.06, 0.09), scale=0.5)

    center = (0.0, 4.0, 3.4)
    # Stark white-cyan jagged radial starburst shockwave + sharp lightning arcs
    star_m = k.emission("star_white_cyan", (0.78, 0.98, 1.0), 34.0)
    cyan_m = k.emission("star_cyan_edge", (0.20, 0.90, 1.0), 22.0)
    sb_main = a1.starburst(k, center, r_outer=4.8, r_inner=0.85, n_spikes=26, m=star_m, seed=32, face_to=(0, -8.8, 1.9), name="impact_star")
    sb_ring = a1.starburst(k, (0.0, 4.2, 3.4), r_outer=5.6, r_inner=1.2, n_spikes=18, m=cyan_m, seed=33, face_to=(0, -8.8, 1.9), name="impact_rim")
    k.tag(sb_main, "starburst")
    k.tag(sb_ring, "starburst")

    for i, ang in enumerate(((-3.8, 4.0, 1.8), (3.8, 4.0, 5.0), (-3.5, 4.0, 5.2), (3.5, 4.0, 1.6))):
        bolt = a1.lightning_bolt(k, center, ang, cyan_m, segments=8, jitter=0.35, width=0.11, seed=32 + i, forks=2, name=f"impact_bolt{i}")
        k.tag(bolt, "starburst")

    # Colliding divine arrows angled toward center (slightly in front so they read sharply against core)
    arr_m = k.mat("divine_arrow_sil", (0.03, 0.06, 0.10), rough=0.4)
    a1_obj = k.arrow((-3.2, 3.2, 2.3), (-0.45, 3.5, 3.25), r=0.045, m=arr_m, head_m=cyan_m, name="arrow_left")
    a2_obj = k.arrow((3.2, 3.2, 4.5), (0.45, 3.5, 3.55), r=0.045, m=arr_m, head_m=cyan_m, name="arrow_right")
    k.tag(a1_obj, "arrows"); k.tag(a2_obj, "arrows")

    # Dark cel-shaded smoke plumes blooming behind the starburst
    smoke_m = k.mat("impact_smoke", (0.03, 0.045, 0.07), rough=0.95)
    rnd = random.Random(32)
    for i in range(14):
        ang = 6.283 * i / 14.0
        dist = rnd.uniform(3.2, 5.2)
        p = (dist * 1.2 * (1 if i % 2 == 0 else -1) * abs((i % 5) - 2) * 0.4 + rnd.uniform(-1, 1),
             rnd.uniform(5.8, 8.5), 3.4 + rnd.uniform(-2.2, 2.6))
        s = k.sphere(f"smoke_puff{i}", 1.0, p, smoke_m, seg=14, scale=(rnd.uniform(1.6, 2.8), 1.5, rnd.uniform(1.4, 2.4)))
        k.displace(s, 0.65, 1.6, seed=i + 32)
        s.visible_shadow = False
        k.tag(s, "smoke")

    # Silhouetted warriors below for scale
    sil = k.silhouette_mat("ground_sil", (0.01, 0.015, 0.025))
    k.soldier_line(-5.5, 5.5, 0.5, 9, kind="krk_kaurava_soldier", m=sil, seed=32, face=180, jitter=0.5, scale=1.0, tag_name="warriors")

    k.light("POINT", (0.0, 3.0, 3.4), color=(0.55, 0.95, 1.0), energy=4500, size=1.0)
    k.camera((0.0, -8.8, 1.9), (0.0, 4.0, 3.3), lens=28, roll=6)
    k.post(mist=(10, 45, (0.05, 0.10, 0.16), 0.3), bloom=1.1, bloom_threshold=0.80, posterize=8, ink=0.95, vignette=0.35, contrast=18)
