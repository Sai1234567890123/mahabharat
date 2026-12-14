"""CON-0217 Tight dynamic action layout (LO): Karna lunging through a crisscrossing astra arrow volley on a grey layout grid."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Crisscrossing Arrow Volley Action Layout"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lunging crowned warrior framed cleanly at center", src="description / story_purpose", tags=["warrior"], min=0.05, where="center"),
    dict(item="Dense crisscrossing diagonal foreground and midground arrow spikes", src="description / camera_plan", tags=["arrows"], min=0.04),
    dict(item="Coral-pink and tangerine cel-FX impact timing arcs", src="lighting_plan / style", tags=["fx"], min=0.01),
    dict(item="Clean grey production layout grid floor and backdrop", src="lighting_plan / style", tags=["grid"], min=0.35),
    dict(item="Steep foreshortened low-angle action layout framing", src="camera_plan", cam=dict(lens_max=30, z_max=1.2)),
    dict(item="Production color-coded lighting (pastel cyan spikes vs coral-pink & orange FX)", src="lighting_plan", visual=True),
    dict(item="Crisp 2D anime layout (LO) aesthetic with red/blue separation lines", src="style / palette", visual=True),
]
VISUAL = {5: "pass: pastel cyan/blue arrow volley crisscrossing a graphite-grey layout grid, coral-pink lunge arc and tangerine/coral impact bursts read as colour-coded FX", 6: "partial: cel-shaded anime LO look with blue ink outlines, grey layout-block chariot in the BG and a clear lunging silhouette; no separate red/blue genga separation lines, the lunge arc is pale coral, and Karna's face turns away from camera"}


def _p_lunge_thrust(h):
    """deep forward lunge: front knee bent, back leg long, sword arm driven forward, off arm flung back, chin up"""
    from moves import arm
    h.move("torso", (0, -0.15, -0.32))
    h.move("foot_ik.L", (0.18, -0.62, 0)); h.move("foot_ik.R", (-0.2, 0.6, 0))
    h.turn("chest", "X", 12, keep=True)
    arm(h, "R", (0.15, -0.9, 0.15), (0.0, -1.0, 0.12), (0.0, -1.0, 0.1))
    arm(h, "L", (0.5, 0.65, -0.25), (0.35, 0.8, 0.05), (0.25, 0.8, 0.1))
    h.fingers("R", 85); h.fingers("L", 30, spread=15)
    h.turn("head", "X", -10)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2  # noqa: F401  registers lunge_strike
    import _agent3
    rnd = random.Random(217)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.52, 0.55, 0.6), horizon=(0.66, 0.68, 0.7), ground=(0.40, 0.42, 0.44), strength=0.7)

    # grey production layout grid floor + far backdrop (graphite tiles, not a white wall)
    grid_m = _agent3.checker_mat("lo_grid", (0.40, 0.42, 0.45), (0.50, 0.52, 0.55), scale=10.0, rough=0.95)
    wall_m = _agent3.checker_mat("lo_wall", (0.46, 0.48, 0.52), (0.52, 0.54, 0.58), scale=6.0, rough=0.95)
    k.tag(k.plane("lo_floor", 60, 60, (0, 14, -0.01), grid_m), "grid")
    k.tag(k.plane("lo_wall", 70, 24, (0, 30, 9), wall_m, rot=(90, 0, 0)), "grid")

    # grey layout-block enemy chariots in the BG (Arjuna's side of the volley)
    lay_m = k.mat("lo_block", (0.30, 0.32, 0.36), rough=0.9)
    for loc, f in (((-4.6, 12.0, 0), 25), ((5.2, 15.0, 0), -20)):
        k.tag(k.kit("krk_rank_chariot", loc, face=f, m=lay_m), "grid")

    # lunging warrior, three-quarter, framed whole at centre
    k.POSES["lunge_thrust"] = _p_lunge_thrust
    war = k.hero("karna", (0.0, 0.6, 0.0), face=-55, pose_name="lunge_thrust", tag_name="warrior")
    war.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    steel = k.mat("lo_steel", (0.75, 0.8, 0.86), rough=0.3, metal=0.8)
    k.tag(_agent2.hold_sword(war, "R", length=1.0, m=steel, name="lo_sword")[0], "warrior")

    # crisscrossing arrow volley: two diagonal flights (from upper left and upper right) + arrows spiked in the ground.
    cyan_m = k.mat("lo_cyan", (0.55, 0.85, 1.0), rough=0.5, emit=(0.45, 0.78, 0.98), emit_strength=0.9)
    blue_m = k.mat("lo_blue", (0.30, 0.55, 0.90), rough=0.5, emit=(0.25, 0.5, 0.9), emit_strength=0.5)
    cam = Vector((0.6, -2.6, 0.6))
    camo = k.camera(tuple(cam), (0.0, 0.6, 1.1), lens=26, roll=-9)
    bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene

    def hides_hero(pts):
        for q in pts:
            v = world_to_camera_view(sc, camo, q)
            if 0.36 < v.x < 0.64 and 0.12 < v.y < 0.98 and v.z < 4.6:
                return True
        return False
    n_ok = 0
    tries = 0
    while n_ok < 18 and tries < 600:
        tries += 1
        side = 1 if n_ok % 2 else -1
        y = rnd.uniform(1.6, 7.0)
        p0 = Vector((side * rnd.uniform(1.8, 4.0), y, rnd.uniform(1.4, 3.6)))
        p1 = p0 + Vector((-side * rnd.uniform(1.6, 2.6), rnd.uniform(-0.4, 0.4), -rnd.uniform(0.6, 1.6)))
        if hides_hero([p0.lerp(p1, t / 10) for t in range(11)]):
            continue
        a = k.arrow(p0, p1, r=0.013, m=cyan_m if n_ok % 3 else blue_m, head_m=cyan_m, name=f"lo_arr_{n_ok}")
        k.tag(a, "arrows")
        n_ok += 1
    # spent arrows spiked in the ground: jagged foreground/midground spikes
    # three big foreground lances slashing diagonally across the frame edges (the LO "whip" vectors)
    for i, (p0, p1) in enumerate((((-1.9, -0.6, 0.0), (-0.9, 0.2, 2.6)), ((2.1, -0.3, 0.0), (1.2, 0.6, 2.8)),
                                  ((-1.6, 0.0, 2.6), (-0.6, 1.2, 1.8)))):
        p0, p1 = Vector(p0), Vector(p1)
        if hides_hero([p0.lerp(p1, t / 10) for t in range(11)]):
            continue
        k.tag(k.arrow(p0, p1, r=0.016, m=blue_m, head_m=cyan_m, name=f"lo_lance_{i}"), "arrows")
    for i in range(12):
        x = rnd.choice((-1, 1)) * rnd.uniform(0.9, 3.4)
        y = rnd.uniform(1.0, 5.5)
        base = Vector((x, y, 0.0))
        tip = base + Vector((rnd.uniform(-0.9, 0.9), rnd.uniform(-0.6, 0.3), rnd.uniform(0.7, 1.3)))
        if hides_hero([base.lerp(tip, t / 6) for t in range(7)]):
            continue
        a = k.arrow(tip, base - (tip - base) * 0.12, r=0.013, m=blue_m, head_m=cyan_m, name=f"lo_spike_{i}")
        k.tag(a, "arrows")

    # coral-pink + tangerine cel-FX timing blotches: lunge arc and arrow-impact bursts (kept low strength so they stay coloured)
    coral = k.emission("fx_coral_m", (1.0, 0.38, 0.42), 1.6)
    tang = k.emission("fx_tang_m", (1.0, 0.52, 0.12), 1.6)
    fx = [k.smear((-0.3, 0.2, 1.2), 1.0, 200, 320, width=0.2, color=(1.0, 0.40, 0.45), strength=1.7,
                  plane_rot=(78, 0, -30), name="fx_lunge")]
    for i, (c, m) in enumerate((((-1.7, 1.4, 0.05), tang), ((1.9, 2.2, 0.05), coral), ((-2.4, 4.0, 1.2), coral),
                                ((2.6, 3.2, 1.9), tang))):
        fx.append(_agent3.starburst(k, c, 9, r=(0.25, 0.7), w=0.09, m=m, cam=tuple(cam), seed=30 + i, name=f"fx_hit{i}"))
    for o in fx:
        o.visible_shadow = False
        k.tag(o, "fx")

    k.sun(azimuth=30, elevation=45, color=(1.0, 0.97, 0.93), strength=2.0, angle=6.0)
    k.light("AREA", (2.5, -2.0, 2.5), color=(0.80, 0.90, 1.0), energy=120, size=3.0, target=(0.0, 0.6, 1.2))

    k.post(bloom=0.2, bloom_threshold=0.95, posterize=12, ink=0.75, ink_color=(0.12, 0.18, 0.42), contrast=8, vignette=0.12)
