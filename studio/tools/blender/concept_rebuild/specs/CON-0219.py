"""CON-0219 Wide ensemble 1-vs-3 rooftop melee: bright white hero surrounded by three peach/grey attackers on slate concrete."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "1-vs-3 Rooftop Ensemble Combat Orbit"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bright crisp white lead hero clearly readable at center", src="lighting_plan / style", tags=["hero"], min=0.025, where="center"),
    dict(item="Three muted peach and cool-grey attackers surrounding hero", src="description / lighting_plan", tags=["attackers"], min=0.045),
    dict(item="Desaturated urban concrete rooftop arena and parapet edge", src="lighting_plan / style", tags=["rooftop"], min=0.35),
    dict(item="Minimal yellow ground-impact dust splashes", src="style (vfx_elements)", tags=["dust"], min=0.002),
    dict(item="Elevated 3/4 spatial orbit framing showing all four fighters on floor plane", src="camera_plan / style", cam=dict(lens_max=34, pitch_max=-5)),
    dict(item="Clean uniform overcast rooftop daylight separating white vs peach/grey values", src="lighting_plan / style", visual=True),
    dict(item="Stylized cel-shaded 3D previs look with crisp black outlines", src="style / palette", visual=True),
]
VISUAL = {5: "pass: even overcast light, white hero clearly separated from two peach and one cool-grey attacker on slate concrete", 6: "pass: cel-shaded previs with crisp black ink outlines and flat values; the yellow dust splashes read as pale flat discs"}


def build(k):
    import _agent5
    import bpy
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=-0.05)
    k.world_sky(zenith=(0.48, 0.52, 0.56), horizon=(0.64, 0.67, 0.70), ground=(0.28, 0.30, 0.32), strength=0.75)

    # Desaturated slate-grey concrete rooftop arena & urban skyline parapet
    conc = k.mat_noise("rooftop_conc", (0.28, 0.30, 0.32), (0.38, 0.40, 0.42), scale=1.8, rough=0.88, bump=0.2)
    parapet = k.mat("parapet_grey", (0.22, 0.24, 0.26), rough=0.85)
    roof_objs = [
        k.plane("rooftop_floor", 32, 32, (0, 2, 0), conc),
        k.box("parapet_back", (26, 0.6, 1.1), (0, 8.5, 0.55), parapet),
        k.box("parapet_L", (0.6, 20, 1.1), (-11, 2, 0.55), parapet),
        k.box("parapet_R", (0.6, 20, 1.1), (11, 2, 0.55), parapet),
        _agent5.city_blocks_z(k, (0, 34, -14), (24, 14), n=28, h=(8, 22), m=k.mat("dist_city", (0.26, 0.28, 0.32), 0.9), seed=4),
    ]
    for o in roof_objs:
        k.tag(o, "rooftop")

    # Central crisp white lead hero
    white_gi = k.mat("hero_white_gi", (0.90, 0.91, 0.93), rough=0.65, spec=0.2)
    hero = k.hero("arjuna", (0.0, 1.5, 0.0), face=-22, pose_name="sword_draw", tag_name="hero", silhouette=white_gi)
    hero.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Three surrounding attackers in muted warm peach and cool light-grey uniforms
    peach_m = k.mat("attacker_peach", (0.68, 0.46, 0.38), rough=0.7)
    grey_m = k.mat("attacker_grey", (0.42, 0.45, 0.49), rough=0.7)
    for (ax, ay, af, m) in ((-1.9, 1.0, -78, peach_m), (1.9, 1.3, 82, grey_m), (0.6, 3.6, 165, peach_m)):
        att = k.kit("krk_kaurava_soldier", (ax, ay, 0.0), face=af, scale=1.02, m=m)
        k.tag(att, "attackers")

    # Minimal yellow ground-impact dust splashes
    dust_m = k.emission("yellow_splash", (0.95, 0.85, 0.32), 3.0)
    for i, (dx, dy) in enumerate(((-0.7, 1.2), (0.8, 1.8), (0.2, 2.3))):
        sp = k.disc(f"impact_splash_{i}", 0.32, (dx, dy, 0.03), dust_m, seg=12)
        sp.visible_shadow = False
        k.tag(sp, "dust")

    # Uniform overcast daylight with crisp directional ground shadow
    k.sun(azimuth=-42, elevation=56, color=(0.98, 0.98, 1.0), strength=2.8, angle=10.0)
    k.light("AREA", (0.0, -4.0, 6.0), color=(0.86, 0.90, 0.95), energy=500, size=6.0, target=(0.0, 1.5, 1.0))

    k.camera((0.3, -3.0, 2.4), (0.0, 1.6, 0.9), lens=28)
    k.post(bloom=0.2, bloom_threshold=0.95, posterize=14, ink=1.0, ink_color=(0.03, 0.03, 0.04), contrast=6, vignette=0.15)
