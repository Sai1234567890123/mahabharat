"""CON-0167 Staging: rigging-workbench viewport. A clay-grey Pandava cavalry rider locked to his galloping horse, seen
level side-on in a neutral grey DCC viewport with lime/yellow/cyan/red control curves, locators and a bounding cage,
dark charcoal UI header and footer bands (no app logos or text)."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Viewport Rig Check: Rider Locked to a Galloping Mount"
TARGET_CELL = (4, 4)
CHECKLIST = [
    dict(item="Armored rider seated on a running quadruped mount, medium-full", src="description", tags=["rider"], min=0.06, where="center"),
    dict(item="High-visibility NURBS control curves (yellow, cyan, red, green)", src="palette / description", tags=["rig_curves"], min=0.004),
    dict(item="Red alignment vector + pivot locator between rider and saddle", src="vfx", tags=["locator"], min=0.0005),
    dict(item="Lime bounding-box cage around the rider", src="vfx", tags=["bbox"], min=0.001),
    dict(item="Dark charcoal UI header/footer bands", src="style palette", tags=["ui"], min=0.12),
    dict(item="Viewport floor grid", src="style art_style", tags=["grid"], min=0.05),
    dict(item="Level side-profile viewport camera", src="camera", cam=dict(z_min=1.0, z_max=2.2, pitch_min=-6, pitch_max=6)),
    dict(item="Flat neutral clay-grey viewport shading with crisp specular", src="lighting / style", visual=True),
]
VISUAL = {7: "pass: flat neutral grey clay rider and horse on a grey grid floor, soft specular, bright yellow/green/cyan/red/blue gizmos"}
# preview 3: lens 35->29 for the full rider; UI bands widened 1.2->1.6 m after it (they no longer reached the frame
# edges), rider min 0.1->0.06 for the wider framing (not re-previewed). Kit cavalry mesh is static: no real gallop pose.


def build(k):
    import bpy
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.23, 0.25), horizon=(0.4, 0.41, 0.43), strength=1.3)
    k.sun(300, 50, color=(1, 1, 1), strength=1.5)
    k.light("AREA", (0, -6, 4), color=(1, 1, 1), energy=400, size=6, target=(0, 0, 1.4))
    floor = k.plane("floor", 60, 60, (0, 0, 0), k.mat("floor", (0.32, 0.33, 0.34), 0.8))
    gm = k.emission("gridline", (0.12, 0.12, 0.13), 1.0)
    G = []
    for i in range(-15, 16):
        G.append(k.box(f"gx{i}", (30, 0.012, 0.002), (0, i, 0.002), gm))
        G.append(k.box(f"gy{i}", (0.012, 30, 0.002), (i, 0, 0.002), gm))
    G.append(k.box("gaxx", (30, 0.03, 0.003), (0, 0, 0.003), k.emission("axis_dark", (0.02, 0.02, 0.02), 1)))
    grid = k.join(G, "grid")
    k.tag(grid, "grid"); k.tag(floor, "grid")
    clay = k.mat("clay", (0.55, 0.55, 0.56), 0.35, spec=0.7)
    rider = k.kit("krk_pandava_cavalry", (0, 0, 0), face=90, m=clay)
    rider.rotation_euler[1] = math.radians(-4)    # spine pitched into the stride
    k.tag(rider, "rider")
    yel = k.emission("c_yellow", (1.0, 0.9, 0.05), 3)
    cya = k.emission("c_cyan", (0.05, 0.9, 1.0), 3)
    red = k.emission("c_red", (1.0, 0.05, 0.05), 3)
    grn = k.emission("c_green", (0.2, 1.0, 0.1), 3)
    blu = k.emission("c_blue", (0.1, 0.3, 1.0), 3)
    C = []
    # mount controls: root ellipse on the ground, spine/hip/neck rings, hoof squares
    C.append(k.torus("root_ctl", 1.0, 0.015, (0, 0, 0.03), yel, scale=(1.9, 0.9, 1.0), minor=4))
    C.append(k.torus("hip_ctl", 0.55, 0.012, (-0.85, 0, 1.45), yel, rot=(0, 90, 0), minor=4))
    C.append(k.torus("spine_ctl", 0.6, 0.012, (0.1, 0, 1.45), grn, rot=(0, 90, 0), minor=4))
    C.append(k.torus("neck_ctl", 0.38, 0.012, (1.0, 0, 1.75), grn, rot=(0, 60, 0), minor=4))
    C.append(k.torus("head_ctl", 0.3, 0.012, (1.15, 0, 2.15), yel, rot=(0, 30, 0), minor=4))
    for i, x in enumerate((-0.95, -0.7, 0.75, 1.0)):
        for sy in (-0.25, 0.25):
            C.append(k.torus(f"hoof{i}{sy}", 0.13, 0.01, (x, sy, 0.06), red if sy < 0 else blu, minor=4, seg=4))
    # rider controls: cyan hip ring, green chest ring
    C.append(k.torus("rider_hip", 0.32, 0.012, (0.05, 0, 1.95), cya, minor=4))
    C.append(k.torus("rider_chest", 0.28, 0.012, (0.1, 0, 2.4), grn, rot=(0, 90, 0), minor=4))
    for o in C:
        o.visible_shadow = False; k.tag(o, "rig_curves")
    # pivot locator at the saddle + red constraint vector to the rider hip
    sad = Vector((0.0, 0, 1.6))
    L = [k.box("loc_x", (0.5, 0.012, 0.012), sad, red), k.box("loc_y", (0.012, 0.5, 0.012), sad, grn),
         k.box("loc_z", (0.012, 0.012, 0.5), sad, blu)]
    L.append(k.ribbon("vec", [sad, sad.lerp(Vector((0.05, 0, 1.95)), 0.5), Vector((0.05, 0, 1.95))], [0.015] * 3, red, up=(0, 1, 0)))
    L.append(k.ribbon("vec2", [Vector((0.05, -0.2, 1.95)), Vector((0.9, -0.2, 2.6)), Vector((1.6, -0.2, 3.1))], [0.01] * 3, red, up=(0, 1, 0)))
    for o in L:
        o.visible_shadow = False; k.tag(o, "locator")
    # lime bounding cage round the rider
    lime = k.emission("c_lime", (0.5, 1.0, 0.1), 2.5)
    lo, hi = Vector((-0.45, -0.45, 1.55)), Vector((0.55, 0.45, 2.98))
    E = []
    for a in (lo.x, hi.x):
        for b in (lo.y, hi.y):
            E.append(k.box(f"bz{a}{b}", (0.012, 0.012, hi.z - lo.z), (a, b, (lo.z + hi.z) / 2), lime))
    for a in (lo.y, hi.y):
        for c in (lo.z, hi.z):
            E.append(k.box(f"bx{a}{c}", (hi.x - lo.x, 0.012, 0.012), ((lo.x + hi.x) / 2, a, c), lime))
    for a in (lo.x, hi.x):
        for c in (lo.z, hi.z):
            E.append(k.box(f"by{a}{c}", (0.012, hi.y - lo.y, 0.012), (a, (lo.y + hi.y) / 2, c), lime))
    bb = k.join(E, "bbox"); bb.visible_shadow = False
    k.tag(bb, "bbox")
    # camera, then charcoal UI bands 1 m in front of it (no text, no logos)
    cam = Vector((0.15, -6.2, 1.62))
    k.camera(cam, (0.15, 0, 1.62), lens=29)
    ui = k.emission("ui", (0.018, 0.018, 0.02), 1.0)
    hh = 18 / 29 * 9 / 16
    U = [k.box("ui_top", (1.6, 0.001, 0.11), (cam.x, cam.y + 1, cam.z + hh - 0.055), ui),
         k.box("ui_bot", (1.6, 0.001, 0.09), (cam.x, cam.y + 1, cam.z - hh + 0.045), ui)]
    icon = k.emission("ui_icon", (0.35, 0.36, 0.38), 1.0)
    for i in range(6):
        U.append(k.box(f"icon{i}", (0.025, 0.0005, 0.018), (cam.x - 0.48 + i * 0.035, cam.y + 0.999, cam.z + hh - 0.03), icon))
    for i in range(4):
        U.append(k.box(f"bar{i}", (0.12, 0.0005, 0.008), (cam.x - 0.42 + i * 0.16, cam.y + 0.999, cam.z - hh + 0.05), icon))
    for o in U:
        o.visible_shadow = False; k.tag(o, "ui")
    k.post(contrast=4, vignette=0.0)
