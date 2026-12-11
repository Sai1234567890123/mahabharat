"""CON-0008 Night War-Yajna Torch Line (Kurukshetra). Reel REF-0003 is a painting time-lapse (rotated canvas):
TARGET_CELL shows the finished painting, a dark torch line down one edge, a huge dark mass centre-frame and a golden
aura in umber smoke. Rebuilt as a lateral view along a row of mashal-bearing priests/warriors framing a towering
banner shrine backlit through amber yajna mist."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Night War-Yajna Torch Line"
TARGET_CELL = (4, 8)
CHECKLIST = [
    dict(item="Foreground row of priests/warriors with raised hands", src="description / animation", tags=["priests"], min=0.06,
         where="left"),
    dict(item="Flaming mashal torches held along the row", src="assets", tags=["torches"], min=0.002),
    dict(item="Towering war-banner shrine centre-frame", src="description", tags=["shrine"], min=0.06),
    dict(item="Pandava (ape) banner flying above the shrine", src="assets", tags=["banner"], min=0.004),
    dict(item="Low lateral dolly framing along the torch row", src="camera", cam=dict(z_max=2.0, lens_max=30)),
    dict(item="Dual warm torch fill vs amber dawn mist, shrine backlit", src="lighting", visual=True),
    dict(item="Hazy incense/battlefield dust with luminous awe, sepia-umber-gold palette", src="vfx / palette", visual=True),
    dict(item="Painterly digital concept-art finish", src="style", visual=True),
]
VISUAL = {5: "partial: shrine is backlit by an amber sun glow and torches give warm pools, but the glow sits high-right as haze,"
                " not the cell's tight golden aura; frame reads dusk-sepia rather than night",
          6: "partial: amber haze, motes and god-ray shafts give the sepia-umber-gold mood; no crimson accents beyond the banner",
          7: "partial: kuwahara softening only; foreground priests sit low/cropped (auto 0.033) so the dark torch column of"
             " the cell (4,8) is missing; vs_target_cell 21.6 < old 38.3 (the reel is a rotated painting-app canvas)"}


def build(k):
    import random
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="painterly", exposure=-0.3)
    cam = Vector((-0.6, -7.0, 1.5))
    # sky: umber smoke, glowing amber behind the shrine
    sdir = Vector((0.5, 1.0, 0.22)).normalized()
    k.world_sky(zenith=(0.06, 0.035, 0.02), horizon=(0.55, 0.32, 0.12), ground=(0.08, 0.05, 0.03), strength=0.5,
                sun_dir=sdir, sun_color=(1.0, 0.7, 0.3), sun_glow=6.0, glow_size=0.14)
    k.sun(azimuth=175, elevation=16, color=(1.0, 0.66, 0.3), strength=2.0)
    k.ground(c1=(0.12, 0.08, 0.05), c2=(0.22, 0.14, 0.08), scale=0.7)
    # shrine: stepped plinth + dark shikhara + tall banner pole
    dark = k.mat_noise("shrine_stone", (0.05, 0.035, 0.025), (0.12, 0.08, 0.05), scale=2, rough=0.8, bump=0.3)
    P = [k.box("plinth1", (12, 12, 1.5), (3.5, 24, 0.75), dark), k.box("plinth2", (9, 9, 1.5), (3.5, 24, 2.25), dark)]
    sp = k.spire((3.5, 24, 3.0), h=15, r=3.6, m=dark, tiers=9, name="shrine_spire")
    for o in (sp if isinstance(sp, list) else [sp]):
        k.tag(o, "shrine")
    for o in P:
        k.tag(o, "shrine")
    import bpy
    pole = k.cyl("banner_pole", 0.16, 12, (3.5, 24, 15), dark, seg=10)
    k.tag(pole, "shrine")
    ban = k.kit("krk_ape_banner", (3.5, 24, 22.5), face=0)
    A.fit_height(ban, 6.5)
    k.tag(ban, "banner")
    cloth = k.ribbon("banner_cloth", [(3.6, 24, 25.8), (6.0, 24.5, 25.3), (8.5, 24.2, 25.9), (10.5, 24.6, 25.4)],
                     [2.4, 2.1, 1.7, 0.6], k.mat("crimson_cloth", (0.45, 0.04, 0.02), 0.7), up=(0, 1, 0))
    k.tag(cloth, "banner")
    # backlight aura behind the shrine
    k.light_rays((14.0, 40, 12), (-2, -6, 0), n=9, length=50, spread=14, width=(0.6, 2.5), color=(1, 0.7, 0.35), strength=0.4,
                 seed=3, name="shaft")
    # foreground torch line: priests and warriors receding along x = -2.6, hands raised, mashals lit
    sil = k.silhouette_mat("priest_sil", (0.035, 0.022, 0.015))
    rnd = random.Random(8)
    for i in range(11):
        y = -5.0 + i * 2.6 + rnd.uniform(-0.3, 0.3)
        x = -1.7 - rnd.uniform(0, 0.4) - 0.05 * i
        f = A.raised_hands_figure(k, (x, y, 0), sil, face=-90 + rnd.uniform(-20, 20), h=rnd.uniform(1.7, 1.85), seed=i,
                                  name=f"priest{i}")
        k.tag(f, "priests")
        if i % 2 == 0 and i > 0:   # i == 0 is too near the lens: its flame blew out the top-left
            for o in A.mashal(k, (x + 0.35, y - 0.1, 0.9), h=1.6, lean=(0, 8), light=40, strength=8, name=f"mashal{i}"):
                if o.type != "LIGHT":
                    k.tag(o, "torches")
    # second, farther row on the right side of the path (warm fill)
    for i in range(6):
        y = 6 + i * 3.2
        x = 5.0 + rnd.uniform(0, 0.8)
        f = A.raised_hands_figure(k, (x, y, 0), sil, face=90, h=1.8, seed=20 + i, name=f"warrior{i}")
        k.tag(f, "priests")
        for o in A.mashal(k, (x - 0.3, y, 0.9), h=1.6, lean=(0, -8), light=30, strength=8, name=f"mashal_r{i}"):
            if o.type != "LIGHT":
                k.tag(o, "torches")
    # incense / battlefield dust haze
    dust = k.dust_kick((1.5, 16, 1.5), (10, 14, 1.5), n=26, color=(0.7, 0.45, 0.22), density=0.35, seed=4)
    for o in dust:
        k.tag(o, "mist")
    k.tag(k.motes((0, 8, 3), (6, 10, 3), n=220, r=(0.01, 0.03), color=(1, 0.7, 0.3), strength=10, seed=5), "mist")
    k.camera(tuple(cam), (2.6, 24, 12.0), lens=26, roll=-2)
    k.post(mist=(6, 45, (0.55, 0.35, 0.15), 0.6), bloom=0.7, bloom_threshold=0.8, kuwahara=5, vignette=0.45,
           tint=(1.0, 0.72, 0.42, 0.25), saturation=1.0, contrast=8)
