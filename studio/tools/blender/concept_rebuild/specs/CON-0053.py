"""CON-0053 90-Degree Citadel Rampart Plunge: vertiginous straight-down aerial dive following a plunging warrior
off a high sandstone fort tower into mist below. Photoreal AI Epic Cinema."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "90° Citadel Rampart Plunge"
CHECKLIST = [
    dict(item="Plunging warrior diving straight down beside the fort wall", src="description / animation", tags=["warrior"], min=0.025, where="center"),
    dict(item="High sandstone citadel fort tower dropping vertically into the abyss", src="description / assets", tags=["tower"], min=0.22),
    dict(item="City rooftops far below veiled in cool valley mist", src="description / set", tags=["city"], min=0.06),
    dict(item="Cool valley mist below the ramparts", src="description / vfx", tags=["mist"], min=0.04),
    dict(item="90-degree downward tracking camera", src="camera", cam=dict(lens_max=28, z_min=20.0, pitch_max=-75)),
    dict(item="Cool overcast diffused daylight with dizzying altitude scale", src="lighting / story", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: cool diffused daylight over warm sandstone ledges, the warrior seen from above falling past the cornices toward hazy rooftops; the drop reads only ~30 m because the cornices crowd the top of frame, there is no radial blur, and the mist is a soft blue-grey bank rather than a deep valley fog",
}


def plunge_dive(h):
    """High-speed head-first plunge pose falling downward along -Z."""
    import moves
    h.turn("torso", "X", 125)
    h.turn("head", "X", -35)
    moves.arm(h, "L", (0.55, -0.2, -0.7), (0.65, -0.3, -0.6), (0.7, -0.35, -0.55))
    moves.arm(h, "R", (0.55, -0.2, -0.7), (0.65, -0.3, -0.6), (0.7, -0.35, -0.55))
    h.fingers("L", 30); h.fingers("R", 30)


def build(k):
    import random
    import bpy
    k.POSES["plunge_dive"] = plunge_dive
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.30, 0.38), horizon=(0.58, 0.64, 0.70), ground=(0.24, 0.28, 0.32), strength=0.95)
    k.sun(azimuth=130, elevation=42, color=(0.86, 0.92, 0.98), strength=1.5, angle=6.0)
    k.ground(c1=(0.16, 0.18, 0.2), c2=(0.24, 0.26, 0.28), scale=0.05)

    # 120 m sandstone citadel tower face: wall plane 2 m beyond the camera line, two bastions, string courses every
    # 12 m and rows of dark arrow-slit windows so the face converges hard into the drop
    H = 120.0
    sand = k.mat_noise("citadel_sandstone", (0.4, 0.27, 0.15), (0.6, 0.43, 0.27), scale=0.6, rough=0.84, bump=0.65)
    trim = k.mat_noise("citadel_trim", (0.3, 0.2, 0.12), (0.46, 0.33, 0.21), scale=0.9, rough=0.80, bump=0.55)
    slit = k.mat("slit_dark", (0.02, 0.018, 0.016), rough=0.9)
    tower_parts = [
        k.box("citadel_wall", (30.0, 10.0, H), (0.0, 7.0, H / 2), sand),
        k.box("citadel_bastion_l", (5.0, 4.0, H + 1), (-9.0, 2.0, (H + 1) / 2), trim),
        k.box("citadel_bastion_r", (5.0, 4.0, H + 1), (9.0, 2.0, (H + 1) / 2), trim),
    ]
    for z in range(12, int(H), 12):
        tower_parts.append(k.box(f"course_{z}", (30.0, 0.9, 0.6), (0.0, 1.85, z), trim))
    slits = []
    for z in range(6, int(H), 6):
        for x in (-5.0, -2.5, 0.0, 2.5, 5.0):
            slits.append(k.box(f"slit_{z}_{x}", (0.5, 0.3, 1.8), (x, 1.92, z), slit))
    tower_parts.append(k.join(slits, "arrow_slits"))
    for o in tower_parts:
        k.tag(o, "tower")

    # plunging warrior 3.6 m under the lens, keyed falling with the camera (so only the world streaks)
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (0.3, 0.1, H + 0.5), face=0, pose_name="plunge_dive", tag_name="warrior")
    speed = 3.0
    for ff, d in ((f - 1, speed), (f, 0.0), (f + 1, -speed)):
        h.rig.location.z = H + 0.5 + d
        h.rig.keyframe_insert("location", index=2, frame=ff)
    h.rig.location.z = H + 0.5

    # city rooftops 120 m below, veiled in cool valley mist
    town = k.mat_noise("town_sandstone", (0.2, 0.14, 0.09), (0.36, 0.26, 0.17), scale=0.08, rough=0.9, bump=0.3)
    k.tag(k.city_blocks((0, -40), (115, 45), n=520, h=(3, 10), m=town, seed=53), "city")
    # valley mist: two broad translucent layers laid flat over the drop (face-on from above, no blobs)
    import _agent2 as a2
    for i, (z, a) in enumerate(((22.0, 0.2), (48.0, 0.14))):
        k.tag(a2.haze_card(f"valley_mist{i}", (0.0, -62.0, z), (260.0, 118.0), color=(0.7, 0.77, 0.85), alpha=a), "mist")
    rnd = random.Random(53)
    wisp_m = k.glow_falloff("plunge_wisp_m", (0.74, 0.8, 0.87), 0.25, 2.5)
    for i in range(5):     # a few thin, flattened wisps drifting across the layers
        c = k.sphere(f"plunge_wisp{i}", 1.0, (rnd.uniform(-60, 60), rnd.uniform(-70, -15), rnd.uniform(28, 40)), wisp_m,
                     seg=16, scale=(rnd.uniform(25, 40), rnd.uniform(5, 9), 1.5))
        c.visible_shadow = False
        k.tag(c, "mist")

    k.light("AREA", (-6.0, -8.0, H + 4), color=(0.82, 0.88, 0.96), energy=900, size=8.0, target=(0.0, 0.0, H - 8))
    # straight-down follow camera, falling with the warrior: motion blur gives the radial streak
    cam = k.camera((0.0, -1.0, H + 4.1), (0.0, 0.6, 0.0), lens=20)
    sc = bpy.context.scene
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    for ff, d in ((f - 1, speed), (f, 0.0), (f + 1, -speed)):
        cam.location.z = H + 4.1 + d
        cam.keyframe_insert("location", index=2, frame=ff)
    cam.location.z = H + 4.1
    for ob in (cam, h.rig):
        ad = ob.animation_data
        if ad and ad.action:
            for fc in getattr(ad.action, "fcurves", []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    k.post(mist=(40, 110, (0.64, 0.70, 0.78), 0.5), bloom=0.25, vignette=0.35, contrast=10)
