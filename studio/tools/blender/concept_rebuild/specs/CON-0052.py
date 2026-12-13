"""CON-0052 Macro War-Elephant Shoulder Grip: shoulder-mounted 35 mm macro cam of a Pandava warrior's hand gripping
knotted rope & bronze-plated wrinkled shoulder hide of a charging colossal war-elephant. Photoreal AI Epic Cinema."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Macro War-Elephant Shoulder Grip"
CHECKLIST = [
    dict(item="Colossal wrinkled war-elephant shoulder hide & bronze armor plate", src="description / assets", tags=["elephant"], min=0.30),
    dict(item="Knotted hemp harness rope anchored across the elephant shoulder", src="description", tags=["rope"], min=0.03),
    dict(item="Pandava warrior hand & forearm gripping the rope in macro", src="description / assets", tags=["hand"], min=0.06, where="left"),
    dict(item="Overcast dusty Kurukshetra backdrop & flying grit", src="lighting / vfx", tags=["dust"], min=0.02),
    dict(item="Shoulder-mounted 35 mm macro camera with shaking recoil roll", src="camera", cam=dict(lens_min=28, lens_max=45, dof=True)),
    dict(item="Overcast dust bounce & tactile skin/hide micro-speculars", src="lighting", visual=True),
    dict(item="Raw small-vs-colossal kinetic weight and tension", src="story / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: overcast bounce with a cool sky fill; the hide now shows long sinuous wrinkles over a crease net beside a verdigris bronze plate with rivets, but it reads pale grey like weathered clay rather than dark pored elephant skin; the twisted hemp rope reads well",
    6: "partial: a bracer-armed forearm grips the rope against a hide wall that fills the frame, with handheld shake blur and a tilted 35 mm view; the fingers stay mostly hidden behind the rope and no colossal silhouette edge shows, so the scale contrast is implied rather than seen",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.28, 0.33), horizon=(0.56, 0.54, 0.50), ground=(0.22, 0.20, 0.18), strength=0.95)
    k.sun(azimuth=135, elevation=32, color=(0.88, 0.90, 0.94), strength=2.4, angle=8.0)

    # Colossal charging war-elephant shoulder: one huge wrinkled hide wall filling the frame (scale baked, then displaced)
    from mathutils import Matrix, Vector
    import _w19_A as w
    hide_m = w.elephant_hide_mat("elephant_hide", crease_scale=8.0, fold_scale=1.4, bump=1.0)
    plate_m = a1.bronze_verdigris_mat(k, "elephant_bronze_plate")
    shoulder = k.sphere("elephant_shoulder", 1.0, (0.6, 3.6, 1.0), hide_m, seg=96)
    shoulder.data.transform(Matrix.Diagonal((4.2, 3.0, 3.6, 1.0)))
    k.displace(shoulder, 0.14, 0.3, seed=52)
    plate = k.box("armor_plate", (1.1, 0.07, 0.9), (1.45, 0.62, 1.75), plate_m, rot=(4, 0, -8))
    rivets = [k.sphere(f"rivet{i}", 0.04, (1.0 + i * 0.3, 0.57, 2.12 - i * 0.03), plate_m, seg=10) for i in range(4)]
    rivets += [k.sphere(f"rivetb{i}", 0.04, (1.0 + i * 0.3, 0.6, 1.38 - i * 0.03), plate_m, seg=10) for i in range(4)]
    for o in [shoulder, plate] + rivets:
        k.tag(o, "elephant")

    # Knotted hemp harness rope running down the hide, just proud of the wrinkled surface
    rope_m = w.rope_mat("hemp_rope")
    rope_pts = [Vector(p) for p in ((0.32, 0.47, 0.2), (0.3, 0.45, 0.8), (0.3, 0.44, 1.35), (0.33, 0.48, 1.9), (0.4, 0.6, 2.6))]
    rope = a1._tube(k, rope_pts, [0.05] * 5, rope_m, Vector((0, 1, 0)), "harness_rope", seg=16)
    knots = [k.torus(f"rope_knot{i}", 0.06, 0.035, (0.3, 0.445, z), rope_m, seg=20, minor=8) for i, z in enumerate((0.95, 1.7))]
    k.tag(rope, "rope")
    for o in knots:
        k.tag(o, "rope")

    # Macro Pandava warrior forearm & hand reaching in from lower left and gripping the rope
    skin_m = k.mat_noise("warrior_hand_skin", (0.48, 0.28, 0.18), (0.58, 0.36, 0.24), scale=12.0, rough=0.48, bump=0.25)
    sleeve_m = k.mat("pandava_crimson_armor", (0.52, 0.08, 0.07), rough=0.45, metal=0.25)
    hand = a1.gripping_hand_arm(k, (0.1, 0.28, 1.28), skin_m, plate_m, sleeve_m, rot=(0, -19, 40), scale=1.4, name="warrior_grip")
    k.tag(hand, "hand")

    # Overcast Kurukshetra dust bounce & flying grit
    k.ground(c1=(0.18, 0.16, 0.14), c2=(0.26, 0.23, 0.20), scale=0.6)
    dust_m = k.glow_falloff("elephant_dust_m", (0.62, 0.58, 0.52), 0.7, 1.8)
    d1 = k.sphere("bg_dust", 1.0, (-2.5, 4.5, 1.5), dust_m, seg=14, scale=(4.5, 2.0, 2.8))
    d1.visible_shadow = False
    k.tag(d1, "dust")
    k.tag(k.motes((0.4, 0.25, 1.4), (1.0, 0.2, 0.8), n=120, r=(0.002, 0.005), color=(0.6, 0.55, 0.48), strength=0.8, seed=52, name="grit"), "dust")

    k.light("AREA", (-1.5, -1.8, 2.4), color=(0.82, 0.86, 0.94), energy=280, size=3.0, target=(0.3, 0.45, 1.35))
    k.light("AREA", (0.5, -1.5, 0.2), color=(0.75, 0.65, 0.52), energy=180, size=3.0, target=(0.3, 0.45, 1.35))

    # pulverised dust puffs drifting past the lower frame edge
    puff_m = k.glow_falloff("dust_puff_m", (0.6, 0.56, 0.5), 0.5, 2.2)
    for i, (x, z, r) in enumerate(((1.5, 0.55, 0.45), (-0.2, 0.35, 0.35), (2.2, 1.0, 0.5))):
        pf = k.sphere(f"dust_puff{i}", r, (x, 0.3, z), puff_m, seg=14, scale=(1.6, 0.6, 0.8))
        pf.visible_shadow = False
        k.tag(pf, "dust")
    cam = k.camera((-0.25, -0.95, 1.5), (0.55, 0.6, 1.3), lens=35, roll=-12, dof_target=(0.3, 0.44, 1.35), fstop=4.0)
    import bpy
    w.camera_shake(cam, bpy.context.scene.frame_current, amount=(0.5, 0.3, 1.0), shift=0.006)
    k.post(mist=(4, 28, (0.55, 0.53, 0.50), 0.35), bloom=0.3, vignette=0.35, contrast=10)
