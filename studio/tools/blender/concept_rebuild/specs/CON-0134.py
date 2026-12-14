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
    5: "partial: overcast diffused light, olive grass on the flats, soft-edged slate mist drifting over the valley and a bright misty horizon read, with ochre and slate blockout monoliths around a tent camp; the far ridges are swallowed by mist (little heightmap ridge detail), the valley floor washes pale under the mist sheets, and the monoliths bunch around the camp as plain stacked blocks",
}


def build(k):
    import random
    import _agent1 as a1
    import _agent5 as a5
    rnd = random.Random(134)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.34, 0.38, 0.43), horizon=(0.78, 0.8, 0.8), ground=(0.18, 0.2, 0.14), strength=1.1)
    k.sun(azimuth=125, elevation=20, color=(0.95, 0.93, 0.88), strength=2.6, angle=8.0)

    land_m = a1.moss_top_mat("gaea_land", bark=((0.2, 0.2, 0.21), (0.36, 0.35, 0.33)), moss=((0.17, 0.2, 0.09), (0.3, 0.33, 0.16)),
                             up=0.55, soft=0.25, scale=0.08, bump=0.4)
    hills = [(-150, y, rnd.uniform(40, 70), rnd.uniform(30, 45)) for y in range(-180, 200, 45)]
    hills += [(155, y, rnd.uniform(45, 75), rnd.uniform(30, 45)) for y in range(-160, 200, 45)]
    hills += [(x, 210, rnd.uniform(80, 120), rnd.uniform(40, 60)) for x in range(-220, 240, 60)]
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
    for i in range(11):      # blockout monoliths: stacked, tilted rock slabs (tall and angular, not domes)
        x, y = rnd.uniform(-75, 75), rnd.uniform(15, 170)
        hgt = rnd.uniform(16, 32)
        w = rnd.uniform(6.0, 10.0)
        m = ochre_m if i % 3 else slate_m
        rz = rnd.uniform(0, 90)
        parts = [k.box(f"mono{i}_a", (w, w * 0.8, hgt * 0.6), (x, y, hgt * 0.3 - 0.5), m, rot=(rnd.uniform(-4, 4), rnd.uniform(-4, 4), rz)),
                 k.box(f"mono{i}_b", (w * 0.75, w * 0.6, hgt * 0.45), (x + rnd.uniform(-0.5, 0.5), y, hgt * 0.75 - 0.5), m,
                       rot=(rnd.uniform(-7, 7), rnd.uniform(-7, 7), rz + rnd.uniform(-15, 15))),
                 k.box(f"mono{i}_c", (w * 1.3, w * 1.1, hgt * 0.15), (x, y, 0.5), m, rot=(0, 0, rz + 20))]
        for o in parts:
            k.tag(o, "rocks")

    tent_m = k.mat("tent_canvas", (0.62, 0.55, 0.42), rough=0.85)
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(4, 22)
        o = k.kit("krk_war_tent", (6 + rr * math.cos(a), 62 + rr * math.sin(a) * 0.7, 0.0), face=rnd.uniform(0, 360), scale=1.6, m=tent_m)
        k.tag(o, "camp")

    fog = []        # soft-edged noisy mist sheets drifting low over the valley (no hard card outlines)
    for i, (x, y, z, sx, sy) in enumerate([(-40, 55, 4, 160, 40), (50, 85, 6, 170, 45), (-10, 130, 9, 260, 60),
                                           (30, 190, 16, 360, 80)]):
        fog.append(k.plane(f"fog{i}", sx, sy, (x, y, z), a5.mist_card_mat(f"fog_m{i}", color=(0.6, 0.64, 0.68), alpha=0.45,
                                                                       strength=0.75, scale=0.12), rot=(8, 0, 0)))
        fog[-1].visible_shadow = False
    for o in fog:
        k.tag(o, "fog")

    k.camera((-25.0, -70.0, 48.0), (5.0, 120.0, 10.0), lens=30)
    k.post(mist=(80, 420, (0.64, 0.68, 0.7), 0.38), bloom=0.25, contrast=8, saturation=0.92, vignette=0.18)
