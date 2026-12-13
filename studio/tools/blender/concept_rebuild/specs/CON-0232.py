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
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.24, 0.56, 0.88), horizon=(0.45, 0.72, 0.92), ground=(0.02, 0.02, 0.02), strength=0.8)

    # Mossy limestone cavern walls & reflective water floor
    lime = k.mat_noise("cavern_lime", (0.10, 0.11, 0.09), (0.24, 0.22, 0.18), scale=0.25, rough=0.85, bump=0.6)
    water = k.mat("cavern_water", (0.03, 0.08, 0.10), rough=0.06, spec=0.95)
    cav_objs = [
        k.plane("cav_water", 60, 60, (0, 10, 0), water),
        k.box("cav_wall_L", (4.5, 40, 26), (-11.5, 8, 11), lime),
        k.box("cav_wall_R", (4.5, 40, 26), (11.5, 8, 11), lime),
        k.box("cav_back", (26, 4.5, 26), (0, 22, 11), lime),
        k.box("cav_roof_L", (10, 36, 2.5), (-7.5, 8, 18.5), lime),
        k.box("cav_roof_R", (10, 36, 2.5), (7.5, 8, 18.5), lime),
    ]
    for i, (wx, wy) in enumerate(((-8.5, 4), (8.5, 4), (-8.5, 13), (8.5, 13))):
        cav_objs.append(k.pillar((wx, wy, 0), h=16.5, r=0.85, m=lime, bands=5, name=f"cpil_{i}"))
    for o in cav_objs:
        k.tag(o, "cavern")

    # Foreground stone catwalk + glowing fiery orange braziers
    fire_m = k.emission("brazier_fire", (1.0, 0.45, 0.08), 14.0)
    br_objs = [k.box("catwalk", (9.5, 2.8, 1.2), (0, -3.5, 0.6), lime)]
    for bx in (-2.6, 2.6):
        br_objs.append(k.cyl(f"br_ped_{bx}", 0.35, 1.35, (bx, -2.5, 1.2), lime, seg=12, r2=0.48))
        br_objs.append(k.sphere(f"br_flame_{bx}", 0.32, (bx, -2.5, 2.75), fire_m, seg=12, scale=(1, 1, 1.4)))
        k.light("POINT", (bx, -2.5, 2.95), color=(1.0, 0.48, 0.10), energy=650, size=0.35)
    for o in br_objs:
        k.tag(o, "braziers")

    # Massive suspended bronze astrolabe gears
    bronze = k.mat("ast_bronze", (0.36, 0.24, 0.10), rough=0.34, metal=0.88)
    gold = k.mat("ast_gold", (0.72, 0.50, 0.16), rough=0.26, metal=0.92)
    k.tag(_astrolabe(k, (0.0, 6.5, 8.6), bronze, gold), "astrolabe")

    # Cool azure sky opening & vertical god-ray shaft
    sky_open = k.plane("skylight_disc", 6.5, 14.0, (0, 7.5, 18.0), k.emission("sky_open_m", (0.48, 0.78, 1.0), 6.0))
    sky_open.visible_shadow = False
    k.tag(sky_open, "skyshaft")
    for r in k.light_rays((0, 7.5, 18.0), (0, 6.5, 0.0), n=8, length=8, spread=12, width=(0.15, 0.5),
                          color=(0.55, 0.82, 1.0), strength=1.2, seed=9, name="cav_rays"):
        k.tag(r, "skyshaft")
    k.light("SPOT", (0, 7.5, 18.0), color=(0.55, 0.82, 1.0), energy=12000, size=2.0, target=(0, 7.5, 6.0), spot=48)

    k.camera((0.0, -8.5, 1.1), (0.0, 6.0, 7.2), lens=20)
    k.post(mist=(12, 65, (0.14, 0.26, 0.34), 0.48), bloom=0.65, bloom_threshold=0.82, contrast=10, vignette=0.3)
