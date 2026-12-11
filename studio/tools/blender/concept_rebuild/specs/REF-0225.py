"""REF-0225 Ashwatthama's ambush landing (reel rebuild, original scene): a dark-cloaked Ashwatthama drops into a sunlit
overgrown temple courtyard in a three-point landing, his crimson eyes and blade glowing, a radial dust shockwave and
cracked crater rim around him, a Pandava shield-wall of soldiers recoiling among vine-draped sandstone columns; low
wide impact angle, harsh midday sun (9:16)."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Ashwatthama's Ambush Landing"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark cloaked figure in a crouched impact landing at centre", src="start_beats", tags=["wraith"], min=0.03),
    dict(item="Glowing crimson eyes and blade", src="vfx_elements / palette", tags=["crimson"], min=0.002),
    dict(item="Radial ground-impact dust shockwave and crater rubble", src="vfx_elements / blender_tasks", tags=["dust"], min=0.05),
    dict(item="Armoured shield-wall warriors watching", src="start_beats", tags=["warriors"], min=0.03),
    dict(item="Crumbling vine-draped sandstone columns of the temple ruin", src="atmosphere / blender_tasks", tags=["ruins"], min=0.12),
    dict(item="Stone courtyard ground", src="start_beats", tags=["courtyard"], min=0.1),
    dict(item="Low wide landing/impact angle", src="camera_angle", cam=dict(z_max=1.2, lens_max=28)),
    dict(item="Harsh midday sun with crisp shadows, dust softening the backlight", src="lighting", visual=True),
    dict(item="Dusty sandstone beige, charcoal cloak, olive moss, pale sky, vivid crimson glow", src="palette", visual=True),
]
VISUAL = {7: "partial: hard high sun with crisp shadows on columns and tilted slabs; dust reads as oversized white grit flecks, not soft backlit clouds",
          8: "pass: sandstone beige ruins, charcoal cloaked kneeling figure, olive moss/canopy, pale sky, vivid crimson eyes and blade trail; foreground slabs are a little too large"}
CAM = (0.4, -0.4, 0.8)


def build(k):
    import random
    import _agent3
    rnd = random.Random(3)
    k.render_setup(samples=20, style="photoreal", exposure=0.1)
    k.world_sky(zenith=(0.3, 0.5, 0.75), horizon=(0.75, 0.8, 0.82), ground=(0.4, 0.33, 0.25), strength=1.0)
    k.sun(azimuth=160, elevation=62, color=(1.0, 0.95, 0.85), strength=6.0, angle=1.0)
    paving = k.mat_noise("paving", (0.38, 0.3, 0.2), (0.62, 0.5, 0.36), scale=1.5, rough=0.9, bump=0.6)
    k.tag(k.plane("courtyard", 120, 120, (0, 20, 0), paving), "courtyard")
    # crater rim: broken slabs pushed up in a ring + dust ring
    sand = k.mat_noise("sandstone", (0.45, 0.34, 0.22), (0.7, 0.58, 0.42), scale=2, rough=0.9, bump=0.5)
    D = []
    for i in range(16):
        a = 2 * math.pi * i / 16 + rnd.uniform(-0.1, 0.1)
        D.append(k.box(f"slab{i}", (rnd.uniform(0.5, 0.9), 0.5, 0.12), (math.cos(a) * 1.5, 3 + math.sin(a) * 1.3, 0.12), sand,
                       rot=(rnd.uniform(-25, 25), rnd.uniform(15, 35) * (1 if math.cos(a) > 0 else -1), math.degrees(a))))
    # (preview 3: the solid dust-ring tori read as a white plinth hiding the landing; removed, not re-rendered)
    for o in _agent3.rocks(k, (0, 3, 0.1), (2.2, 2.0), 10, r=(0.12, 0.3), m=sand, seed=4, name="debris"):
        D.append(o)
    D.append(k.motes((0, 3, 1.0), (4, 2.5, 1.0), n=300, r=(0.02, 0.06), color=(0.85, 0.72, 0.55), strength=0.8, seed=2,
                     name="grit"))
    for o in D:
        k.tag(o, "dust")
    # Ashwatthama: dark silhouette in a crouched landing, crimson eyes and blade
    cloak = k.silhouette_mat("cloak", (0.025, 0.022, 0.022))
    k.hero("arjuna", (0, 3, 0), face=0, pose_name="kneel", silhouette=cloak, tag_name="wraith", scale=1.15)
    _agent3.no_hero_subsurf()
    red = k.emission("crimson", (1.0, 0.08, 0.12), 40)
    C = [k.sphere("eye_l", 0.04, (-0.06, 2.68, 1.36), red, seg=8), k.sphere("eye_r", 0.04, (0.06, 2.68, 1.36), red, seg=8),
         k.sword((0.55, 2.6, 0.15), length=1.1, m=k.emission("blade_red", (1.0, 0.1, 0.12), 25), rot=(15, 30, 0), name="blade"),
         _agent3.streak(k, "blade_trail", [(1.4, 2.4, 1.6), (1.1, 2.3, 0.9), (0.6, 2.5, 0.25)], [0.04, 0.16, 0.06],
                        k.glow_falloff("trail_m", (1.0, 0.1, 0.12), 8, 1.5), CAM)]
    for o in C:
        k.tag(o, "crimson")
    k.light("POINT", (0, 2.6, 1.2), color=(1.0, 0.1, 0.1), energy=15, size=0.1)
    # Pandava shield-wall recoiling at the sides
    W = k.soldier_line(-3.4, -1.3, 4.4, 4, kind="krk_pandava_archer", seed=1, face=-120, tag_name="warriors") + \
        k.soldier_line(1.3, 3.5, 4.8, 4, kind="krk_pandava_archer_b", seed=2, face=120, tag_name="warriors")
    # vine-draped ruin columns and a broken colonnade behind
    moss = k.mat_noise("moss_sand", (0.3, 0.3, 0.15), (0.6, 0.52, 0.36), scale=2, rough=0.9, bump=0.6)
    vine = k.mat("vine", (0.18, 0.26, 0.08), 0.8)
    R = []
    for i, (x, y, h) in enumerate(((-2.6, 2.0, 7), (2.8, 2.4, 6), (-4.5, 11, 8), (-1.5, 12, 6.5), (1.8, 12, 8), (4.8, 11, 5))):
        R.append(k.pillar((x, y, 0), h=h, r=0.5, m=moss, name=f"column{i}"))
        for j in range(3):
            R.append(k.cyl(f"vine{i}_{j}", 0.03, h * rnd.uniform(0.4, 0.8), (x + rnd.uniform(-0.5, 0.5), y - 0.45, h * 0.3),
                           vine, seg=5))
    R.append(k.box("lintel", (7.5, 0.9, 0.8), (-0.0, 12, 8.6), moss, rot=(0, 4, 0)))
    R.append(k.box("back_wall", (30, 1.5, 5), (0, 16, 2.5), sand))
    R.extend(k.tree((-6, 17, 4), h=9, trunk_r=0.5, canopy_r=5, bark=vine, leaf=k.mat("leaf", (0.2, 0.3, 0.1), 0.8), seed=2))
    for o in R:
        k.tag(o, "ruins")
    k.camera(CAM, (0.0, 4.0, 1.4), lens=24)
    k.post(mist=(12, 40, (0.8, 0.72, 0.6), 0.45), bloom=0.6, bloom_threshold=0.9, vignette=0.25, saturation=1.0,
           contrast=10, grain=0.03)
