"""CON-0090 Anamorphic Flare Hand-Charge Beat (Dwaraka, Krishna). Bow-hand flare at the instant before release, REF-0030."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Anamorphic Flare Hand-Charge Beat"
TARGET_CELL = (2, 8)
CHECKLIST = [
    dict(item="Krishna at full draw, the frame before release", src="description", tags=["krishna"], min=0.05),
    dict(item="Bow and gripping bow-hand in a tight CU", src="description / camera", tags=["bow"], min=0.003),
    dict(item="Thin horizontal + vertical anamorphic streak flare from the bow grip", src="description / lighting",
         tags=["flare"], min=0.004),
    dict(item="Cyan / magenta energy rings charging around him", src="style vfx", tags=["rings"], min=0.003),
    dict(item="Rising golden aura embers", src="animation / vfx", tags=["embers"], min=0.0005),
    dict(item="Tight hand/weapon CU, medium-low", src="camera", cam=dict(lens_min=45, pitch_min=-15)),
    dict(item="Dark crimson arena lit by cyan/magenta/white flare and golden aura", src="lighting / palette", visual=True),
    dict(item="Dark-shaded stylised 3D with additive 2D flares (glare compositor)", src="style / assets", visual=True),
]
VISUAL = {6: "partial: flare + cyan/magenta rings over a dark crimson arena; Krishna's blue skin reads purple and the frame "
               "is busier/more magenta than the dark red-brown target cell (vs_target_cell ~30)",
          7: "pass: dark cel-shaded hero with posterized ink look, additive starburst/anamorphic streaks and bloom"}


def build(k):
    import math
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.008, 0.012), horizon=(0.16, 0.025, 0.03), ground=(0.04, 0.006, 0.008), strength=1.0)

    # dark crimson enclosed arena: tiered ring wall + floor
    wall = k.mat_noise("arena_wall", (0.10, 0.015, 0.02), (0.22, 0.04, 0.035), scale=3.0, rough=0.7) \
        if hasattr(k, "mat_noise") else k.mat("arena_wall", (0.15, 0.03, 0.03), rough=0.7)
    seats = []
    for i in range(5):
        R, H = 7 + i * 1.6, 0.8 + i * 1.1
        for j in range(48):
            a = 2 * math.pi * j / 48
            seats.append(k.box(f"tier{i}_{j}", (1.0, 1.7, H), (R * math.cos(a), R * math.sin(a), H / 2), wall,
                               rot=(0, 0, math.degrees(a))))
    k.join(seats, "arena")
    k.ground(c1=(0.07, 0.01, 0.012), c2=(0.12, 0.02, 0.02), scale=0.4, bump=0.03)

    h = k.hero("krishna", (0, 0, 0), face=0, pose_name="bow_full_draw", scale=1.0)
    lp, ld = A.hand_pos(h, "L")
    rp, _ = A.hand_pos(h, "R")
    grip = lp + Vector((0.0, 0.0, 0.0))
    bow_m = k.mat("bow_m", (0.25, 0.12, 0.05), rough=0.4, metal=0.3)
    b = k.bow(tuple(grip), h=1.5, m=bow_m, rot=(0, 0, 180), string_m=k.emission("str_m", (1, 0.9, 0.7), 3.0),
              draw=(grip - rp).length - 0.09)
    k.tag(b, "bow")

    # anamorphic flare at the grip: long thin horizontal streak + shorter vertical + hot core + starburst
    cam_loc = grip + Vector((1.2, 2.1, -0.35))
    fl = []
    fl.append(k.ribbon("streak_h", [grip + Vector((-3.0, 0, 0)), grip, grip + Vector((3.0, 0, 0))], [0.0, 0.012, 0.0],
                       k.glow_falloff("streak_h_m", (1.0, 0.92, 1.0), 8, 0.6), up=(0, 1, 0)))
    fl.append(k.ribbon("streak_v", [grip + Vector((0, 0, -1.4)), grip, grip + Vector((0, 0, 1.4))], [0.0, 0.01, 0.0],
                       k.glow_falloff("streak_v_m", (1.0, 0.95, 0.95), 6, 0.6), up=(0, 1, 0)))
    core = k.halo(tuple(grip), 0.14, color=(1.0, 0.85, 0.95), strength=16, face_to=tuple(cam_loc), rings=1, rays=10)
    for o in fl + [core]:
        o.visible_shadow = False
        k.tag(o, "flare")
    # orient streaks to face the camera
    for o in fl:
        o.location = grip
        for v in o.data.vertices:
            v.co -= grip
        q = (cam_loc - grip).to_track_quat("-Y", "Z")
        o.rotation_euler = q.to_euler()
    k.light("POINT", tuple(grip + Vector((0.1, 0.2, 0.05))), (1, 0.8, 0.95), 15, 0.05)

    # cyan / magenta charge rings around the hero
    rings = [k.torus("ring_c", 1.05, 0.012, (0, 0, 1.0), k.emission("ring_c_m", (0.2, 0.9, 1.0), 12), rot=(14, 0, 0), seg=128, minor=6),
             k.torus("ring_m", 1.25, 0.015, (0, 0, 1.45), k.emission("ring_m_m", (1.0, 0.25, 0.75), 12), rot=(-10, 6, 0), seg=128, minor=6)]
    for o in rings:
        o.visible_shadow = False
        k.tag(o, "rings")
    k.light("POINT", (-1.5, 1.0, 2.0), (1.0, 0.15, 0.3), 60, 0.5)
    k.light("POINT", (1.5, -1.0, 0.5), (0.2, 0.9, 1.0), 30, 0.5)

    em = k.motes((0.2, 0.0, 1.4), (0.9, 0.6, 0.9), n=45, r=(0.004, 0.01), color=(1, 0.75, 0.25), strength=14, seed=5,
                 name="embers")
    k.tag(em, "embers")
    k.light("POINT", (-0.4, -0.6, 1.0), (1.0, 0.6, 0.15), 60, 0.3)

    k.light("AREA", tuple(grip + Vector((1.5, 0.5, 1.2))), (1, 0.35, 0.3), 25, 1.0, target=tuple(grip))
    k.camera(tuple(cam_loc), tuple(grip + Vector((-0.55, 0.0, -0.12))), lens=50, dof_target=tuple(grip), fstop=2.8)
    k.post(bloom=0.5, posterize=10, ink=0.7, saturation=1.2, contrast=10, vignette=0.45, tint=(0.85, 0.2, 0.15, 0.25))
