"""CON-0008 Night War-Yajna Torch Line (EP Kurukshetra, Pandava camp): priests and warriors with flaming mashals in
the foreground frame a towering Pandava war-banner shrine through thick amber campfire mist. 2D anime / cel look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Night War-Yajna Torch Line"
CHECKLIST = [
    dict(item="Foreground priests and warriors framing the shot", src="description", tags=["bearers"], min=0.04, where="foreground"),
    dict(item="Flaming mashal torches held up in the row", src="description / assets", tags=["torches"], min=0.004),
    dict(item="Towering war-banner shrine beyond the torch row", src="description", tags=["shrine"], min=0.05),
    dict(item="Pandava (ape) war banner crowning the shrine", src="assets", tags=["banner"], min=0.008, where="upper_half"),
    dict(item="Thick campfire mist / incense haze between row and shrine", src="description / vfx", tags=["mist"], min=0.08),
    dict(item="Eye-level lateral dolly along the torch row (35 mm)", src="camera", cam=dict(lens_min=28, lens_max=40, z_max=2.2)),
    dict(item="Dual warm torch fill against amber dawn mist", src="lighting", visual=True),
    dict(item="Reverent stillness, mortal-vs-divine scale, sepia-umber anime look", src="story / style / palette", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: warm torch flames and fire-pit glow against amber mist read; overall frame brighter/more orange than a night yajna, mist banks blotchy in the sky", 7: "partial: shrine + ape banner tower over small torch bearers (scale gap reads), sepia-umber cel look; nearest bearers cropped at frame bottom, near embers read as big white streaks"}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.025, 0.04), horizon=(0.7, 0.36, 0.12), ground=(0.08, 0.05, 0.03), strength=0.45,
                sun_dir=Vector((0.15, 1.0, 0.05)).normalized(), sun_color=(1.0, 0.6, 0.25), sun_glow=3.0, glow_size=0.06,
                stars=0.4)
    k.sun(azimuth=185, elevation=7, color=(1.0, 0.6, 0.28), strength=1.2)        # amber dawn backlight
    k.ground(c1=(0.05, 0.035, 0.02), c2=(0.1, 0.065, 0.04), scale=0.5)
    # shrine: stepped sandstone vedi + shikhara + giant Pandava banner pole
    stone = k.mat_noise("shrine_stone", (0.32, 0.2, 0.12), (0.5, 0.33, 0.2), scale=3, rough=0.85)
    S = []
    for i, (w, hh) in enumerate(((16, 1.2), (12, 1.2), (8.5, 1.2))):
        S.append(k.box(f"vedi{i}", (w, w, hh), (0, 23, hh / 2 + i * 1.2), stone))
    S.append(k.spire((0, 24, 3.6), h=14, r=3.4, m=stone))
    for x in (-5.5, 5.5):
        S.append(k.pillar((x, 18, 0), h=9, r=0.45, m=stone, name=f"shrine_pillar{x}"))
    for o in S:
        k.tag(o, "shrine")
    ban = k.kit("krk_ape_banner", (3.6, 20.5, 3.6), face=0, scale=1.4)
    k.tag(ban, "banner")
    k.light("AREA", (0, 8, 7), color=(1.0, 0.5, 0.2), energy=1.6e4, size=10, target=(0, 23, 8))   # fire glow on shrine
    # sacrificial fire pit in front of the shrine
    fire = a1.embers(k, (0, 15, 1.2), (2.5, 1.2, 1.5), n=90, color=(1.0, 0.5, 0.12), strength=18, seed=2, name="pit_embers",
                     length=(0.3, 0.9), width=(0.05, 0.12))
    k.light("POINT", (0, 15, 1.5), color=(1.0, 0.5, 0.15), energy=4000, size=1.5)
    # mist: stacked warm glowing cards in depth
    for i, (y, z, a, sx, sz) in enumerate([(5, 0.4, 0.35, 16, 1.6), (11, 1.0, 0.5, 22, 2.6), (17, 1.0, 0.5, 26, 2.4),
                                           (27, 1.5, 0.5, 34, 2.6), (9, 0.2, 0.3, 10, 1.2)]):
        f = k.sphere(f"mistbank{i}", 1.0, ((i - 2) * 2.5, y, z), k.glow_falloff(f"mist_m{i}", (0.95, 0.55, 0.22), a, 2.2), seg=32,
                     scale=(sx, 2.5, sz))
        f.visible_shadow = False
        k.tag(f, "mist")
    # torch row: bearers along X in the foreground (camera dollies along this row), facing the shrine
    dark = k.mat("bearer_m", (0.05, 0.03, 0.02), 0.8)
    pole_m = k.mat("pole_m", (0.12, 0.07, 0.03), 0.8)
    flame_m = k.emission("flame_m", (1.0, 0.55, 0.15), 22)
    rnd = random.Random(7)
    spots = [(-2.3, -5.0), (-3.6, -1.6), (-2.0, 2.6), (2.3, 2.4), (3.8, -1.4), (2.4, -4.8), (-6.5, 4.0), (6.3, 4.2),
             (-1.2, 7.0), (1.4, 7.4), (-8.0, 9.0), (8.2, 9.5)]
    for i, (x, y) in enumerate(spots):
        hand = "R" if x < 0 else "L"
        b, hp = a1.torch_bearer(k, (x, y, 0), dark, face=180 + rnd.uniform(-12, 12), h=rnd.uniform(1.7, 1.85), seed=i,
                                name=f"bearer{i}", hand=hand, robe=(i % 3 == 0))
        k.tag(b, "bearers")
        pole, flame = a1.mashal(k, tuple(hp + Vector((0, 0, 0.55))), pole_m, flame_m, h=1.2, lean=(0.05 if x < 0 else -0.05, 0.1, 0),
                                name=f"mashal{i}", light=(i < 6), energy=90)
        k.tag(pole, "bearers")
        k.tag(flame, "torches")
    for i, e in enumerate([(-2.3, -5.0), (2.4, -4.8), (-3.6, -1.6)]):
        k.tag(a1.embers(k, (e[0], e[1], 2.7), (0.4, 0.4, 0.8), n=18, seed=10 + i, name=f"tembers{i}", strength=16), "torches")
    k.camera((-0.4, -9.0, 1.5), (0.2, 22.0, 7.4), lens=28)
    k.post(mist=(10, 40, (0.6, 0.34, 0.14), 0.45), bloom=0.8, bloom_threshold=0.8, posterize=9, ink=0.9, vignette=0.35,
           saturation=1.1)
