"""REF-0235 Aerial sky duel: golden-armored warrior with crown plumes diving with white-gold lightning staff over opponent."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Aerial Sky Duel: Golden-Plumed Warrior & Lightning Staff"
TARGET_CELL = (4, 2)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Golden-armored warrior diving in mid-air against pale sky", src="start_beats / art_style", tags=["warrior"], min=0.04),
    dict(item="Long arcing golden crown plumes whipping in flight", src="start_beats / art_style", tags=["plumes"], min=0.004),
    dict(item="Spinning spear/staff erupting with white-gold lightning arcs", src="middle_beats / vfx_elements", tags=["staff"], min=0.005),
    dict(item="Branching incandescent white-gold lightning bursts", src="middle_beats / vfx_elements", tags=["lightning"], min=0.02),
    dict(item="Pale cyan-blue robed opponent silhouette below", src="middle_beats / end_beats", tags=["opponent"], min=0.015, where="bottom"),
    dict(item="Dramatic low-angle skyward duel framing", src="camera_angle", cam=dict(lens_max=34, pitch_min=10)),
    dict(item="Cool cerulean sky daylight contrasted with blinding white-gold lightning bursts", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.14, 0.28, 0.46), horizon=(0.48, 0.62, 0.74), ground=(0.18, 0.24, 0.30), strength=0.9)

    # Distant misty sky/cloud horizon ground far below
    k.ground(size=300, c1=(0.24, 0.34, 0.44), c2=(0.46, 0.56, 0.66), scale=0.4, rough=0.85, loc=(0, 0, -4.0))

    # Golden-armored diving warrior aloft
    war = k.hero("karna", (-0.15, 1.5, 2.2), face=-24, pose_name="sword_draw", tag_name="warrior")
    war.rig.rotation_euler.rotate_axis("X", math.radians(22))
    war.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Long arcing golden crown plumes whipping behind
    plume_m = k.mat("crown_plume", (0.92, 0.68, 0.18), rough=0.35, metal=0.6)
    p1 = k.ribbon("plume_L", [(-0.18, 1.55, 3.85), (-0.75, 2.0, 4.45), (-1.45, 2.5, 4.25), (-2.05, 2.9, 3.65)],
                  [0.06, 0.08, 0.05, 0.015], plume_m, up=(0, -1, 0))
    p2 = k.ribbon("plume_R", [(-0.08, 1.55, 3.85), (0.55, 2.0, 4.55), (1.25, 2.5, 4.45), (1.85, 2.9, 3.85)],
                  [0.06, 0.08, 0.05, 0.015], plume_m, up=(0, -1, 0))
    k.tag(p1, "plumes"); k.tag(p2, "plumes")

    # Spinning golden-iron staff + white-gold lightning burst
    staff_m = k.mat("staff_gold", (0.75, 0.54, 0.16), rough=0.25, metal=0.9)
    st = k.cyl("divine_staff", 0.032, 2.8, (0.35, 1.15, 2.35), staff_m, seg=10, rot=(55, -38, 15))
    k.tag(st, "staff")

    cam_pos = (0.8, -5.2, 1.3)
    flare = k.halo((0.25, 1.15, 2.95), 0.95, (1.0, 0.92, 0.58), strength=18.0, face_to=cam_pos, rings=1, rays=14, name="staff_flare")
    k.tag(flare, "lightning")
    for i, (p0, p1) in enumerate((
        ((0.25, 1.15, 2.95), (-1.6, 1.8, 4.5)),
        ((0.25, 1.15, 2.95), (1.8, 1.8, 4.3)),
        ((0.25, 1.15, 2.95), (-1.4, 1.4, 1.2)),
        ((0.25, 1.15, 2.95), (1.6, 1.4, 1.4)),
    )):
        b = _agent3.lightning_bolt(k, p0, p1, width=0.05, jitter=0.26, segs=12, color=(1.0, 0.94, 0.62), strength=16.0,
                                   up=(0, -1, 0), seed=35 + i, name=f"sky_bolt_{i}")
        k.tag(b, "lightning")

    # Pale cyan-blue robed opponent silhouette below
    opp = k.kit("krk_pandava_archer", (0.2, 0.6, 0.0), face=175, scale=1.05,
                m=k.mat("cyan_robe", (0.35, 0.52, 0.64), rough=0.65))
    k.tag(opp, "opponent")

    k.sun(azimuth=-45, elevation=48, color=(0.95, 0.98, 1.0), strength=3.4, angle=6.0)
    k.light("POINT", (0.25, 1.0, 2.95), color=(1.0, 0.90, 0.55), energy=1400, size=0.4)

    k.camera(cam_pos, (0.0, 1.8, 2.6), lens=26)
    k.post(mist=(14, 80, (0.45, 0.58, 0.72), 0.4), bloom=0.8, bloom_threshold=0.78, contrast=10, vignette=0.25)
