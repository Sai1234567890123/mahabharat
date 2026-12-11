"""CON-0116 Karna Kavacha-Kundala Silhouette & Selective-Contrast Framing: Defiant tragic grandeur. Medium shot of
Karna with outstretched arms and glowing golden Surya kavacha-kundala, flanked by desaturated charcoal/silver
monochrome warriors, subtle crimson banner accents, and smoky matte cloud flashes."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna Kavacha-Kundala Selective-Contrast Defiant Stance"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna centered with outstretched arms in warm bronze-gold selective color", src="original_shot_description / palette", tags=["karna"], min=0.05, where="center"),
    dict(item="Glowing Surya Kavach chest emblem and Kundal earrings", src="story_purpose", tags=["kavach"], min=0.004),
    dict(item="Flanking monochrome charcoal/silver warriors", src="original_shot_description / lighting_plan", tags=["warriors"], min=0.04),
    dict(item="Golden energy flares and sparks around outstretched palms", src="style vfx_elements", tags=["sparks"], min=0.004),
    dict(item="Smoky charcoal-silver backdrop clouds", src="style atmosphere", tags=["smoke"], min=0.04),
    dict(item="Eye-level frontal heroic framing", src="camera_plan / style", cam=dict(lens_min=35, z_min=1.0, z_max=1.6, pitch_min=-5, pitch_max=10)),
    dict(item="Selective-contrast war-poster palette: desaturated greyscale background vs warm bronze-gold Karna", src="palette / lighting", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.05)
    k.world_sky(zenith=(0.07, 0.07, 0.08), horizon=(0.32, 0.32, 0.34), ground=(0.04, 0.04, 0.045), strength=0.95)
    k.sun(azimuth=175, elevation=58, color=(0.95, 0.94, 0.92), strength=3.2, angle=4.0)

    k.ground(size=200, c1=(0.05, 0.05, 0.055), c2=(0.12, 0.12, 0.13), scale=0.4, bump=0.3)

    # Central Karna with outstretched arms (levitate pose) in warm bronze-gold
    h = k.hero("karna", (0.0, 0.0, 0.0), face=0, pose_name="levitate", scale=1.0, tag_name="karna")

    # Kavach chest sun-plate & Kundal earrings
    kav_m = k.mat("kavach_gold", (1.0, 0.72, 0.18), rough=0.22, metal=0.9, emit=(1.0, 0.65, 0.14), emit_strength=3.5)
    KV = [
        k.disc("kavach_plate", 0.15, (0.0, -0.17, 1.33), kav_m, rot=(84, 0, 0), seg=24),
        k.torus("kavach_rim", 0.16, 0.016, (0.0, -0.17, 1.33), kav_m, rot=(84, 0, 0), seg=32, minor=6),
        k.sphere("kundal_l", 0.032, (-0.11, -0.02, 1.57), kav_m, seg=12),
        k.sphere("kundal_r", 0.032, (0.11, -0.02, 1.57), kav_m, seg=12),
    ]
    kj = k.join(KV, "kavach")
    k.tag(kj, "kavach")

    # Golden palm flares & sparks around outstretched hands
    cam = (0.0, -3.1, 1.28)
    lp, _ = A.hand_pos(h, "L")
    rp, _ = A.hand_pos(h, "R")
    hl = k.halo(tuple(lp), 0.28, color=(1.0, 0.72, 0.2), strength=10, face_to=cam, rings=1, rays=8, name="flare_l")
    hr = k.halo(tuple(rp), 0.28, color=(1.0, 0.72, 0.2), strength=10, face_to=cam, rings=1, rays=8, name="flare_r")
    sp = A.embers((0.0, -0.1, 1.2), (1.3, 0.3, 0.6), n=95, color=(1.0, 0.7, 0.18), strength=18, seed=116,
                   streak=0.08, dirn=(0, 0, 1), name="palm_sparks")
    for o in (hl, hr, sp):
        k.tag(o, "sparks")

    # Flanking monochrome charcoal/silver warriors + subtle crimson banner accent
    mono_d = k.mat("mono_dark", (0.11, 0.11, 0.12), rough=0.65)
    mono_s = k.mat("mono_silver", (0.24, 0.24, 0.25), rough=0.55)
    WR = [
        k.kit("krk_kaurava_soldier", (-1.55, 1.8, 0), -25, 1.0, mono_d),
        k.kit("krk_pandava_archer", (-2.6, 2.8, 0), -18, 1.0, mono_s),
        k.kit("krk_kaurava_soldier_b", (1.55, 1.8, 0), 25, 1.0, mono_d),
        k.kit("krk_pandava_archer_b", (2.6, 2.8, 0), 18, 1.0, mono_s),
        k.kit("krk_kaurava_soldier", (-0.95, 3.6, 0), -10, 1.0, mono_s),
        k.kit("krk_kaurava_soldier", (0.95, 3.6, 0), 10, 1.0, mono_s),
    ]
    crim = k.mat("crimson_accent", (0.58, 0.04, 0.06), rough=0.75)
    WR.append(k.ribbon("banL", [(-2.2, 4.4, 3.8), (-2.2, 4.3, 2.2), (-2.2, 4.4, 0.9)], [0.35, 0.3, 0.12], crim, up=(0, 1, 0)))
    WR.append(k.ribbon("banR", [(2.2, 4.4, 3.8), (2.2, 4.3, 2.2), (2.2, 4.4, 0.9)], [0.35, 0.3, 0.12], crim, up=(0, 1, 0)))
    for o in WR:
        k.tag(o, "warriors")

    # Monochrome smoke matte flashes behind
    sm = A.solid_clouds((0.0, 9.0, 2.2), (8.5, 2.0, 1.8), n=12, r=(1.6, 3.4), c1=(0.14, 0.14, 0.15), c2=(0.34, 0.34, 0.36),
                        seed=7, emit=0.5, name="mono_smoke")
    k.tag(sm, "smoke")

    # Top-down warm rim & bronze key on Karna; cool flat fill on background
    k.light("SPOT", (0.0, 1.8, 4.6), color=(1.0, 0.78, 0.38), energy=1200, size=0.4, target=(0, 0, 1.45), spot=38)
    k.light("AREA", (1.2, -2.5, 1.7), color=(1.0, 0.78, 0.45), energy=140, size=1.4, target=(0, 0, 1.4))
    k.light("AREA", (0.0, 4.0, 4.0), color=(0.7, 0.72, 0.78), energy=220, size=6.0, target=(0, 2.2, 1.3))

    k.camera(cam, (0.0, 0.2, 1.38), lens=42)
    k.post(mist=(6, 42, (0.2, 0.2, 0.22), 0.45), bloom=0.7, posterize=10, ink=0.85, contrast=12, saturation=0.95, vignette=0.35)
