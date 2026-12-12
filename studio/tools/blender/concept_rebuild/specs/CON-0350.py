"""CON-0350 Trailer color-script tableau (Wakfu/Ankama clean cel-shaded 2D anime): sunlit golden Hastinapura palace
architecture on the left contrasting with dark Lakshagriha volcanic lava fissures on the right, while a hero
charged with golden flame aura confronts glowing cyan magic floor ripples and magenta lightning bolts."""
import math
import random

TITLE = "Trailer color-script: golden palace, volcanic rifts & cyan-magenta magic clash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero with golden flame aura confronting the magical surge", src="description / vfx", tags=["hero"], min=0.03),
    dict(item="Sunlit golden Hastinapura palace towers and colonnade on the left", src="lighting / palette", tags=["palace"], min=0.15, where="left"),
    dict(item="Dark volcanic obsidian rock and glowing crimson-orange lava fissures on the right", src="description / palette", tags=["lava_rifts"], min=0.15, where="right"),
    dict(item="Cyan magic floor ripples and crackling magenta lightning bolts", src="vfx / palette", tags=["magic_vfx"], min=0.04),
    dict(item="Dramatic eye-level establishing trailer framing", src="camera", cam=dict(z_min=1.2, z_max=2.6, pitch_min=-5, pitch_max=10)),
    dict(item="Sharp cel-shaded contrast between sunlit palace gold, blood-crimson lava, and cyan/magenta magic", src="lighting", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.04, 0.16), horizon=(0.55, 0.28, 0.22), ground=(0.05, 0.03, 0.04), strength=0.85)
    k.sun(azimuth=-55, elevation=32, color=(1.0, 0.84, 0.45), strength=4.0)

    gold_stone = k.mat_noise("pal_gold", (0.58, 0.40, 0.14), (0.82, 0.62, 0.24), scale=1.8, rough=0.65, bump=0.3)
    volc_rock = k.mat_noise("volc_obs", (0.04, 0.02, 0.03), (0.12, 0.04, 0.05), scale=2.2, rough=0.88, bump=0.5)
    lava_em = k.emission("lava_glow", (1.0, 0.24, 0.04), 10.0)

    # Left half: sunlit golden Hastinapura palace terrace & spires
    pal_floor = k.box("palace_terrace", (16.0, 32.0, 0.5), (-7.5, 10.0, -0.25), gold_stone)
    k.tag(pal_floor, "palace")
    for i in range(4):
        p = k.pillar((-4.2 - i * 1.4, 4.0 + i * 3.8, 0.0), h=6.5, r=0.45, m=gold_stone, name=f"pal_p{i}")
        k.tag(p, "palace")
    sp1 = k.spire((-7.5, 16.0, 0.0), h=14.0, r=3.2, m=gold_stone, tiers=7, name="pal_spire1")
    sp2 = k.spire((-3.5, 22.0, 0.0), h=11.0, r=2.5, m=gold_stone, tiers=6, name="pal_spire2")
    k.tag(sp1, "palace")
    k.tag(sp2, "palace")

    # Right half: dark Lakshagriha volcanic rock & glowing crimson-orange lava fissures
    lava_floor = k.box("volc_floor", (18.0, 32.0, 0.46), (8.5, 10.0, -0.27), volc_rock)
    k.tag(lava_floor, "lava_rifts")
    for fi in range(6):
        pts = [(1.2 + j * 1.8, 1.0 + fi * 3.2 + (j % 2) * 0.8, 0.02) for j in range(5)]
        fiss = k.ribbon(f"lava_rift{fi}", pts, [0.22, 0.38, 0.30, 0.42, 0.15], lava_em, up=(0, 0, 1))
        k.tag(fiss, "lava_rifts")
    crags = k.mountains((9.5, 20.0, -1.0), width=18.0, height=12.0, depth=6.0, m=volc_rock, seed=50, peaks=6, name="volc_crags")
    k.tag(crags, "lava_rifts")

    # Center hero with golden flame aura
    ka = k.hero("karna", (-0.6, 2.5, 0.0), -25, "arms_raised", tag_name="hero")
    A.slim(ka, 1)
    k.tag(k.halo((-0.6, 2.7, 1.3), 1.45, (1.0, 0.74, 0.18), 8.0, face_to=(-1.2, -7.8, 1.8), rings=1, rays=8, name="gold_aura"), "hero")

    # Cyan magic floor ripples + magenta lightning bolts + glowing celestial orb
    cyan_m = k.emission("cyan_magic", (0.18, 0.92, 1.0), 12.0)
    mag_m = k.emission("mag_bolt", (0.98, 0.16, 0.78), 14.0)
    for o in k.shock_rings((0.6, 3.8, 0.08), [1.4, 2.4, 3.5], color=(0.18, 0.92, 1.0), strength=10.0, thick=0.05):
        k.tag(o, "magic_vfx")
    orb = k.sphere("magic_orb", 0.55, (1.4, 4.8, 2.4), cyan_m, seg=18)
    k.tag(orb, "magic_vfx")
    for bi in range(4):
        b = A.bolt(k, (1.4, 4.8, 2.4), (3.8 - bi * 0.9, 6.0 + bi * 1.4, 7.5), 8, 0.45, mag_m, bi + 5, f"mag_b{bi}", w=0.10)
        k.tag(b, "magic_vfx")

    k.light("AREA", (-6.0, 0.0, 8.0), (1.0, 0.82, 0.42), 2600, 5.0, target=(-2.0, 4.0, 1.5))
    k.light("POINT", (4.5, 4.0, 1.8), (1.0, 0.25, 0.06), 1400, 1.2)
    k.light("POINT", (1.4, 4.5, 2.4), (0.35, 0.85, 1.0), 800, 0.8)

    k.camera((-1.2, -7.8, 1.8), (0.2, 8.0, 2.5), lens=28)
    k.post(mist=(14, 52, (0.25, 0.12, 0.22), 0.35), bloom=0.65, bloom_threshold=0.9, posterize=9, ink=0.85, contrast=10,
           saturation=1.18, vignette=0.2)
