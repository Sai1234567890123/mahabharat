"""CON-0333 Body-mechanics blocking playblast (flat viewport look): the rigged Karna braced low, shoulder into a big cyan
proxy block (stand-in for the sunken chariot wheel / boulder weight test), feet driving on a bright yellow stage, green
rig control curves around his feet and hips, all inside a dark-grey software viewport frame with a camera safe-frame
gate; flat unlit shading."""
import math
TITLE = "Karna pushes the cyan proxy block in a flat viewport playblast"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna braced, pushing the heavy block (weight-shift pose)", src="description / animation", tags=["karna"], min=0.03),
    dict(item="Large cyan primitive box", src="description / palette", tags=["box"], min=0.06),
    dict(item="Bright yellow stage floor", src="palette", tags=["stage"], min=0.15),
    dict(item="Green rig control curves / locators", src="vfx / description", tags=["rig_curves"], min=0.004),
    dict(item="Dark-grey viewport UI framing and camera safe-frame gate", src="art style / vfx", tags=["ui"], min=0.08),
    dict(item="Eye-level three-quarter viewport angle", src="camera", cam=dict(z_min=1.0, z_max=2.6, pitch_min=-20, pitch_max=5)),
    dict(item="Flat default viewport shading", src="lighting", visual=True),
    dict(item="Palette: bright yellow floor, cyan cube, dark grey UI", src="palette", visual=True),
]
VISUAL = {6: "pass: flat, evenly lit viewport-style shading with soft default shadows on a grey void backdrop",
          7: "pass: bright yellow stage, cyan proxy block, dark-grey UI border and grey safe-frame gate; note Karna's hands stop short of the block (braced pose not in contact) and no monitor-glass reflections are faked"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.33, 0.33, 0.34), horizon=(0.38, 0.38, 0.39), ground=(0.3, 0.3, 0.3), strength=1.4)
    k.light("AREA", (-3, -4, 6), (1, 1, 1), 1200, 8.0, target=(0, 0, 0))
    stage = k.box("stage", (8, 8, 0.2), (0, 1.0, -0.1), k.mat("yellow_floor", (0.85, 0.7, 0.05), 0.9))
    k.tag(stage, "stage")
    box = k.box("cyan_box", (1.6, 1.6, 1.6), (0.9, 1.6, 0.8), k.mat("cyan_m", (0.05, 0.7, 0.85), 0.8), rot=(0, 0, 15))
    k.tag(box, "box")
    ka = k.hero("karna", (-0.45, 1.0, 0), -95, "braced")
    A.slim(ka, 1)
    gm = k.emission("curve_m", (0.1, 1.0, 0.2), 3.0)
    curves = [k.torus("ctl_hips", 0.45, 0.012, (-0.45, 0.9, 1.0), gm, seg=48, minor=4),
              k.torus("ctl_root", 0.7, 0.012, (-0.45, 0.9, 0.03), gm, seg=48, minor=4),
              k.torus("ctl_foot_l", 0.16, 0.01, (-0.75, 1.05, 0.05), gm, seg=32, minor=4, scale=(1, 1.6, 1)),
              k.torus("ctl_foot_r", 0.16, 0.01, (-0.2, 0.7, 0.05), gm, seg=32, minor=4, scale=(1, 1.6, 1)),
              k.torus("ctl_chest", 0.35, 0.012, (-0.3, 0.9, 1.45), gm, seg=48, minor=4)]
    for o in curves:
        o.visible_shadow = False
        k.tag(o, "rig_curves")
    loc = k.emission("loc_m", (1.0, 0.2, 0.2), 3.0)
    for ax in ((0.3, 0.012, 0.012), (0.012, 0.3, 0.012), (0.012, 0.012, 0.3)):
        k.tag(k.box("locator", ax, (0.9, 1.6, 1.85), loc), "rig_curves")
    # viewport UI frame: dark grey panels close to the lens, a thin safe-frame gate
    cam = (-2.9, -3.1, 1.8)
    look = (0.0, 1.2, 0.9)
    k.camera(cam, look, lens=30)
    import bpy
    from mathutils import Vector
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.5                                   # panels 0.5 m in front of the lens; frame half-size there
    hw = d * 18 / 30; hh = hw * 9 / 16
    ui = k.emission("ui_grey", (0.06, 0.06, 0.065), 1.0)
    gate = k.emission("gate_m", (0.55, 0.55, 0.55), 1.0)

    def card(name, w, h, x, y, m):
        o = k.plane(name, w, h, (0, 0, 0), m)
        o.matrix_world = M @ __import__("mathutils").Matrix.Translation(Vector((x, y, -d)))
        return o
    P = [card("ui_top", 2 * hw, hh * 0.18, 0, hh * 0.91, ui), card("ui_left", hw * 0.16, 2 * hh, -hw * 0.92, 0, ui),
         card("ui_bottom", 2 * hw, hh * 0.12, 0, -hh * 0.94, ui), card("ui_right", hw * 0.1, 2 * hh, hw * 0.95, 0, ui)]
    gw, gh = hw * 0.66, hh * 0.68
    for i, (w, h, x, y) in enumerate(((2 * gw, 0.0015, 0, gh), (2 * gw, 0.0015, 0, -gh), (0.0015, 2 * gh, -gw, 0), (0.0015, 2 * gh, gw, 0))):
        P.append(card(f"gate{i}", w, h, x + 0.05 * hw, y, gate))
    for o in P:
        k.tag(o, "ui")
    k.post(contrast=0, saturation=1.0)
