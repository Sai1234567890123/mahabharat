"""CON-0087 Steep Canyon River Vertigo Tilt (Kurukshetra, ChariotDuel). Anime canyon look of REF-0029 F1: a steep 24 mm
downward pan along a sheer lavender-slate canyon wall to a thin bright river ribbon far below in the lower corner."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Steep Canyon River Vertigo Tilt"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Huge sheer canyon stone walls dominate the frame", src="description / assets", tags=["cliff"], min=0.45),
    dict(item="Bright thin mountain river ribbon in the lower corner far below", src="description / assets", tags=["river"], min=0.002,
         where="lower_third"),
    dict(item="Forest-green foliage clinging to the rims and ledges", src="palette", tags=["foliage"], min=0.01),
    dict(item="Tiny warrior braking down the far wall with a white dust-friction plume (scale)", src="animation / vfx", tags=["streak", "figure"], min=0.002),
    dict(item="Steep 24 mm downward pan", src="camera", cam=dict(lens_max=26, pitch_max=-45)),
    dict(item="Bright flat anime daylight, crisp crevice shadows, lavender-slate rock, cool mountain haze", src="lighting / palette", visual=True),
    dict(item="Dizzying vertical altitude", src="vfx", visual=True),
]
VISUAL = {5: "fail: lavender-slate rock and white haze dominate but the wall fills the frame at a skewed angle; river is a thin pale line, no crisp crevice read", 6: "fail: frame reads as abstract rock facets; the tiny braking warrior is not visible (needs a re-framed camera, not a tweak)"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.25, 0.5, 0.95), horizon=(0.74, 0.84, 0.98), ground=(0.45, 0.5, 0.6), strength=1.3)
    k.sun(azimuth=72, elevation=58, color=(1, 0.97, 0.92), strength=4.0, angle=0.5)
    rock = k.mat_noise("rock", (0.5, 0.47, 0.6), (0.34, 0.32, 0.46), scale=0.06, rough=0.9, bump=0.8)
    rock2 = k.mat_noise("rock2", (0.55, 0.5, 0.62), (0.36, 0.33, 0.48), scale=0.04, rough=0.9, bump=0.8)
    # canyon running along +Y, floor 320 m below the rim
    L = A.cliff_wall((-38, 160, -160), size=(36, 520, 340), m=rock2, strength=14, noise=16, seed=1, name="wallL")
    R = A.cliff_wall((70, 160, -160), size=(36, 520, 340), m=rock, strength=9, noise=22, seed=2, name="wallR")
    for o in (L, R):
        o.modifiers["sub0"].levels = 4; o.modifiers["sub0"].render_levels = 7
        k.tag(o, "cliff")
    rnd = random.Random(4)
    # canyon floor with the river ribbon
    k.ground(size=2000, c1=(0.3, 0.38, 0.3), c2=(0.38, 0.44, 0.34), scale=0.03, loc=(0, 0, -330), bump=0.0)
    water = k.emission("river_m", (0.55, 0.95, 1.0), 2.2)
    pts = [Vector((-6 + 5 * math.sin(t * 0.03), t, -329.5)) for t in range(-40, 700, 20)]
    k.tag(k.ribbon("river", pts, [9.0] * len(pts), water), "river")
    # foliage on the rims and a few ledges
    leaf = k.mat_noise("leaf", (0.1, 0.38, 0.12), (0.2, 0.55, 0.16), scale=0.3, rough=0.85, bump=0.4)
    bl = []
    for i in range(90):
        side = -1 if i % 2 else 1
        x = (-24 if side < 0 else 50) + rnd.uniform(-6, 6) * -side
        bl.append(k.sphere(f"bush{i}", rnd.uniform(2.5, 5), (x, rnd.uniform(-20, 420), 10 + rnd.uniform(-1, 2)), leaf, seg=10,
                           scale=(1.2, 1.2, 0.8)))
    for i in range(20):
        bl.append(k.sphere(f"ledge{i}", rnd.uniform(1.5, 3), (-19, rnd.uniform(0, 300), rnd.uniform(-40, -250)), leaf, seg=8,
                           scale=(0.8, 1.6, 0.6)))
    fol = k.join(bl, "foliage")
    k.displace(fol, 1.0, 1.5, 1)
    k.tag(fol, "foliage")
    # tiny figure far down the opposite wall, blade dragged into the stone: a long white dust-friction scrape above it
    fig = k.kit("krk_pandava_archer", (-10.6, 120, -150), 90, 1.6, k.mat("fig_m", (0.6, 0.22, 0.08), rough=0.7))
    fig.rotation_euler = (0, math.radians(12), math.radians(90))
    k.tag(fig, "figure")
    white = k.glow_falloff("streak_m", (1, 1, 1), 3.0, 0.8)
    st = k.ribbon("streak", [Vector((-10.3, 120 - 0.4 * t, -147 + 7.0 * t)) for t in range(14)], [0.6 + 0.35 * t for t in range(14)],
                  white, up=(1, 0, 0))
    st.visible_shadow = False
    k.tag(st, "streak")
    puffs = k.glow_falloff("dust_m", (0.95, 0.95, 1.0), 1.6, 1.2)
    pf = [k.sphere(f"puff{i}", 1.2 + 0.6 * i, (-9.5 + 0.6 * i, 120 + rnd.uniform(-1, 1), -146 + 5 * i), puffs, seg=10,
                   scale=(0.5, 1.3, 1.0)) for i in range(6)]
    k.tag(k.join(pf, "puffs"), "streak")
    k.tag(A.speed_lines((20, 60, -40), n=30, spread=(18, 8), length=(12, 30), dirn=(0, 0, 1), strength=1.0, seed=3,
                        name="speedlines"), "streak")
    # camera on the right rim, tilting steeply down across the gorge to the opposite wall and the river at its foot
    k.camera((74, -30, 42), (-20, 95, -150), lens=24, roll=18)
    k.post(mist=(60, 520, (0.66, 0.74, 0.92), 0.6), posterize=10, ink=0.8, saturation=1.1, contrast=6, vignette=0.15)
