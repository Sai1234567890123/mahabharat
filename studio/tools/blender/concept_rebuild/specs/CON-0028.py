"""CON-0028 Garuda Banking Through Dawn Clouds: 35 mm upward aerial chase behind colossal winged Garuda beating upward
into a rose-gold cloud break surrounded by trailing smaller celestial birds. 3D Lookdev."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Garuda Banking Through Dawn Clouds"
CHECKLIST = [
    dict(item="Colossal winged Garuda banking upward into cloud break", src="description / assets", tags=["garuda"], min=0.06, where="center"),
    dict(item="Trailing smaller celestial birds in swirling flock", src="description / assets", tags=["flock"], min=0.012),
    dict(item="Rose-gold dawn clouds framing a bright sky break", src="description / assets", tags=["clouds"], min=0.10),
    dict(item="Upward 35 mm aerial chase track", src="camera", cam=dict(lens_min=28, lens_max=45, pitch_min=10)),
    dict(item="Warm peach sky backlight illuminating translucent feather SSS", src="lighting", visual=True),
    dict(item="Noble mythic freedom, soaring scale, airy sky wonder", src="story / vfx", visual=True),
]
TARGET_CELL = (6, 4)
VISUAL = {
    4: "pending: ready for L4 render",
    5: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    sun_dir = Vector((0.05, 1.0, 0.25)).normalized()
    k.world_sky(
        zenith=(0.35, 0.24, 0.28),
        horizon=(0.98, 0.68, 0.55),
        ground=(0.45, 0.30, 0.25),
        strength=1.0,
        sun_dir=sun_dir,
        sun_color=(1.0, 0.78, 0.62),
        sun_glow=8.0,
        glow_size=0.16,
    )
    k.sun(azimuth=178, elevation=15, color=(1.0, 0.72, 0.54), strength=5.5)

    # Colossal Garuda banking upward away from camera (face=180 -> flying +Y)
    wing_m = a1.sss_feather_mat(k, "garuda_feather", color=(0.34, 0.14, 0.10), sss_radius=(1.0, 0.45, 0.25), sss_weight=0.8)
    body_m = k.mat("garuda_body", (0.28, 0.13, 0.09), rough=0.45, metal=0.1)
    gold_m = k.mat("garuda_gold", (0.95, 0.68, 0.26), rough=0.22, metal=0.95)
    garuda = a1.garuda_figure(k, (0.0, 4.0, 6.2), wing_m, body_m, gold_m=gold_m, face=180, flap=16.0, bank=(18, -14, 0))
    k.tag(garuda, "garuda")

    # Warm peach backlight right through the cloud break for translucent wing SSS
    k.light("AREA", (0.0, 12.0, 8.5), color=(1.0, 0.72, 0.52), energy=5500, size=6.0, target=(0.0, 4.0, 6.2))
    k.light("AREA", (-4.0, -3.0, 4.0), color=(0.75, 0.58, 0.68), energy=400, size=5.0, target=(0.0, 4.0, 6.2))

    # Trailing smaller celestial birds swirling behind and around Garuda
    bird_m = a1.sss_feather_mat(k, "flock_feather", color=(0.24, 0.11, 0.09), sss_radius=(1.0, 0.45, 0.25), sss_weight=0.6)
    birds = []
    rnd = random.Random(28)
    for i in range(34):
        t = i / 33.0
        ang = t * math.pi * 2.4 - 0.6
        rad = 2.8 + t * 5.2 + rnd.uniform(-0.8, 0.8)
        bx = math.cos(ang) * rad
        by = 1.5 + t * 14.0 + rnd.uniform(-1.5, 1.5)
        bz = 4.2 + t * 6.5 + math.sin(ang * 2) * 1.4 + rnd.uniform(-0.6, 0.6)
        b = a1.bird_silhouette(k, (bx, by, bz), span=rnd.uniform(0.55, 0.95), m=bird_m,
                               rot=(rnd.uniform(-10, 18), rnd.uniform(-16, 16), 180 + rnd.uniform(-20, 20)),
                               flap=rnd.uniform(-0.3, 0.6), name=f"cel_bird{i}")
        birds.append(b)
    flock = k.join(birds, "celestial_flock")
    k.tag(flock, "flock")

    # Rose-gold dawn clouds framing the sunlit break
    cloud_m = k.mat_noise("dawn_cloud", (0.78, 0.54, 0.48), (0.98, 0.78, 0.68), scale=0.3, rough=1.0, bump=0.3)
    glow_cl = k.glow_falloff("dawn_cloud_glow", (1.0, 0.74, 0.58), 1.4, 1.5)
    for i, (cx, cy, cz, sx, sz, use_g) in enumerate((
        (-13, 22, 4.5, 9, 3.5, False), (14, 24, 5.2, 10, 3.8, False), (-9, 34, 14, 11, 4.2, True),
        (11, 36, 15, 12, 4.0, True), (-18, 42, 9, 13, 5.0, False), (19, 44, 10, 14, 5.2, False),
        (0, 52, 2.5, 28, 4.0, False), (0, 28, -2.5, 22, 3.5, False),
    )):
        s = k.sphere(f"dawn_cl{i}", 1.0, (cx, cy, cz), glow_cl if use_g else cloud_m, seg=16, scale=(sx, 5.5, sz))
        if not use_g:
            k.displace(s, 1.5, 3.5, seed=i + 28)
        s.visible_shadow = False
        k.tag(s, "clouds")

    k.camera((1.8, -7.5, 2.2), (0.0, 4.0, 6.2), lens=35, roll=-8)
    k.post(mist=(18, 95, (0.92, 0.68, 0.58), 0.35), bloom=0.75, bloom_threshold=0.88, vignette=0.25, saturation=1.08)
