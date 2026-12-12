"""REF-0417 rebuilt as an original 1-vs-many combat-blocking viewport frame (9:16, Blender Workbench/Solid look):
Abhimanyu (crimson and cobalt) mid-kick in the middle of four Kaurava blocking dummies on a plain grey stage, the
dummies flat magenta and dark red. One dummy is knocked back and tipping out of frame with a red/green/blue pivot
gizmo on him; the orange frustum cone of the shot camera is drawn on the stage so the staging can be checked.
Flat studio viewport light, no effects. Abhimanyu is the Arjuna rig tinted crimson/cobalt (no Abhimanyu rig);
the dummies are kit soldiers re-skinned flat."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Chakravyuha blocking: Abhimanyu vs Kaurava dummies on the grey viewport stage"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero mid-kick in crimson/cobalt (Abhimanyu)", src="start_beats / mahabharata_application", tags=["abhimanyu"],
         min=0.03),
    dict(item="Several enemy blocking rigs in magenta and dark red around him", src="start_beats / palette", tags=["enemies"],
         min=0.02),
    dict(item="Knocked-back enemy with a pivot gizmo", src="end_beats", tags=["gizmo"], min=0.002),
    dict(item="Orange camera-frustum cone drawn on the stage", src="end_beats / palette", tags=["frustum"], min=0.003),
    dict(item="Plain grey stage with a viewport grid", src="art_style / palette", tags=["stage"], min=0.15),
    dict(item="Medium-wide group staging from a slightly raised perspective camera", src="shot_scale / camera_angle",
         cam=dict(lens_min=24, lens_max=50, z_min=1.5, z_max=4.5)),
    dict(item="Flat viewport Workbench light: neutral grey UI tones, crimson/cobalt hero, magenta/dark-red enemies, orange frustum",
         src="lighting / palette", visual=True),
]
VISUAL = {
    6: "partial: flat soft viewport light on a neutral grey stage and grid, magenta and dark-red dummies, orange frustum lines and an "
       "RGB pivot gizmo read as a Blender blocking view; the tinted rig reads crimson/maroon with a purple dhoti but no cobalt, "
       "and the knocked-back dummy at the right edge reads as a red mass more than a tipping body",
}


def _kick(h):
    """front kick: right foot driven forward at hip height, torso leaning back, arms out for balance"""
    from moves import arm
    h.move("foot_ik.R", (0.0, -0.75, 0.8))
    h.move("torso", (0, 0.1, -0.08))
    h.turn("chest", "X", -10, keep=True)
    arm(h, "L", (0.75, -0.2, -0.3), (0.9, -0.1, 0.1), (0.95, 0, 0.1))
    arm(h, "R", (0.6, 0.3, -0.4), (0.7, 0.5, 0.0), (0.7, 0.6, 0.0))
    h.fingers("L", 85); h.fingers("R", 85)


def build(k):
    from mathutils import Vector
    import _agent5 as a5
    k.render_setup(samples=16, style="3d", exposure=0.0)
    cam = (1.9, -4.7, 2.2)
    k.world_sky(zenith=(0.24, 0.24, 0.25), horizon=(0.27, 0.27, 0.28), ground=(0.22, 0.22, 0.22), strength=1.2)
    # plain grey stage with a thin viewport grid and red/green axis lines
    S = [k.plane("stage", 60, 60, (0, 4, -0.01), k.mat("stage_grey", (0.24, 0.24, 0.245), 0.9, spec=0.1))]
    gm = k.emission("grid_m", (0.17, 0.17, 0.175), 1.0)
    G = []
    for i in range(-15, 16):
        G.append(k.ribbon(f"gx{i}", [(i, -10, 0.002), (i, 20, 0.002)], [0.012, 0.012], gm))
        G.append(k.ribbon(f"gy{i}", [(-15, i + 5, 0.002), (15, i + 5, 0.002)], [0.012, 0.012], gm))
    S.append(k.join(G, "grid"))
    S.append(k.ribbon("axis_x", [(-15, 0, 0.004), (15, 0, 0.004)], [0.025, 0.025], k.emission("ax_r", (0.6, 0.12, 0.12), 1.0)))
    S.append(k.ribbon("axis_y", [(0, -10, 0.004), (0, 20, 0.004)], [0.025, 0.025], k.emission("ax_g", (0.25, 0.55, 0.12), 1.0)))
    for o in S:
        k.tag(o, "stage")
    # Abhimanyu: Arjuna rig, crimson tint, cobalt accents come from the kit's dark costume tones
    k.POSES["kick_417"] = _kick
    h = k.hero("arjuna", (0, 0.5, 0), face=-25, pose_name="kick_417", tag_name="abhimanyu")
    a5.tint_hero(h, (0.7, 0.03, 0.06), fac=0.75)
    # Kaurava blocking dummies: flat magenta / dark red (Workbench solid colours)
    mag = k.mat("dummy_magenta", (0.65, 0.05, 0.42), 0.6, spec=0.2)
    dred = k.mat("dummy_darkred", (0.17, 0.01, 0.015), 0.6, spec=0.2)
    E = []
    for i, (x, y, f, m) in enumerate(((-1.0, -0.55, -60, mag), (1.7, 1.6, 140, dred), (-1.6, 2.2, -150, mag))):
        E.append(k.kit("krk_kaurava_soldier", (x, y, 0), f, 1.0, m))
    # the knocked-back dummy, tipping backward past the frustum edge
    kb = k.kit("krk_kaurava_soldier", (1.45, -0.7, 0.35), 110, 1.0, dred)
    kb.rotation_euler = (0, math.radians(-38), math.radians(110))
    E.append(kb)
    for o in E:
        k.tag(o, "enemies")
    # pivot gizmo on the knocked-back dummy: red/green/blue arrows and a white ring
    c = Vector((1.25, -1.15, 1.2))
    Z = []
    for ax, col in ((Vector((0.6, 0, 0)), (1, 0.15, 0.15)), (Vector((0, 0.6, 0)), (0.3, 1, 0.2)), (Vector((0, 0, 0.6)), (0.2, 0.4, 1))):
        mm = k.emission(f"gz_{col}", col, 1.5)
        b = a5.beam(k, "gz_shaft", c, c + ax, 0.03, 0.03, mm, seg=8)
        t = a5.beam(k, "gz_tip", c + ax, c + ax * 1.3, 0.08, 0.0, mm, seg=10)
        Z += [b, t]
    Z.append(k.torus("gz_ring", 0.45, 0.012, tuple(c), k.emission("gz_w", (0.9, 0.9, 0.9), 1.3), seg=64, minor=4))
    for o in Z:
        o.visible_shadow = False
        k.tag(o, "gizmo")
    # orange frustum cone of the shot camera (placed off to the left, looking across the fight)
    om = k.emission("frustum_orange", (1.0, 0.45, 0.05), 1.6)
    apex = Vector((-2.6, -1.6, 1.4))
    look = Vector((0.4, 1.0, 0.9))
    fwd = (look - apex).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(fwd)
    far = [apex + fwd * 3.6 + right * sx * 1.3 + up * sz * 1.4 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    F = [k.ribbon(f"fr{i}", [apex, p], [0.025, 0.025], om, up=tuple(up)) for i, p in enumerate(far)]
    for i in range(4):
        F.append(k.ribbon(f"fe{i}", [far[i], far[(i + 1) % 4]], [0.025, 0.025], om, up=tuple(fwd)))
    F.append(k.box("cam_body", (0.4, 0.3, 0.3), tuple(apex - fwd * 0.2), k.mat("cam_grey", (0.1, 0.1, 0.1), 0.5)))
    for o in F:
        o.visible_shadow = False
        k.tag(o, "frustum")
    # flat Workbench-like studio light
    k.light("AREA", (3, -5, 7), color=(1, 1, 1), energy=1400, size=8, target=(0, 0.5, 1))
    k.light("AREA", (-5, -2, 4), color=(0.95, 0.97, 1.0), energy=500, size=8, target=(0, 0.5, 1))
    k.camera(cam, (0.1, 0.4, 0.9), lens=32)
    k.post(vignette=0.05, contrast=4, saturation=1.05)
