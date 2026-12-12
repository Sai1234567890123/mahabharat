"""CON-0198 Rough 2D key-animation combat cut: dust-choked desert arena clash with radial dust plumes and upward punch trail."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Dust-Choked Arena Clash & Radial Plumes"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero warrior driving upward strike in dusty arena", src="description / style", tags=["hero"], min=0.03),
    dict(item="Armored opponent launched upward by strike with rolling debris spheres", src="style (shot_scale/vfx)", tags=["opponent"], min=0.015),
    dict(item="Massive billowing radial dust plumes across arena ground", src="style (vfx_elements)", tags=["dust"], min=0.06, where="bottom"),
    dict(item="Upward punch air-trails and 2D lightning streaks", src="style (vfx_elements)", tags=["vfx"], min=0.01),
    dict(item="Eye-level / low-angle arena clash framing", src="camera", cam=dict(lens_max=36, z_max=1.3)),
    dict(item="Warm coral-orange backfire rim light cutting through dust-choked haze", src="lighting", visual=True),
    dict(item="Loose rough 2D key-animation grey/cream cel look with fiery aftermath accents", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import moves
    import _agent3
    rnd = random.Random(198)
    k.render_setup(samples=20, style="anime", exposure=-0.05)
    k.world_sky(zenith=(0.24, 0.22, 0.22), horizon=(0.78, 0.54, 0.34), ground=(0.25, 0.20, 0.16), strength=0.75)

    # Dust-choked desert arena ground
    k.ground(size=220, c1=(0.38, 0.31, 0.24), c2=(0.54, 0.44, 0.34), scale=1.4, rough=0.92, bump=0.35)

    # Hero driving upward strike
    kar = k.hero("karna", (-0.85, 0.2, 0.0), face=-68, pose_name="sword_draw", tag_name="hero")
    moves.arm(kar, "R", (-0.1, -0.45, -0.1), (0.3, -0.65, 0.6), (0.45, -0.7, 1.0))
    kar.turn("chest", "X", -14, keep=True)
    kar.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Opponent knocked upward + rolling rigid debris spheres
    opp = k.kit("krk_kaurava_soldier_b", (0.85, 0.4, 1.25), face=65, scale=1.08,
                m=k.mat("opp_grey", (0.22, 0.22, 0.25), rough=0.55))
    opp.rotation_euler = (math.radians(-42), math.radians(-30), math.radians(65))
    k.tag(opp, "opponent")
    sph_m = k.mat("debris_stone", (0.32, 0.28, 0.24), rough=0.7)
    for i, sx in enumerate((-1.8, -0.3, 1.4, 2.2)):
        k.tag(k.sphere(f"debris_{i}", rnd.uniform(0.14, 0.24), (sx, rnd.uniform(-0.8, 1.2), 0.18), sph_m, seg=12), "opponent")

    # Massive radial dust plumes
    dust_m = k.mat("arena_dust", (0.64, 0.58, 0.50), rough=0.92)
    for i in range(16):
        ang = 2 * math.pi * i / 16
        dist = rnd.uniform(0.8, 2.8)
        d = k.sphere(f"dust_{i}", rnd.uniform(0.35, 0.72),
                     (math.cos(ang) * dist, 0.3 + math.sin(ang) * dist * 0.45, 0.25 + rnd.uniform(0, 0.35)),
                     dust_m, seg=12, scale=(1.2, 0.9, 0.75))
        k.tag(d, "dust")

    # Upward punch air-trails & 2D lightning streaks
    up_tr = k.smear((0.0, 0.25, 1.25), 0.9, -45, 95, width=0.22, color=(1.0, 0.92, 0.75), strength=9.0,
                    plane_rot=(85, 0, -5), name="punch_trail")
    b1 = _agent3.lightning_bolt(k, (0.05, 0.2, 1.35), (1.6, 0.5, 2.55), width=0.04, jitter=0.18, segs=10,
                                color=(0.45, 0.9, 1.0), strength=12.0, up=(0, -1, 0), seed=3, name="arc1")
    b2 = _agent3.lightning_bolt(k, (0.05, 0.2, 1.35), (-1.4, 0.4, 2.4), width=0.035, jitter=0.18, segs=10,
                                color=(1.0, 0.52, 0.18), strength=12.0, up=(0, -1, 0), seed=4, name="arc2")
    for o in (up_tr, b1, b2):
        o.visible_shadow = False
        k.tag(o, "vfx")

    k.sun(azimuth=155, elevation=16, color=(1.0, 0.48, 0.18), strength=4.2, angle=6.0)
    k.light("AREA", (0.0, -3.5, 3.0), color=(0.82, 0.86, 0.92), energy=380, size=4.0, target=(0.0, 0.3, 1.2))

    k.camera((0.0, -5.2, 0.95), (0.0, 0.5, 1.25), lens=28)
    k.post(mist=(10, 55, (0.62, 0.44, 0.32), 0.45), bloom=0.55, bloom_threshold=0.85, posterize=12, ink=0.95,
           ink_color=(0.06, 0.05, 0.05), contrast=8, vignette=0.25)
