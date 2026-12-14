"""REF-0407 as a Mahabharata frame (9:16): Pandava Vanavasam pilgrimage, opening beat. Arjuna (rig) stands in a
jungle clearing before a towering weathered basalt deity statue framed by palms, palms pressed together in namaste.
Slight low angle from behind his right shoulder; overcast flat light, moss green and basalt grey under a pale
cerulean-grey sky. Human scale against the colossal stone god."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vanavasam pilgrimage: namaste before the stone god"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Pilgrim warrior in namaste before the statue", src="start_beats", tags=["arjuna"], min=0.03),
    dict(item="Towering dark weathered stone deity statue", src="start_beats / blender_tasks", tags=["statue"], min=0.12),
    dict(item="Jungle palms framing the statue", src="start_beats / blender_tasks", tags=["palms"], min=0.04),
    dict(item="Moss-green jungle ground and undergrowth", src="palette", tags=["jungle"], min=0.06, where="bottom"),
    dict(item="Slight low angle, wide monument establishing", src="camera_angle / shot_scale",
         cam=dict(pitch_min=5, lens_max=35)),
    dict(item="Overcast flat light; moss green, basalt grey, muted sky", src="lighting / palette", visual=True),
    dict(item="Expansive awe: tiny human scale against the colossal stone god", src="atmosphere", visual=True),
]
VISUAL = {
    5: "pass: soft overcast light, no hard shadows; moss-green floor and fronds, near-black basalt statue under a pale grey sky",
    6: "partial: statue towers ~10x Arjuna's height and the low angle sells scale, but the guardian statue reads blobby/cartoon (no carved face or weathering detail) and the palms read more like bamboo",
}


def build(k):
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(407)
    A4.register_namaste(k)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.32, 0.42, 0.52), horizon=(0.62, 0.66, 0.68), ground=(0.12, 0.14, 0.1), strength=1.4)
    k.sun(azimuth=120, elevation=55, color=(0.9, 0.93, 1.0), strength=0.8)
    k.ground(size=400, c1=(0.05, 0.09, 0.03), c2=(0.12, 0.17, 0.06), scale=0.5, rough=0.95)
    k.tag(k.plane("jungle_floor", 60, 60, (0, 10, 0.01), k.mat_noise("moss", (0.04, 0.08, 0.02), (0.13, 0.2, 0.06),
                                                                         scale=2.5, rough=0.95, bump=0.5)), "jungle")
    basalt = k.mat_noise("basalt", (0.03, 0.035, 0.035), (0.11, 0.12, 0.11), scale=2.0, rough=0.8, bump=0.9)
    st = k.guardian_statue((0, 24, 0), h=26.0, m=basalt, face=0, weapon="gada")
    k.tag(st, "statue")
    for o in (st if isinstance(st, (list, tuple)) else [st]):
        k.tag(o, "statue")
    # moss patches climbing the plinth
    moss_m = k.mat_noise("moss_patch", (0.05, 0.12, 0.03), (0.12, 0.24, 0.05), scale=6, rough=0.9, bump=0.6)
    for i in range(10):
        k.tag(A3.crag(k, (rnd.uniform(-4, 4), 24 + rnd.uniform(-4.5, -3.5), rnd.uniform(0.2, 2.0)),
                      (rnd.uniform(0.6, 1.4), 0.4, rnd.uniform(0.3, 0.8)), moss_m, seed=i, name=f"moss{i}"), "statue")
    palm_m = k.mat_noise("palm", (0.04, 0.1, 0.03), (0.1, 0.2, 0.06), scale=4, rough=0.8, bump=0.4)
    for i, (x, y, hh, lean) in enumerate(((-9, 18, 18, 10), (-13, 26, 22, 6), (-6.5, 10, 14, 14), (9, 17, 19, -9),
                                          (13, 27, 23, -5), (6.5, 9, 13, -15))):
        k.tag(A4.palm(k, (x, y, 0), h=hh, m=palm_m, lean=lean, seed=i, name=f"palm{i}"), "palms")
    fern = k.mat("fern", (0.05, 0.16, 0.04), 0.7)
    for i in range(16):
        x = rnd.choice((-1, 1)) * rnd.uniform(2.5, 8)
        k.tag(k.sphere(f"bush{i}", rnd.uniform(0.6, 1.4), (x, rnd.uniform(2, 16), 0.3), fern, seg=10,
                       scale=(1.3, 1.0, 0.6)), "jungle")
    # pilgrim: Arjuna facing the statue (+Y), palms joined
    h = k.hero("arjuna", (0.6, 0, 0), face=180, pose_name="namaste", tag_name="arjuna")
    A4.no_hero_subsurf()
    k.light("AREA", (3, -4, 5), color=(0.92, 0.95, 1.0), energy=250, size=4, target=(0.6, 0, 1.2))
    k.camera((1.7, -3.6, 1.0), (0.0, 20, 8.5), lens=28)
    k.post(mist=(20, 120, (0.6, 0.65, 0.66), 0.25), bloom=0.1, vignette=0.25, saturation=0.95, contrast=8)
