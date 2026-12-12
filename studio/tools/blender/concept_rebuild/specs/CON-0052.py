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
TARGET_CELL = (4, 1)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.28, 0.33), horizon=(0.56, 0.54, 0.50), ground=(0.22, 0.20, 0.18), strength=0.95)
    k.sun(azimuth=135, elevation=32, color=(0.88, 0.90, 0.94), strength=2.4, angle=8.0)

    # Colossal charging war-elephant shoulder & bronze plate filling right/background
    hide_m = k.mat_noise("elephant_hide", (0.11, 0.11, 0.12), (0.21, 0.20, 0.19), scale=14.0, rough=0.72, bump=0.85, detail=10.0)
    plate_m = a1.bronze_verdigris_mat(k, "elephant_bronze_plate")
    shoulder = k.sphere("elephant_shoulder", 2.4, (1.65, 1.45, 0.95), hide_m, seg=36, scale=(1.15, 1.35, 1.2))
    k.displace(shoulder, 0.16, 0.45, seed=52)
    head_mass = k.sphere("elephant_head_mass", 1.8, (2.4, 2.8, 1.8), hide_m, seg=24, scale=(1.1, 1.2, 1.15))
    plate = k.box("armor_plate", (0.25, 1.6, 1.4), (0.15, 1.15, 1.95), plate_m, rot=(10, -24, 18))
    rivets = [k.sphere(f"rivet{i}", 0.045, (0.04, 0.7 + i * 0.25, 2.05 - i * 0.12), plate_m, seg=10) for i in range(4)]
    for o in [shoulder, head_mass, plate] + rivets:
        k.tag(o, "elephant")

    # Knotted hemp harness rope stretched across the elephant hide
    rope_m = k.mat_noise("hemp_rope", (0.28, 0.21, 0.13), (0.42, 0.32, 0.20), scale=18.0, rough=0.88, bump=0.7)
    rope_pts = [(-0.2, 0.4, 0.55), (-0.02, 0.12, 1.15), (0.08, 0.0, 1.48), (0.22, -0.15, 1.95), (0.45, -0.3, 2.65)]
    rope = k.ribbon("harness_rope", rope_pts, [0.11, 0.11, 0.12, 0.11, 0.10], rope_m, up=(-1, 0, 0))
    knot = k.torus("rope_knot", 0.085, 0.038, (0.04, 0.04, 1.38), rope_m, rot=(68, 18, 0), seg=24, minor=8)
    k.tag(rope, "rope"); k.tag(knot, "rope")

    # Macro Pandava warrior forearm & hand gripping the rope tightly
    skin_m = k.mat_noise("warrior_hand_skin", (0.48, 0.28, 0.18), (0.58, 0.36, 0.24), scale=12.0, rough=0.48, bump=0.25)
    sleeve_m = k.mat("pandava_crimson_armor", (0.52, 0.08, 0.07), rough=0.45, metal=0.25)
    hand = a1.gripping_hand_arm(k, (-0.12, -0.02, 1.42), skin_m, plate_m, sleeve_m, rot=(14, -8, 12), scale=1.15, name="warrior_grip")
    k.tag(hand, "hand")

    # Overcast Kurukshetra dust bounce & flying grit
    k.ground(c1=(0.18, 0.16, 0.14), c2=(0.26, 0.23, 0.20), scale=0.6)
    dust_m = k.glow_falloff("elephant_dust_m", (0.62, 0.58, 0.52), 0.7, 1.8)
    d1 = k.sphere("bg_dust", 1.0, (-2.5, 4.5, 1.5), dust_m, seg=14, scale=(4.5, 2.0, 2.8))
    d1.visible_shadow = False
    k.tag(d1, "dust")
    k.tag(k.motes((-0.3, 0.5, 1.5), (1.2, 1.2, 0.9), n=55, r=(0.008, 0.02), color=(0.75, 0.70, 0.62), strength=1.5, seed=52, name="grit"), "dust")

    k.light("AREA", (-1.5, -1.8, 2.4), color=(0.82, 0.86, 0.94), energy=280, size=3.0, target=(0.1, 0.2, 1.42))
    k.light("AREA", (0.5, -1.5, 0.2), color=(0.75, 0.65, 0.52), energy=180, size=3.0, target=(0.2, 0.4, 1.42))

    k.camera((-0.68, -1.12, 1.48), (0.32, 0.65, 1.32), lens=35, roll=-12, dof_target=(0.04, 0.02, 1.40), fstop=2.8)
    k.post(mist=(4, 28, (0.55, 0.53, 0.50), 0.35), bloom=0.3, vignette=0.35, contrast=10)
