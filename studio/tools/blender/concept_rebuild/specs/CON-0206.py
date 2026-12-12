"""CON-0206 Hoysala stone temple interior: precision lathe-turned soapstone pillars, star plinths, and pinpoint ceiling vents."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Hoysala Temple Lathe-Turned Pillars & Vent Light"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Precision lathe-turned Hoysala charcoal soapstone pillars", src="description / style", tags=["pillars"], min=0.18),
    dict(item="Carved mandapa temple floor, star-plinths, and coffered ceiling", src="description / style", tags=["temple"], min=0.30),
    dict(item="Bright pinpoint ceiling vents streaming cool daylight onto pillar ribs", src="style (lighting/atmosphere)", tags=["vents"], min=0.004, where="top"),
    dict(item="Low-angle architectural upward tilt inspecting pillar capitals", src="camera", cam=dict(lens_max=36, pitch_min=5)),
    dict(item="Cool natural daylight grazing dark chloritic-schist stone ribs in dim hall", src="lighting", visual=True),
    dict(item="Photorealistic weathered charcoal-grey Hoysala stonework (nakashi)", src="style / palette", visual=True),
]
VISUAL = {4: "pending: ready for L4 render", 5: "pending: ready for L4 render"}


def _hoysala_pillar(k, loc, m, name="hpil"):
    parts = [
        k.box(name + "_plinth", (1.25, 1.25, 0.45), (0, 0, 0.225), m),
        k.box(name + "_star", (1.05, 1.05, 0.32), (0, 0, 0.56), m, rot=(0, 0, 45)),
        k.cyl(name + "_bell", 0.42, 0.65, (0, 0, 0.72), m, seg=28, r2=0.28),
        k.cyl(name + "_shaft", 0.26, 2.4, (0, 0, 1.37), m, seg=28, r2=0.25),
    ]
    # Precision lathe-turned bell rings and sharp disc ribs
    for z_off, rad, thick in ((1.55, 0.34, 0.05), (1.82, 0.36, 0.04), (2.25, 0.38, 0.06), (2.65, 0.36, 0.04), (3.05, 0.34, 0.05), (3.45, 0.40, 0.07)):
        parts.append(k.torus(f"{name}_ring_{z_off:.2f}", rad, thick, (0, 0, z_off), m, seg=32, minor=10))
    parts.append(k.cyl(name + "_cap", 0.32, 0.45, (0, 0, 3.75), m, seg=24, r2=0.58))
    parts.append(k.box(name + "_bracket", (1.35, 1.35, 0.32), (0, 0, 4.32), m))
    p = k.join(parts, name)
    p.location = loc
    return p


def build(k):
    import bpy
    k.render_setup(samples=20, style="photoreal", exposure=-0.1)
    k.world_sky(zenith=(0.25, 0.32, 0.40), horizon=(0.45, 0.50, 0.52), ground=(0.04, 0.04, 0.04), strength=0.35)

    # Dark Hoysala chloritic-schist / charcoal soapstone (polished ribs catch specular highlights)
    soapstone = k.mat_noise("hoysala_stone", (0.06, 0.06, 0.065), (0.14, 0.135, 0.13), scale=3.5, rough=0.32, spec=0.75, bump=0.22)
    sand_floor = k.mat_noise("mandapa_floor", (0.12, 0.10, 0.085), (0.20, 0.17, 0.14), scale=2.0, rough=0.65, bump=0.25)

    t_objs = [
        k.plane("mandapa_floor", 32, 48, (0, 12, 0), sand_floor),
        k.box("mandapa_wall_L", (0.8, 36, 5.2), (-6.2, 10, 2.6), soapstone),
        k.box("mandapa_wall_R", (0.8, 36, 5.2), (6.2, 10, 2.6), soapstone),
        k.box("mandapa_back", (14, 0.8, 5.2), (0, 22, 2.6), soapstone),
        k.box("ceiling_slab", (14, 36, 0.5), (0, 10, 4.85), soapstone),
    ]
    # Coffered ceiling beams
    for y in (-2, 2, 6, 10, 14, 18):
        t_objs.append(k.box(f"beam_x_{y}", (13, 0.45, 0.45), (0, y, 4.55), soapstone))
    for x in (-4, -1.5, 1.5, 4):
        t_objs.append(k.box(f"beam_y_{x}", (0.45, 34, 0.45), (x, 10, 4.55), soapstone))
    for o in t_objs:
        k.tag(o, "temple")

    # Grid of precision lathe-turned Hoysala pillars
    for x in (-2.4, 2.4):
        for y in (-0.5, 3.2, 6.9, 10.6, 14.3):
            k.tag(_hoysala_pillar(k, (x, y, 0.0), soapstone, name=f"hpil_{x}_{y}"), "pillars")

    # Bright pinpoint ceiling vents streaming cool daylight onto dark stone ribs
    vent_m = k.emission("ceiling_vent", (0.94, 0.98, 1.0), 14.0)
    for i, (vx, vy) in enumerate(((-0.2, 1.4), (0.3, 5.0), (-0.1, 8.8), (2.2, 3.2), (-2.2, 6.8))):
        v = k.plane(f"vent_{i}", 0.55, 0.55, (vx, vy, 4.58), vent_m)
        v.visible_shadow = False
        k.tag(v, "vents")
        k.light("SPOT", (vx, vy, 4.45), color=(0.86, 0.94, 1.0), energy=1400, size=0.18, target=(vx * 0.8, vy + 0.3, 1.6), spot=42, blend=0.35)

    # Soft cool daylight bounce from courtyard entrance behind camera
    k.light("AREA", (0.0, -6.5, 2.2), color=(0.82, 0.88, 0.96), energy=320, size=3.5, target=(0.0, 4.0, 2.2))

    k.camera((-0.6, -4.2, 1.1), (0.2, 4.0, 2.5), lens=30)
    k.post(mist=(6, 30, (0.08, 0.09, 0.11), 0.38), bloom=0.4, bloom_threshold=0.9, contrast=10, vignette=0.35)
