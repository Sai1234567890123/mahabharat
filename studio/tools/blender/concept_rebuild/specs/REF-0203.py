"""REF-0203 (reel: live-action night fire performance, a flame jet erupting from foreground right, a lone bearer
silhouetted behind horizontal fire jets and ground sparks, spinning circular fire rings in the dark) as a Mahabharata
frame: the Sauptika night in the Pandava camp, a lone torch-bearer of Ashwatthama's raid whirling fire as the camp
tents burn. Locked eye-level wide on a black plaza: a towering flame plume foreground right, a low horizontal fire jet,
the silhouetted bearer spinning two fire rings, ballistic sparks streaking along the ground, rim-lit camp onlookers
and tents in the far dark, heavy smoke above. Flames are layered emissive cards (no Mantaflow). 9:16."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "The fire-bearer of the Sauptika night"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone torch-bearer silhouetted mid-ground", src="start_beats / shot_scale", tags=["bearer"], min=0.004),
    dict(item="Massive vertical flame plume erupting foreground right", src="start_beats / vfx_elements", tags=["plume"],
         min=0.04),
    dict(item="Horizontal fire jet sweeping across the bottom of frame", src="start_beats", tags=["jet"], min=0.01),
    dict(item="Crisp circular spinning fire rings swung in the dark", src="end_beats / vfx_elements", tags=["ring"],
         min=0.008),
    dict(item="Streaking ballistic sparks and bouncing ground embers", src="vfx_elements / atmosphere", tags=["sparks"],
         min=0.004),
    dict(item="Distant camp onlookers and tents catching warm rim light", src="lighting / mahabharata_application",
         tags=["crowd"], min=0.008),
    dict(item="Locked eye-level to slight low-angle wide", src="camera_angle / camera_movement", cam=dict(z_max=1.8)),
    dict(item="Single-source firelight crushing everything else to pitch black, heavy smoke haze; black, crimson, "
              "orange, amber, clipped white-yellow cores", src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {
    7: "partial: single-source firelight on a pitch-black plaza with clipped white-yellow cores, orange/crimson tongues and amber sparks; the near plume is a flat layered card that washes salmon-white, the rings read as clean neon loops, the onlookers are dark shapes half-lost against the fire wall and the smoke is only a faint warm haze up top",
}


def flame_mats(k, s=1.0, tag=""):
    return (k.emission("f_out" + tag, (0.7, 0.06, 0.0), 6.0 * s), k.emission("f_mid" + tag, (1.0, 0.45, 0.06), 9.0 * s),
            k.emission("f_core" + tag, (1.0, 0.9, 0.6), 14.0 * s))


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent2 as a2
    import _agent3 as a3
    import _agent5 as a5
    rnd = random.Random(203)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.006, 0.004, 0.003), ground=(0.0, 0.0, 0.0), strength=1.0)
    cam = (0.3, -8.5, 1.2)

    # ---------------------------------------------------------------- black plaza
    gm = k.mat_noise("plaza", (0.015, 0.012, 0.01), (0.035, 0.026, 0.02), scale=1.5, rough=0.85, bump=0.5)
    g = k.plane("ground", 200, 200, (0, 50, 0), gm)
    k.tag(g, "ground")

    # ---------------------------------------------------------------- the bearer and his fire rings
    sil = k.silhouette_mat("bearer_m", (0.006, 0.005, 0.005))
    b, hand = a1.torch_bearer(k, (0, 0, 0), sil, face=0, h=1.8, seed=2, robe=False)
    k.tag(b, "bearer")
    R = []
    # ring 1: around the raised hand, in the picture plane; ring 2: low at the left hand
    for i, (c, rad) in enumerate(((Vector((hand.x, hand.y - 0.05, hand.z)), 1.05), (Vector((-0.55, -0.1, 0.95)), 0.8))):
        pts = a2.arc_points(tuple(c), rad, 0, 340, n=48, plane="XZ", wobble=0.01, seed=i)
        R += a2.flame_ribbon(pts, 0.17, layers=((1.0, 0.95, 0.7, 14, 0.3), (1.0, 0.6, 0.12, 8, 0.65),
                                                (0.95, 0.25, 0.04, 4, 1.0)), name=f"ring{i}")
        R.append(k.sphere(f"ring{i}_head", 0.09, tuple(pts[-1]), k.emission(f"ringhead{i}", (1.0, 0.9, 0.6), 20), seg=10))
        k.light("POINT", tuple(c), color=(1.0, 0.5, 0.15), energy=120, size=0.4).visible_camera = False
    for o in R:
        k.tag(o, "ring")

    # ---------------------------------------------------------------- massive flame plume foreground right
    P = [a5.fire(k, "plume", (1.9, -4.0, 0.0), 6.0, 1.9, flame_mats(k, 0.3, "p"), seed=3, n=6),
         a5.fire(k, "plume_b", (2.4, -3.7, 0.0), 4.0, 1.3, flame_mats(k, 0.27, "q"), seed=5, n=4)]
    base = k.cyl("plume_nozzle", 0.35, 0.5, (2.1, -3.9, 0), k.mat("iron", (0.02, 0.018, 0.016), rough=0.5, metal=0.8), seg=12)
    P.append(base)
    for o in P:
        k.tag(o, "plume")
    pl = k.light("POINT", (2.0, -3.5, 4.0), color=(1.0, 0.45, 0.12), energy=800, size=1.5)
    pl.visible_camera = False
    pl.visible_glossy = False

    # ---------------------------------------------------------------- horizontal fire jet low across frame
    J = []
    for i, z in enumerate((0.35, 0.6)):
        pts = [Vector((2.2 - 4.6 * t, -2.5 + 0.6 * t, z + 0.18 * math.sin(t * 7 + i))) for t in [j / 24 for j in range(25)]]
        J += a2.flame_ribbon(pts, 0.55 - 0.15 * i, layers=((1.0, 0.95, 0.7, 6, 0.3), (1.0, 0.55, 0.1, 3.5, 0.65),
                                                           (0.9, 0.2, 0.03, 2, 1.0)), name=f"jet{i}")
    # a low wall of fire jets behind the bearer, so he reads as a silhouette against it
    J.append(a5.fire(k, "jet_back", (0.6, 3.0, 0.0), 3.0, 4.6, flame_mats(k, 0.3, "j"), seed=11, n=9))
    for o in J:
        k.tag(o, "jet")
    jl = k.light("POINT", (0, -2.3, 0.6), color=(1.0, 0.5, 0.15), energy=150, size=1.0)
    jl.visible_camera = False

    # ---------------------------------------------------------------- sparks: ballistic streaks + bouncing ground embers
    S = [a2.embers((0.8, -1.5, 1.5), (3.5, 2.0, 1.4), n=160, color=(1.0, 0.6, 0.15), strength=30, seed=1, name="sparks_air",
                   streak=0.5, dirn=(-0.6, 0.2, 0.4)),
         a2.embers((0, -1.0, 0.05), (4.5, 3.5, 0.04), n=200, color=(1.0, 0.55, 0.12), strength=30, seed=2, name="sparks_gnd",
                   streak=0.35, dirn=(-1.0, 0.3, 0.05)),
         a1.embers(k, (1.9, -4.0, 6.0), (1.6, 1.0, 2.5), n=80, color=(1.0, 0.65, 0.2), strength=25, seed=4,
                   name="sparks_plume", length=(0.15, 0.45))]
    for o in S:
        k.tag(o, "sparks")

    # ---------------------------------------------------------------- distant camp onlookers and tents, rim-lit
    crowd_m = k.mat("crowd_m", (0.03, 0.02, 0.015), rough=0.6)
    C = [a3.figures(k, -3.0, -1.5, 1.3, 2.6, 7, crowd_m, seed=3, name="onlookers"),   # silhouetted against the fire wall
         a3.figures(k, -6.5, -3.5, 7, 9, 10, crowd_m, seed=4, name="onlookers_far")]
    tent_m = k.mat("tent_m", (0.08, 0.04, 0.02), rough=0.8)
    for i, x in enumerate((-8.0, -5.0, 5.0, 8.5)):
        C.append(k.cyl(f"tent{i}", 2.4, 3.2, (x, 11 + (i % 2) * 2, 0), tent_m, seg=10, r2=0.1))
    for o in C:
        k.tag(o, "crowd")
    rim = k.light("SPOT", (-1.5, 3.2, 4.0), color=(1.0, 0.45, 0.12), energy=1500, size=0.5, target=(-4, 5, 1), spot=80)
    rim.visible_camera = False
    # far burning tent glow
    tf = a5.fire(k, "tent_fire", (-6.0, 13.5, 0.0), 4.0, 2.5, flame_mats(k, 0.6, "t"), seed=8, n=4)
    k.tag(tf, "crowd")

    # ---------------------------------------------------------------- heavy smoke above
    sm = a1.cloud_cards(k, (1.0, 6, 9), (8, 4, 3), 14, r=(3, 6), c1=(0.02, 0.012, 0.008), c2=(0.16, 0.07, 0.03),
                        strength=1.1, seed=6, name="smoke", squash=0.7, power=1.2)
    for o in sm:
        k.tag(o, "smoke")

    k.camera(cam, (0.1, 0, 1.75), lens=30)
    k.post(bloom=0.7, vignette=0.4, saturation=1.15, contrast=14, grain=0.03)
