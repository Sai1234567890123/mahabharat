"""REF-0285 Surya-putra: Karna's bowed silhouette stands before a monumental sun disc (white-hot core with a cold
cyan bloom, ringed by burning orange haze), embers drifting across the battlefield behind him (start beats: hunched
silhouette before the giant sun). The reel is letterboxed in 9:16 (black bars above and below a central band), so the
frame is a band between black mattes (two black cards in front of the lens). TARGET_CELL (0, 8)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna, Son of the Sun, Bowed before Surya's Disc"
TARGET_CELL = (0, 8)
CHECKLIST = [
    dict(item="Karna's bowed silhouette, centred", src="start_beats / camera_angle", tags=["karna"], min=0.01),
    dict(item="Giant glowing sun disc behind him", src="vfx_elements", tags=["sun"], min=0.03),
    dict(item="Dense battlefield embers", src="vfx_elements", tags=["embers"], min=0.0008),
    dict(item="Fiery orange haze / cloud turbulence", src="vfx_elements / palette", tags=["haze"], min=0.05),
    dict(item="Distant battle silhouettes", src="middle_beats", tags=["army"], min=0.005),
    dict(item="Centred solar silhouette framing", src="camera_angle", cam=dict(pitch_min=-6, pitch_max=10)),
    dict(item="Monumental amber backlight, charcoal silhouette, cyan-teal accent in the core; letterboxed", src="lighting / palette", visual=True),
]
VISUAL = {6: "pass: letterboxed band with a huge amber sun disc behind Karna's dark bowed silhouette, army silhouettes and dense embers; the cyan-teal accent is weak (sun core reads white-gold)"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    cam = Vector((0, -6.0, 1.3))
    k.world_sky(zenith=(0.08, 0.02, 0.0), horizon=(0.8, 0.25, 0.05), ground=(0.15, 0.04, 0.01), strength=0.9)
    k.ground(c1=(0.06, 0.02, 0.01), c2=(0.12, 0.05, 0.02), scale=0.5)
    sil = k.silhouette_mat()
    h = k.hero("karna", (0.3, 0, 0), face=-30, pose_name="stand", silhouette=sil)
    _s5.repose(h, lambda hh, mv: (hh.turn("head", "X", 25), hh.turn("chest", "X", 15, keep=True)))
    k.tag(h.rig, "karna")
    sun_c = Vector((-0.2, 40, 4.0))
    d, g = _s5.sun_disc(k, sun_c, 3.0, cam, color=(0.85, 1.0, 1.0), strength=30, glow=2.2)
    ring = k.sphere("sun_ring", 3.0 * 3.2, sun_c + Vector((0, 3, 0)), k.glow_falloff("sun_ring_m", (1.0, 0.4, 0.08), 3.0, 1.0), seg=32)
    ring.visible_shadow = False
    _s5.tag_all(k, [d, g, ring], "sun")
    rnd = random.Random(4)
    Hz = [k.sphere(f"haze{i}", 1.0, (rnd.uniform(-10, 10), 20 + i * 5, rnd.uniform(0, 5)),
                   k.glow_falloff(f"haze_m{i}", (1.0, 0.35, 0.06), 0.8, 1.2), seg=20, scale=(9, 3, 3)) for i in range(5)]
    for o in Hz:
        o.visible_shadow = False
    _s5.tag_all(k, Hz, "haze")
    k.soldier_line(-9, 9, 16, 16, kind="krk_kaurava_soldier", m=sil, seed=2, face=180, tag_name="army")
    k.tag(k.motes((0, 4, 1.8), (5, 5, 1.6), n=300, r=(0.01, 0.03), color=(1.0, 0.5, 0.1), strength=25, seed=6, name="embers"), "embers")
    camo = k.camera(tuple(cam), (0, 0, 1.3), lens=22)
    _s5.letterbox(k, camo, band=0.38)
    k.post(bloom=0.9, bloom_threshold=0.8, vignette=0.4, saturation=1.2, contrast=12)
