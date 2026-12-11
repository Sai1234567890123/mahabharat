"""REF-0365 Karna on a sea cliff drawing his bow toward a giant setting sun: molten gold-orange sky, sun flare upper
right, hazy sea far below, low angle from below the cliff lip (the destiny / Surya beat)."""
import math
TITLE = "Karna draws his bow on a sea cliff before the giant sun"
CHECKLIST = [
    dict(item="Karna at full draw on the cliff edge", src="end_beats", tags=["karna"], min=0.03),
    dict(item="Giant blazing sun in the sky", src="end_beats / vfx_elements", tags=["sun"], min=0.01, where="top"),
    dict(item="Rocky cliff with a sheer edge", src="end_beats / camera_angle", tags=["cliff"], min=0.12),
    dict(item="Hazy sea far below", src="camera_angle", tags=["sea"], min=0.02),
    dict(item="Low-angle cliff view against the sun", src="camera_angle", cam=dict(pitch_min=0)),
    dict(item="Golden-hour sunset flare: molten gold, fiery orange-yellow sky, warm rim on the hero", src="lighting / palette", visual=True),
]
TARGET_CELL = (7, 2)
VISUAL = {5: "partial: orange-gold sunset sky, big sun glow upper right, warm rim on Karna at full draw on the cliff lip; cliff lip is a flat untextured slab, sea hidden behind the cliff at this angle; target cell is ~45% white social-template bands (title + bottom strip) which we do not recreate, so vs_target_cell stays low"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import bpy, moves
    from bows import Bow
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(365)
    k.render_setup(samples=20, style="3d", exposure=-0.3)
    sun_dir = Vector((0.42, 1.0, 0.62)).normalized()
    k.world_sky(zenith=(0.22, 0.06, 0.02), horizon=(1.0, 0.5, 0.1), ground=(0.25, 0.2, 0.18), strength=0.9,
                sun_dir=tuple(sun_dir), sun_color=(1.0, 0.8, 0.35), sun_glow=2.0, glow_size=0.18)
    k.sun(azimuth=160, elevation=18, color=(1.0, 0.7, 0.35), strength=4.0)
    k.light("AREA", (-3, -5, 3), (1.0, 0.75, 0.5), 300, 4.0, target=(0, 0, 1.2))
    # giant sun disc
    sp = Vector((0, 0, 1.5)) + sun_dir * 300
    sun = k.sphere("sun_disc", 30, tuple(sp), k.emission("sun_m", (1.0, 0.9, 0.6), 12), seg=32)
    k.tag(sun, "sun")
    # cloud streaks
    cm = k.mat("cloud", (0.2, 0.08, 0.04), 0.9, emit=(0.5, 0.16, 0.04), emit_strength=0.6)
    C = [k.sphere(f"cl{i}", rnd.uniform(15, 35), (rnd.uniform(-200, 250), rnd.uniform(380, 450), rnd.uniform(120, 260)), cm, seg=12,
                  scale=(3.5, 1, 0.35)) for i in range(10)]
    k.join(C, "clouds")
    # cliff: displaced rock mass with the lip at x ~ 1.5
    rock = k.mat_noise("cliff_rock", (0.25, 0.15, 0.08), (0.45, 0.3, 0.17), scale=1.2, rough=0.9, bump=0.8)
    R = [k.box("cliff", (12, 14, 60), (-6.5, 2, -30), rock), k.box("cliff_lip", (3.2, 4, 0.9), (0.4, 1.0, -0.45), rock, rot=(0, 3, 6))]
    for i in range(14):
        R.append(k.box(f"crag{i}", (rnd.uniform(1.5, 4), rnd.uniform(2, 5), rnd.uniform(3, 9)),
                       (rnd.uniform(-1.6, 0.2), rnd.uniform(-4, 7), rnd.uniform(-14, -1.5)), rock,
                       rot=(rnd.uniform(-12, 12), rnd.uniform(-12, 12), rnd.uniform(0, 40))))
    for o in R:
        k.tag(o, "cliff")
    # sea far below
    sea = k.mat("sea", (0.08, 0.12, 0.15), 0.08, metal=0.0)
    k.tag(k.plane("sea", 6000, 6000, (0, 1500, -30), sea), "sea")
    k.mountains((300, 1400, -30), 1000, 60, depth=60, m=k.mat("far_hills", (0.25, 0.18, 0.14), 0.9), seed=2)
    # Karna at full draw facing the sun
    h = k.hero("karna", (0.9, 1.0, 0.0), face=150, pose_name="stand", scale=1.0)
    h.reset(); moves.bow_draw(h, 1.6); h.key_all(bpy.context.scene.frame_current)
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), bpy.context.scene.frame_current)
    k.tag(h.rig, "karna")
    for o in bpy.data.objects:
        if "bow" in o.name.lower() or "gandiva" in o.name.lower():
            k.tag(o, "karna")
    k.camera((2.2, -3.6, -0.7), (0.9, 2.0, 1.5), lens=28)
    k.post(bloom=0.8, bloom_threshold=0.9, vignette=0.25, contrast=10, saturation=1.2, mist=(80, 900, (0.9, 0.5, 0.2), 0.3))
