"""REF-0270 Karna title card: Karna stands centre-frame, warm sepia-gold and rim-lit, arms flung out with glowing palms,
in front of a desaturated grey battle tableau (spear ranks, smoke swirls, a chariot) (middle beats 034-066). The reel
is a landscape edit letterboxed in 9:16, so the frame is a band between black mattes (two black cards in front of the
lens). No caption text. TARGET_CELL (2, 4)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna Title Card: Glowing Palms before the Grey Battle"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warm-lit Karna centred, arms outstretched", src="middle_beats", tags=["karna"], min=0.01),
    dict(item="Golden spark / energy flare at the hands", src="vfx_elements", tags=["palm_glow"], min=0.0008),
    dict(item="Desaturated monochrome battle backdrop (warriors, spears)", src="middle_beats / palette", tags=["army", "spears"], min=0.02),
    dict(item="Smoke / cloud swirls behind", src="vfx_elements", tags=["smoke"], min=0.03),
    dict(item="Eye-level frontal heroic framing", src="camera_angle", cam=dict(pitch_min=-8, pitch_max=8)),
    dict(item="Rim backlight + warm palm glow vs charcoal greyscale; letterboxed like the reel", src="lighting / palette", visual=True),
]
VISUAL = {
    5: 'partial: letterbox, charcoal battle backdrop and warm glowing palm orbs read; rim backlight is weak (figure front-lit) and the sky band has a red-orange tint, not greyscale',
}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    cam = Vector((0, -3.3, 1.5))
    k.world_sky(zenith=(0.3, 0.3, 0.3), horizon=(0.6, 0.6, 0.6), ground=(0.2, 0.2, 0.2), strength=1.3)
    k.ground(c1=(0.12, 0.12, 0.12), c2=(0.22, 0.22, 0.22), scale=0.5)
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="stand")
    _s5.repose(h, lambda hh, mv: _s5.arms_wide(hh, mv, lift=-0.35, fwd=-0.45))
    k.tag(h.rig, "karna")
    gm = k.glow_falloff("palm_glow_m", (1.0, 0.75, 0.3), 1.6, 1.0)
    G = [k.sphere("palmL", 0.11, (0.72, -0.35, 1.05), gm, seg=16), k.sphere("palmR", 0.11, (-0.72, -0.35, 1.05), gm, seg=16),
         k.motes((0, -0.35, 1.1), (0.9, 0.2, 0.25), n=60, r=(0.006, 0.014), color=(1.0, 0.7, 0.25), strength=25, seed=2, name="palm_sparks")]
    _s5.tag_all(k, G, "palm_glow")
    grey = k.mat("grey_army", (0.2, 0.2, 0.2), 0.8)
    k.soldier_line(-6, 6, 8, 12, kind="krk_kaurava_soldier", m=grey, seed=4, face=0, tag_name="army")
    k.tag(k.kit("krk_rank_chariot", (5, 22, 0), face=-30, m=grey), "army")
    k.tag(_s5.spear_row(k, -6, 6, 9, 30, h=(3.5, 5), m=grey, seed=2), "spears")
    k.tag(_s5.spear_row(k, -4.5, 4.5, 6, 22, h=(3.2, 4.5), m=grey, seed=5, name="spears_near"), "spears")
    sm = k.mat_noise("smoke_grey", (0.3, 0.3, 0.3), (0.7, 0.7, 0.7), scale=2, rough=1.0, bump=0.0)
    rnd = random.Random(6)
    S = [k.sphere(f"smoke{i}", rnd.uniform(2.5, 5), (rnd.uniform(-8, 8), rnd.uniform(12, 18), rnd.uniform(2, 6)), sm, seg=12,
                  scale=(1.6, 1, 0.8)) for i in range(12)]
    _s5.tag_all(k, S, "smoke")
    k.light("AREA", (0, 2.0, 3), color=(1.0, 0.85, 0.6), energy=500, size=2, target=(0, 0, 1.4))
    k.light("AREA", (1.2, -2.5, 2.0), color=(1.0, 0.75, 0.45), energy=300, size=2, target=(0, 0, 1.5))
    camo = k.camera(tuple(cam), (0, 0, 1.4), lens=22)
    _s5.letterbox(k, camo, band=0.3)
    k.post(bloom=0.7, bloom_threshold=0.9, posterize=10, ink=0.7, vignette=0.3, saturation=0.55, contrast=12)
