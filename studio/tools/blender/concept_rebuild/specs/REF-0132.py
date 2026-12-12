"""REF-0132 (reel rebuild, 9:16) Hastinapura sabha mandapa: low-angle upward tilt along dark basalt lathe-turned
star-fluted pillars (8 / 16 / 32 / 64 facets) toward a coffered ceiling pierced by a grid of bright daylight apertures;
cool vent light rakes crisp specular rims along the ribs, a tiny green pointer dot marks one rib."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Star-Fluted Basalt Pillars of the Sabha"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Ornate lathe-turned star/gear-fluted pillars (8-64 facets)", src="start_beats / blender_tasks", tags=["pillars"], min=0.15),
    dict(item="Coffered ceiling pierced by a bright aperture grid", src="start_beats 001-033 / atmosphere", tags=["ceiling", "apertures"], min=0.003, where="upper_half"),
    dict(item="Colonnade depth: rows of pillars receding", src="middle_beats 034-066", tags=["colonnade"], min=0.03),
    dict(item="Green laser dot on a pillar rib", src="vfx_elements", tags=["laser"], min=0.00005),
    dict(item="Low-angle upward tilt toward capitals and ceiling", src="camera_angle", cam=dict(pitch_min=20, z_max=1.5)),
    dict(item="Cool daylight from the vents, high-contrast specular rims on dark stone, dim interior", src="lighting / atmosphere", visual=True),
    dict(item="Charcoal-brown basalt with crisp white pinpoints; photoreal", src="palette / art_style", visual=True),
]
# laser min is tiny on purpose: the reel shows a pinpoint dot
VISUAL = {5: "pass: dim stone hall, cool vent light rakes crisp specular rims down every flute of the turned pillars against near-black shadow, bright pinpoint apertures overhead",
          6: "partial: charcoal basalt and crisp white pinpoints read, but the stone is cool grey-silver rather than charcoal-brown, the far opening is a flat pale void, and the pillar carving is lathe geometry only (no figurative relief)"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(132)
    k.render_setup(samples=20, style="photoreal", exposure=1.0)
    k.world_sky(zenith=(0.6, 0.7, 0.85), horizon=(0.7, 0.75, 0.85), ground=(0.1, 0.09, 0.08), strength=0.6)
    basalt = k.mat_noise("basalt_m", (0.07, 0.055, 0.045), (0.13, 0.1, 0.08), scale=6, rough=0.28, bump=0.15)
    k.box("floor", (40, 40, 0.2), (0, 6, -0.1), k.mat_noise("floor_m", (0.1, 0.08, 0.06), (0.16, 0.13, 0.1), scale=1, rough=0.5, bump=0.2))
    # 4x4 grid of fluted pillars; hero pillar right by the camera
    H = 5.5
    for ix, x in enumerate((-4.5, -1.5, 1.5, 4.5)):
        for iy, y in enumerate((0, 3.5, 7, 10.5)):
            p = A.fluted_pillar((x, y, 0.25), h=H, r=0.42, m=basalt, name=f"fp{ix}{iy}")
            k.tag(p, "pillars" if iy == 0 or (iy == 1 and ix in (1, 2)) else "colonnade")
    # beams over the pillar rows and coffered ceiling slab with an aperture grid
    zc = H + 0.6
    for x in (-4.5, -1.5, 1.5, 4.5):
        k.tag(k.box(f"beamy{x}", (0.7, 14, 0.6), (x, 5.25, zc + 0.3), basalt), "ceiling")
    for y in (0, 3.5, 7, 10.5):
        k.tag(k.box(f"beamx{y}", (11, 0.7, 0.6), (0, y, zc + 0.3), basalt), "ceiling")
    k.tag(k.box("slab", (14, 16, 0.4), (0, 5.25, zc + 0.8), basalt), "ceiling")
    ap = k.emission("ap_m", (0.95, 0.97, 1.0), 25)
    A_ = []
    for i in range(-6, 7):
        for j in range(-1, 15):
            A_.append(k.box(f"ap{i}_{j}", (0.12, 0.12, 0.02), (i * 0.75 + 0.37, j * 0.75, zc + 0.59), ap))
    k.tag(k.join(A_, "apertures"), "apertures")
    # cool daylight shafts from upper vents raking the ribs
    for x, y in ((-3, 2), (3, 6), (0, 9)):
        k.light("SPOT", (x, y, zc + 0.5), color=(0.8, 0.88, 1.0), energy=3000, size=0.2, target=(x * 0.5, y - 1.5, 2.0), spot=35)
    k.light("AREA", (2.5, -4, 1.5), color=(0.75, 0.85, 1.0), energy=120, size=3, target=(0, 0, 3))
    for sx in (-1, 1):   # raking vent light along the near ribs
        k.light("AREA", (sx * 6.5, 1.5, zc - 0.3), color=(0.8, 0.88, 1.0), energy=900, size=0.6, target=(sx * 1.5, 0, 2.5))
    # tiny green laser dot on the near pillar rib
    k.tag(k.sphere("laser", 0.025, (-1.5 + 0.0, -0.46, 2.9), k.emission("laser_m", (0.1, 1.0, 0.2), 60), seg=10), "laser")
    k.camera((-0.2, -2.8, 0.9), (-0.6, 3.5, 5.2), lens=18)
    k.post(bloom=0.4, vignette=0.4, saturation=1.0, contrast=12)
