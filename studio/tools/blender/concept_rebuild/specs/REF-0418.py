"""REF-0418 rebuilt as an original Bhima gada-swing clay test (9:16, 3D lookdev): an untextured matte-grey clay
Bhima at the peak of a torso-driven horizontal swing of a massive log gada, wide stance, hips leading, the log
dragging behind his hands, grey motion-blur streaks fanning along its arc. He stands on a warm off-white gridded
studio floor in a pitch-black void under one hard directional key that throws a crisp floor shadow. Bhima is the
Arjuna rig skinned in clay (no Bhima rig); the log gada is a tapered, knotted cylinder."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Clay Bhima: heavy log-gada swing on the gridded studio floor"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Muscular warrior (Bhima) in a full-body heavy swing, matte clay", src="start_beats / mahabharata_application",
         tags=["bhima"], min=0.04),
    dict(item="Giant log club dragging behind his hands", src="start_beats / blender_tasks", tags=["gada"], min=0.01),
    dict(item="Directional motion-blur streaks along the swing arc", src="vfx_elements", tags=["blur"], min=0.01),
    dict(item="Warm off-white gridded floor", src="art_style / palette", tags=["floor"], min=0.15),
    dict(item="Eye-level / slightly low front-three-quarter full-body framing", src="camera_angle / shot_scale",
         cam=dict(z_max=1.6, lens_min=28, lens_max=60)),
    dict(item="Hard directional key with a crisp floor shadow against a pure black void", src="lighting", visual=True),
    dict(item="Monochrome matte clay grey, warm off-white floor, pitch black; mass and momentum", src="palette / atmosphere", visual=True),
]
VISUAL = {
    5: "pass: one hard key throws a crisp long floor shadow; the floor falls off into a pure black void (a faint back spot rims him)",
    6: "partial: matte clay grey hero and log on a warm off-white grid against pitch black; the blur streaks are separate pale "
       "bands crossing in front of his chest and face, so they read as graphic speed lines more than real blur, and the "
       "Arjuna rig reads lean rather than massive",
}


def _swing(h):
    """horizontal swing peak: wide stance, hips and chest twisted toward his right, both hands out at his right hip"""
    from moves import arm
    h.move("torso", (0, 0, -0.14))
    h.move("foot_ik.L", (0.2, -0.25, 0.0)); h.move("foot_ik.R", (-0.2, 0.3, 0.0))
    h.turn("chest", "Z", -28, keep=True)
    h.turn("chest", "X", 8, keep=True)
    arm(h, "R", (0.75, -0.45, -0.45), (0.85, -0.45, -0.25), (0.9, -0.4, -0.15))
    arm(h, "L", (-0.2, -0.8, -0.55), (-0.75, -0.6, -0.2), (-0.85, -0.5, -0.1))
    h.fingers("L", 85); h.fingers("R", 85)
    h.turn("head", "Z", -15, keep=True)


def build(k):
    from mathutils import Vector
    import _agent5 as a5
    k.POSES["swing_418"] = _swing
    k.render_setup(samples=16, style="3d", exposure=0.0)
    cam = (1.7, -4.3, 1.5)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), ground=(0, 0, 0), strength=0.0)
    # warm off-white gridded studio floor (finite, falls off into the black void)
    fm = k.mat("studio_floor", (0.62, 0.56, 0.48), 0.85, spec=0.2)
    gm = k.mat("grid_line", (0.18, 0.16, 0.14), 0.9)
    F = [k.plane("floor_base", 9, 9, (0, 0.5, 0), fm)]
    G = []
    for i in range(-9, 10):
        v = i * 0.5
        G.append(k.ribbon(f"gx{i}", [(v, -4.0, 0.004), (v, 5.0, 0.004)], [0.012, 0.012], gm))
        G.append(k.ribbon(f"gy{i}", [(-4.5, v + 0.5, 0.004), (4.5, v + 0.5, 0.004)], [0.012, 0.012], gm))
    F.append(k.join(G, "floor_grid"))
    for o in F:
        k.tag(o, "floor")
    clay = k.mat("clay", (0.42, 0.42, 0.42), 0.75, spec=0.3)
    h = k.hero("arjuna", (0, 0.3, 0), face=-20, pose_name="swing_418", scale=1.08, tag_name="bhima", silhouette=clay)
    pR, pL = a5.hand(h, "R"), a5.hand(h, "L")
    grip = (pR + pL) / 2
    hip = Vector((0, 0.3, grip.z))
    d = (grip - hip); d.z = 0; d.normalize()
    side = Vector((0, 0, 1)).cross(d)
    # the log gada trails behind the hands (dragging along the swing): out past his right hand and back along the arc
    dirn = (d * 0.75 + side * 0.65 + Vector((0, 0, 0.12))).normalized()
    log_m = k.mat_noise("log_clay", (0.36, 0.36, 0.36), (0.48, 0.48, 0.47), scale=6.0, rough=0.8, bump=0.6)
    tip = grip + dirn * 2.0
    L = [a5.beam(k, "log", grip - dirn * 0.25, tip, 0.07, 0.2, log_m, seg=14),
         k.sphere("log_end", 0.21, tuple(tip), log_m, seg=14)]
    for i, t in enumerate((0.45, 0.7, 0.88)):
        L.append(k.sphere(f"knot{i}", 0.07 + 0.05 * t, tuple(grip + dirn * 2.0 * t + side * 0.08), log_m, seg=10))
    for o in L:
        o.visible_shadow = True
        k.tag(o, "gada")
    # grey motion-blur streaks fanning behind the log along its horizontal arc (the swing travels toward -side)
    ang = math.degrees(math.atan2(tip.y - hip.y, tip.x - hip.x))
    B = []
    bm_ = k.glow_falloff("blur_m", (0.7, 0.7, 0.69), 0.35, 1.2)
    for i, (r, hgt) in enumerate(((1.2, 0.07), (1.55, 0.1), (1.9, 0.13), (2.2, 0.1))):
        B.append(a5.arc_sheet(k, f"blur{i}", (hip.x, hip.y, grip.z), r, ang + 6, ang + 70, hgt, 0.02, bm_, z0=dirn.z * r * 0.5 + (i - 1.5) * 0.16, rise=0.1 + 0.12 * i))
    for o in B:
        k.tag(o, "blur")
    # one hard directional key (crisp shadow), faint rim so the clay separates from the void
    k.sun(azimuth=-55, elevation=48, color=(1.0, 0.97, 0.92), strength=4.0, angle=0.6)
    k.light("SPOT", (-2.5, 4.5, 3.0), color=(0.9, 0.92, 1.0), energy=600, size=0.3, target=(0, 0.3, 1.2), spot=30)
    k.camera(cam, (0, 0.4, 0.95), lens=35)
    k.post(vignette=0.25, contrast=10, saturation=0.9)
