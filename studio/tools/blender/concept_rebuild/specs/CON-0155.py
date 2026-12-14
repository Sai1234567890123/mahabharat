"""CON-0155 Rock-cut pillar proportions, bracket carvings, & cave-mouth bounce lighting for Maya Sabha / Hastinapur
colonnade sets. Photorealistic 6th-century Chalukyan rock-cut terracotta sandstone architecture: monolithic pillars
with carved brackets leading into velvety umber cave sanctum shadows."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Chalukyan Rock-Cut Sandstone Colonnade and Cave Bounce"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Monolithic carved terracotta sandstone pillars with sculpted bracket capitals", src="original_shot_description / story_purpose", tags=["pillars"], min=0.14),
    dict(item="Deep rock-cut cave walls, cliff overhang, and shaded corridor ceiling", src="original_shot_description / lighting_plan", tags=["cave"], min=0.22),
    dict(item="Carved stone relief shrine inside the dark sanctum end", src="style camera_angle", tags=["shrine"], min=0.025, where="center"),
    dict(item="Sunlit terracotta sandstone veranda floor fading into cave shadow", src="lighting_plan / palette", tags=["ground"], min=0.12, where="lower_third"),
    dict(item="Eye-level architectural walkthrough down the colonnade", src="camera_plan / style", cam=dict(lens_max=36, z_min=1.2, z_max=2.0)),
    dict(item="Warm terracotta bounce sunlight from cave mouth fading into velvety umber interior shadow", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: "partial: harsh warm sun from the mouth lays a bright ochre patch across the floor and the near pillars, falling off into deep umber down the colonnade to a dim relief shrine; the square Badami-style pillars now show base relief panels, medallion blocks, kalasha cushions and bracket capitals, but the carving is blocky and shallow, the cool interior ambient barely reads and the near pillar faces are a little flat",
}


def build(k):
    import _agent2 as A
    import _agent1 as a1

    k.render_setup(samples=20, style="photoreal", exposure=-0.35)
    k.world_sky(zenith=(0.24, 0.44, 0.68), horizon=(0.74, 0.68, 0.58), ground=(0.2, 0.12, 0.06), strength=1.0,
                sun_dir=(-0.4, -0.5, 0.55), sun_color=(1.0, 0.84, 0.56), sun_glow=0.8, glow_size=0.012)
    k.sun(azimuth=-30, elevation=26, color=(1.0, 0.8, 0.5), strength=8.0, angle=1.5)

    # Terracotta sandstone floor
    terra_fl = k.mat_noise("terracotta_floor", (0.36, 0.23, 0.14), (0.52, 0.35, 0.22), scale=0.6, rough=0.82, bump=0.45)
    fl = k.plane("cave_floor", 60, 80, (0, 12, 0), terra_fl)
    k.tag(fl, "ground")

    # Monolithic Chalukyan rock-cut pillars with wide carved bracket capitals
    terra_st = k.mat_noise("chalukya_sandstone", (0.5, 0.28, 0.15), (0.66, 0.42, 0.24), scale=0.8, rough=0.78, bump=0.55)
    relief_st = k.mat_noise("chalukya_relief", (0.42, 0.23, 0.12), (0.58, 0.35, 0.19), scale=5.0, rough=0.8, bump=0.8)
    dark_st = k.mat_noise("umber_rock", (0.14, 0.08, 0.05), (0.28, 0.15, 0.08), scale=0.7, rough=0.85, bump=0.65)
    PL = []
    for side in (-1, 1):
        for i, y in enumerate((0.0, 3.8, 7.6, 11.4)):
            px = side * 2.6
            PL.append(a1.chalukya_pillar(k, (px, y, 0.0), 5.4, 0.85, terra_st, relief_st, name=f"rc_{side}_{i}"))
            PL.append(k.box(f"bm_{side}_{i}", (0.85, 3.8, 0.55), (px, y + 1.9, 5.68), terra_st))
    for o in PL:
        k.tag(o, "pillars")

    # Deep rock-cut cave walls, lintel overhang, ceiling & outer cliff rock
    CV = [
        A.cliff_wall((-6.2, 8.0, 3.8), size=(5.5, 24.0, 9.0), m=dark_st, seed=1, name="cave_wallL", strength=1.2, noise=2.5),
        A.cliff_wall((6.2, 8.0, 3.8), size=(5.5, 24.0, 9.0), m=dark_st, seed=2, name="cave_wallR", strength=1.2, noise=2.5),
        k.box("cave_ceiling", (14.0, 26.0, 2.4), (0.0, 9.5, 7.1), dark_st),
        k.box("cave_back", (12.0, 1.2, 7.5), (0.0, 15.8, 3.5), dark_st),
        k.box("mouth_overhang", (16.0, 1.6, 3.0), (0.0, -3.4, 6.6), dark_st),  # rock-cut lip over the cave mouth
    ]
    for o in CV:
        k.tag(o, "cave")

    # Carved sandstone relief shrine at sanctum end
    sh = k.guardian_statue((0.0, 13.8, 0.0), h=4.6, m=terra_st, face=0, weapon="gada", name="sanctum_relief")
    fr1 = k.pillar((-1.4, 13.4, 0.0), h=3.8, r=0.32, m=terra_st, bands=5, name="sh_fL")
    fr2 = k.pillar((1.4, 13.4, 0.0), h=3.8, r=0.32, m=terra_st, bands=5, name="sh_fR")
    for o in (sh, fr1, fr2):
        k.tag(o, "shrine")

    # Warm bounce sunlight from cave mouth fading inward
    k.light("AREA", (0.0, -3.5, 0.6), color=(1.0, 0.8, 0.58), energy=110, size=4.5, target=(0, 6.0, 2.5)).visible_camera = False
    k.light("AREA", (0.0, 2.0, 6.2), color=(0.55, 0.66, 0.88), energy=90, size=6.0, target=(0, 4.0, 0.0)).visible_camera = False
    k.light("SPOT", (-2.5, -4.5, 3.2), color=(1.0, 0.84, 0.56), energy=1400, size=0.6, target=(0.0, 4.0, 2.2), spot=50)

    k.camera((0.0, -5.4, 1.55), (0.0, 10.0, 2.25), lens=27)
    k.post(mist=(6, 32, (0.06, 0.035, 0.02), 0.5), bloom=0.3, contrast=12, saturation=1.18, vignette=0.28)
