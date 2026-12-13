"""CON-0333 Body-mechanics blocking playblast: Karna braces and pushes a heavy cyan proxy block (stand-in for the
mired chariot wheel / boulder) across a bright yellow floor against a flat grey cyc, rig locator poles and flags around;
flat default viewport shading framed by dark software-UI bars. A mechanics reminder, not a lookdev shot."""
import math
TITLE = "Blocking playblast: Karna braces against a heavy cyan proxy block"
CHECKLIST = [
    dict(item="Karna braced, leaning into the push", src="story / animation", tags=["karna"], min=0.03),
    dict(item="Large cyan primitive proxy block", src="palette / description", tags=["block"], min=0.08),
    dict(item="Bright yellow floor", src="palette", tags=["floor"], min=0.15, where="lower_third"),
    dict(item="Rig locator poles with coloured flags/curves", src="vfx (rig curves, locators)", tags=["locators"], min=0.003),
    dict(item="Dark grey software UI framing", src="palette / lighting", tags=["ui"], min=0.08),
    dict(item="Eye-level three-quarter viewport angle", src="camera", cam=dict(pitch_min=-10, pitch_max=5, lens_max=40)),
    dict(item="Flat default viewport shading: yellow floor, cyan cube, grey backdrop, dark UI", src="lighting / palette", visual=True),
]
TARGET_CELL = (4, 6)
VISUAL = {6: "partial: flat viewport-like light, grey cyc, cyan block, yellow floor and dark UI bars read; AgX desaturates the cyan/yellow to pastel and there is no monitor-glass glare"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    k.render_setup(samples=20, style="3d", exposure=0.4)
    k.world_sky(zenith=(0.55, 0.56, 0.6), horizon=(0.6, 0.6, 0.63), strength=1.2)
    floor = k.box("stage_floor", (16, 8, 0.4), (1, 1, -0.2), k.mat("yellow_floor", (1.0, 0.62, 0.04), 0.6))
    k.tag(floor, "floor")
    k.box("cyc", (30, 0.2, 14), (1, 6, 6), k.mat("grey_cyc", (0.45, 0.46, 0.5), 0.9))

    def push(h):
        from moves import arm
        h.move("foot_ik.L", (0.12, -0.3, 0)); h.move("foot_ik.R", (-0.12, 0.55, 0))
        h.move("torso", (0, -0.22, -0.12))
        h.turn("torso", "X", 18); h.turn("chest", "X", 10, keep=True)
        for s in "LR":
            arm(h, s, (0.15, -0.9, 0.05), (0.08, -1, 0.15), (0, -1, 0.25))
        h.fingers("L", 30); h.fingers("R", 30)
        h.turn("head", "X", -14)
    k.POSES["push"] = push
    h = k.hero("karna", (-0.55, 0, 0), face=90, pose_name="push")
    A.slim(h, 1)
    k.tag(h.rig, "karna")
    cube = k.box("proxy_block", (1.6, 1.6, 1.6), (1.15, 0.0, 0.8), k.mat("cyan", (0.0, 0.85, 0.8), 0.5, emit=(0.0, 0.6, 0.55), emit_strength=0.4))
    k.tag(cube, "block")
    # rig locators / curves: thin grey poles with blue and red flags, a green NURBS-like ring
    pm = k.mat("pole_grey", (0.7, 0.7, 0.72), 0.5)
    for i, (x, y, col) in enumerate(((2.8, 1.5, (0.05, 0.1, 0.9)), (-3.5, 2.5, (0.9, 0.05, 0.05)), (4.5, 3.0, (0.05, 0.1, 0.9)))):
        k.tag(k.cyl(f"loc_pole{i}", 0.03, 3.2, (x, y, 0), pm), "locators")
        k.tag(k.sphere(f"loc_knob{i}", 0.07, (x, y, 3.2), pm), "locators")
        k.tag(k.box(f"loc_flag{i}", (0.8, 0.04, 0.12), (x + 0.4, y, 2.9), k.emission(f"flag{i}", col, 1.5)), "locators")
    k.tag(k.torus("ctrl_ring", 0.5, 0.012, (-0.9, 0, 0.05), k.emission("ctrl_green", (0.1, 0.9, 0.3), 2.0)), "locators")
    k.tag(k.torus("ctrl_ring2", 0.35, 0.01, (-0.9, -0.1, 1.15), k.emission("ctrl_green2", (0.1, 0.9, 0.3), 2.0), rot=(0, 90, 0)), "locators")
    # flat viewport-ish lighting: soft overhead + front fill
    k.light("AREA", (0, -2, 6), (1, 1, 1), 600, 6.0, target=(0.3, 0, 0.8))
    k.light("AREA", (-2, -6, 2), (1, 1, 1), 250, 4.0, target=(0.3, 0, 0.8))
    cam_loc = Vector((-1.5, -5.8, 1.3))
    cam = k.camera(tuple(cam_loc), (0.4, 0.3, 0.95), lens=30)
    # dark software UI bars just in front of the lens (bottom panel, top header, side strip)
    ui = k.emission("ui_dark", (0.03, 0.035, 0.04), 1.0)
    mw = cam.matrix_world
    import bpy
    bpy.context.view_layer.update()
    mw = cam.matrix_world

    def ui_bar(nm, cx, cy, w, hgt):
        # in camera space at depth 0.5 m (frame half-width there = 0.5*18/30 = 0.3)
        p = k.plane(nm, w, hgt, (0, 0, 0), ui)
        p.parent = cam
        p.location = (cx, cy, -0.5)
        k.tag(p, "ui")
    ui_bar("ui_bottom", 0, -0.145, 0.62, 0.07)
    ui_bar("ui_top", 0, 0.16, 0.62, 0.045)
    ui_bar("ui_left", -0.292, 0, 0.02, 0.36)
    k.post(contrast=4, saturation=1.05, vignette=0.1)
