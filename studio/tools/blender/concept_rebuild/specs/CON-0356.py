"""CON-0356 Bhagavad Gita Vishvarupa Darshan (stylized 2D comic/digital painting with neon-cyan & magenta cosmic
overlays): tiny sunlit golden chariot and kneeling Arjuna dwarfed by a colossal multi-armed glowing Vishvarupa
cosmic giant towering into royal violet nebula space over fiery battle embers."""
import math
import random

TITLE = "Vishvarupa Darshan: tiny golden chariot before colossal cosmic multi-armed giant"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tiny sunlit golden chariot in the lower foreground", src="required_assets / palette", tags=["chariot"], min=0.015, where="bottom"),
    dict(item="Arjuna kneeling in awe beside the chariot", src="description / animation", tags=["arjuna"], min=0.008),
    dict(item="Colossal multi-armed emissive Vishvarupa cosmic giant towering upward", src="required_assets / shot scale", tags=["vishvarupa"], min=0.14),
    dict(item="Glowing neon-cyan and magenta cosmic halo rings and nebula bursts", src="vfx / palette", tags=["cosmic_aura"], min=0.05),
    dict(item="Fiery amber-crimson battle haze along the horizon", src="lighting / palette", tags=["battle_haze"], min=0.06),
    dict(item="Low-angle vertical colossal scale framing looking up at Vishvarupa", src="camera", cam=dict(lens_max=28, z_max=2.0, pitch_min=10)),
    dict(item="Fiery amber-crimson battlefield contrasting with neon cyan, royal violet, and magenta cosmic glow", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.03, 0.16), horizon=(0.45, 0.12, 0.14), ground=(0.08, 0.03, 0.02), strength=0.85, stars=1.0)
    k.sun(azimuth=-45, elevation=32, color=(1.0, 0.85, 0.45), strength=4.0)

    k.ground(260, c1=(0.14, 0.06, 0.04), c2=(0.26, 0.12, 0.06), scale=1.2)

    # Tiny sunlit golden chariot + kneeling Arjuna in foreground
    gold_ch = k.mat("chariot_gold", (0.95, 0.72, 0.18), rough=0.25, metal=0.92)
    chariot = k.kit("krk_arjuna_chariot", (-1.8, -2.5, 0.0), 25, scale=0.85, m=gold_ch)
    k.tag(chariot, "chariot")
    ar = k.hero("arjuna", (0.35, -3.2, 0.0), 170, "kneel", tag_name="arjuna")
    A.slim(ar, 1)

    # Colossal multi-armed emissive Vishvarupa cosmic giant (rising from y=22, z=0..28)
    vx, vy = 0.0, 24.0
    body_m = k.mat("vishva_cyan", (0.08, 0.45, 0.72), rough=0.35, metal=0.4, emit=(0.15, 0.82, 1.0), emit_strength=2.2)
    crown_m = k.mat("vishva_gold", (1.0, 0.76, 0.20), rough=0.25, metal=0.9, emit=(1.0, 0.78, 0.25), emit_strength=3.0)
    arm_mag = k.mat("vishva_mag", (0.72, 0.12, 0.65), rough=0.35, emit=(0.98, 0.22, 0.85), emit_strength=3.2)

    v_parts = [
        k.cyl("v_waist", 2.8, 7.0, (vx, vy, 0.0), body_m, seg=18, r2=2.2),
        k.sphere("v_chest", 3.6, (vx, vy, 10.5), body_m, seg=20, scale=(1.35, 0.75, 1.25)),
        k.sphere("v_head_c", 1.8, (vx, vy - 0.3, 16.5), crown_m, seg=16, scale=(0.9, 0.9, 1.1)),
        k.cyl("v_crown_c", 1.5, 4.5, (vx, vy - 0.3, 17.8), crown_m, seg=14, r2=0.4),
    ]
    # Flanking divine heads & multi-armed fan radiating outward
    for sx in (-1, 1):
        v_parts.append(k.sphere(f"v_head{sx}", 1.3, (vx + sx * 2.2, vy + 0.2, 15.8), body_m, seg=14))
        v_parts.append(k.cyl(f"v_crown{sx}", 1.0, 3.2, (vx + sx * 2.2, vy + 0.2, 16.8), crown_m, seg=12, r2=0.3))
        for ai in range(4):
            ang = 25 + ai * 26
            rad = math.radians(ang)
            ax = vx + sx * (3.2 + math.sin(rad) * 5.5)
            az = 11.0 + math.cos(rad) * 5.2
            m = crown_m if ai % 2 == 0 else arm_mag
            arm = k.cyl(f"v_arm{sx}_{ai}", 0.55, 7.2, (vx + sx * 2.8, vy, 11.2), m, seg=10, r2=0.38,
                        rot=(0, sx * ang, 0))
            v_parts.append(arm)
            v_parts.append(k.sphere(f"v_hand{sx}_{ai}", 0.75, (ax, vy, az), crown_m, seg=10))
    vishva = k.join(v_parts, "vishvarupa")
    k.tag(vishva, "vishvarupa")

    # Neon-cyan & magenta cosmic halo rings + nebula motes
    for rad, col in ((8.5, (0.18, 0.95, 1.0)), (12.0, (0.98, 0.18, 0.82))):
        rg = k.torus(f"v_halo_{rad}", rad, 0.18, (vx, vy + 1.5, 14.5), k.emission(f"vh_{rad}", col, 12.0),
                     rot=(90, 0, 0), seg=96, minor=8)
        rg.visible_shadow = False
        k.tag(rg, "cosmic_aura")
    k.tag(k.halo((vx, vy + 2.0, 15.5), 7.5, (0.25, 0.88, 1.0), 10.0, face_to=(-1.0, -9.5, 1.2), rings=1, rays=16, name="v_rays"), "cosmic_aura")
    k.tag(k.motes((vx, vy - 2.0, 13.0), (14.0, 6.0, 10.0), 120, (0.06, 0.18), (0.95, 0.25, 0.88), 10.0, seed=11, name="nebula_motes"), "cosmic_aura")

    # Fiery amber-crimson battle haze along horizon
    haze_m = k.emission("battle_amber", (0.95, 0.26, 0.06), 2.5)
    k.tag(A.blobs(k, "haze_l", (-12.0, 18.0, 1.5), (6.0, 4.0, 1.5), 8, (2.0, 3.8), haze_m, seed=1), "battle_haze")
    k.tag(A.blobs(k, "haze_r", (12.0, 18.0, 1.5), (6.0, 4.0, 1.5), 8, (2.0, 3.8), haze_m, seed=2), "battle_haze")

    k.light("AREA", (-4.0, -6.0, 5.0), (1.0, 0.86, 0.50), 1200, 4.0, target=(-0.5, -2.5, 0.8))
    k.camera((-1.0, -9.5, 1.2), (0.0, 22.0, 12.0), lens=22)
    k.post(mist=(22, 85, (0.35, 0.10, 0.22), 0.35), bloom=0.70, bloom_threshold=0.9, posterize=9, ink=0.75, contrast=10,
           saturation=1.18, vignette=0.25)
