"""CON-0357 Pandava pilgrimage look-dev (photoreal epic cinema, 16:9). Arjuna, bare-chested pilgrim, stands seen from
behind in a corridor of tall dark sal trunks above the Ganga; warm golden shafts pierce the trunks from a low amber
dusk sun; past the forest edge the jade-turquoise river runs below a stepped terracotta-and-white ghat with a saffron
flag and soft mountain haze. Eye-level, slow tracking framing between vertical trunks; olive-amber filmic grade with
fine grain."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Pandava pilgrimage: Arjuna in the sal grove above the Ganga ghats"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna standing in the grove as a quiet pilgrim (medium silhouette)", src="description / hero_focus", tags=["arjuna"],
         min=0.02),
    dict(item="Dense vertical sal/pine trunk corridor framing the shot", src="required_assets", tags=["trunks"], min=0.12),
    dict(item="Warm golden god-ray shafts piercing the trunks", src="lighting / vfx", tags=["rays"], min=0.01),
    dict(item="Jade-turquoise Ganga with stepped terracotta-white ghat and saffron accent", src="required_assets / palette",
         tags=["river", "ghat"], min=0.004),
    dict(item="Eye-level ridge view", src="camera_plan", cam=dict(z_min=1.2, z_max=2.2, pitch_min=-6, pitch_max=6)),
    dict(item="Warm golden shafts through dark trunks, soft amber dusk horizon, mountain haze", src="lighting", visual=True),
    dict(item="Filmic olive-gold, deep forest charcoal, amber sunset, jade river, terracotta-white ghat, saffron accent; calm solitude",
         src="palette / atmosphere", visual=True),
]
VISUAL = {5: "partial: low amber dusk sun behind, dark charcoal trunks and long warm floor shadows, haze on the hills; the god-ray shafts are soft cones that read as diagonal streaks rather than true volumetric beams",
          6: "pass: olive-gold grade, deep charcoal trunks, amber sky, jade Ganga strip, terracotta-and-white ghat houses with a saffron flag; calm solitary silhouette. Hills are low-poly and the town is simple boxes"}


def build(k):
    import math
    import random
    import bpy
    import _agent5 as A
    rnd = random.Random(357)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.32, 0.45), horizon=(1.0, 0.62, 0.3), ground=(0.08, 0.07, 0.04), strength=1.2,
                sun_dir=(0.3, 1.0, 0.12), sun_color=(1.0, 0.6, 0.25), sun_glow=0.6, glow_size=0.012)
    k.sun(azimuth=165, elevation=10, color=(1.0, 0.65, 0.3), strength=3.5)
    # forest floor on the ridge, ends at the bank
    floor = k.mat_noise("forest_floor", (0.06, 0.05, 0.02), (0.16, 0.13, 0.05), scale=1.5, rough=0.95, bump=0.3)
    k.tag(k.plane("floor", 80, 30, (0, 3, 0), floor), "ground")
    A.rocks(k, (0, 10, 0), (12, 6), 14, r=(0.2, 0.6), m=k.mat("moss_rock", (0.1, 0.1, 0.04), 0.9), seed=3, name="rock")
    # tall dark trunks: a corridor with a gap on the line of sight
    bark = k.mat_noise("sal_bark", (0.02, 0.018, 0.014), (0.07, 0.06, 0.045), scale=8, rough=0.9, bump=0.6)
    T = []
    for i in range(70):
        x, y = rnd.uniform(-22, 22), rnd.uniform(-2, 17)
        if abs(x) < 2.0 + y * 0.12 or (abs(x) < 1.5 and y < 4):
            continue
        r = rnd.uniform(0.22, 0.5)
        T.append(k.cyl(f"trunk{i}", r, 30, (x, y, -0.2), bark, seg=10, r2=r * 0.6))
    for s in (-1, 1):                                   # two near framing trunks
        T.append(k.cyl(f"near_trunk{s}", 0.55, 30, (s * 2.6, -3.0, -0.2), bark, seg=14, r2=0.4))
    for o in T:
        k.tag(o, "trunks")
    # dark olive canopy mass above the frame
    leaf = k.mat_noise("canopy", (0.03, 0.04, 0.01), (0.09, 0.1, 0.03), scale=3, rough=0.8, bump=0.2)
    A.blobs(k, "canopy", (0, 14, 17), (24, 16, 3), 40, (3, 6), leaf, seed=2)
    # golden god rays from the low sun behind the grove
    for o in k.light_rays((-26, 26, 24), (4, 4, 0), n=7, length=42, spread=7, width=(0.5, 1.1), color=(1.0, 0.72, 0.35),
                          strength=0.12, seed=5, name="rays"):
        k.tag(o, "rays")
    # river below the ridge, the ghat on the far bank, town and mountains in haze
    water = k.mat("ganga", (0.06, 0.45, 0.38), 0.25, spec=0.3)
    k.tag(k.plane("river", 400, 90, (0, 63, -1.0), water), "river")
    k.box("bank", (80, 2, 1.2), (0, 18.5, -0.6), floor)
    stone = k.mat_noise("ghat_stone", (0.55, 0.42, 0.32), (0.75, 0.65, 0.55), scale=2, rough=0.8, bump=0.2)
    G = [k.box(f"ghat_step{i}", (90, 1.2, 0.4), (0, 108 + i * 1.2, -1 + i * 0.4), stone) for i in range(10)]
    walls = [k.mat("terracotta", (0.55, 0.22, 0.1), 0.8), k.mat("lime_white", (0.85, 0.82, 0.75), 0.8)]
    for i in range(26):
        w, d, hh = rnd.uniform(3, 5.5), rnd.uniform(3, 5), rnd.uniform(3, 7)
        G.append(k.box(f"ghat_house{i}", (w, d, hh), (-45 + i * 3.6, 122 + rnd.uniform(0, 6), 3 + hh / 2), walls[rnd.random() < 0.5]))
    G.append(k.cyl("flag_pole", 0.08, 8, (4, 114, 1), k.mat("pole", (0.2, 0.15, 0.1), 0.8), seg=6))
    G.append(k.plane("saffron_flag", 2.4, 1.5, (5.2, 114, 8), k.emission("saffron", (1.0, 0.35, 0.02), 1.5), rot=(90, 0, 0)))
    for o in G:
        k.tag(o, "ghat")
    k.mountains((0, 300), 600, 90, depth=60, m=k.mat("haze_hills", (0.3, 0.25, 0.25), 0.9), seed=4)
    # Arjuna, bare-chested pilgrim, seen from behind, looking out over the river
    h = k.hero("arjuna", (0.3, 1.5, 0), face=172, pose_name="stand", tag_name="arjuna")
    A.no_hero_subsurf()
    k.light("AREA", (2.5, 4.5, 3.0), color=(1.0, 0.65, 0.3), energy=150, size=2, target=(0.3, 1.5, 1.3))
    k.camera((0.6, -6.0, 1.7), (0.0, 20, 1.6), lens=35)
    k.post(mist=(20, 220, (0.9, 0.6, 0.32), 0.35), bloom=0.35, bloom_threshold=1.0, vignette=0.35,
           tint=(0.85, 0.8, 0.45, 0.12), saturation=1.05, contrast=10, grain=0.03)
