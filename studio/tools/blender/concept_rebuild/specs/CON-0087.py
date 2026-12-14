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
    dict(item="Tiny warrior braking down the wall with a white dust-friction plume (scale)", src="animation / vfx", tags=["streak", "figure"], min=0.001),  # tiny scale figure ~40 m away: 0.002 would make him not tiny
    dict(item="Steep 24 mm downward pan", src="camera", cam=dict(lens_max=26, pitch_max=-45)),
    dict(item="Bright flat anime daylight, crisp crevice shadows, lavender-slate rock, cool mountain haze", src="lighting / palette", visual=True),
    dict(item="Dizzying vertical altitude", src="vfx", visual=True),
]
VISUAL = {5: "partial: bright flat anime light on faceted lavender-slate rock with ink crevice lines and a pale-cyan river far below; the far wall falls into deep navy shadow and the haze is mild, so less cool mountain mist than asked",
          6: "pass: steep look down a sheer wall with a tiny red warrior and his white friction plume high on the face and the river ribbon a thin line at the canyon foot sell the drop"}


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
    pts = [Vector((-6 + 5 * math.sin(t * 0.03), t, -329.5)) for t in range(-40, 220, 20)]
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
    # camera first, then ray-cast from it onto the displaced walls so the figure, scrape and ledge bushes sit on
    # stone that the camera actually sees (bulges nearer the lens hid them before)
    import bpy
    cam = k.camera((5, -10, 15), (-50, 80, -160), lens=24, roll=-8)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    M = bpy.context.scene.camera.matrix_world
    hw = 18.0 / 24.0; hh = hw * 9.0 / 16.0
    co = M.translation.copy()

    def cast(sx, sy):
        d = (M.to_3x3() @ Vector(((sx - 0.5) * 2 * hw, (0.5 - sy) * 2 * hh, -1.0))).normalized()
        hit, loc, nrm, _i, ob, _m = bpy.context.scene.ray_cast(dg, co, d)
        return (loc, d, ob) if hit else (None, d, None)
    loc, d, _ = cast(0.22, 0.5)
    if loc is None:
        loc = co + d * 45
    fp = loc - d * 7.0
    fig = k.kit("krk_pandava_archer", (fp.x, fp.y, fp.z - 1.8), 90, 2.2, k.mat("fig_m", (0.75, 0.2, 0.06), rough=0.7))
    fig.rotation_euler = (0, math.radians(12), math.radians(90))
    k.tag(fig, "figure")
    white = k.glow_falloff("streak_m", (1, 1, 1), 1.6, 0.8)
    spts = []
    for t in range(8):
        l2, d2, _ = cast(0.215 - 0.004 * t, 0.46 - 0.045 * t)
        spts.append((l2 if l2 is not None else co + d2 * 45) - d2 * 3.0)
    st = k.ribbon("streak", spts, [0.5 + 0.25 * t for t in range(8)], white, up=(1, 0, 0))
    st.visible_shadow = False
    k.tag(st, "streak")
    puffs = k.glow_falloff("dust_m", (0.95, 0.95, 1.0), 1.2, 1.2)
    pf = [k.sphere(f"puff{i}", 0.7 + 0.35 * i, spts[i] + Vector((0.8, rnd.uniform(-1, 1), 0)), puffs, seg=10,
                   scale=(0.6, 1.3, 1.0)) for i in range(5)]
    k.tag(k.join(pf, "puffs"), "streak")
    ledges = []
    for i in range(60):
        l3, d3, ob = cast(rnd.uniform(0.0, 0.5), rnd.uniform(0.05, 0.95))
        if l3 is None or ob is None or not ob.name.startswith("wall") or (l3 - co).length > 170 or (l3 - co).length < 45 or (l3 - fp).length < 8:
            continue
        ledges.append(k.sphere(f"ledgeb{i}", rnd.uniform(1.1, 2.0), l3 - d3 * 0.8, leaf, seg=10, scale=(1.0, 1.3, 0.7)))
        if len(ledges) >= 14:
            break
    if ledges:
        k.tag(k.join(ledges, "ledge_bushes"), "foliage")
    k.post(mist=(60, 520, (0.66, 0.74, 0.92), 0.6), posterize=10, ink=0.8, saturation=1.1, contrast=6, vignette=0.15)
