"""CON-0323 Kurukshetra intro-trailer climax: dusty amber battlefield, crimson war banner and hero chariot on the left,
Krishna in saffron-gold silk revealed from a low angle with a blinding radial divine aura, army silhouettes behind."""
import math
TITLE = "Kurukshetra trailer climax: Krishna's radiant aura over the dusty army field"
CHECKLIST = [
    dict(item="Krishna in saffron-gold, low-angle reveal at frame centre", src="description / camera", tags=["krishna"], min=0.03, where="center"),
    dict(item="Blinding warm radial aura / halo behind Krishna", src="lighting / vfx", tags=["aura"], min=0.08),
    dict(item="Billowing vermilion-crimson war banner", src="description / vfx", tags=["banner"], min=0.01),
    dict(item="Hero chariot with horses on the field", src="description / assets", tags=["chariot"], min=0.02),
    dict(item="Background army silhouettes across the dusty field", src="assets", tags=["army"], min=0.01),
    dict(item="Swirling golden dust motes", src="vfx", tags=["motes"], min=0.0008),
    dict(item="Low heroic angle looking up", src="camera", cam=dict(pitch_min=0, z_max=1.6)),
    dict(item="Stormy amber/bronze sky, heavy haze, saffron-gold + white-gold glow, painterly composite", src="lighting / palette / style", visual=True),
]
TARGET_CELL = (7, 5)
VISUAL = {7: "pass: stormy bronze sky, amber haze, blinding gold radial aura with rays, crimson banner, painterly kuwahara; Krishna reads more orange than saffron-gold silk, horse team mostly hidden behind chariot"}


def build(k):
    import random
    from mathutils import Vector
    rnd = random.Random(323)
    k.render_setup(samples=20, style="painterly", exposure=-1.0)
    k.world_sky(zenith=(0.08, 0.04, 0.015), horizon=(0.6, 0.32, 0.1), ground=(0.2, 0.11, 0.04), strength=0.9,
                sun_dir=(0, 1, 0.35), sun_color=(1.0, 0.75, 0.35), sun_glow=1.5, glow_size=0.3)
    k.sun(azimuth=180, elevation=20, color=(1.0, 0.72, 0.38), strength=4.0)
    k.light("AREA", (0, -8, 3), (1.0, 0.7, 0.4), 600, 6.0, target=(0, 0, 1.6))
    k.ground(c1=(0.32, 0.2, 0.09), c2=(0.5, 0.33, 0.16), scale=0.4)
    cam = Vector((0.3, -4.6, 0.6))
    # Krishna centre, aura behind
    h = k.hero("krishna", (0, 0, 0), face=0, pose_name="arms_raised", scale=1.0)
    k.tag(h.rig, "krishna")
    a = k.halo((0, 0.8, 1.7), 1.5, color=(1.0, 0.7, 0.25), strength=6, face_to=cam, rings=2, rays=16)
    k.tag(a, "aura")
    for r in k.light_rays((0, 2.0, 2.0), (0, 2.0, 40), n=14, length=30, spread=50, width=(0.2, 1.6), color=(1.0, 0.65, 0.25), strength=1.0, seed=3):
        k.tag(r, "aura")
    k.light("POINT", (0, 0.6, 2.0), (1.0, 0.7, 0.35), 500, 1.0)
    # crimson banner on a tall pole, left
    pole = k.cyl("pole", 0.06, 6, (-3.6, 4, 3.0), k.mat("wood", (0.2, 0.12, 0.06), 0.7), seg=8)
    red = k.mat("vermilion", (0.75, 0.05, 0.02), 0.6, emit=(0.8, 0.1, 0.02), emit_strength=0.6)
    pts = [Vector((-3.6 - t * 0.35, 4 + 0.3 * math.sin(t * 1.3), 5.6 - 0.1 * t + 0.3 * math.sin(t * 0.9))) for t in range(9)]
    flag = k.ribbon("banner", pts, [1.4 - 0.1 * t for t in range(9)], red, up=(0, 0, 1))
    k.tag(flag, "banner"); k.tag(pole, "banner")
    # hero chariot + horses left-middle
    ch = k.kit("krk_rank_chariot_red", (-6.5, 9, 0), face=30)
    k.tag(ch, "chariot")
    hs = k.kit("krk_horse_team", (-8.6, 5.5, 0), face=30)
    k.tag(hs, "chariot")
    # army silhouettes lines
    sil = k.silhouette_mat("army_sil", (0.12, 0.07, 0.035))
    k.soldier_line(-30, 30, 22, 40, kind="krk_pandava_archer", m=sil, seed=1, tag_name="army")
    k.soldier_line(-40, 40, 34, 50, kind="krk_kaurava_soldier", m=sil, seed=2, tag_name="army")
    # stormy clouds + haze + motes
    k.cloud_blobs((0, 70, 22), (80, 10, 8), 26, r=(8, 16), color=(0.18, 0.09, 0.03), density=0.6, seed=4)
    k.tag(k.motes((0, 3, 2.5), (7, 5, 2.5), n=420, r=(0.012, 0.035), color=(1.0, 0.8, 0.4), strength=10, seed=5), "motes")
    k.camera(tuple(cam), (0, 0, 1.6), lens=28)
    k.post(mist=(10, 50, (0.45, 0.25, 0.09), 0.4), bloom=0.6, bloom_threshold=1.0, kuwahara=5, vignette=0.35,
           tint=(1.0, 0.75, 0.45, 0.3), saturation=1.3, contrast=8)
