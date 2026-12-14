"""REF-0218 Mounted archery at full gallop: Arjuna on a galloping horse draws on a charging boar through a snowy
Himalayan pine forest (the Kirata hunt), high-key winter sun, cobalt snow shadows, scarlet ribbon."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna Draws at Full Gallop on the Himalayan Boar (Kirata Hunt)"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Archer at full draw riding a horse", src="middle_beats", tags=["arjuna", "bow"], min=0.003),
    dict(item="Galloping mount under the archer", src="animation_style (gallop-to-release)", tags=["horse"], min=0.04),
    dict(item="Dark boar charging through the trees ahead", src="start/middle beats", tags=["boar"], min=0.004),
    dict(item="Snowy pine forest: trunks and snow-laden branches", src="middle beats / atmosphere", tags=["pines"], min=0.15),
    dict(item="Snow spray kicked up under the hooves", src="vfx_elements", tags=["spray"], min=0.01),
    dict(item="Scarlet ribbon trailing from the arrows", src="vfx_elements / palette", tags=["ribbon"], min=0.002),
    dict(item="Over-the-shoulder side tracking at rider height", src="camera_angle", cam=dict(z_min=1.4, z_max=2.8)),
    dict(item="High-key winter sun, cobalt snow shadows, cerulean sky", src="lighting / palette", visual=True),
]
VISUAL = {7: "pass: high-key winter sun, long cobalt snow shadows, cerulean sky and blue-snow pines; Arjuna is cut by the right edge and the horse rump dominates the lower frame"}
# a3 fix (13 Dec): boars were off frame right (x 8-13); moved into the view lane at y ~14, scale 1.1 -> 1.4.


def build(k):
    import bpy
    import horse_gaits
    import horse_team
    import moves
    import _agent3
    from bows import Bow
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.2)
    k.world_sky(zenith=(0.12, 0.3, 0.85), horizon=(0.55, 0.72, 0.95), ground=(0.7, 0.78, 0.9), strength=1.4)
    k.sun(azimuth=-55, elevation=30, color=(1.0, 0.93, 0.82), strength=5.0, angle=1.5)
    k.ground(c1=(0.82, 0.86, 0.95), c2=(0.95, 0.96, 1.0), scale=0.4, rough=0.7, bump=0.15)
    # forest
    bark = k.mat_noise("bark", (0.35, 0.2, 0.12), (0.55, 0.36, 0.22), scale=3, rough=0.8)
    needle = k.mat("needles", (0.04, 0.09, 0.2), 0.9)
    snow = k.mat("snow", (0.92, 0.95, 1.0), 0.6)
    rnd = random.Random(3)
    P = []
    for i in range(46):
        x, y = rnd.uniform(-14, 26), rnd.uniform(3, 40)
        if abs(y - 14) < 1.8 and -2 < x < 14:     # keep the boar lane open
            continue
        P.append(_agent3.pine(k, (x, y, 0), h=rnd.uniform(12, 20), r=rnd.uniform(1.8, 3.0), bark=bark, needle=needle, snow=snow,
                              seed=i, name=f"pine{i}"))
    P.append(_agent3.pine(k, (2.4, -3.6, 0), h=18, r=2.2, bark=bark, needle=needle, snow=snow, seed=99, name="pine_fg"))
    for o in P:
        k.tag(o, "pines")
    # boars ahead, charging along +X through the trees
    bm = k.mat("boar_fur", (0.04, 0.035, 0.04), 0.8)
    for i, (x, y) in enumerate(((4.0, 14.0), (6.0, 13.4), (2.6, 14.6))):
        k.tag(_agent3.boar(k, (x, y, 0), face=90 + rnd.uniform(-8, 8), m=bm, s=1.4, name=f"boar{i}"), "boar")
    # horse galloping along +X at the airborne apex
    horse = horse_team._rigged_horse("bay", "mount")
    horse.location = (0, 0, 0); horse.rotation_euler = (0, 0, math.radians(90))
    horse_gaits.pose(horse, "gallop", 0.31)
    k.tag(horse, "horse")
    # rider: Arjuna seated, side-on, drawing toward his left (+Y) where the boars run
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (0.15, 0, 0.6), face=90, pose_name="stand")
    h.reset(); moves.bow_draw(h, 1.6)
    h.move("foot_ik.L", (0.28, 0.1, 0.4)); h.move("foot_ik.R", (-0.28, 0.1, 0.4))
    h.key_all(f)
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, "bow")
    # scarlet ribbons whipping back from the quiver / arrow
    red = k.mat("ribbon", (0.75, 0.03, 0.03), 0.6)
    bpy.context.view_layer.update()
    sp = moves.bow_string_point(h)
    r1 = k.ribbon("ribbon1", [sp, sp + Vector((-0.5, -0.1, 0.15)), sp + Vector((-1.1, 0.05, 0.05)), sp + Vector((-1.6, -0.1, 0.2))],
                  [0.03, 0.04, 0.035, 0.01], red, up=(0, 1, 0.3))
    back = h.rig.matrix_world @ h.pb["DEF-spine.003"].head if "DEF-spine.003" in h.pb else sp + Vector((-0.3, 0, -0.2))
    r2 = k.ribbon("ribbon2", [back, back + Vector((-0.6, -0.15, 0.25)), back + Vector((-1.3, 0.1, 0.1))], [0.035, 0.035, 0.01], red,
                  up=(0, 1, 0.2))
    for o in (r1, r2):
        k.tag(o, "ribbon")
    for o in k.dust_kick((-0.6, 0, 0.3), (1.4, 0.7, 0.3), n=14, color=(0.95, 0.97, 1.0), density=1.0, seed=4, name="spray"):
        k.tag(o, "spray")
    k.light("AREA", (-3, -6, 4), color=(0.55, 0.7, 1.0), energy=600, size=6, target=(0, 0, 1.6))   # blue snow bounce
    _agent3.no_hero_subsurf()
    k.camera((-2.0, -2.3, 2.3), (0.6, 3.0, 1.75), lens=30)
    k.post(mist=(14, 60, (0.7, 0.8, 0.98), 0.35), bloom=0.4, bloom_threshold=1.0, kuwahara=5, vignette=0.2, saturation=1.15, contrast=6)
