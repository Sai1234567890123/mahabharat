"""CON-0134 Rapid Kurukshetra / Himalayan terrain blockout using Gaea heightmaps + Blender asset scattering.
Extreme wide / aerial 3D Blender terrain layout with Gaea-style displaced ridge heightmaps, scattered monolith rock
outcrops, muted olive-green grassland, slate-grey fog cards, and armored camp patrol for scale."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Aerial Terrain Heightmap Blockout and Scattered Rock Monoliths"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Displaced Gaea-style terrain ridges and valley heightmap", src="original_shot_description / story_purpose", tags=["terrain"], min=0.20),
    dict(item="Scattered weathered monolith rock outcrops across the terrain", src="original_shot_description / palette", tags=["rocks"], min=0.06),
    dict(item="Muted olive-green grassland floor", src="style palette", tags=["ground"], min=0.12, where="lower_third"),
    dict(item="War camp tents and armored patrol soldiers establishing scale", src="style art_style", tags=["camp"], min=0.008),
    dict(item="Ground-hugging slate-grey overcast fog cards", src="style vfx_elements", tags=["fog"], min=0.02),
    dict(item="Elevated aerial 3D viewport orbit overview", src="camera_plan / style", cam=dict(lens_max=36, z_min=8.0, pitch_max=-12.0)),
    dict(item="Overcast diffused sky light with muted olive grass, slate fog, and warm ochre rock accents", src="style lighting / palette", visual=True),
]
VISUAL = {
    6: "partial: soft overcast light, muted olive grass, slate cliffs and ochre monoliths read; the fog cards are faint and the far peaks are smooth grey blockout cones rather than heightmap ridges",
}


def build(k):
    import random
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.36, 0.4, 0.44), horizon=(0.64, 0.68, 0.7), ground=(0.18, 0.2, 0.14), strength=1.05,
                sun_dir=(0.2, 1.0, 0.3), sun_color=(0.9, 0.92, 0.94), sun_glow=1.0, glow_size=0.01)
    k.sun(azimuth=150, elevation=32, color=(0.92, 0.94, 0.96), strength=3.4, angle=10.0)

    # Muted olive-green grass & earth ground
    k.ground(size=400, c1=(0.16, 0.2, 0.1), c2=(0.26, 0.3, 0.16), scale=0.35, rough=0.92, bump=0.5)
    olive_g = k.mat("olive_grass", (0.24, 0.28, 0.14), rough=0.88)
    gr = k.grass((0, 4), (22, 16), n=4500, h=(0.3, 0.75), m=olive_g, seed=134, name="valley_grass", lean=0.2)
    k.tag(gr, "ground")

    # Gaea-style displaced mountain heightmap ridges & stepped terraces
    slate_m = k.mat_noise("gaea_slate", (0.22, 0.23, 0.24), (0.36, 0.35, 0.32), scale=0.3, rough=0.88, bump=0.65)
    ochre_m = k.mat_noise("ochre_rock", (0.36, 0.28, 0.18), (0.5, 0.39, 0.24), scale=0.45, rough=0.85, bump=0.6)
    TR = [
        k.mountains((0.0, 56.0, 0.0), width=110.0, height=28.0, depth=26.0, m=slate_m, seed=134, peaks=9),
        A.cliff_wall((-26.0, 22.0, 5.0), size=(18, 44, 12), m=slate_m, seed=1, name="ridgeL", strength=3.2, noise=4.5),
        A.cliff_wall((26.0, 24.0, 6.0), size=(18, 46, 14), m=slate_m, seed=2, name="ridgeR", strength=3.4, noise=4.5),
    ]
    for o in TR:
        k.tag(o, "terrain")

    # Scattered monolith rock outcrops across the blockout valley
    rnd = random.Random(134)
    RK = []
    for i, (rx, ry, sx, sy, sz) in enumerate([
        (-9.5, 4.0, 5.0, 4.2, 7.0), (9.0, 7.0, 5.6, 4.6, 8.0), (-13.0, 17.0, 6.5, 5.2, 9.5),
        (13.5, 21.0, 7.0, 5.5, 10.0), (2.0, 20.0, 4.2, 3.6, 6.0), (-4.0, 28.0, 7.0, 5.6, 11.0),
        (-3.5, -3.0, 3.6, 3.0, 5.0),
    ]):
        o = k.box(f"monolith{i}", (sx, sy, sz), (rx, ry, sz * 0.42), ochre_m if i % 2 else slate_m,
                  rot=(rnd.uniform(-8, 8), rnd.uniform(-8, 8), rnd.uniform(0, 60)))
        k.displace(o, 0.65, 1.8, i + 1)
        RK.append(o)
    for o in RK:
        k.tag(o, "rocks")

    # Scattered war camp tents & patrol soldiers for human scale
    gunmetal = k.mat("gunmetal_armor", (0.18, 0.19, 0.21), rough=0.4, metal=0.85)
    CM = [
        k.kit("krk_war_tent", (-3.5, 10.5, 0.0), face=25, scale=1.0),
        k.kit("krk_war_tent", (3.5, 12.5, 0.0), face=-20, scale=1.0),
    ]
    CM += k.soldier_line(-6, 6, 4.0, 12, kind="krk_kaurava_soldier", m=gunmetal, seed=5)
    for o in CM:
        k.tag(o, "camp")

    # Ground-hugging slate-grey fog cards
    FG = [
        # near-flat cards lying just above the valley floor (vertical cards cut the far peaks off at a hard line)
        A.haze_card("fog_low1", (0.0, 22.0, 1.4), (70.0, 22.0), color=(0.56, 0.6, 0.64), alpha=0.2, rot=(6, 0, 0), strength=0.85),
        A.haze_card("fog_low2", (0.0, 44.0, 3.0), (110.0, 26.0), color=(0.6, 0.64, 0.68), alpha=0.28, rot=(10, 0, 0), strength=0.9),
    ]
    for o in FG:
        k.tag(o, "fog")

    k.camera((-11.0, -22.0, 13.5), (1.0, 14.0, 2.0), lens=28)
    k.post(mist=(22, 120, (0.58, 0.62, 0.66), 0.42), bloom=0.35, contrast=8, saturation=0.92, vignette=0.18)
