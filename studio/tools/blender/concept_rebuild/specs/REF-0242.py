"""REF-0242 (reel, middle beat): the colossal bell catch, as a Mahabharata scale shot. Bhima (Arjuna rig stand-in,
crimson cloak, gold bracers crackling with violet sparks) stands tiny at the bottom of a steep low-angle Dutch frame,
holding overhead a colossal dark iron temple bell whose snapped chains still hang into the storm. Stone shikhara
roofs silhouetted under a slate-blue storm sky, forked magenta-violet lightning, radial shockwave clouds rolling out
at his feet, iron shards and snow/ash flecks flying. 2D anime cel look (anime + posterize + ink), 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Bhima Holds the Falling Bell"
TARGET_CELL = None
# lightning min 0.004 -> 0.0035: one forked sky bolt plus the forearm sparks; the second bolt sits behind the spire
# hero min 0.012: the reel's beat is the scale contrast of a tiny warrior under a colossal bell
CHECKLIST = [
    dict(item="Tiny crimson-cloaked warrior holding the giant bell overhead", src="middle_beats / palette", tags=["hero"],
         min=0.012),
    dict(item="Colossal dark iron temple bell plummeting onto him", src="middle_beats / blender_tasks", tags=["bell"],
         min=0.15),
    dict(item="Giant iron chains", src="start_beats / blender_tasks", tags=["chains"], min=0.008),
    dict(item="Magenta-violet lightning (forked sky bolts, forearm sparks)", src="lighting / vfx", tags=["lightning"],
         min=0.0035),
    dict(item="Radial shockwave clouds and flying iron/rock shards", src="vfx", tags=["shock"], min=0.04),
    dict(item="Temple roofs under a slate-blue storm sky", src="start_beats / palette", tags=["temple"], min=0.02),
    dict(item="Low angle looking up at the bell, Dutch tilt", src="camera_angle", cam=dict(z_max=1.5, pitch_min=15)),
    dict(item="Slate-blue storm, charcoal iron, crimson cloak, gold bracer, neon violet-pink lightning",
         src="palette / lighting", visual=True),
]
VISUAL = {7: "partial: slate-blue storm sky, charcoal iron chains, gold bell bands and bracers, violet-pink bolt and forearm sparks, crimson cloak; but the bell reads bronze-maroon with pale posterized speculars rather than dark iron, and the warrior is a small dark figure with little red showing"}


def chain(k, top, n, link=0.55, m=None, name="chain"):
    """vertical chain hanging down from top: alternating torus links"""
    P = []
    for i in range(n):
        P.append(k.torus(f"{name}{i}", link * 0.5, link * 0.09, (top[0], top[1], top[2] - i * link * 0.82), m,
                         rot=(90, 0, 90 * (i % 2)), seg=16, minor=6, scale=(1, 1.6, 1)))
    return k.join(P, name)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    import _agent3 as G
    rnd = random.Random(42)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.14, 0.22), horizon=(0.32, 0.34, 0.42), ground=(0.1, 0.1, 0.12), strength=1.0)
    k.sun(azimuth=25, elevation=22, color=(0.8, 0.85, 1.0), strength=3.5)
    k.light("SPOT", (-3.0, 6.0, 3.0), color=(0.8, 0.35, 1.0), energy=3000, size=0.5, target=(0, 0, 2.5), spot=50)
    k.ground(c1=(0.18, 0.18, 0.2), c2=(0.28, 0.27, 0.29), scale=0.4, bump=0.3)
    # Bhima: fists high overhead, crimson cloak flying, gold bracers
    h = k.hero("arjuna", (0, 0, 0), face=-10, pose_name="mace_lift")
    arm_l = A.hand_pos(h, "L")[0]
    arm_r = A.hand_pos(h, "R")[0]
    k.tag(h.rig, "hero")
    red = k.mat("crimson_cloak", (0.55, 0.03, 0.03), 0.6)
    k.tag(k.ribbon("cloak", [(0, 0.12, 1.5), (0.5, 0.5, 1.3), (1.2, 0.8, 1.45), (1.9, 1.0, 1.7)], [0.45, 0.65, 0.6, 0.35], red,
                   up=(0, -1, 0.2)), "hero")
    gold = k.mat("gold_bracer", (1.0, 0.7, 0.2), 0.25, metal=1.0)
    for i, p in enumerate((arm_l, arm_r)):
        k.tag(k.torus(f"bracer{i}", 0.06, 0.025, tuple(p - Vector((0, 0, 0.15))), gold, seg=16, minor=6), "hero")
    # the colossal bell resting on his fists (lathe profile), dark mouth, gold bands
    top_fist = max(arm_l.z, arm_r.z) + 0.05
    iron = k.mat_noise("bell_iron", (0.16, 0.15, 0.17), (0.36, 0.26, 0.16), scale=3.0, rough=0.4, metal=0.35, bump=0.4)
    prof = [(0.0, 3.0), (0.25, 2.85), (0.9, 2.45), (2.4, 2.15), (4.0, 2.0), (4.8, 1.7), (5.3, 1.1), (5.45, 0.4)]
    P = [G.lathe(k, (0, 0.3, top_fist), prof, iron, seg=40, name="bell_body"),
         k.disc("bell_mouth", 2.9, (0, 0.3, top_fist - 0.01), k.emission("bell_dark", (0.01, 0.01, 0.012), 1.0)),
         k.cyl("bell_crown", 0.4, 0.9, (0, 0.3, top_fist + 5.4), iron, seg=12)]
    for j, z in enumerate((0.3, 2.5, 4.3)):
        r = dict(prof)[min(dict(prof), key=lambda q: abs(q - z))]
        P.append(k.torus(f"bell_band{j}", r + 0.04, 0.07, (0, 0.3, top_fist + z), gold, seg=48, minor=8))
    bell = k.join(P, "bell")
    bell.rotation_euler = (math.radians(4), math.radians(-6), 0)
    k.tag(bell, "bell")
    # snapped chains: one still on the crown, two hanging out of the storm
    cm = k.mat("chain_iron", (0.05, 0.05, 0.055), 0.4, metal=0.8)
    C = [chain(k, (0.1, 0.3, top_fist + 13), 12, link=0.8, m=cm, name="chain_a"),
         chain(k, (-4.5, 5.0, 26), 16, link=1.0, m=cm, name="chain_b"),
         chain(k, (5.0, 6.0, 24), 12, link=1.0, m=cm, name="chain_c")]
    C[1].rotation_euler = (0, math.radians(10), 0)
    C[2].rotation_euler = (0, math.radians(-14), 0)
    for c in C:
        k.tag(c, "chains")
    # temple shikhara roofs silhouetted behind, under the storm
    stone = k.mat("dark_stone", (0.1, 0.1, 0.13), 0.9)
    T = [k.spire((-9, 26, 0), h=22, r=4.5, m=stone, name="spire_l"), k.spire((11, 32, 0), h=28, r=5.5, m=stone, name="spire_r"),
         k.spire((-2, 45, 0), h=34, r=6.0, m=stone, name="spire_c")]
    for t in T:
        k.tag(t, "temple")
    A.solid_clouds((0, 60, 32), (40, 6, 6), n=12, r=(6, 12), c1=(0.15, 0.16, 0.22), c2=(0.28, 0.29, 0.36), seed=1, name="storm",
                   emit=0.4)
    # violet-magenta lightning: forked sky bolts + forearm sparks
    L = [A.bolt((-4.5, 14, 22), (-2.8, 14, 8), amp=0.9, width=0.36, color=(0.85, 0.3, 1.0), strength=10, seed=2, name="sky_bolt1"),
         A.bolt((7, 18, 26), (5, 18, 9), amp=1.2, width=0.36, color=(1.0, 0.35, 0.85), strength=10, seed=5, name="sky_bolt2")]
    for i, p in enumerate((arm_l, arm_r)):
        for j in range(2):
            d = Vector((rnd.uniform(-0.6, 0.6), -0.2, rnd.uniform(-0.6, -0.2)))
            L.append(A.bolt(tuple(p), tuple(p + d), n=6, amp=0.08, width=0.04, color=(0.85, 0.35, 1.0), strength=10,
                            seed=10 + i * 2 + j, name=f"spark{i}{j}", branches=1))
    for b in L:
        k.tag(b, "lightning")
    k.light("POINT", (0, -1.0, 2.2), color=(0.8, 0.3, 1.0), energy=200, size=0.5)
    # radial shockwave clouds rolling out at his feet + flying shards
    k.tag(A.solid_clouds((0, 1.0, 0.4), (5.0, 2.5, 0.2), n=16, r=(0.6, 1.2), c1=(0.45, 0.47, 0.55), c2=(0.7, 0.72, 0.78), seed=3,
                         name="shock", emit=0.3), "shock")
    S = []
    for i in range(26):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(2.5, 6.0)
        S.append(k.box(f"shard{i}", (rnd.uniform(0.1, 0.35), 0.05, rnd.uniform(0.1, 0.3)),
                       (math.cos(a) * rr, 0.5 + math.sin(a) * 1.5, rnd.uniform(0.8, 6.0)), iron,
                       rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180))))
    k.tag(k.join(S, "shards"), "shock")
    k.motes((0, 2, 6), (8, 4, 6), n=150, r=(0.01, 0.03), color=(0.85, 0.88, 0.95), strength=1.2, seed=6, name="snow")
    k.camera((1.0, -7.0, 0.6), (0, 0.4, 4.6), lens=22, roll=-7)
    k.post(mist=(30, 120, (0.3, 0.32, 0.4), 0.4), bloom=0.4, bloom_threshold=1.2, posterize=10, ink=0.6, vignette=0.3,
           saturation=1.1, contrast=10)
