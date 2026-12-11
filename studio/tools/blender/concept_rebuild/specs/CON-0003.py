"""CON-0003 Colossal Vedic Gate Guardian Scale Shot (Hastinapur)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Colossal Vedic Gate Guardian Scale Shot"
CHECKLIST = [
    dict(item="Monumental carved sandstone & bronze Vedic guardians", src="description", tags=["guardians"], min=0.12),
    dict(item="Hastinapur gate between the guardians", src="assets", tags=["gate"], min=0.03),
    dict(item="Foreground foliage / pillar the camera tilts past", src="description", tags=["foliage", "fg_pillar"], min=0.02),
    dict(item="Tiny foreground crowd / guards for scale", src="animation", tags=["crowd"], min=0.002),
    dict(item="24 mm steep upward tilt", src="camera", cam=dict(lens_max=26, pitch_min=14)),
    dict(item="Cream-blue sky", src="camera / palette", visual=True),
    dict(item="Crisp morning sun key with soft atmospheric haze", src="lighting", visual=True),
    dict(item="Light golden dust motes", src="vfx", tags=["motes"], min=0.0005),
]
TARGET_CELL = (1, 5)
VISUAL = {5: "pass: deep blue zenith fading to cream at the horizon, as in the reel's Bali sky",
          6: "partial: side morning key gives some modelling on the statues, haze is light; statues are smooth blob primitives, not carved"}
# Note: preview 3 used an off-centre camera that hid the left guardian behind the fg pillar and lost the motes; the camera
# was reverted to preview 2 (6/6 auto, vs_target_cell 36.4) and the motes enlarged. This final combination is not previewed.


def build(k):
    import _agent1 as a1  # noqa: F401
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.3, 0.75), horizon=(0.85, 0.86, 0.82), ground=(0.4, 0.38, 0.3), strength=1.0,
                sun_dir=Vector((-0.6, -0.5, 0.35)).normalized(), sun_color=(1.0, 0.9, 0.7), sun_glow=2.0, glow_size=0.02)
    k.sun(azimuth=-105, elevation=24, color=(1.0, 0.92, 0.78), strength=4.5)       # crisp morning key, front-left
    k.ground(c1=(0.3, 0.36, 0.18), c2=(0.45, 0.48, 0.28), scale=0.4)
    stone = k.mat_noise("sandstone_ivory", (0.62, 0.57, 0.48), (0.78, 0.74, 0.64), scale=2.5, rough=0.75, bump=0.5)
    bronze = k.mat("bronze_gold", (0.75, 0.52, 0.22), rough=0.35, metal=1.0)
    dark = k.mat_noise("volcanic_grey", (0.12, 0.12, 0.12), (0.25, 0.24, 0.22), scale=3, rough=0.9)
    # colossal guardians flanking the gate, slightly turned inward
    gs = []
    for sx in (-1, 1):
        g = k.guardian_statue((sx * 13, 22, 3.0), h=34, m=stone, face=-sx * 12)
        k.tag(g, "guardians")
        gs.append(g)
        crown = k.cyl(f"crown_gold{sx}", 2.1, 3.0, (sx * 13, 22, 3.0 + 34 * 25.4 / 30), bronze, seg=16, r2=0.9)
        k.tag(crown, "guardians")
        plinth = k.box(f"rock_plinth{sx}", (14, 14, 3.0), (sx * 13, 22, 1.5), dark)
        k.tag(plinth, "gate")
    # gate: two towers + arched lintel + small spire
    for sx in (-1, 1):
        k.tag(k.box(f"gate_tower{sx}", (4.5, 5, 22), (sx * 5.5, 30, 11), stone), "gate")
        k.tag(k.spire((sx * 5.5, 30, 22), h=10, r=2.2, m=stone, tiers=7, name=f"tower_spire{sx}"), "gate")
    k.tag(k.box("gate_lintel", (15, 5, 4), (0, 30, 20), stone), "gate")
    k.tag(k.arch((-3.3, 30, 13), (3.3, 30, 13), 4.5, 1.2, m=bronze, name="gate_arch", pointed=0.3), "gate")
    k.tag(k.spire((0, 30, 22), h=14, r=3.0, m=stone, tiers=9, name="gate_spire"), "gate")
    k.tag(k.box("gate_door", (6.6, 0.4, 13), (0, 30.5, 6.5), k.mat("door_dark", (0.06, 0.04, 0.03))), "gate")
    # trees behind (dark green masses like the reel)
    bark = k.mat("bark", (0.12, 0.09, 0.06))
    leaf = k.mat_noise("leaf_dark", (0.04, 0.09, 0.03), (0.1, 0.18, 0.06), scale=3, rough=0.8)
    for i, (x, y) in enumerate([(-30, 42), (28, 44), (-12, 50), (14, 52), (-45, 30), (45, 34), (-22, 36), (24, 36)]):
        k.tree((x, y, 0), h=19, canopy_r=12, bark=bark, leaf=leaf, seed=i, name=f"bgtree{i}")
    # foreground: carved pillar at the left edge + foliage bushes along the bottom
    fgp = k.pillar((-4.6, -9, 0), h=9, r=0.55, m=stone, name="fg_pillar")
    k.tag(fgp, "fg_pillar")
    leaf_l = k.mat_noise("leaf_fg", (0.08, 0.2, 0.05), (0.2, 0.38, 0.1), scale=5, rough=0.7)
    import random
    rnd = random.Random(7)
    bushes = []
    for i in range(14):
        x = rnd.uniform(-9, 9)
        bushes.append(k.sphere(f"bush{i}", rnd.uniform(0.45, 0.9), (x, rnd.uniform(-11, -7), 0.15), leaf_l, seg=12,
                               scale=(1.4, 1, 0.8)))
    b = k.join(bushes, "fg_bushes")
    k.displace(b, 0.35, 0.15, 3)
    k.tag(b, "foliage")
    for i in range(6):
        f = k.fern_card((rnd.uniform(-8, 8), rnd.uniform(-9.5, -7.5), 0), size=1.8, m=leaf_l, seed=i, name=f"fern{i}",
                        rot=(90, 0, rnd.uniform(-30, 30)))
        k.tag(f, "foliage")
    # tiny guards / crowd at the gate foot for scale
    crowd_m = k.mat("crowd_cloth", (0.85, 0.82, 0.75), rough=0.8)
    k.soldier_line(-7, 7, 9, 11, kind="krk_pandava_archer", m=crowd_m, seed=3, jitter=1.2, scale=0.85, tag_name="crowd")
    # golden dust motes in the sun
    k.tag(k.motes((0, 6, 8), (14, 10, 8), n=260, r=(0.025, 0.05), color=(1.0, 0.75, 0.35), strength=5.0, seed=2), "motes")
    k.camera((1.5, -17, 1.0), (1.5, 22, 12.0), lens=24)
    k.post(mist=(30, 200, (0.85, 0.86, 0.85), 0.12), bloom=0.3, vignette=0.15, contrast=6)
