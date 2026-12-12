"""REF-0240 Hoysala Maya-Sabha ceiling mandala: steep upward 9:16 look past lathe-turned pillars into carved lotus dome."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Hoysala Lathe-Turned Pillars & Lotus Ceiling Dome"
TARGET_CELL = (5, 6)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Concentric carved Hoysala lotus mandala ceiling dome overhead", src="middle_beats / blender_tasks", tags=["dome"], min=0.22, where="top"),
    dict(item="Golden hanging-bud central finial inside ceiling dome", src="middle_beats", tags=["bud"], min=0.015, where="center"),
    dict(item="Lathe-turned chloritic-schist Hoysala pillars framing the sides", src="art_style / blender_tasks", tags=["pillars"], min=0.14),
    dict(item="Recessed dark mandapa beams and walls with velvet-black shadow recesses", src="lighting / palette", tags=["mandapa"], min=0.12),
    dict(item="Steep upward zenith tilt into carved dome", src="camera_angle", cam=dict(lens_max=28, pitch_min=35)),
    dict(item="Warm golden bounced light on soapstone dome against velvet-black recesses", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def _lathe_pillar(k, loc, m, name="hp"):
    parts = [
        k.box(name + "_base", (1.1, 1.1, 0.6), (0, 0, 0.3), m),
        k.cyl(name + "_shaft", 0.24, 2.8, (0, 0, 0.6), m, seg=28, r2=0.23),
    ]
    for z_o, rr in ((1.1, 0.34), (1.55, 0.38), (2.05, 0.36), (2.55, 0.39), (3.05, 0.35)):
        parts.append(k.torus(f"{name}_ring_{z_o:.1f}", rr, 0.055, (0, 0, z_o), m, seg=32, minor=10))
    parts.append(k.cyl(name + "_cap", 0.3, 0.45, (0, 0, 3.4), m, seg=24, r2=0.55))
    parts.append(k.box(name + "_ab", (1.2, 1.2, 0.3), (0, 0, 4.0), m))
    p = k.join(parts, name)
    p.location = loc
    return p


def build(k):
    import bpy
    k.render_setup(samples=20, style="photoreal", exposure=-0.1)
    k.world_sky(zenith=(0.04, 0.03, 0.02), horizon=(0.12, 0.09, 0.05), ground=(0.02, 0.02, 0.02), strength=0.35)

    soapstone = k.mat_noise("hoysala_schist", (0.10, 0.09, 0.08), (0.24, 0.20, 0.15), scale=4.0, rough=0.34, spec=0.75, bump=0.3)
    gold_ochre = k.mat_noise("dome_ochre", (0.34, 0.24, 0.10), (0.62, 0.44, 0.16), scale=5.0, rough=0.28, metal=0.6, bump=0.35)
    velvet = k.mat("velvet_recess", (0.015, 0.012, 0.01), rough=0.92)

    # Mandapa ceiling frame & walls
    for o in (
        k.plane("mand_floor", 24, 24, (0, 2, 0), soapstone),
        k.box("mand_wall_L", (0.6, 20, 6), (-4.5, 2, 3), velvet),
        k.box("mand_wall_R", (0.6, 20, 6), (4.5, 2, 3), velvet),
        k.box("mand_back", (12, 0.6, 6), (0, 8.5, 3), velvet),
        k.box("beam_F", (9.5, 0.55, 0.55), (0, -0.5, 4.25), soapstone),
        k.box("beam_B", (9.5, 0.55, 0.55), (0, 5.5, 4.25), soapstone),
        k.box("beam_L", (0.55, 7.0, 0.55), (-2.6, 2.5, 4.25), soapstone),
        k.box("beam_R", (0.55, 7.0, 0.55), (2.6, 2.5, 4.25), soapstone),
    ):
        k.tag(o, "mandapa")

    # Lathe-turned pillars framing left and right
    for px in (-2.6, 2.6):
        for py in (-0.5, 2.5, 5.5):
            k.tag(_lathe_pillar(k, (px, py, 0.0), soapstone, name=f"hp_{px}_{py}"), "pillars")

    # Concentric carved lotus mandala ceiling dome overhead at (0, 2.5, 4.5..6.8)
    dome_parts = [k.disc("dome_backing", 3.4, (0, 2.5, 6.8), velvet, seg=48)]
    for tier, (rad, z_pos, n_pet) in enumerate(((2.8, 4.65, 24), (2.2, 5.15, 20), (1.6, 5.65, 16), (1.0, 6.10, 12))):
        dome_parts.append(k.torus(f"dome_ring_{tier}", rad, 0.14, (0, 2.5, z_pos), gold_ochre if tier >= 1 else soapstone, seg=48, minor=10))
        for i in range(n_pet):
            a = 2 * math.pi * i / n_pet
            dome_parts.append(k.sphere(f"dpet_{tier}_{i}", rad * 0.16,
                                       (math.cos(a) * rad, 2.5 + math.sin(a) * rad, z_pos - 0.08),
                                       gold_ochre if tier % 2 else soapstone, seg=8, scale=(1.2, 0.7, 0.5)))
    for o in dome_parts:
        k.tag(o, "dome")

    # Central hanging lotus bud medallion descending from dome apex
    bud_parts = [
        k.cyl("bud_stem", 0.22, 0.85, (0, 2.5, 5.85), gold_ochre, seg=16, r2=0.38),
        k.cyl("bud_tip", 0.36, 0.75, (0, 2.5, 5.10), gold_ochre, seg=16, r2=0.04),
    ]
    k.tag(k.join(bud_parts, "hanging_bud"), "bud")

    # Warm golden upward bounce lighting into the dome
    k.light("SPOT", (0.0, 2.2, 1.2), color=(1.0, 0.76, 0.32), energy=2600, size=0.8, target=(0.0, 2.5, 5.6), spot=65)
    k.light("AREA", (0.0, -3.0, 1.5), color=(1.0, 0.82, 0.48), energy=480, size=3.0, target=(0.0, 2.5, 3.2))

    k.camera((0.0, -3.8, 0.9), (0.0, 2.5, 5.2), lens=22)
    k.post(mist=(6, 26, (0.06, 0.04, 0.02), 0.3), bloom=0.35, bloom_threshold=0.88, contrast=12, vignette=0.35)
