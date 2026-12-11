"""REF-0103 Vanavas chapter card: three stacked 2.5D cutout diorama bands (9:16). Reel beat matched: locked-off eye-level
multi-band split showing a golden pine clearing, a crimson campfire night camp of the exiled Pandavas, and a blue-grey
rainstorm in the pines, flat layered pine silhouettes with depth, diagonal white rain, small floating title cards."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vanavas Three-Band Forest Diorama"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Stacked panel backdrops: golden haze, crimson night, storm grey", src="start_beats / lighting", tags=["sky"], min=0.25),
    dict(item="Flat layered pine-tree cutout silhouettes at several depths", src="art_style / blender_tasks", tags=["pines"], min=0.15),
    dict(item="Red-lit campfire with flickering flames (night camp band)", src="start_beats / vfx_elements", tags=["fire"], min=0.002),
    dict(item="Diagonal white rain streaks (storm band)", src="vfx_elements", tags=["rain"], min=0.004),
    dict(item="Floating rectangular card overlays", src="start_beats / vfx_elements", tags=["cards"], min=0.004),
    dict(item="Eye-level locked-off diorama framing", src="camera_angle", cam=dict(pitch_max=6, pitch_min=-6)),
    dict(item="Olive-gold forest, stormy blue-grey, deep crimson/orange campfire night", src="palette", visual=True),
    dict(item="Moody contrasting wilderness biomes, storybook 2.5D depth", src="atmosphere", visual=True),
]
VISUAL = {6: "pass: olive-gold pine clearing, deep crimson night with an orange campfire, blue-grey storm band with white diagonal rain", 7: "pass: three flat layered cutout biomes stacked as a locked-off storybook diorama with small title cards; the lakeside/mountain band of the reel is not included"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(8)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), ground=(0, 0, 0), strength=0.0)
    W = 16.0
    bands = [  # center z, sky colour, pine colours (back -> front), ground colour
        (14.6, (1.0, 0.75, 0.35), [(0.55, 0.5, 0.22), (0.35, 0.33, 0.12), (0.16, 0.16, 0.06)], (0.3, 0.26, 0.1)),
        (7.3, (0.55, 0.05, 0.04), [(0.25, 0.02, 0.03), (0.12, 0.01, 0.015), (0.03, 0.0, 0.0)], (0.06, 0.0, 0.0)),
        (0.0, (0.42, 0.5, 0.58), [(0.28, 0.36, 0.44), (0.16, 0.22, 0.3), (0.07, 0.1, 0.14)], (0.1, 0.13, 0.16)),
    ]
    H = 6.9
    for bi, (zc, sky, pines, gcol) in enumerate(bands):
        z0 = zc - H / 2
        k.tag(k.plane(f"sky{bi}", W, H, (0, 8, zc), k.emission(f"sky{bi}_m", sky, 1.0), rot=(90, 0, 0)), "sky")
        k.tag(k.box(f"ground{bi}", (W, 8, 0.6), (0, 4, z0 + 0.3), k.emission(f"ground{bi}_m", gcol, 1.0)), "pines")
        for li, col in enumerate(pines):
            m = k.emission(f"pine{bi}{li}_m", col, 1.0)
            y = 6 - li * 2.2
            P = []
            for t in range(9 + li * 2):
                x = -W / 2 + rnd.uniform(0, W)
                hh = rnd.uniform(2.2, 4.2) * (0.75 + 0.2 * li)
                c = k.cyl(f"pine{bi}{li}{t}", hh * 0.24, hh, (x, y, z0 + 0.5), m, seg=3, r2=0.0, smooth=False)
                c.scale = (1, 0.04, 1)
                P.append(c)
            k.tag(k.join(P, f"pines{bi}{li}"), "pines")
        if bi == 1:   # campfire night camp: fire, glow, two tent cards
            fire = [k.cyl(f"flame{i}", 0.45 - 0.1 * i, 1.5 - 0.3 * i, (0.6 + 0.12 * i, 1.0 - 0.05 * i, z0 + 0.6),
                          k.emission(f"flame{i}_m", ((1.0, 0.95, 0.6), (1.0, 0.55, 0.1), (1.0, 0.25, 0.05))[i], 20 - 5 * i), seg=5, r2=0.0)
                    for i in range(3)]
            k.tag(k.join(fire, "campfire"), "fire")
            k.tag(k.sphere("fireglow", 0.8, (0.6, 1.6, z0 + 1.0), k.glow_falloff("fireglow_m", (1.0, 0.35, 0.08), 4, 2.0), seg=16), "fire")
            k.tag(A.embers((0.6, 1.0, z0 + 2.2), (1.2, 0.2, 1.4), n=40, color=(1.0, 0.5, 0.1), strength=20, seed=1, name="sparks"), "fire")
            tm = k.emission("tent_m", (0.05, 0.0, 0.0), 1.0)
            for x in (-3.2, 3.4):
                t = k.cyl(f"tent{x}", 1.1, 1.3, (x, 2.0, z0 + 0.6), tm, seg=3, r2=0.0, smooth=False); t.scale = (1, 0.05, 1)
                k.tag(t, "pines")
        if bi == 2:   # diagonal rain streaks
            rm = k.emission("rain_m", (0.9, 0.95, 1.0), 2.5)
            R = []
            for i in range(260):
                p = Vector((rnd.uniform(-W / 2, W / 2), rnd.uniform(-1.0, 0.5), rnd.uniform(z0 + 0.4, z0 + H)))
                L = rnd.uniform(0.4, 0.9)
                R.append(k.ribbon(f"rain{i}", [p, p + Vector((-0.35 * L, 0, -L))], [0.03, 0.03], rm, up=(0, 1, 0)))
            ro = k.join(R, "rain"); ro.visible_shadow = False
            k.tag(ro, "rain")
    # black dividers between the bands and small floating title cards
    dm = k.emission("divider_m", (0, 0, 0), 0.0)
    for zz in (3.65, 10.95):
        k.box(f"divider{zz}", (W + 2, 0.2, 0.35), (0, -2, zz), dm)
    cm = k.emission("card_m", (0.95, 0.92, 0.85), 1.2)
    for i, (x, zz) in enumerate(((-3.6, 16.8), (3.2, 9.2), (-3.0, 1.9))):
        k.tag(k.plane(f"card{i}", 2.2, 0.6, (x, -1.5, zz), cm, rot=(90, 0, 0)), "cards")
        k.box(f"cardtext{i}", (1.5, 0.02, 0.08), (x - 0.1, -1.52, zz), k.emission(f"cardtext{i}_m", (0.15, 0.1, 0.08), 1.0))
    k.camera((0, -60, 7.3), (0, 0, 7.3), lens=100)
    k.post(posterize=10, ink=0.6, saturation=1.1, contrast=6, vignette=0.15)
