"""REF-0313 middle/end beat as a Mahabharata frame (9:16): looking out of a dark soapstone mandapa of the Indraprastha
temple court. Polished lathe-turned pillars and carved rafter eaves frame the view; a long dark mandapa wall with an
elephant-and-horse plinth frieze recedes on the left, coconut palms on the right, and a pilgrim walks the stone path
across the lawn toward the tall golden-ochre gopuram under a pale overcast sky."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Toward the Golden Gopuram of Indraprastha"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark polished lathe-turned stone pillars framing the view", src="start_beats / blender_tasks", tags=["pillars"], min=0.06),
    dict(item="Tall golden-ochre gopuram", src="middle_beats / palette", tags=["gopuram"], min=0.06, where="center"),
    dict(item="Elephant / horse frieze band along the dark mandapa plinth", src="middle_beats / end_beats", tags=["frieze"], min=0.01),
    dict(item="Overhanging stone eaves with carved rafter ribs", src="end_beats / blender_tasks", tags=["eaves"], min=0.05, where="top"),
    dict(item="Visitor walking toward the gopuram", src="end_beats", tags=["visitor"], min=0.0015),
    dict(item="Palm trees on the lawn", src="end_beats / palette", tags=["palms"], min=0.01),
    dict(item="Daylight contrast: dark polished stone with warm highlights vs bright ochre tower and pale sky", src="lighting", visual=True),
    dict(item="Charcoal stone, granite grey, golden ochre #C9A24D, overcast white sky, palm green", src="palette", visual=True),
]
VISUAL = {6: "pass: dark polished lathe pillars and rafter eave in the foreground, bright golden tower and pale sky beyond, warm fill on the pillar turnings; the eave underside reads lighter grey than polished charcoal",
          7: "partial: charcoal pillars, granite path, golden-ochre gopuram, white overcast sky and palm green read; the gopuram is a plain stepped block stack without sculpture, palms are thin, the elephant frieze is small at the left edge, and the visitor is a primitive figure"}


def elephant(k, s, m, name):
    P = [k.sphere(name + "_b", 0.5 * s, (0, 0, 0.55 * s), m, seg=10, scale=(1.3, 0.6, 0.85)),
         k.sphere(name + "_h", 0.3 * s, (0.65 * s, 0, 0.75 * s), m, seg=10),
         k.cyl(name + "_tr", 0.09 * s, 0.6 * s, (0.85 * s, 0, 0.15 * s), m, seg=6, r2=0.05 * s)]
    for dx in (-0.4, 0.35):
        P.append(k.cyl(name + f"_l{dx}", 0.12 * s, 0.4 * s, (dx * s, 0, 0), m, seg=6))
    return k.join(P, name)


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(313)
    k.render_setup(samples=20, style="photoreal", exposure=0.6)
    k.world_sky(zenith=(0.55, 0.62, 0.72), horizon=(0.86, 0.87, 0.88), ground=(0.2, 0.2, 0.18), strength=2.0)
    k.sun(azimuth=60, elevation=45, color=(1.0, 0.95, 0.85), strength=2.6, angle=8)
    k.ground(c1=(0.08, 0.14, 0.04), c2=(0.14, 0.22, 0.07), scale=1.5, rough=0.9)
    st = a4.schist_mat("soapstone", dark=(0.02, 0.02, 0.022), light=(0.09, 0.085, 0.08), patina=(0.12, 0.1, 0.07), rough=0.22)
    granite = k.mat_noise("granite", (0.22, 0.21, 0.2), (0.36, 0.35, 0.33), scale=6, rough=0.8)
    # mandapa floor we stand in, and the path out to the gopuram
    k.box("mandapa_floor", (10, 12, 0.5), (0, 3.5, -0.2), granite)
    k.box("path", (3.0, 60, 0.1), (0, 37, 0.0), granite)
    # foreground pillars and the eave with rafter ribs overhead
    for sx in (-1, 1):
        for y in (0.5, 8.0):
            k.tag(a4.lathe_pillar(k, (sx * 2.6, y, 0.05), 7.2, st, name=f"pil{sx}_{y}"), "pillars")
    k.tag(k.box("beam", (9, 10, 0.5), (0, 4.0, 7.6), st), "eaves")
    for i in range(14):
        k.tag(k.box(f"rafter{i}", (0.18, 10, 0.25), (-4.1 + i * 0.63, 4.0, 7.25), st), "eaves")
    e = k.box("eave_lip", (10, 2.2, 0.22), (0, 9.6, 7.2), st, rot=(-18, 0, 0))
    k.tag(e, "eaves")
    k.light("AREA", (0, 13, 3), color=(1.0, 0.9, 0.75), energy=900, size=5, target=(0, 7, 2.5))
    # long dark mandapa wall receding on the left, plinth with elephant / horse frieze
    X = -8.0
    k.tag(k.box("lwall", (3, 44, 5.5), (X - 1.5, 32, 2.75 + 1.4), st), "mandapa")
    k.tag(k.box("lroof", (4.5, 45, 0.5), (X - 1.2, 32, 7.0), st, rot=(0, 8, 0)), "mandapa")
    k.tag(k.box("lplinth", (1.0, 44, 1.9), (X + 0.4, 32, 0.95), st), "frieze")
    for i in range(36):
        el = elephant(k, 1.35, st, f"eleph{i}")
        el.location = (X + 1.1, 11 + i * 1.18, 0.15)
        el.rotation_euler = (0, 0, math.radians(90))
        k.tag(el, "frieze")
    for i in range(8):
        k.tag(k.box(f"lpil{i}", (0.6, 0.6, 5.5), (X + 0.3, 12 + i * 5.5, 4.15), st), "mandapa")
    # golden-ochre gopuram at the far end of the court
    ochre = k.mat_noise("ochre", (0.5, 0.36, 0.12), (0.72, 0.56, 0.24), scale=1.5, rough=0.75, bump=0.5)
    k.tag(a4.gopuram(k, (0, 66, 0), 0.95, ochre, storeys=9, name="gopuram"), "gopuram")
    k.box("court_wall", (70, 1.5, 6), (0, 64, 3), granite)
    # coconut palms on the right lawn
    pm = k.mat("palm_green", (0.06, 0.12, 0.03), rough=0.6)
    for i, (x, y, h) in enumerate(((7, 16, 12), (10, 26, 15), (8, 38, 14), (13, 50, 17))):
        k.tag(a4.palm(k, (x, y, 0), h=h, m=pm, lean=rnd.uniform(-8, 8), seed=i, name=f"palm{i}"), "palms")
    # a pilgrim walking toward the gopuram (primitive figure, no extra rig)
    v = a4.sage(k, (0.3, 15, 0), face=180, seated=False, beard=False, palms=False, scale=1.0, name="visitor", seed=3)
    k.tag(v, "visitor")
    k.camera((0.0, 2.0, 1.6), (0.0, 40, 10.0), lens=20)
    k.post(vignette=0.2, contrast=8, saturation=1.0)
