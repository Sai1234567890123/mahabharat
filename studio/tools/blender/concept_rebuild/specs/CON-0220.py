"""CON-0220 Extreme wide monumental establishing shot: two tiny champions atop steel truss gantry over neon-dusk arena city."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Monumental Truss Gantry Over Neon Arena City"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Monumental crisscrossing steel truss gantry across upper foreground", src="description / camera_plan", tags=["gantry"], min=0.08),
    dict(item="Two tiny silhouetted champions facing off atop the gantry", src="description", tags=["champions"], min=0.004),
    dict(item="Sprawling dusk arena city and stadium blocks far below", src="description / lighting_plan", tags=["city"], min=0.25, where="bottom"),
    dict(item="Blazing electric-cyan holographic arena flame erupting below", src="lighting_plan", tags=["flame"], min=0.025),
    dict(item="Dramatic canted high-angle extreme wide establishing sweep", src="camera_plan", cam=dict(lens_max=28, z_min=3.5)),
    dict(item="Twilight slate-blue dusk pierced by electric-cyan flame and neon rim lights", src="lighting_plan / style", visual=True),
    dict(item="Stylized 2.5D Arcane/Spider-Verse projection look with warm city pinpoints", src="style / palette", visual=True),
]
VISUAL = {5: "partial: slate-blue dusk sky and an electric-cyan flame with rings below read, but the gantry is a near-black mass and the two navy champions on its deck do not separate from it at thumbnail size", 6: "fail: reads as dark 3D with ink rather than a 2.5D projection look; only a few warm/magenta city pinpoints show and the city blocks are lost in shadow"}


def build(k):
    import _agent5
    import bpy
    import _agent3
    rnd = random.Random(220)
    k.render_setup(samples=20, style="anime", exposure=-0.15)
    k.world_sky(zenith=(0.04, 0.06, 0.16), horizon=(0.14, 0.18, 0.34), ground=(0.02, 0.025, 0.06), strength=0.65)

    # Sprawling arena city & stadium far below (z = -18)
    city_m = k.mat_noise("arena_city", (0.04, 0.05, 0.10), (0.09, 0.11, 0.18), scale=0.5, rough=0.75)
    ground_m = k.mat("city_ground", (0.025, 0.03, 0.065), rough=0.85)
    c_objs = [
        k.plane("city_floor", 320, 320, (0, 50, -18), ground_m),
        _agent5.city_blocks_z(k, (0, 50, -18), (45, 28), n=120, h=(4, 18), m=city_m, avoid=[(0, 26, 12)], seed=9),
        k.torus("arena_bowl", 12.5, 2.2, (0, 26, -16.5), city_m, seg=48, minor=10, scale=(1.2, 1.0, 0.6)),
    ]
    # Warm & neon city light pinpoints
    pin_a = k.emission("city_amber", (1.0, 0.65, 0.25), 8.0)
    pin_m = k.emission("city_mag", (0.95, 0.22, 0.72), 8.0)
    for i in range(45):
        px, py = rnd.uniform(-34, 34), rnd.uniform(12, 64)
        c_objs.append(k.box(f"pin_{i}", (0.35, 0.35, 0.45), (px, py, rnd.uniform(-16, -6)), pin_a if i % 3 else pin_m))
    for o in c_objs:
        k.tag(o, "city")

    # Monumental steel truss bridge/gantry spanning foreground/midground at z=0..2.2
    steel = k.mat("truss_lavender", (0.12, 0.13, 0.22), rough=0.38, metal=0.82)
    g_objs = [
        k.box("truss_deck", (26, 2.4, 0.45), (0, 7.5, 1.3), steel),
        k.box("truss_topL", (26, 0.35, 0.35), (0, 6.4, 3.2), steel),
        k.box("truss_topR", (26, 0.35, 0.35), (0, 8.6, 3.2), steel),
        k.box("truss_botL", (26, 0.4, 0.4), (0, 6.4, -0.8), steel),
        k.box("truss_botR", (26, 0.4, 0.4), (0, 8.6, -0.8), steel),
    ]
    for x in range(-10, 12, 2):
        for y_s in (6.4, 8.6):
            if y_s == 6.4 and -5 <= x <= 3:
                continue  # open the near side mid-span so the champions on the deck are not hidden behind struts
            g_objs.append(k.box(f"strut_v_{x}_{y_s}", (0.28, 0.28, 4.0), (x, y_s, 1.2), steel))
            g_objs.append(k.box(f"strut_d_{x}_{y_s}", (0.22, 0.22, 4.4), (x + 1.0, y_s, 1.2), steel, rot=(0, 26, 0)))
    for o in g_objs:
        k.tag(o, "gantry")

    # Two tiny silhouetted champions atop the gantry
    navy_sil = k.silhouette_mat("champ_sil", (0.018, 0.02, 0.045))
    c1 = k.hero("karna", (-3.0, 7.5, 1.52), face=-90, pose_name="stand", scale=1.0, tag_name="champions", silhouette=navy_sil)
    c1.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    c2 = k.kit("krk_kaurava_soldier_b", (-1.2, 7.5, 1.52), face=90, scale=1.0, m=navy_sil)
    k.tag(c2, "champions")

    # Blazing electric-cyan holographic arena flame erupting from stadium center
    cam_pos = (-3.5, -1.5, 4.6)  # closer so the champions read; they silhouette against the cyan flame below
    # flat emissive rings round the stadium instead of a face-on k.halo (renders as a solid disc)
    ring_em = k.emission("arena_ring", (0.18, 0.88, 1.0), 3.0)
    cy_halo = k.join([k.torus(f"arena_ring{i}", rr, 0.32, (0, 26, -15.5 + i * 1.5), ring_em, seg=64, minor=6) for i, rr in enumerate((5.0, 7.5, 10.0))], "arena_flame")
    cy_core = k.cyl("flame_pillar", 3.0, 14.0, (0, 26, -16.5), k.glow_falloff("flame_core", (0.25, 0.92, 1.0), 1.6, 1.2), seg=16, r2=0.3)
    cy_core.visible_shadow = False
    k.tag(cy_halo, "flame"); k.tag(cy_core, "flame")

    k.light("AREA", (0, 24, -6.0), color=(0.2, 0.88, 1.0), energy=12000, size=8.0, target=(0, 7.5, 1.8))
    k.light("SPOT", (-8, 2, 6), color=(0.95, 0.25, 0.78), energy=3200, size=1.0, target=(0, 7.5, 2.0), spot=55)

    k.camera(cam_pos, (0.5, 18.0, -2.5), lens=22, roll=-9)
    k.post(mist=(18, 110, (0.10, 0.14, 0.30), 0.55), bloom=0.75, bloom_threshold=0.8, posterize=14, ink=0.7, contrast=10, vignette=0.3)
