"""REF-0242 Scale-contrast action: crimson-cloaked Bhima standing on giant chains catching colossal iron bell under purple lightning."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Bhima Catching Colossal Chained Bell in Storm"
TARGET_CELL = (5, 7)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Crimson-cloaked warrior catching colossal bell overhead", src="middle_beats / mahabharata_application", tags=["bhima"], min=0.02),
    dict(item="Colossal carved dark iron temple bell filling upper half", src="middle_beats / blender_tasks", tags=["bell"], min=0.14, where="upper_half"),
    dict(item="Giant interlocking charcoal iron chains spanning lower foreground", src="start_beats / middle_beats", tags=["chains"], min=0.05, where="bottom"),
    dict(item="Forked purple-magenta sky lightning bolts across storm sky", src="start_beats / vfx_elements", tags=["lightning"], min=0.015),
    dict(item="Radial wind-cloud shockwave rings erupting from catch impact", src="middle_beats / vfx_elements", tags=["shockwave"], min=0.02),
    dict(item="Low-angle scale-contrast framing looking up at colossal bell", src="camera_angle", cam=dict(lens_max=30, pitch_min=8)),
    dict(item="Overcast slate-blue storm sky punctuated by neon purple-magenta lightning & crimson cloak", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(242)
    k.render_setup(samples=20, style="anime", exposure=-0.1)
    k.world_sky(zenith=(0.14, 0.18, 0.30), horizon=(0.34, 0.42, 0.56), ground=(0.08, 0.10, 0.16), strength=0.85)

    # Stormy mountain horizon far below
    k.ground(size=240, c1=(0.08, 0.10, 0.16), c2=(0.18, 0.22, 0.30), scale=0.6, rough=0.85, loc=(0, 0, -4.0))

    # Giant interlocking charcoal iron chains spanning foreground at z=0.45
    iron_m = k.mat("dark_iron", (0.05, 0.055, 0.07), rough=0.35, metal=0.88)
    for i in range(-6, 7):
        rx = 90 if i % 2 == 0 else 0
        link = k.torus(f"chain_{i}", 0.52, 0.14, (i * 0.72, 1.8, 0.45 + 0.02 * i * i), iron_m,
                       rot=(rx, 0, 0), seg=24, minor=8, scale=(1.35, 0.85, 0.85))
        k.tag(link, "chains")

    # Crimson-cloaked Bhima standing on chain catching the bell overhead
    crim = k.mat("bhima_crimson", (0.72, 0.05, 0.06), rough=0.65)
    bhima = k.hero("karna", (0.0, 1.8, 0.72), face=0, pose_name="arms_raised", tag_name="bhima")
    cloak = k.ribbon("bhima_cloak", [(0.0, 1.9, 2.2), (0.85, 2.2, 1.85), (1.75, 2.4, 1.35)], [0.35, 0.55, 0.3], crim, up=(0, -1, 0))
    k.tag(cloak, "bhima")
    bhima.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Colossal dark iron temple bell suspended directly over Bhima's raised hands
    bell_parts = [
        k.cyl("bell_lip", 2.35, 0.85, (0, 2.0, 2.75), iron_m, seg=32, r2=1.95),
        k.cyl("bell_body", 1.95, 2.45, (0, 2.0, 3.60), iron_m, seg=32, r2=1.45),
        k.sphere("bell_crown", 1.48, (0, 2.0, 6.05), iron_m, seg=24, scale=(1, 1, 0.65)),
        k.torus("bell_band", 1.98, 0.08, (0, 2.0, 3.65), iron_m, seg=32, minor=8),
        k.torus("bell_ring", 0.55, 0.14, (0, 2.0, 7.1), iron_m, rot=(90, 0, 0), seg=24, minor=8),
    ]
    k.tag(k.join(bell_parts, "bell"), "bell")

    # Radial white shockwave wind-cloud bursts from impact
    shock_m = k.mat("wind_shock", (0.86, 0.90, 0.96), rough=0.85)
    for i in range(14):
        a = 2 * math.pi * i / 14
        r = rnd.uniform(1.8, 3.4)
        sc = k.sphere(f"wshock_{i}", rnd.uniform(0.35, 0.72), (math.cos(a) * r, 2.0 + math.sin(a) * 0.6, 2.55 + rnd.uniform(-0.3, 0.4)),
                      shock_m, seg=10, scale=(1.4, 0.8, 0.6))
        k.tag(sc, "shockwave")

    # Forked purple-magenta sky lightning bolts
    for i, (p0, p1) in enumerate((
        ((-3.2, 8.5, 9.5), (-0.8, 7.5, 2.8)),
        ((3.4, 8.8, 9.2), (0.9, 7.5, 2.6)),
        ((-1.8, 9.0, 10.0), (1.4, 8.0, 5.2)),
    )):
        b = _agent3.lightning_bolt(k, p0, p1, width=0.075, jitter=0.48, segs=14, color=(0.88, 0.28, 1.0), strength=18.0,
                                   up=(0, -1, 0), seed=42 + i, name=f"purp_bolt_{i}")
        k.tag(b, "lightning")

    k.sun(azimuth=-45, elevation=42, color=(0.82, 0.88, 1.0), strength=3.2, angle=8.0)
    k.light("AREA", (0.0, 6.0, 6.0), color=(0.88, 0.35, 1.0), energy=3600, size=5.0, target=(0, 2.0, 3.2))

    k.camera((0.0, -8.5, 1.2), (0.0, 2.0, 3.2), lens=24)
    k.post(mist=(14, 70, (0.28, 0.35, 0.50), 0.42), bloom=0.75, bloom_threshold=0.8, posterize=12, ink=0.9, contrast=10, vignette=0.28)
