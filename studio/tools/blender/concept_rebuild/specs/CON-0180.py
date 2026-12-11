"""CON-0180 Low-angle vertical staging: armored winged celestial warrior suspended mid-air above massed army."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Airborne Winged Warrior Over Massed Army"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Armored celestial warrior suspended mid-air clutching chest spear shaft", src="description / animation", tags=["karna"], min=0.025, where="upper_half"),
    dict(item="Tattered feathered wings framing the airborne warrior", src="description / lighting", tags=["wings"], min=0.03, where="upper_half"),
    dict(item="Spear shaft clutched at his chest", src="description / assets", tags=["spear"], min=0.0015),
    dict(item="Vast medieval army phalanx massed on the plain far below", src="description / camera", tags=["army"], min=0.02, where="lower_third"),
    dict(item="Steep upward low-angle perspective", src="camera", cam=dict(lens_max=28, pitch_min=8)),
    dict(item="Overcast storm-diffused zenith light on wet gunmetal armor and tattered feathers", src="lighting", visual=True),
    dict(item="Muted desaturated dark-fantasy cinema grade with charcoal storm sky", src="palette / style", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def _wing(k, side, origin, feather_m, quill_m):
    parts = []
    for i in range(11):
        f = i / 10.0
        L = 1.45 + 0.85 * math.sin(f * math.pi * 0.85)
        ang_z = side * math.radians(18 + f * 58)
        ang_y = side * math.radians(12 + f * 22)
        dx = side * math.cos(math.radians(20 + f * 48)) * L
        dy = 0.25 + f * 0.45
        dz = math.sin(math.radians(38 - f * 65)) * L * 0.85
        pts = [
            origin,
            (origin[0] + dx * 0.45, origin[1] + dy * 0.45, origin[2] + dz * 0.45 + 0.12),
            (origin[0] + dx, origin[1] + dy, origin[2] + dz),
        ]
        parts.append(k.ribbon(f"wing_{side}_{i}", pts, [0.16, 0.22, 0.04 + 0.03 * (i % 2)], feather_m, up=(0, -1, 0)))
        parts.append(k.cyl(f"quill_{side}_{i}", 0.015, L * 0.75, origin, quill_m, seg=6,
                           rot=(math.degrees(ang_y) * 0.3, math.degrees(ang_z), 0)))
    return k.join(parts, f"wing_{side}")


def build(k):
    import bpy
    import moves
    import _agent3
    k.render_setup(samples=20, style="3d", exposure=-0.2)
    k.world_sky(zenith=(0.05, 0.07, 0.095), horizon=(0.20, 0.23, 0.27), ground=(0.04, 0.04, 0.045), strength=0.75)

    # Stormy plain & distant ridge
    k.ground(size=500, c1=(0.07, 0.065, 0.06), c2=(0.14, 0.13, 0.11), scale=0.8, rough=0.92, bump=0.45)
    k.tag(k.mountains((0, 140, 0), 320, 22, depth=50, m=k.mat("ridge", (0.06, 0.07, 0.085), 0.95), seed=5), "ground")

    # Vast phalanx army massed far below
    army_m = k.mat("army_iron", (0.08, 0.085, 0.095), rough=0.75, metal=0.4)
    army_objs = []
    for row, y in enumerate((30, 38, 46, 56, 68)):
        kind = "krk_kaurava_soldier" if row % 2 == 0 else "krk_pandava_archer"
        army_objs.extend(k.soldier_line(-24, 24, y, 16, kind=kind, m=army_m, seed=row + 1, jitter=1.1, scale=1.05, tag_name="army"))
    for cx in (-14, 0, 14):
        ch = k.kit("krk_rank_chariot", (cx, 42, 0), face=0, scale=1.0, m=army_m)
        k.tag(ch, "army")

    # Suspended celestial warrior mid-air
    kar = k.hero("karna", (0.0, 2.5, 6.2), face=8, pose_name="braced")
    moves.arm(kar, "L", (0.2, -0.45, -0.25), (-0.15, -0.45, 0.05), (-0.05, -0.35, 0.15))
    moves.arm(kar, "R", (-0.2, -0.45, -0.25), (0.12, -0.42, 0.15), (0.05, -0.35, 0.25))
    kar.turn("chest", "X", -12, keep=True)
    kar.turn("head", "X", 14)
    kar.rig.rotation_euler.rotate_axis("X", math.radians(-10))
    kar.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Tattered wings & trailing cloth
    feather_m = k.mat_noise("feathers", (0.34, 0.34, 0.33), (0.55, 0.54, 0.50), scale=6.0, rough=0.85, bump=0.2)
    quill_m = k.mat("quill", (0.18, 0.17, 0.16), rough=0.6)
    for s in (-1, 1):
        w = _wing(k, s, (s * 0.25, 2.75, 7.65), feather_m, quill_m)
        k.tag(w, "wings")

    # Spear shaft clutched across chest
    spear_m = k.mat("pewter_spear", (0.22, 0.21, 0.20), rough=0.35, metal=0.85)
    sp_shaft = k.cyl("spear_shaft", 0.025, 2.4, (0.05, 2.25, 6.95), spear_m, seg=10, rot=(58, 22, -15))
    sp_head = k.cyl("spear_head", 0.05, 0.28, (-0.38, 1.55, 7.92), spear_m, seg=8, r2=0.002, rot=(58, 22, -15))
    k.tag(k.join([sp_shaft, sp_head], "spear"), "spear")

    # Storm-diffused overcast zenith key + muted slate rim
    k.sun(azimuth=-35, elevation=58, color=(0.78, 0.84, 0.92), strength=2.6, angle=18)
    k.light("AREA", (0.0, 5.5, 11.5), color=(0.75, 0.82, 0.9), energy=2200, size=6.0, target=(0.0, 2.5, 7.2))
    k.light("AREA", (-3.5, -1.5, 6.0), color=(0.62, 0.68, 0.76), energy=420, size=4.0, target=(0.0, 2.5, 7.2))

    k.camera((0.0, -5.0, 4.0), (0.0, 4.0, 6.8), lens=22)
    k.post(mist=(22, 160, (0.18, 0.21, 0.25), 0.55), saturation=0.5, contrast=10, vignette=0.35)
