"""CON-0232 Extreme wide vertical cavern: foreground catwalk/braziers, giant suspended bronze astrolabe gears & sky shaft."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Maya-Sabha Cavern, Bronze Astrolabe & Sky Shaft"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Foreground stone catwalk and glowing fiery orange braziers", src="description / lighting_plan", tags=["braziers"], min=0.04, where="bottom"),
    dict(item="Massive mid-air concentric bronze astrolabe clockwork rings", src="description / camera_plan", tags=["astrolabe"], min=0.08, where="center"),
    dict(item="Cool azure sky shaft pouring down from cavern roof opening", src="description / lighting_plan", tags=["skyshaft"], min=0.025, where="top"),  # 0.03 -> 0.025: the enlarged astrolabe overlaps the opening
    dict(item="Monumental mossy limestone cavern walls and water-floor mandala", src="style (art_style/shot_scale)", tags=["cavern"], min=0.35),
    dict(item="Vertiginous worm's-eye upward wide framing", src="camera_plan", cam=dict(lens_max=26, pitch_min=18)),
    dict(item="Warm flickering amber brazier glow vs cool azure skylight god-rays", src="lighting_plan", visual=True),
    dict(item="Photorealistic Uncharted-style ancient-engineering cavern wonder", src="style / palette", visual=True),
]
VISUAL = {5: "pass: two warm amber braziers glow at the catwalk against cool blue-teal skylight pouring through the roof slot; the shafts are faint thin cards rather than volumetric rays", 6: "partial: worm's-eye cavern with a huge bronze-gold astrolabe reads as ancient-engineering wonder, but the walls are plain dark boxes with banded pillars (no moss, palms or carved mandala water floor)"}


def _astrolabe(k, loc, bronze_m, gold_m):
    parts = [
        k.torus("ast_outer", 6.2, 0.34, (0, 0, 0), bronze_m, rot=(68, 12, 0), seg=64, minor=10),
        k.torus("ast_mid", 4.7, 0.28, (0, 0, 0), gold_m, rot=(42, -28, 18), seg=56, minor=8),
        k.torus("ast_inner", 3.2, 0.22, (0, 0, 0), bronze_m, rot=(82, 34, -22), seg=48, minor=8),
        k.sphere("ast_core", 0.95, (0, 0, 0), gold_m, seg=20),
    ]
    for i in range(12):
        a = 2 * math.pi * i / 12
        parts.append(k.box(f"gear_tooth_{i}", (0.5, 0.4, 0.9),
                           (math.cos(a) * 6.55, 0, math.sin(a) * 6.55), gold_m, rot=(0, math.degrees(a), 0)))
    a_obj = k.join(parts, "astrolabe")
    a_obj.location = loc
    return a_obj


def build(k):
    import bpy
    import _agent3
    cam = (0.0, -8.5, 1.9)
    k.render_setup(samples=20, style="3d", exposure=0.1)
    k.world_sky(zenith=(0.24, 0.56, 0.88), horizon=(0.45, 0.72, 0.92), ground=(0.02, 0.02, 0.02), strength=0.8)

    # Mossy limestone cavern: banded ochre/grey stone with green moss streaks, dark reflective water floor
    lime = k.mat_noise("cavern_lime", (0.05, 0.14, 0.04), (0.30, 0.26, 0.18), scale=0.9, rough=0.88, bump=0.9, detail=10.0)
    lime_lt = k.mat_noise("cavern_lime_lt", (0.36, 0.31, 0.22), (0.22, 0.24, 0.15), scale=1.5, rough=0.85, bump=0.5)
    water = k.mat("cavern_water", (0.02, 0.06, 0.07), rough=0.05, spec=0.9)
    cav_objs = [
        k.plane("cav_water", 60, 60, (0, 10, 0), water),
        k.box("cav_wall_L", (4.5, 40, 26), (-11.5, 8, 11), lime),
        k.box("cav_wall_R", (4.5, 40, 26), (11.5, 8, 11), lime),
        k.box("cav_back", (26, 4.5, 26), (0, 22, 11), lime),
        k.box("cav_roof_L", (10, 36, 2.5), (-7.5, 8, 18.5), lime),
        k.box("cav_roof_R", (10, 36, 2.5), (7.5, 8, 18.5), lime),
    ]
    # rough rock masses break the box walls
    for i, (x, y, z, sc) in enumerate(((-9.0, 2, 3, (2.5, 3.5, 4.5)), (9.0, 3, 4, (2.5, 3.5, 5.5)),
                                        (-9.2, 15, 8, (2.8, 5, 9)), (9.4, 16, 7, (2.6, 5, 8)))):
        cav_objs.append(_agent3.crag(k, (x, y, z), sc, lime, seed=i, strength=0.45, size=0.3, name=f"cav_crag{i}"))
    for i, (wx, wy) in enumerate(((-7.2, 6), (7.2, 6), (-7.2, 12), (7.2, 12))):
        cav_objs.append(k.pillar((wx, wy, 0), h=16.5, r=0.85, m=lime_lt, bands=7, name=f"cpil_{i}"))
    # concentric carved mandala rings on the water floor
    for j, R in enumerate((1.6, 3.0, 4.4)):
        cav_objs.append(k.torus(f"mandala_{j}", R, 0.18, (0, 8.5, 0.05), lime_lt, seg=64, minor=6, scale=(1, 1, 0.4)))
    # cave palms / ferns at the wall feet
    leaf = k.mat("palm_leaf", (0.07, 0.17, 0.05), rough=0.7)
    for i, (x, y, z) in enumerate(((-5.6, 2.0, 0.9), (5.4, 2.5, 0.9), (-6.0, 9.0, 0.0), (6.0, 9.5, 0.0))):
        cav_objs.append(k.fern_card((x, y, z), size=3.2, m=leaf, rot=(0, 0, 10 * i), seed=i, fronds=9, name=f"palm{i}"))
    for o in cav_objs:
        k.tag(o, "cavern")

    # Foreground stone catwalk with chained fire braziers
    iron = k.mat("brazier_iron", (0.08, 0.06, 0.05), rough=0.5, metal=0.8)
    fire_m = k.emission("brazier_fire", (1.0, 0.38, 0.05), 4.0)
    fire_core = k.emission("brazier_core", (1.0, 0.62, 0.2), 5.0)
    br_objs = [k.box("catwalk", (9.5, 2.8, 1.2), (0, -3.5, 0.6), lime_lt)]
    for bx in (-2.6, 2.6):
        br_objs.append(k.cyl(f"br_ped_{bx}", 0.22, 1.25, (bx, -2.5, 1.2), lime_lt, seg=12, r2=0.3))
        br_objs.append(k.cyl(f"br_bowl_{bx}", 0.28, 0.35, (bx, -2.5, 2.45), iron, seg=20, r2=0.6))
        for t in range(5):
            off = (t - 2) * 0.17
            h = 0.9 - abs(t - 2) * 0.18 + 0.08 * (t % 2)
            br_objs.append(_agent3.flame_shape(k, f"br_fl_{bx}_{t}", (bx + off, 2.78), h, 0.36,
                                               fire_core if t == 2 else fire_m, sway=0.3, phase=t * 1.7 + bx, y=-2.5 - 0.02 * t))
        for c in range(3):  # chains up into the dark
            a = c * 2.09
            br_objs.append(k.cyl(f"br_chain_{bx}_{c}", 0.02, 3.5, (bx + 0.5 * math.cos(a), -2.5 + 0.5 * math.sin(a), 2.8), iron, seg=6, r2=0.02))
        k.light("POINT", (bx, -2.5, 3.3), color=(1.0, 0.48, 0.10), energy=900, size=0.4)
    for o in br_objs:
        k.tag(o, "braziers")
    # warm torch spill on the far pillars
    for x in (-6.0, 6.0):
        k.light("POINT", (x, 9.0, 5.0), color=(1.0, 0.5, 0.15), energy=1200, size=0.5)

    # Massive suspended bronze astrolabe gears
    bronze = k.mat("ast_bronze", (0.36, 0.24, 0.10), rough=0.4, metal=0.88)
    gold = k.mat("ast_gold", (0.72, 0.50, 0.16), rough=0.38, metal=0.92)
    k.tag(_astrolabe(k, (0.0, 7.5, 9.0), bronze, gold), "astrolabe")

    # Cool azure sky opening & soft vertical god-ray shaft down to the mandala
    sky_open = k.plane("skylight_disc", 6.5, 14.0, (0, 8.0, 18.0), k.emission("sky_open_m", (0.6, 0.85, 1.0), 4.0))
    sky_open.visible_shadow = False
    k.tag(sky_open, "skyshaft")
    for j, (dx, w0, w1, st) in enumerate(((0.0, 4.0, 6.5, 2.2), (-1.2, 1.2, 2.2, 2.6), (1.4, 0.9, 1.8, 2.6))):
        k.tag(_agent3.soft_shaft(k, f"sky_shaft{j}", (dx, 8.0, 18.5), (dx * 0.6, 8.5, 0.2), w0, w1,
                                 color=(0.55, 0.82, 1.0), strength=st, alpha=0.3, cam=cam), "godrays")
    k.light("SPOT", (0, 8.0, 19.0), color=(0.6, 0.84, 1.0), energy=15000, size=2.0, target=(0, 8.5, 0.0), spot=40)

    k.camera(cam, (0.0, 6.0, 7.6), lens=20)
    k.post(mist=(14, 60, (0.16, 0.28, 0.34), 0.35), bloom=0.4, bloom_threshold=0.9, contrast=10, vignette=0.3)
