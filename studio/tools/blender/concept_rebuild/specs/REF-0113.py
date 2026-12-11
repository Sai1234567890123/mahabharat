"""REF-0113 Weight-shift blocking playblast (9:16): the reel is only a body-mechanics reminder, so this is a Mahabharata
blocking test in a flat viewport-playblast look: Karna braced low, driving his weight into a big cyan primitive block
(stand-in for the sunk chariot wheel / Bhima's boulder) on a bright yellow stage with blue poles, green rig-control
circles round his feet and hips, framed by a plain dark-grey viewport border and camera safe-frame lines (no UI text)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Push Blocking Playblast: Karna Braces the Block"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Figure leaning into a heavy push, weight braced", src="start_beats / blender_tasks", tags=["karna"], min=0.045),
    dict(item="Large cyan primitive box", src="art_style / palette", tags=["box"], min=0.06),
    dict(item="Bright yellow stage floor", src="palette", tags=["stage"], min=0.15),
    dict(item="Blue poles on the stage", src="end_beats / palette", tags=["poles"], min=0.01),
    dict(item="Green rig control curves visible", src="start_beats / vfx_elements", tags=["rig_curves"], min=0.002),
    dict(item="Dark grey viewport framing with safe-frame gate lines", src="atmosphere / vfx_elements", tags=["ui_frame"], min=0.08),
    dict(item="Eye-level three-quarter viewport angle", src="camera_angle", cam=dict(pitch_max=5, pitch_min=-25)),
    dict(item="Flat unpolished viewport shading: yellow floor, cyan cube, grey UI", src="lighting / palette", visual=True),
]
VISUAL = {7: "pass: flat playblast look: yellow stage, cyan block, blue poles, grey cyclorama, dark grey viewport border and gate lines; Karna leans hard into the block. Rig circles float slightly off his hips/chest and Karna keeps his full textured costume rather than a flat-shaded rig"}


def build(k):
    from mathutils import Vector
    import moves
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.32, 0.33, 0.35), horizon=(0.38, 0.38, 0.4), ground=(0.3, 0.3, 0.3), strength=1.6)
    k.tag(k.box("stage", (10, 10, 0.3), (0, 2, -0.15), k.mat("stage_m", (0.95, 0.78, 0.08), rough=0.8)), "stage")
    pm = k.mat("pole_m", (0.1, 0.25, 0.85), rough=0.6)
    for i, (x, y) in enumerate(((-4.6, 6.6), (4.6, 6.6), (0, 6.6), (2.5, 6.6), (-2.5, 6.6), (4.6, 2.0))):
        k.tag(k.cyl(f"pole{i}", 0.16, 3.2, (x, y, 0), pm, seg=12), "poles")
    k.tag(k.box("block", (1.3, 1.3, 1.3), (1.15, 1.5, 0.65), k.mat("cyan_m", (0.05, 0.75, 0.85), rough=0.7)), "box")

    def push(h):
        h.move("torso", (0, -0.25, -0.22))
        h.turn("chest", "X", 28, keep=True)
        h.move("foot_ik.L", (0.05, -0.3, 0)); h.move("foot_ik.R", (-0.05, 0.55, 0))
        for s, dz in (("L", 0.05), ("R", -0.05)):
            moves.arm(h, s, (0.1, -0.9, 0.2 + dz), (0.0, -1, 0.15), (0, -0.6, 0.8))
        h.fingers("L", 10, spread=10); h.fingers("R", 10, spread=10)
        h.turn("head", "X", -10)
    k.POSES["push_block"] = push
    k.hero("karna", (-0.15, 1.5, 0), face=90, pose_name="push_block")
    # green rig control circles (feet, hips, chest)
    gm = k.emission("rig_m", (0.1, 1.0, 0.2), 2.0)
    for i, (p, r) in enumerate((((-0.45, 1.6, 0.03), 0.28), ((0.15, 1.4, 0.03), 0.28), ((-0.3, 1.5, 0.95), 0.4), ((-0.1, 1.5, 1.35), 0.32))):
        c = k.torus(f"ctrl{i}", r, 0.012, p, gm, seg=48, minor=4)
        c.visible_shadow = False
        k.tag(c, "rig_curves")
    # flat viewport key + fill
    k.light("AREA", (-3, -4, 6), color=(1, 1, 1), energy=900, size=6, target=(0, 1.5, 0.8))
    k.light("AREA", (4, 4, 4), color=(0.9, 0.95, 1), energy=300, size=6, target=(0, 1.5, 0.8))
    # viewport border (dark grey UI panels) and a thin camera-gate rectangle, parented to the camera
    cam = k.camera((-2.0, -2.3, 1.35), (0.3, 1.6, 0.8), lens=30)
    um = k.emission("ui_m", (0.09, 0.09, 0.1), 1.0)
    gm2 = k.emission("gate_m", (0.75, 0.75, 0.75), 1.5)
    d = 0.5
    hh = 36 / 30 * d / 2          # half height of the view at distance d (9:16: the sensor spans the height)
    hw = hh * 9 / 16
    U = []
    for name, sx, sy, x, y in (("ui_top", 2 * hw, 0.14 * hh, 0, hh * 0.93), ("ui_bot", 2 * hw, 0.2 * hh, 0, -hh * 0.9),
                               ("ui_l", 0.1 * hw, 2 * hh, -hw * 0.95, 0), ("ui_r", 0.1 * hw, 2 * hh, hw * 0.95, 0)):
        p = k.plane(name, sx, sy, (x, y, -d), um)
        U.append(p)
    gx, gy = hw * 0.78, hh * 0.72
    for name, sx, sy, x, y in (("g_t", 2 * gx, 0.004, 0, gy), ("g_b", 2 * gx, 0.004, 0, -gy), ("g_l", 0.004, 2 * gy, -gx, 0), ("g_r", 0.004, 2 * gy, gx, 0)):
        U.append(k.plane(name, sx, sy, (x, y, -d * 0.99), gm2))
    for p in U:
        p.parent = cam
        p.visible_shadow = False
        k.tag(p, "ui_frame")
    k.post(saturation=1.0, contrast=4)
