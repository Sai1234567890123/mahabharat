"""CON-0204 Emerald Gothic colonnade & fluted columns: eerie emerald fog backlighting vs crackling crimson-pink lightning."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Emerald Gothic Colonnade & Fluted Columns"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sculpted fluted classical stone columns lining the hall", src="description / style", tags=["columns"], min=0.14),
    dict(item="Dark obsidian gothic hall floor, arches, and receding colonnade", src="style (shot_scale/palette)", tags=["hall"], min=0.22),
    dict(item="Distant throne dais beneath overhead dark-red vortex", src="style (shot_scale/vfx)", tags=["throne"], min=0.015),
    dict(item="Crackling crimson-pink lightning bolts piercing the emerald mist", src="style (lighting/vfx)", tags=["lightning"], min=0.01),
    dict(item="Low-angle upward architectural vista framing", src="camera", cam=dict(lens_max=32, pitch_min=5)),
    dict(item="Eerie emerald-green fog backlighting contrasted against sharp crimson-pink lightning", src="lighting", visual=True),
    dict(item="Gothic dark-fantasy Blender environment look with obsidian and emerald-mist contrast", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def _fluted_column(k, loc, h=8.5, r=0.52, m=None, name="fcol"):
    parts = [
        k.box(name + "_plinth", (r * 3.0, r * 3.0, 0.7), (0, 0, 0.35), m),
        k.torus(name + "_base_t", r * 1.12, 0.14, (0, 0, 0.8), m, seg=24, minor=8),
        k.cyl(name + "_core", r * 0.92, h, (0, 0, 0.85), m, seg=20, r2=r * 0.82),
    ]
    for i in range(12):
        a = 2 * math.pi * i / 12
        parts.append(k.cyl(f"{name}_flute_{i}", r * 0.11, h * 0.96, (math.cos(a) * r * 0.90, math.sin(a) * r * 0.90, 0.95),
                           m, seg=8, r2=r * 0.09))
    parts.append(k.cyl(name + "_cap", r * 0.95, 0.8, (0, 0, 0.85 + h), m, seg=16, r2=r * 1.45))
    parts.append(k.box(name + "_abacus", (r * 3.2, r * 3.2, 0.45), (0, 0, 0.85 + h + 0.95), m))
    col = k.join(parts, name)
    col.location = loc
    return col


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="3d", exposure=-0.15)
    k.world_sky(zenith=(0.01, 0.055, 0.042), horizon=(0.04, 0.24, 0.16), ground=(0.01, 0.02, 0.018), strength=0.65)

    # Obsidian stone & slate hall
    obs_m = k.mat_noise("obsidian_col", (0.04, 0.045, 0.05), (0.09, 0.10, 0.11), scale=2.2, rough=0.45, metal=0.2, bump=0.3)
    floor_m = k.mat_noise("obs_floor", (0.02, 0.025, 0.028), (0.05, 0.06, 0.065), scale=1.8, rough=0.22, bump=0.15)
    k.tag(k.plane("hall_floor", 40, 60, (0, 18, 0), floor_m), "hall")
    k.tag(k.box("hall_roof", (20, 48, 0.8), (0, 16, 11.8), obs_m), "hall")
    k.tag(k.box("hall_wall_L", (0.8, 48, 12), (-9.5, 16, 6), obs_m), "hall")
    k.tag(k.box("hall_wall_R", (0.8, 48, 12), (9.5, 16, 6), obs_m), "hall")

    # Fluted column colonnade + showcase foreground fluted column
    for side in (-1, 1):
        for i, y in enumerate((-1.0, 4.5, 10.0, 15.5, 21.0)):
            col = _fluted_column(k, (side * 4.8, y, 0.0), h=8.5, r=0.52 if i > 0 else 0.58, m=obs_m, name=f"col_{side}_{i}")
            k.tag(col, "columns")
            if i > 0:
                k.tag(k.arch((side * 4.8, y - 5.5, 9.8), (side * 4.8, y, 9.8), 1.6, 0.55, obs_m, name=f"arch_{side}_{i}", pointed=1.0), "hall")
    for y in (4.5, 10.0, 15.5, 21.0):
        k.tag(k.arch((-4.8, y, 9.8), (4.8, y, 9.8), 1.8, 0.55, obs_m, name=f"xarch_{y}", pointed=1.0), "hall")

    # Distant throne dais & overhead dark-red vortex
    dais = k.box("throne_dais", (5.5, 4.5, 1.0), (0, 22.0, 0.5), obs_m)
    seat = k.box("throne_seat", (1.6, 1.4, 2.8), (0, 22.8, 2.0), k.mat("throne_gold", (0.38, 0.28, 0.10), 0.35, metal=0.85))
    vort = k.halo((0, 21.0, 7.6), 3.6, (0.88, 0.12, 0.25), strength=9.0, face_to=(0.6, -6.5, 1.15), rings=2, rays=10, name="vortex")
    for o in (dais, seat, vort):
        k.tag(o, "throne")

    # Crackling crimson-pink lightning bolts
    bolts = [
        ((-3.5, 14.0, 8.8), (0.8, 12.0, 3.2)),
        ((3.6, 16.0, 9.0), (-0.4, 15.0, 4.0)),
        ((0.2, 18.0, 8.2), (1.8, 14.0, 1.8)),
        ((-2.2, 6.0, 8.5), (-3.8, 4.5, 2.2)),
    ]
    for i, (p0, p1) in enumerate(bolts):
        b = _agent3.lightning_bolt(k, p0, p1, width=0.065, jitter=0.45, segs=14,
                                   color=(1.0, 0.18, 0.48), strength=16.0, up=(0, -1, 0), seed=40 + i, name=f"crim_bolt_{i}")
        k.tag(b, "lightning")

    # Eerie emerald fog backlight + crimson lightning accent
    k.light("AREA", (0, 25.0, 6.0), color=(0.10, 0.95, 0.55), energy=9000, size=8.0, target=(0, 6.0, 2.5))
    k.light("POINT", (0, 14.0, 5.5), color=(1.0, 0.18, 0.48), energy=850, size=0.6)
    k.light("AREA", (1.5, -5.0, 3.0), color=(0.18, 0.52, 0.42), energy=280, size=3.5, target=(-4.2, -1.0, 3.2))

    k.camera((0.6, -6.5, 1.15), (0.0, 8.0, 3.6), lens=26)
    k.post(mist=(8, 46, (0.04, 0.25, 0.16), 0.65), bloom=0.75, bloom_threshold=0.8, contrast=10, vignette=0.35)
