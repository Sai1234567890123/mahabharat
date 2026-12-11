"""CON-0024 Circular Astra-Channeling Stance: low 50 mm heroic close-up of warrior hands weaving circular mudra
energy in cold dust mist just before full release. Photoreal AI Epic Cinema."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Circular Astra-Channeling Stance"
CHECKLIST = [
    dict(item="Warrior torso and raised channeling hands in close-up", src="description / assets", tags=["hero"], min=0.14, where="center"),
    dict(item="Circular glowing mudra energy rings around hands/wrists", src="description / vfx", tags=["mudra"], min=0.015, where="center"),
    dict(item="Glowing mudra spark particles around palms", src="assets / vfx", tags=["sparks"], min=0.002),
    dict(item="Cold storm dust mist backdrop", src="description", tags=["mist"], min=0.04),
    dict(item="Low 50 mm hero close-up", src="camera", cam=dict(lens_min=45, lens_max=60, pitch_min=2)),
    dict(item="Moody storm backlight with warm glowing palm rim", src="lighting", visual=True),
    dict(item="Mythic boss climax tension just before release", src="story / vfx", visual=True),
]
TARGET_CELL = (2, 8)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(
        zenith=(0.03, 0.05, 0.07),
        horizon=(0.10, 0.15, 0.19),
        ground=(0.025, 0.035, 0.045),
        strength=0.8,
        sun_dir=Vector((0.0, 1.0, 0.25)).normalized(),
        sun_color=(0.45, 0.65, 0.8),
        sun_glow=1.5,
        glow_size=0.22,
    )
    k.sun(azimuth=180, elevation=18, color=(0.5, 0.7, 0.9), strength=2.6)
    k.ground(c1=(0.04, 0.05, 0.06), c2=(0.08, 0.10, 0.12), scale=0.6)

    k.hero("karna", (0.0, 0.0, 0.0), face=8, pose_name="mudra", tag_name="hero")

    # Circular mudra energy rings & swirling ribbons in front of his hands/chest
    gold_glow = k.glow_falloff("mudra_glow", (1.0, 0.58, 0.14), 9.0, 1.3)
    gold_core = k.emission("mudra_core", (1.0, 0.72, 0.25), 18.0)
    rings = [
        k.torus("mudra_outer", 0.34, 0.022, (0.0, -0.40, 1.28), gold_glow, rot=(78, 12, 0), seg=64, minor=10),
        k.torus("mudra_inner", 0.22, 0.012, (0.0, -0.42, 1.28), gold_core, rot=(75, -18, 0), seg=64, minor=8),
        k.smear((0.0, -0.41, 1.28), 0.30, -30, 190, width=0.065, color=(1.0, 0.65, 0.18), strength=10.0, plane_rot=(78, 15, 0), name="mudra_arc1"),
        k.smear((0.0, -0.39, 1.28), 0.26, 140, 350, width=0.055, color=(1.0, 0.52, 0.12), strength=10.0, plane_rot=(82, -20, 0), name="mudra_arc2"),
    ]
    for r in rings:
        r.visible_shadow = False
        k.tag(r, "mudra")

    sp = a1.embers(k, (0.0, -0.42, 1.28), (0.35, 0.2, 0.35), n=85, color=(1.0, 0.68, 0.2), strength=14.0, seed=24,
                   name="mudra_sparks", length=(0.04, 0.14), width=(0.006, 0.012), dir=(0.2, -0.1, 0.8))
    k.tag(sp, "sparks")

    # Warm palm light illuminating forearms, chest, and jawline + cool slate storm rim
    k.light("POINT", (0.0, -0.48, 1.26), color=(1.0, 0.58, 0.16), energy=140, size=0.18)
    k.light("AREA", (-1.6, 1.8, 2.1), color=(0.42, 0.62, 0.88), energy=900, size=1.8, target=(0.0, 0.0, 1.45))
    k.light("AREA", (1.6, 1.8, 2.0), color=(0.45, 0.68, 0.90), energy=800, size=1.8, target=(0.0, 0.0, 1.45))

    # Cold storm dust mist behind him
    mist_m = k.glow_falloff("cold_mist_m", (0.24, 0.34, 0.42), 0.8, 1.8)
    for i, (x, y, z, sx) in enumerate(((-1.2, 2.5, 1.4, 2.8), (1.3, 3.2, 1.6, 3.2), (0.0, 4.5, 1.8, 4.5))):
        mc = k.sphere(f"dust_mist{i}", 1.0, (x, y, z), mist_m, seg=16, scale=(sx, 0.8, 1.8))
        mc.visible_shadow = False
        k.tag(mc, "mist")

    k.camera((0.14, -1.65, 1.15), (0.0, 0.0, 1.42), lens=50, dof_target=(0.0, -0.25, 1.38), fstop=2.2)
    k.post(mist=(2.5, 18.0, (0.09, 0.14, 0.18), 0.45), bloom=0.85, bloom_threshold=0.85, vignette=0.45, contrast=10, saturation=0.95)
