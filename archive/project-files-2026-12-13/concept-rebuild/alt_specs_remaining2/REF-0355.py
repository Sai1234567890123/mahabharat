"""REF-0355 Ashwatthama's night raid, firelit camp: a pitch-black teal night over the sleeping Pandava camp, a row of
blazing bonfires and braziers across the middle ground throwing warm chiaroscuro light on tents and dark warrior
silhouettes, a hooded raider (primitive silhouette) with a lit torch in the foreground (end beats: dark firelit camp
silhouettes, thrown-torch arc). TARGET_CELL (9, 2)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Ashwatthama Enters the Firelit Pandava Camp"
TARGET_CELL = (9, 2)
CHECKLIST = [
    dict(item="Row of blazing bonfires / braziers", src="end_beats / vfx", tags=["fires"], min=0.02),
    dict(item="Dark warrior silhouettes around the fires", src="end_beats", tags=["warriors"], min=0.03),
    dict(item="War tents of the camp", src="mahabharata_application", tags=["tents"], min=0.03),
    dict(item="Hooded raider with a torch in the foreground", src="mahabharata_application / end_beats", tags=["raider"], min=0.02),
    dict(item="Glowing ember trails", src="vfx_elements", tags=["embers"], min=0.0008),
    dict(item="Low-angle firelit hero framing", src="camera_angle", cam=dict(z_max=1.8, pitch_min=-6)),
    dict(item="Warm orange firelight against deep black-teal night; chiaroscuro", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    cam = Vector((0.8, -7, 1.2))
    k.world_sky(zenith=(0.0, 0.005, 0.008), horizon=(0.01, 0.02, 0.025), strength=0.4)
    k.ground(c1=(0.03, 0.02, 0.015), c2=(0.07, 0.045, 0.03), scale=0.6)
    sil = k.silhouette_mat()
    rnd = random.Random(4)
    fire = k.glow_falloff("fire_m", (1.0, 0.45, 0.08), 10, 1.2)
    hot = k.emission("fire_core", (1.0, 0.75, 0.35), 20)
    FI = []
    for i in range(7):
        x = -9 + i * 3 + rnd.uniform(-0.6, 0.6)
        y = 8 + rnd.uniform(-1.5, 1.5)
        FI.append(k.sphere(f"fire{i}", 1.0, (x, y, 0.9), fire, seg=16, scale=(0.9, 0.9, 1.5)))
        FI.append(k.sphere(f"firecore{i}", 0.35, (x, y, 0.45), hot, seg=12, scale=(1.2, 1.2, 1.2)))
        k.light("POINT", (x, y - 0.5, 1.2), color=(1.0, 0.5, 0.15), energy=900, size=0.8)
    for o in FI:
        o.visible_shadow = False
    _s5.tag_all(k, FI, "fires")
    W = k.soldier_line(-7, 7, 5.0, 16, kind="krk_pandava_archer", m=sil, seed=2, face=180, tag_name="warriors")
    T = [k.kit("krk_war_tent", (-6, 13, 0), face=10), k.kit("krk_war_tent", (5, 14, 0), face=-15), k.kit("krk_war_tent", (0, 17, 0), face=0)]
    _s5.tag_all(k, T, "tents")
    r = _s5.figure(k, (1.5, -2.2, 0), sil, h=1.85, cloak=True, arms_up=0.3, name="raider")
    torch_m = k.emission("torch_m", (1.0, 0.55, 0.15), 25)
    R = [r, k.cyl("torch", 0.03, 0.7, (1.85, -2.2, 1.3), sil, seg=6), k.sphere("torch_flame", 0.12, (1.85, -2.2, 2.05), torch_m, seg=10,
                                                                         scale=(1, 1, 1.8))]
    _s5.tag_all(k, R, "raider")
    k.light("POINT", (1.85, -2.4, 2.1), color=(1.0, 0.55, 0.2), energy=60, size=0.2)
    k.tag(_s5.streaks(k, (0, 7, 2.5), (9, 2, 2), 150, hot, length=(0.1, 0.3), w=0.01, seed=3, name="embers"), "embers")
    k.camera(tuple(cam), (0, 6, 1.4), lens=28)
    k.post(bloom=0.8, bloom_threshold=0.8, vignette=0.45, saturation=1.1, contrast=14)
