"""CON-0196 STAGING: Karna vs Arjuna, the hand-to-hand break in a night-jungle skirmish. Low-angle medium two-shot:
Arjuna (rig) whips a high side kick that smashes the sal trunk Karna has just slipped behind; bark splinters burst,
a crisp sakuga smear trails the leg, a campfire on the ground throws hard orange uplight and drifting embers into deep
night-jungle black, with a cool cobalt/navy fill and a warm yellow rim. Karna = dark primitive mannequin (one rig per
scene). 2D anime cel look (anime + posterize + ink)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Staging: The Kick That Splits the Sal Tree"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna mid high-kick, tight martial-arts pose", src="description / camera_angle", tags=["arjuna"], min=0.04),
    dict(item="Karna, the rival, in the two-shot", src="hero_focus / shot_scale", tags=["karna"], min=0.01),
    dict(item="Tree trunk smashed by the kick, bark splinters flying", src="camera_angle / vfx", tags=["tree", "splinters"],
         min=0.002),
    dict(item="Campfire with glowing orange embers drifting in the night air", src="lighting / vfx", tags=["fire"], min=0.004),
    dict(item="Low-angle dynamic camera", src="camera_angle", cam=dict(z_max=1.0, pitch_min=3)),
    dict(item="Warm orange campfire uplight against deep night-jungle shadows; cobalt/navy cel shadow, yellow rim",
         src="lighting / palette", visual=True),
    dict(item="Bold high-contrast anime sakuga look with a crisp motion smear on the kicking leg", src="style / vfx",
         visual=True),
]
VISUAL = {5: "pass: hard orange campfire uplight bathes the kicker and the trunk against near-black jungle; Karna catches a warm yellow rim, but the cobalt/navy cel shadow reads only faintly in the fern and tree linework",
          6: "partial: posterized cel bands, ink lines and a crisp smear trailing the kick read as anime sakuga, but the smear is a broad pale crescent and the kick reads more as a stomp toward the trunk than a clean high side kick; Karna is a primitive mannequin (one rig per scene)"}


def build(k):
    import bpy
    import _agent3 as A3
    rnd = random.Random(7)
    k.render_setup(samples=20, style="anime", exposure=0.3)
    k.world_sky(zenith=(0.005, 0.01, 0.03), horizon=(0.02, 0.04, 0.08), ground=(0.01, 0.01, 0.015), strength=0.6)
    k.ground(size=120, c1=(0.05, 0.035, 0.02), c2=(0.1, 0.07, 0.04), scale=1.5, loc=(0, 0, -0.01))
    bark = k.mat_noise("bark", (0.08, 0.04, 0.02), (0.22, 0.12, 0.06), scale=6, rough=0.9, bump=0.6)
    leaf = k.mat("leaf", (0.01, 0.04, 0.03), 0.9)
    # the struck trunk right of frame, with a burst of splinters at the impact point
    trunk = k.cyl("struck_trunk", 0.32, 9, (1.35, 0.15, 0), bark, seg=16, r2=0.25)
    k.tag(trunk, "tree")
    sm = k.mat("splinter", (0.55, 0.36, 0.18), 0.8)
    S = []
    for i in range(22):
        a, el = rnd.uniform(-1.3, 1.3), rnd.uniform(-0.6, 0.9)
        d = rnd.uniform(0.25, 0.95)
        p = (1.1 - 0.4 * d * math.cos(a) * 0.4, 0.15 - d * math.sin(a) * 0.5 - 0.2, 1.15 + d * el)
        S.append(k.box(f"spl{i}", (rnd.uniform(0.05, 0.16), 0.03, 0.02), p, sm,
                       rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180))))
    k.tag(k.join(S, "splinters"), "splinters")
    # jungle behind: dark trunks, canopy, foreground ferns
    for i, (x, y) in enumerate([(-3.5, 4), (-1.2, 6.5), (3.8, 5), (5.5, 9), (-6, 8), (1.8, 11)]):
        t, c = k.tree((x, y, 0), h=12, trunk_r=0.5, canopy_r=4, bark=bark, leaf=leaf, seed=i)
        k.tag(t, "jungle"); k.tag(c, "jungle")
    for i, (x, y, s) in enumerate([(-2.4, -0.6, 1.4), (2.7, -0.3, 1.6), (-1.4, 2.0, 1.8), (3.2, 2.2, 2.0)]):
        k.tag(k.fern_card((x, y, 0), size=s, m=leaf, rot=(0, 0, rnd.uniform(-30, 30)), seed=i), "jungle")
    # Arjuna: high side kick toward +X (camera at -Y sees him in profile)
    h = k.hero("arjuna", (0, 0, 0), face=90, pose_name="stand", tag_name="arjuna")
    from moves import arm
    h.move("torso", (0, 0.12, -0.12))
    h.move("foot_ik.R", (0.05, -0.95, 1.05))
    h.move("foot_ik.L", (0.0, 0.1, 0))
    h.turn("chest", "X", 12, keep=True)
    arm(h, "L", (0.3, -0.6, -0.2), (0.1, -0.8, 0.55), (0.05, -0.7, 0.7))
    arm(h, "R", (0.5, 0.6, -0.5), (0.4, 0.8, -0.2), (0.3, 0.9, -0.1))
    h.fingers("L", 90); h.fingers("R", 90)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A3.no_hero_subsurf()
    # crisp sakuga smear trailing the kicking leg (hip pivot, arc from low-back up to the trunk)
    k.tag(k.smear((0, -0.12, 0.95), 0.95, -110, 8, width=0.14, color=(1.0, 0.8, 0.45), strength=1.1), "smear")
    # Karna: dark mannequin ducking back from behind the trunk, fist cocked
    km = k.mat("karna_m", (0.12, 0.13, 0.25), 0.5)
    J = dict(pelvis=(2.15, 0.2, 0.82), chest=(2.3, 0.2, 1.25), head=(2.38, 0.15, 1.58),
             Lsh=(2.3, -0.05, 1.36), Lel=(2.05, -0.2, 1.05), Lwr=(1.9, -0.3, 1.3),
             Rsh=(2.32, 0.45, 1.36), Rel=(2.6, 0.35, 1.05), Rwr=(2.75, 0.2, 0.85),
             Lhip=(2.1, 0.05, 0.78), Lkn=(1.85, 0.0, 0.45), Lft=(1.9, -0.05, 0.05),
             Rhip=(2.15, 0.35, 0.78), Rkn=(2.45, 0.4, 0.42), Rft=(2.7, 0.45, 0.05))
    k.tag(A3.mannequin(k, J, km, name="karna"), "karna")
    # campfire on the ground, foreground left: flat cel flames, logs, embers drifting up
    fx, fy = -0.55, -1.0
    F = [k.cyl(f"log{i}", 0.06, 0.8, (fx - 0.35, fy + (i - 1) * 0.08, 0.06), bark, seg=8, rot=(0, 90, (i - 1) * 40))
         for i in range(3)]
    fo = k.emission("fire_o", (1.0, 0.4, 0.05), 6)
    fy_ = k.emission("fire_y", (1.0, 0.8, 0.3), 9)
    for i in range(5):
        F.append(A3.flame_shape(k, f"flame{i}", (fx - 0.24 + i * 0.12, 0.05), rnd.uniform(0.5, 0.85), 0.24, fo,
                                phase=i * 1.7, y=fy - 0.01 * i))
        F.append(A3.flame_shape(k, f"flamey{i}", (fx - 0.16 + i * 0.08, 0.05), rnd.uniform(0.25, 0.45), 0.12, fy_,
                                phase=i * 1.1, y=fy - 0.06 - 0.01 * i))
    F.append(A3.triangles(k, (fx + 0.3, 1.5), (0.9, 0.9), 40, (0.01, 0.025), fo, seed=2, y=fy + 0.1))
    for o in F:
        k.tag(o, "fire")
    k.motes((0.3, 0.0, 1.6), (1.6, 1.0, 1.0), n=80, r=(0.01, 0.02), color=(1.0, 0.5, 0.1), strength=10, seed=4,
            name="embers")
    # lights: hard orange campfire uplight, cool navy moon fill from behind-left, warm yellow rim from behind-right
    k.light("POINT", (fx, fy, 0.45), color=(1.0, 0.45, 0.1), energy=900, size=0.3)
    k.light("SUN", (0, 0, 10), color=(0.25, 0.4, 1.0), energy=0.6, target=(3, -3, 0))
    k.light("SPOT", (3.5, 3.0, 3.0), color=(1.0, 0.85, 0.35), energy=1800, size=0.3, target=(0.8, 0, 1.2), spot=35)
    k.light("SPOT", (3.6, -1.2, 2.6), color=(1.0, 0.8, 0.3), energy=900, size=0.3, target=(2.3, 0.2, 1.1), spot=25)
    k.camera((0.75, -3.9, 0.45), (0.9, 0.0, 1.15), lens=26, roll=4, dof_target=(0.8, 0, 1.1), fstop=5.6)
    k.post(mist=(6, 20, (0.02, 0.04, 0.09), 0.5), bloom=0.4, bloom_threshold=1.0, posterize=9, ink=0.9, vignette=0.35,
           saturation=1.2, contrast=14)
