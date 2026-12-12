"""REF-0344 (reel, start/end beats): gada combat test on a neutral grey studio floor. Elevated 3/4 isometric game
camera: Bhima (our rig) finishes a heavy overhead gada slam, a stark black-ink crescent smear tracing the swing,
the floor fracturing into tilted slabs and rock debris around the impact, soft pink smoke puffs rolling off it.
Soft overhead key, crisp contact shadow. Painterly stylised 3D. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Gada Slam Test: Bhima on the Grey Stage"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bhima full body mid gada slam", src="start_beats / mahabharata_application", tags=["bhima"], min=0.04),
    dict(item="Heavy gada (mace) striking the floor", src="start_beats / blender_tasks", tags=["gada"], min=0.004),
    dict(item="Stark black-ink crescent smear arc of the swing", src="vfx_elements / art_style", tags=["smear"],
         min=0.02),
    dict(item="Floor fracture slabs and rock debris at the impact", src="vfx_elements / start_beats",
         tags=["fracture"], min=0.02),
    dict(item="Soft pink smoke puffs off the slam", src="end_beats / palette", tags=["smoke"], min=0.01),
    dict(item="Elevated 3/4 isometric game camera (~45-55 deg)", src="camera_angle",
         cam=dict(pitch_max=-40, pitch_min=-60)),
    dict(item="Soft overhead studio key with crisp contact shadows on a neutral grey floor", src="lighting",
         visual=True),
    dict(item="Neutral grey stage, muted bronze/steel, stark black ink, pastel pink smoke", src="palette",
         visual=True),
]
VISUAL = {
    6: "pass: soft high key on a mid-grey floor, crisp contact shadows under Bhima, slabs and puffs",
    7: "partial: grey stage, bronze gada, steel-and-orange costume (rig texture, not muted bronze armour), stark black smear and cracks, pastel pink puffs",
}


def build(k):
    import bpy
    from mathutils import Vector
    import moves
    import _agent3 as A3
    import _agent4 as D4
    rnd = random.Random(344)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.45, 0.45, 0.46), horizon=(0.4, 0.4, 0.41), strength=0.7)
    k.sun(azimuth=200, elevation=68, color=(1.0, 0.98, 0.95), strength=3.0, angle=4.0)
    floor_m = k.mat_noise("stage", (0.3, 0.3, 0.3), (0.36, 0.36, 0.35), scale=2.0, rough=0.9, bump=0.1)
    k.tag(k.plane("stage", 60, 60, (0, 0, -0.01), floor_m), "stage")
    # Bhima: braced wide stance, both hands driving the gada down in front of him
    face = -35.0
    h = k.hero("arjuna", (0, 0, 0), face=face, pose_name="braced", tag_name="bhima")
    moves.arm(h, "L", (0.15, -0.85, -0.45), (-0.1, -0.85, -0.5), (-0.1, -0.8, -0.6))
    moves.arm(h, "R", (0.15, -0.85, -0.45), (-0.1, -0.85, -0.5), (-0.1, -0.8, -0.6))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    hl = (h.rig.matrix_world @ h.pb["hand_fk.L"].matrix).translation
    hr = (h.rig.matrix_world @ h.pb["hand_fk.R"].matrix).translation
    grip = (hl + hr) / 2
    fwd = Vector((math.sin(math.radians(face)), -math.cos(math.radians(face)), 0))
    head = Vector((grip.x, grip.y, 0)) + fwd * 0.75 + Vector((0, 0, 0.32))
    bronze = k.mat("bronze", (0.55, 0.36, 0.18), 0.35, metal=1.0)
    steel = k.mat("steel", (0.5, 0.5, 0.52), 0.3, metal=1.0)
    G = [D4.tube(k, [tuple(grip + (grip - head).normalized() * 0.25), tuple(head)], 0.035, 0.05, steel, name="gada_shaft"),
         k.sphere("gada_head", 0.24, tuple(head), bronze, seg=24, scale=(1, 1, 1.15))]
    for i in range(8):
        a = 2 * math.pi * i / 8
        G.append(k.sphere(f"gada_rib{i}", 0.07, tuple(head + Vector((math.cos(a) * 0.22, math.sin(a) * 0.22, 0))), bronze,
                          seg=10, scale=(1, 1, 2.0)))
    for o in G:
        k.tag(o, "gada")
    # black-ink crescent smear: arc in the swing plane from above/behind his head down to the impact
    ink = k.emission("ink", (0.01, 0.01, 0.01), 1.0)
    side = Vector((fwd.y, -fwd.x, 0))
    piv = Vector((0, 0, 1.3))
    pts, ws = [], []
    n = 28
    for i in range(n + 1):
        u = i / n
        a = math.radians(115 - 140 * u)           # from overhead-behind to the floor in front
        r = 1.15 + 0.2 * u
        pts.append(tuple(piv + fwd * (math.cos(a) * r) + Vector((0, 0, math.sin(a) * r)) + side * 0.15))
        ws.append(0.02 + 0.42 * math.sin(math.pi * u ** 0.8) ** 1.5)
    sm = k.ribbon("smear", pts, ws, ink, up=tuple(side))
    sm.visible_shadow = False
    k.tag(sm, "smear")
    # floor fracture: tilted slabs, crack lines and rock debris around the impact point
    imp = Vector((head.x, head.y, 0))
    rock = k.mat_noise("slab", (0.38, 0.38, 0.37), (0.46, 0.45, 0.44), scale=4.0, bump=0.4)
    F = []
    for i in range(9):
        a = 2 * math.pi * i / 9 + rnd.uniform(-0.2, 0.2)
        d = rnd.uniform(0.7, 1.3)
        p = imp + Vector((math.cos(a) * d, math.sin(a) * d, 0.06))
        F.append(k.box(f"slab{i}", (rnd.uniform(0.5, 0.8), rnd.uniform(0.4, 0.6), 0.14), tuple(p), rock,
                       rot=(rnd.uniform(-22, 22), rnd.uniform(-22, 22), math.degrees(a))))
    for i in range(10):
        a = 2 * math.pi * i / 10 + rnd.uniform(-0.15, 0.15)
        L = rnd.uniform(1.4, 2.4)
        F.append(k.ribbon(f"crack{i}", [tuple(imp + Vector((0, 0, 0.005))),
                                        tuple(imp + Vector((math.cos(a) * L * 0.5 + rnd.uniform(-0.1, 0.1),
                                                            math.sin(a) * L * 0.5, 0.005))),
                                        tuple(imp + Vector((math.cos(a) * L, math.sin(a) * L, 0.005)))],
                          [0.07, 0.04, 0.0], ink))
    F.append(A3.rocks(k, (imp.x, imp.y, 0.0), (1.6, 1.6), 16, r=(0.06, 0.16), m=rock, seed=4, name="debris"))
    for o in F:
        if isinstance(o, (list, tuple)):
            for oo in o:
                k.tag(oo, "fracture")
        else:
            k.tag(o, "fracture")
    # pastel pink smoke puffs rolling off the slam
    pink = k.mat("pink_smoke", (0.95, 0.62, 0.72), 1.0)
    P = []
    fa = math.atan2(fwd.y, fwd.x)
    for i in range(7):                           # billowing clusters on the far side of the impact, away from him
        a = fa + math.radians(-95 + i * 32 + rnd.uniform(-8, 8))
        d = rnd.uniform(0.9, 1.4)
        c = imp + Vector((math.cos(a) * d, math.sin(a) * d, 0.12))
        for j in range(3):
            P.append(k.sphere(f"puff{i}_{j}", rnd.uniform(0.13, 0.24),
                              tuple(c + Vector((rnd.uniform(-0.18, 0.18), rnd.uniform(-0.18, 0.18), rnd.uniform(0, 0.2)))),
                              pink, seg=16))
    for o in P:
        o.visible_shadow = False
        k.tag(o, "smoke")
    mid = imp * 0.35
    k.camera((mid.x + 3.7, mid.y - 3.7, 5.6), (mid.x, mid.y, 0.75), lens=55)
    k.post(kuwahara=4, contrast=8, vignette=0.2)
