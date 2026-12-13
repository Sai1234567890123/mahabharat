"""CON-0167 Rig-workbench check for the Kurukshetra cavalry: Arjuna in clay off-white armour seated on a sage-olive
clay war-horse, side profile in a neutral grey DCC viewport, with lime/yellow wireframe control cages around the
mount, cyan locator rings, red parent-offset vector lines and RGB axis pivots; dark charcoal UI header/footer bars
(no text). The reel cells show the viewport as a small grey square on a black phone frame, so TARGET_CELL (1, 4) is
rough (the concept text wins: viewport fills the frame)."""
import math
import random
TITLE = "Viewport rig check: Arjuna locked to a galloping mount"
TARGET_CELL = (1, 4)
CHECKLIST = [
    dict(item="Armoured rider seated atop the running mount", src="description", tags=["rider"], min=0.02),
    dict(item="Quadruped mount in muted olive/sage clay", src="description / palette", tags=["mount"], min=0.08),
    dict(item="Lime-green / yellow wireframe control cages", src="style / vfx", tags=["cages"], min=0.01),
    dict(item="Red constraint / offset vector lines", src="vfx", tags=["vectors"], min=0.001),
    dict(item="Axis locators / pivot gizmos", src="vfx", tags=["locators"], min=0.0005),
    dict(item="Dark charcoal UI header and footer", src="palette", tags=["ui"], min=0.08),
    dict(item="Level side-profile viewport camera", src="camera", cam=dict(pitch_min=-12, pitch_max=8)),
    dict(item="Flat neutral viewport clay shading with crisp speculars", src="lighting", visual=True),
    dict(item="Neutral grey, charcoal UI, lime/yellow cages, red lines", src="palette", visual=True),
]
VISUAL = {7: "pass: flat neutral clay shading on grey viewport floor grid, soft speculars on the sage mount and clay rider",
          8: "pass: grey viewport, charcoal header/footer bars, lime body cages, yellow leg rings, red offset vectors, RGB axis locators; reel cell is a black phone frame around a small viewport, so vs_target_cell is low (shape 0) by design"}


def _ride(h):
    from moves import arm
    h.move("torso", (0, 0.0, -0.42))
    h.move("foot_ik.L", (0.32, -0.15, 0.3)); h.move("foot_ik.R", (-0.32, -0.15, 0.3))
    h.turn("chest", "X", 12, keep=True)
    for s in "LR":
        arm(h, s, (0.15, -0.6, -0.6), (0.05, -1, -0.2), (0, -1, -0.1))
    h.fingers("L", 80); h.fingers("R", 80)


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import bpy
    from mathutils import Vector
    import _agent5 as A
    k.POSES["ride"] = _ride
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.36, 0.37, 0.39), horizon=(0.42, 0.43, 0.45), strength=1.2)
    grid = k.mat("viewport_floor", (0.3, 0.31, 0.32), 0.8)
    k.plane("floor", 60, 60, (0, 0, 0), grid)
    lm = k.emission("grid_line", (0.22, 0.23, 0.24), 1.0)
    for i in range(-12, 13):
        k.box(f"gx{i}", (0.02, 60, 0.002), (i * 1.0, 0, 0.002), lm)
        k.box(f"gy{i}", (60, 0.02, 0.002), (0, i * 1.0, 0.002), lm)
    k.sun(150, 50, (1, 1, 1), 2.5)
    k.light("AREA", (-3, -6, 5), (1, 1, 1), 600, 6, target=(0, 0, 1.3))
    sage = k.mat("clay_sage", (0.33, 0.36, 0.25), 0.35, spec=0.6)
    clay = k.mat("clay_white", (0.55, 0.55, 0.53), 0.35, spec=0.7)
    hs = k.kit("krk_horse_white", (0, 0, 0), face=-90, m=sage)
    hs.rotation_euler.y = math.radians(-4)
    k.tag(hs, "mount")
    h = k.hero("arjuna", (-0.05, 0.0, 0.98), face=-90, pose_name="ride", silhouette=clay)
    A.slim(h, 0)
    k.tag(h.rig, "rider")
    # wireframe control cages around the mount (lime body hoops, yellow leg rings) and cyan locators on the rider
    lime = k.emission("cage_lime", (0.45, 1.0, 0.1), 3.0)
    yel = k.emission("cage_yellow", (1.0, 0.9, 0.1), 3.0)
    cyan = k.emission("cage_cyan", (0.1, 0.9, 1.0), 3.0)
    red = k.emission("vec_red", (1.0, 0.08, 0.05), 4.0)

    def cage(name, r, h_, loc, m, rot, seg=8):
        c = k.cyl(name, r, h_, loc, m, seg=seg, rot=rot, smooth=False)
        w = c.modifiers.new("wire", "WIREFRAME"); w.thickness = 0.018
        return k.tag(c, "cages")
    cage("body_cage", 0.55, 2.3, (1.15, 0, 1.35), lime, (0, -90, 0), seg=10)
    cage("neck_cage", 0.3, 0.9, (-1.0, 0, 1.55), lime, (0, -55, 0))
    for i, x in enumerate((-0.85, -0.6, 0.75, 1.0)):
        k.tag(k.torus(f"leg_ring{i}", 0.17, 0.012, (x, 0.18 if i % 2 else -0.18, 0.45), yel, seg=32, minor=6), "cages")
        k.tag(k.torus(f"hoof_ring{i}", 0.2, 0.012, (x, 0.18 if i % 2 else -0.18, 0.08), yel, seg=32, minor=6), "cages")
    k.tag(k.torus("hip_ctrl", 0.45, 0.014, (0.15, 0, 1.55), cyan, seg=48, minor=6), "cages")
    k.tag(k.torus("cog_ctrl", 0.8, 0.014, (0, 0, 0.03), yel, seg=64, minor=6), "cages")
    # red parent-offset vectors: rider hip -> saddle, saddle -> ground pivot
    for i, (a, b) in enumerate([((0.15, 0, 1.55), (0.1, 0, 1.15)), ((0.1, 0, 1.15), (0, 0, 0.03)),
                                ((0.15, 0, 1.55), (-1.2, 0, 2.0))]):
        k.tag(k.ribbon(f"vec{i}", [Vector(a), Vector(b)], [0.025, 0.025], red, up=(0, 1, 0)), "vectors")
    # RGB axis locators
    for j, p in enumerate([(0.15, -0.05, 1.55), (0, -0.05, 0.03), (-1.2, -0.05, 2.0)]):
        for ax, col in enumerate([(1, 0.1, 0.1), (0.2, 1, 0.2), (0.2, 0.4, 1)]):
            d = [0, 0, 0]; d[ax] = 0.35
            m = k.emission(f"axis{ax}", col, 4)
            k.tag(k.ribbon(f"axis{j}_{ax}", [Vector(p), Vector(p) + Vector(d)], [0.02, 0.02], m,
                           up=(0, 1, 0) if ax != 1 else (0, 0, 1)), "locators")
    cam = k.camera((0.0, -6.6, 1.45), (0.0, 0, 1.4), lens=44)
    # charcoal UI header / footer bars just in front of the lens
    bpy.context.view_layer.update()
    ui = k.emission("ui_charcoal", (0.03, 0.032, 0.035), 1.0)
    M = cam.matrix_world
    for nm, yy in (("ui_header", 0.107), ("ui_footer", -0.107)):
        p = k.plane(nm, 0.45, 0.028, (0, 0, 0), ui)
        p.matrix_world = M @ __import__("mathutils").Matrix.Translation((0, yy, -0.5))
        k.tag(p, "ui")
    k.post(contrast=4, saturation=1.0)
