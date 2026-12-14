"""CON-0225 High-angle terrain diorama overview: sculpted grassy hills, central jagged crag, cloud gobos & valley mist."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Rolling Hills, Monolith Crag & Valley Mist Diorama"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sculpted rolling grassy hills across wide terrain", src="description / style", tags=["hills"], min=0.35),
    dict(item="Central jagged slate-rock monolith crag rising from valley", src="style (art_style/camera)", tags=["crag"], min=0.05),
    dict(item="Low-lying valley mist layer and dappled cloud-shadow bands", src="description / style", tags=["mist_layer"], min=0.04),
    dict(item="High-angle wide terrain overlook framing", src="description / camera", cam=dict(lens_max=34, z_min=4.0, pitch_max=-8)),
    dict(item="Scattered sal trees and a worn path breaking the grass uniformity", src="story_purpose", tags=["trees"], min=0.01),
    dict(item="Low-angle directional sunlight dappled by overhead cloud gobos", src="lighting_plan / style", visual=True),
    dict(item="Rich dark emerald shadows, sunlit moss-gold slopes, and stormy slate sky", src="style / palette", visual=True),
]
VISUAL = {5: "partial: warm low sun rakes the right-hand slopes and throws long tree and crag shadows with a few cloud-shadow patches, but the whole left foreground hill sits in one flat near-black shadow instead of a dapple", 6: "partial: emerald shade, moss-gold sunlit grass, slate crag and a silver-grey storm-cloud bank read; the valley mist is a smooth pale blue-grey wash that reads more like still water than drifting fog"}


HILLS = ((-42, -28, 13, 24), (46, -22, 15, 26), (-58, 22, 22, 30), (52, 30, 24, 30), (0, 85, 32, 45),
         (-22, -62, 7, 20), (30, -58, 6, 18), (-20, 40, 8, 14), (24, 52, 9, 16))
T0 = (0.0, 60.0)   # terrain centre (world); hill coords are local to it


def _h(x, y):
    lx, ly = x - T0[0], y - T0[1]
    return sum(hh * math.exp(-((lx - hx) ** 2 + (ly - hy) ** 2) / (hr * hr)) for hx, hy, hh, hr in HILLS)


def _scree(k, m, rnd):
    """scree boulders round the crag foot"""
    P = []
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(6, 13)
        x, y = math.cos(a) * d, 46 + math.sin(a) * d * 0.7
        P.append(k.sphere(f"scree_{i}", rnd.uniform(0.6, 1.6), (x, y, _h(x, y)), m, seg=6, scale=(1.3, 1.0, 0.7)))
    return k.join(P, "scree")


def build(k):
    import _agent2 as A2
    import _agent4 as A4
    import _agent5 as A5
    rnd = random.Random(225)
    k.render_setup(samples=20, style="3d", exposure=-0.05)
    k.world_sky(zenith=(0.05, 0.065, 0.085), horizon=(0.26, 0.3, 0.36), ground=(0.03, 0.045, 0.03), strength=1.0)

    # sculpted rolling hills (dense grid terrain), rich emerald shade to moss-gold sunlit grass
    grass_m = k.mat_noise("hill_grass", (0.018, 0.06, 0.02), (0.2, 0.2, 0.05), scale=0.06, rough=0.9, bump=0.35)
    k.tag(A5.terrain(k, "hills", (300, 230), (T0[0], T0[1], 0.0), grass_m, res=170, hills=HILLS, noise=0.8,
                     noise_scale=0.05, seed=4), "hills")

    # central jagged slate crag rising from the valley, scree at its foot
    slate_m = k.mat_noise("crag_slate", (0.05, 0.06, 0.075), (0.17, 0.19, 0.22), scale=0.4, rough=0.8, bump=0.6)
    for i, (cx, cy, r, h, lean) in enumerate(((0.0, 46.0, 8.0, 30.0, (0.05, 0.0)), (-7.5, 44.0, 4.8, 17.0, (-0.12, 0.0)),
                                              (5.8, 49.0, 3.4, 11.0, (0.15, 0.05)))):
        k.tag(A4.crag_peak(k, (cx, cy, _h(cx, cy) - 1.0), r, h, slate_m, seed=i + 2, name=f"crag_{i}", jag=0.22, lean=lean), "crag")
    k.tag(_scree(k, slate_m, rnd), "crag")

    # scattered sal trees on the slopes and a worn dirt path down the valley (breaking grass uniformity, scale cue)
    bark = k.mat("sal_bark", (0.05, 0.035, 0.025), rough=0.9)
    leaf = k.mat_noise("sal_leaf", (0.012, 0.04, 0.014), (0.06, 0.1, 0.03), scale=1.5, rough=0.9)
    tp = []
    for i in range(70):
        x, y = rnd.uniform(-70, 70), rnd.uniform(10, 120)
        if abs(x) < 14 and y < 70:
            continue
        z = _h(x, y) - 0.8
        hh = rnd.uniform(7, 12)
        tp.append(k.cyl(f"tr_{i}", 0.35, hh * 0.5 + 0.8, (x, y, z), bark, seg=6))
        for b in range(3):
            o = (rnd.uniform(-0.25, 0.25) * hh, rnd.uniform(-0.25, 0.25) * hh, rnd.uniform(-0.1, 0.12) * hh)
            tp.append(k.sphere(f"cn_{i}_{b}", hh * rnd.uniform(0.18, 0.26), (x + o[0], y + o[1], z + hh * 0.62 + o[2]), leaf,
                               seg=8, scale=(1.0, 1.0, rnd.uniform(0.7, 1.0))))
    k.tag(k.join(tp, "sal_trees"), "trees")
    pts, ws = [], []
    for j in range(16):
        y = -6 + j * 4.0
        x = 7.0 * math.sin(j * 0.45) + (4.0 if y > 38 else 0.0) + (8.0 if y > 44 else 0.0)
        pts.append((x, y, _h(x, y) + 0.12))
        ws.append(2.2 - j * 0.05)
    path_m = k.mat_noise("path_dirt", (0.16, 0.12, 0.07), (0.3, 0.24, 0.14), scale=0.6, rough=0.95)
    k.tag(k.ribbon("dirt_path", pts, ws, path_m), "trees")

    # low-lying valley mist: stacked noisy semi-transparent layers (soft edges, no hard sheets)
    for i, z in enumerate((1.2, 2.6, 4.2)):
        mm = A4.noise_emission_mat(f"valley_mist_{i}", (0.42, 0.48, 0.56), (0.7, 0.75, 0.82), strength=0.9,
                                   scale=0.05 + i * 0.02, alpha=0.26, detail=4.0, lo=0.4, hi=0.75)
        mp = k.plane(f"mist_{i}", 170, 120, (0, 46 + i * 6, z), mm)
        mp.visible_shadow = False
        k.tag(mp, "mist_layer")

    # stormy silver-blue cloud bank, plus a hidden noise gobo high up that dapples the ground with cloud shadow
    k.tag(A2.solid_clouds((0, 190, 60), (150, 25, 12), n=16, r=(16, 30), c1=(0.16, 0.19, 0.23), c2=(0.4, 0.44, 0.5), seed=5,
                          name="storm", emit=0.5), "sky_clouds")
    gb = k.plane("cloud_gobo", 600, 600, (31, 87, 40), A5.gobo_mat("cloud_gobo_m", scale=0.012, cut=0.62))
    gb.visible_camera = False

    k.sun(azimuth=-38, elevation=19, color=(1.0, 0.82, 0.5), strength=4.6, angle=2.0)

    k.camera((-10.0, -26.0, 24.0), (0.0, 46.0, 7.0), lens=28)
    k.post(mist=(40, 220, (0.36, 0.42, 0.5), 0.45), bloom=0.25, bloom_threshold=0.95, contrast=12, vignette=0.25, saturation=1.1)
