"""CON-0083 Fractured Halo Ring Framing (Kurukshetra, ChariotDuel). Anime splash look of REF-0028."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Fractured Halo Ring Framing"
TARGET_CELL = (1, 1)
CHECKLIST = [
    dict(item="Monumental fractured sandstone torana ring behind the warrior", src="description / assets", tags=["torana"], min=0.08, where="center"),
    dict(item="Warrior silhouette centred inside the ring", src="description", tags=["warrior"], min=0.03, where="center"),
    dict(item="Storm-cloud sky", src="description / lighting", tags=["clouds"], min=0.1),
    dict(item="Tattered ember ribbon trails", src="animation / vfx", tags=["embers"], min=0.004),
    dict(item="Low symmetrical 28 mm camera", src="camera", cam=dict(lens_max=30, lens_min=26, z_max=1.2, pitch_min=3)),
    dict(item="Cool overcast clouds + warm ember key light", src="lighting", visual=True),
    dict(item="Fiery accent piercing a desaturated stormy gloom (molten orange vs slate grey)", src="vfx / palette", visual=True),
]
VISUAL = {5: "partial: cool slate storm clouds and dark sky read; warm key only shows as a rim on the sword arm, the ring "
               "is lit warm-yellow rather than ember-orange",
          6: "partial: gloom is desaturated but the ember trail renders pale cream, embers greyish; little molten orange"}


def build(k):
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.09, 0.1, 0.14), horizon=(0.42, 0.4, 0.42), ground=(0.1, 0.09, 0.09), strength=1.0)
    k.sun(azimuth=10, elevation=30, color=(0.7, 0.76, 0.9), strength=0.9)
    k.ground(c1=(0.12, 0.1, 0.09), c2=(0.22, 0.17, 0.13), scale=0.5)
    cl = A.solid_clouds((0, 60, 20), (45, 8, 10), n=20, r=(6, 12), seed=3, c1=(0.13, 0.14, 0.17), c2=(0.3, 0.31, 0.35), emit=0.3)
    k.tag(cl, "clouds")

    sand = k.mat_noise("sandstone", (0.55, 0.36, 0.22), (0.35, 0.22, 0.14), scale=3.0, rough=0.85, bump=0.5)
    ring = A.fractured_ring((0, 3.5, 4.0), R=3.7, r=0.55, m=sand, gaps=((62, 76), (196, 210), (318, 326)))
    k.tag(ring, "torana")
    for x in (-4.6, 4.6):   # the two plinths the ring stands on
        k.tag(k.box(f"plinth{x}", (1.4, 1.4, 1.0), (x * 0.52, 3.5, 0.5), sand), "torana")

    dark = k.mat("warrior_m", (0.02, 0.018, 0.02), rough=0.35, spec=0.7)
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="sword_draw", scale=1.45, tag_name="warrior", silhouette=dark)
    steel = k.mat("blade_m", (0.9, 0.8, 0.7), rough=0.15, metal=1.0, emit=(1, 0.55, 0.2), emit_strength=8)
    sw, grip, tip = A.hold_sword(h, "R", 1.1, steel)
    k.tag(sw, "warrior")

    # warm ember key from low right, cool fill from the sky
    k.light("AREA", (2.5, -1.5, 0.4), color=(1, 0.45, 0.12), energy=500, size=1.5, target=(0, 0, 1.4))
    k.light("AREA", (-1.5, 2.0, 3.0), color=(1, 0.55, 0.2), energy=400, size=2, target=(0, 0, 1.5))   # rim
    pts = A.bezier((-3.5, -0.6, 0.6), (0.4, -0.4, 2.2), (3.6, 0.2, 5.2), n=36)
    trail = A.flame_ribbon(pts, 0.14, layers=((1.0, 0.7, 0.3, 2.5, 0.35), (1.0, 0.38, 0.06, 1.4, 1.0)), name="trail")
    for o in trail:
        k.tag(o, "embers")
    em = A.embers((0, 0.5, 2.5), (5, 2, 3), n=110, color=(1, 0.45, 0.1), strength=7, seed=5, streak=0.18, dirn=(0.4, 0, 1))
    k.tag(em, "embers")

    k.camera((0, -6.6, 0.5), (0, 0, 2.7), lens=28)
    k.post(mist=(20, 120, (0.4, 0.4, 0.44), 0.5), bloom=0.35, bloom_threshold=1.2, posterize=10, ink=0.8,
           saturation=0.9, contrast=6, vignette=0.3)
