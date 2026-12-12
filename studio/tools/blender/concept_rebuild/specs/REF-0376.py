"""REF-0376 Karna glowing solar Kavach warrior reveal (9:16 vertical action montage beat): golden-armored Karna
standing arms-spread against a bright cerulean-cyan sky with a blazing neon-gold solar chest emblem and fiery
crimson banner accents."""
import math

TITLE = "Warrior Karna: blazing solar Kavach emblem against bright cyan sky"
TARGET_CELL = (8, 2)
CHECKLIST = [
    dict(item="Armored Karna standing arms wide in defiant reveal", src="end_beats / blender_tasks", tags=["karna"], min=0.09, where="center"),
    dict(item="Glowing neon-gold solar emblem and armor outline on chest", src="vfx_elements / end_beats", tags=["kavach_sun"], min=0.03, where="center"),
    dict(item="Crimson and gold war banners flanking the horizon", src="end_beats / palette", tags=["banners"], min=0.04),
    dict(item="Bright cerulean-cyan sky and Kurukshetra dust horizon", src="lighting / palette", tags=["horizon"], min=0.25),
    dict(item="Heroic low-angle medium-full portrait framing", src="camera_angle", cam=dict(z_min=0.9, z_max=1.8, pitch_min=0, pitch_max=10)),
    dict(item="Crisp saturated daylight with glowing solar yellow chest burst against cerulean sky", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.14, 0.54, 0.88), horizon=(0.64, 0.86, 0.96), ground=(0.35, 0.28, 0.18), strength=1.05)
    k.sun(azimuth=-38, elevation=42, color=(1.0, 0.94, 0.82), strength=4.0)

    # Cerulean-cyan sky & warm dusty horizon
    hor_gnd = k.plane("kuru_horizon", 90.0, 90.0, (0.0, 15.0, 0.0), k.mat_noise("k_dust", (0.34, 0.24, 0.14), (0.52, 0.38, 0.22), scale=1.5, rough=0.9))
    sky_p = k.plane("cyan_sky", 20.0, 26.0, (0.0, 18.0, 6.0),
                    A.gradient_emit("c_sky", (0.55, 0.84, 0.96), (0.14, 0.52, 0.88), 1.35, axis="Y", lo=-10, hi=10),
                    rot=(90, 0, 0))
    k.tag(hor_gnd, "horizon")
    k.tag(sky_p, "horizon")

    # Crimson & gold banners flanking
    crim_m = k.mat("w_crimson", (0.78, 0.06, 0.08), rough=0.55)
    for sx in (-1, 1):
        ban = k.kit("krk_ape_banner", (sx * 1.4, 5.2, 0.0), 0, scale=0.9, m=crim_m)
        k.tag(ban, "banners")

    # Golden-armored Karna arms spread wide
    gold_arm = k.mat("karna_w_gold", (0.86, 0.62, 0.18), rough=0.28, metal=0.9)
    ka = k.hero("karna", (0.0, 0.8, 0.0), 0, "arms_raised", tag_name="karna", silhouette=gold_arm)
    A.slim(ka, 1)
    k.tag(A.drape(k, "w_sash", 0.72, 0.92, (0.0, 0.92, 0.05), 0, crim_m, folds=4, depth=0.05), "karna")

    # Glowing neon-gold solar Kavach chest emblem
    kav = k.halo((0.0, 0.62, 1.38), 0.68, (1.0, 0.88, 0.18), 16.0, face_to=(0.0, -4.4, 1.3), rings=2, rays=12, name="kavach_sun")
    core = k.disc("kav_disc", 0.16, (0.0, 0.60, 1.38), k.emission("kav_c", (1.0, 0.96, 0.52), 18.0), rot=(90, 0, 0), seg=24)
    core.visible_shadow = False
    k.tag(kav, "kavach_sun")
    k.tag(core, "kavach_sun")

    k.light("POINT", (0.0, 0.2, 1.4), (1.0, 0.82, 0.25), 650, 0.35)
    k.camera((0.0, -4.4, 1.3), (0.0, 1.0, 1.45), lens=42)
    k.post(bloom=0.65, bloom_threshold=0.88, contrast=8, saturation=1.18, vignette=0.18)
