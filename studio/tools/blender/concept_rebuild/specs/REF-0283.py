"""REF-0283 Divyastra barrage look-dev (painterly Arcane-style target): Arjuna (rig) leaps airborne against a golden
sunset cloudbank, drawing a radiant white-gold star-flared arrow; a fan of violet / cyan energy beams streaks across
the sky toward the enemy; slate-blue storm shadows sit in the cloud bellies, golden dust ring below. Extreme low
angle, sharp warm rim light, painterly kuwahara."""
TITLE = "Airborne Arjuna looses a star-flared divyastra over sunset clouds"
TARGET_CELL = (9, 7)
CHECKLIST = [
    dict(item="Airborne archer (Arjuna) drawing the bow", src="middle_beats / end_beats", tags=["arjuna"], min=0.04),
    dict(item="Radiant white-gold star-flared arrow", src="middle_beats / vfx_elements", tags=["star_arrow"], min=0.006),
    dict(item="Multi-beam violet / cyan energy barrage", src="end_beats / vfx_elements", tags=["barrage"], min=0.02),
    dict(item="Volumetric sunset cloudbanks", src="art_style / palette", tags=["clouds"], min=0.2),
    dict(item="Golden dust ring", src="vfx_elements", tags=["dust_ring"], min=0.005),
    dict(item="Extreme low-angle hero reveal", src="camera_angle", cam=dict(pitch_min=12)),
    dict(item="Golden-hour rim light vs cool steel-blue storm shadows, emissive magenta/cyan/gold accents", src="lighting", visual=True),
    dict(item="Warm sunset amber, slate storm blue, bronze/gold armour, magenta/cyan/white-gold magic", src="palette", visual=True),
]
VISUAL = {6: "pending", 7: "pending"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector, Euler
    import bpy
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.18, 0.32), horizon=(1.0, 0.62, 0.32), ground=(0.3, 0.2, 0.15), strength=1.1,
                sun_dir=(0.3, 1, 0.12), sun_color=(1.0, 0.75, 0.4), sun_glow=4.0, glow_size=0.2)
    rnd = random.Random(4)
    cm = k.mat_noise("cloud", (0.25, 0.3, 0.42), (0.95, 0.68, 0.45), scale=0.35, rough=1.0, bump=0.3)
    C = []
    for i in range(40):
        C.append(k.sphere(f"cl{i}", rnd.uniform(4, 9), (rnd.uniform(-45, 45), rnd.uniform(40, 80), rnd.uniform(-8, 14)), cm,
                          seg=18, scale=(1.5, 1, 0.75)))
    S.tag_all(k, C, "clouds")
    k.sun(195, 8, color=(1.0, 0.7, 0.38), strength=4.5)
    k.light("AREA", (-6, -4, -2), color=(0.45, 0.55, 0.8), energy=600, size=6, target=(0, 0, 6))
    h = k.hero("arjuna", (0, 0, 5.0), -75, "bow_full_draw")
    k.tag(h.rig, "arjuna")
    h.rig.rotation_euler = Euler((math.radians(-10), math.radians(-18), math.radians(-75)))
    bpy.context.view_layer.update()
    lh, rh = S.hand_pos(h, "L"), S.hand_pos(h, "R")
    d = (lh - rh).normalized()
    bw = k.bow((0, 0, 0), h=1.8, m=k.mat("bowgold", (0.9, 0.6, 0.2), rough=0.3, metal=1.0), draw=(lh - rh).length * 0.8)
    bw.location = lh
    bw.rotation_euler = (-d).to_track_quat("X", "Z").to_euler()
    k.tag(bw, "arjuna")
    wg = k.emission("whitegold", (1.0, 0.92, 0.7), 30)
    tip = lh + d * 0.6
    A = [k.arrow(tuple(rh), tuple(tip), r=0.015, m=wg, head_m=wg)]
    for i in range(10):
        a = i * math.pi / 5
        L = 0.9 if i % 2 == 0 else 0.45
        v = Vector((math.cos(a), 0, math.sin(a))) * L
        A.append(k.ribbon(f"star{i}", [tip, tip + v], [0.06, 0.0], wg, up=(0, 1, 0)))
    A.append(S.haze(k, "star_glow", tip, 1.4, 1.4, (2, -9, 1), (1.0, 0.9, 0.6), 4.0, 1.3))
    S.tag_all(k, A, "star_arrow")
    # violet / cyan beam fan ahead of the arrow
    B = []
    for i in range(9):
        col = (0.7, 0.3, 1.0) if i % 2 else (0.3, 0.9, 1.0)
        end = tip + d * 30 + Vector((0, rnd.uniform(0, 10), rnd.uniform(-6, 8)))
        B.append(S.tendril(k, tip + d * 1.2, end, k.emission(f"beam{i}", col, 12), n=10, amp=0.3, w=0.35, waves=0.5, seed=i,
                           name=f"beam{i}"))
    S.tag_all(k, B, "barrage")
    # golden dust ring below the leap
    k.tag(k.torus("dust_ring", 3.2, 0.12, (0, 1, 1.0), k.emission("dustring_m", (1.0, 0.72, 0.35), 3.0), seg=96, minor=10,
                  scale=(1, 1, 0.35)), "dust_ring")
    k.tag(S.embers(k, (0, 0, 4.5), (4, 3, 3), n=150, color=(1.0, 0.75, 0.4), strength=10, seed=5), "dust_ring")
    k.camera((2.0, -8.5, 0.5), (0, 2, 6.8), lens=28)
    k.post(bloom=0.9, kuwahara=5, contrast=10, saturation=1.15, vignette=0.3)
