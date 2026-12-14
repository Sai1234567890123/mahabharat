"""CON-0134 Rapid Kurukshetra / Himalayan terrain blockout using Gaea heightmaps + Blender asset scattering.
Extreme wide aerial over a heightmap valley: eroded slate ridges, olive grass on the flats, scattered ochre monolith
outcrops, a war camp for scale, ground-hugging slate fog and a bright misty overcast horizon."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Aerial Terrain Heightmap Blockout and Scattered Rock Monoliths"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Displaced Gaea-style terrain ridges and valley heightmap", src="original_shot_description / story_purpose", tags=["terrain"], min=0.35),
    dict(item="Scattered weathered monolith rock outcrops across the valley", src="original_shot_description / palette", tags=["rocks"], min=0.01),
    dict(item="War camp tents establishing scale", src="style art_style", tags=["camp"], min=0.004),
    dict(item="Ground-hugging slate-grey fog cards", src="style vfx_elements", tags=["fog"], min=0.02),
    dict(item="Elevated aerial extreme-wide overview", src="camera_plan / style", cam=dict(lens_max=36, z_min=30.0, pitch_max=-10.0)),
    dict(item="Overcast diffused light with bright misty horizon backlight; olive grass, slate fog, ochre rock accents", src="style lighting / palette", visual=True),
]
VISUAL = {
    5: 'pass: overcast diffused light with a bright misty horizon over eroded green-grey ridges, soft layered slate mist in the mid valley, faceted ochre and slate monoliths scattered around a tent camp for scale; the grass is a little greener than muted olive',
}


def build(k):
    import random
    import _agent1 as a1
    import _agent5 as a5
    rnd = random.Random(134)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.34, 0.38, 0.43), horizon=(0.9, 0.91, 0.9), ground=(0.18, 0.2, 0.14), strength=1.1)
    k.sun(azimuth=125, elevation=20, color=(0.95, 0.93, 0.88), strength=3.0, angle=6.0)

    land_m = a1.moss_top_mat("gaea_land", bark=((0.2, 0.2, 0.21), (0.36, 0.35, 0.33)), moss=((0.17, 0.2, 0.09), (0.3, 0.33, 0.16)),
                             up=0.55, soft=0.25, scale=0.08, bump=0.4)
    hills = [(-150, y, rnd.uniform(40, 70), rnd.uniform(30, 45)) for y in range(-180, 200, 45)]
    hills += [(155, y, rnd.uniform(45, 75), rnd.uniform(30, 45)) for y in range(-160, 200, 45)]
    hills += [(x, 230, rnd.uniform(55, 85), rnd.uniform(35, 50)) for x in range(-220, 240, 60)]
    hills += [(-70, 60, 18, 25), (80, -10, 14, 22), (30, 120, 22, 28)]

    def carve(x, y, z):      # erosion terraces on the slopes, flat valley floor
        if z > 3:
            z = z - 1.2 * (z % 6.0) / 6.0 + 0.6 * abs(math.sin(x * 0.11 + y * 0.07)) * min(z / 20, 1) * 4
        return max(z, 0.0)
    ter = a5.terrain(k, "heightmap", (560, 520), (0, 140, 0), land_m, res=200, hills=hills, noise=5.0, noise_scale=0.035,
                     seed=134, floor=carve)
    k.tag(ter, "terrain")

    ochre_m = k.mat_noise("ochre_rock", (0.4, 0.29, 0.16), (0.56, 0.42, 0.24), scale=0.6, rough=0.85, bump=0.6)
    slate_m = k.mat_noise("slate_rock", (0.2, 0.2, 0.21), (0.34, 0.33, 0.31), scale=0.6, rough=0.85, bump=0.6)
    spots = [(-62, 40), (-30, 25), (38, 30), (70, 55), (-55, 95), (-18, 75), (45, 110), (85, 130), (-80, 150), (10, 160),
             (-35, 135), (60, 180), (25, 45)]
    for i, (x, y) in enumerate(spots):     # faceted, tapered eroded rock pillars scattered across the valley
        x += rnd.uniform(-6, 6); y += rnd.uniform(-6, 6)
        hgt = rnd.uniform(13, 28) * (1.3 if i % 4 == 0 else 1.0)
        w = rnd.uniform(5.0, 8.5)
        m = ochre_m if i % 3 else slate_m
        o = a5.monolith(k, f"mono{i}", (x, y, -1.0), hgt, w, m, seed=134 + i, sides=rnd.choice((6, 7, 8)),
                        taper=rnd.uniform(0.45, 0.8), lean=(rnd.uniform(-0.08, 0.08), rnd.uniform(-0.05, 0.05)), jitter=0.3, disp=0)
        k.tag(o, "rocks")
        for j in range(2):                 # broken scree blocks at the foot
            r2 = rnd.uniform(1.2, 2.4)
            o2 = a5.monolith(k, f"scree{i}_{j}", (x + rnd.uniform(-w, w) * 1.3, y + rnd.uniform(-w, w) * 1.3, -0.4), r2 * 1.2, r2, m,
                             seed=900 + i * 3 + j, sides=6, taper=0.6, rings=3, disp=0)
            k.tag(o2, "rocks")

    tent_m = k.mat("tent_canvas", (0.62, 0.55, 0.42), rough=0.85)
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(4, 22)
        o = k.kit("krk_war_tent", (6 + rr * math.cos(a), 62 + rr * math.sin(a) * 0.7, 0.0), face=rnd.uniform(0, 360), scale=1.6, m=tent_m)
        k.tag(o, "camp")

    fog = []        # thin ground-hugging mist bands in the mid and far valley, never over the near floor
    for i, (x, y, z, sx, sy) in enumerate([(-30, 105, 3.5, 150, 30), (40, 140, 5, 190, 34), (0, 185, 9, 320, 50),
                                           (-60, 70, 2.5, 70, 16)]):
        for j in range(3):   # stacked low-alpha layers soften the line where a sheet meets a slope
            fog.append(k.plane(f"fog{i}_{j}", sx * (1 + 0.15 * j), sy * (1 + 0.3 * j), (x, y, z + 1.6 * j),
                               a5.mist_card_mat(f"fog_m{i}_{j}", color=(0.66, 0.7, 0.74), alpha=0.14, strength=0.75, scale=0.12 + 0.03 * j),
                               rot=(3, 0, 0)))
            fog[-1].visible_shadow = False
    for o in fog:
        k.tag(o, "fog")

    k.camera((-25.0, -70.0, 48.0), (5.0, 120.0, 10.0), lens=30)
    k.post(mist=(110, 480, (0.74, 0.77, 0.79), 0.3), bloom=0.25, contrast=12, saturation=0.95, vignette=0.2)
