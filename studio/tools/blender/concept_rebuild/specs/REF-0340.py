"""REF-0340 (reel, start beats): Kurukshetra cavalry clash at golden hour. High crane view over a dusty ochre valley:
Pandava and Kaurava cavalry wings collide in the foreground, opposing infantry lines and war elephants behind them,
and a bannered stepped temple fortress on a misty slate cliff with a waterfall closes the frame. Low sun pierces the
dust from behind the cliff. Our kit only. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kurukshetra: Cavalry Clash Below the Cliff Temple"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dusty cavalry clash in the foreground (two wings meeting)", src="start_beats / animation_style",
         tags=["cavalry"], min=0.03),
    dict(item="Opposing army lines behind the clash", src="start_beats", tags=["army"], min=0.01),
    dict(item="Charging war elephants", src="middle_beats", tags=["elephant"], min=0.008),
    dict(item="Bannered stepped temple fortress on a misty cliff", src="start_beats / blender_tasks",
         tags=["temple"], min=0.02, where="top"),
    dict(item="Waterfall pouring off the cliff", src="start_beats / atmosphere", tags=["waterfall"], min=0.003),
    dict(item="High crane angle looking down over the massed armies", src="camera_angle",
         cam=dict(pitch_max=-8, lens_max=40)),
    dict(item="Golden-hour sunbeams piercing battlefield dust, slate-teal mist on the cliffs", src="lighting / atmosphere",
         visual=True),
    dict(item="Desaturated slate/teal mist, dusty ochre field, emerald jungle, warm gold", src="palette", visual=True),
]
VISUAL = {
    6: "partial: low warm sun glow top right and backlit dust behind the cavalry, slate mist on the cliff; no visible sunbeam shafts, waterfall reads as a flat white strip",
    7: "partial: slate-teal cliff, dusty ochre field, gold-orange banners; emerald jungle only at the frame edges, overall a bit grey",
}


def build(k):
    import bpy
    import _agent3 as A3
    rnd = random.Random(340)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.3, 0.36), horizon=(0.95, 0.72, 0.42), ground=(0.4, 0.32, 0.22), strength=1.0,
                sun_dir=(0.3, 1.0, 0.38), sun_color=(1.0, 0.72, 0.38), sun_glow=0.8, glow_size=0.012)
    k.sun(azimuth=163, elevation=20, color=(1.0, 0.74, 0.45), strength=3.5)
    k.ground(size=600, c1=(0.36, 0.27, 0.16), c2=(0.5, 0.39, 0.24), scale=0.15)
    # jungle edges (emerald canopy) on both flanks
    leaf = k.mat_noise("jungle", (0.04, 0.14, 0.07), (0.08, 0.22, 0.1), scale=1.2)
    bark = k.mat("bark", (0.12, 0.08, 0.05), 0.9)
    for i, (x, y) in enumerate([(-34, 40), (-30, 62), (33, 45), (36, 68), (-40, 20), (42, 22)]):
        t = k.tree((x, y, 0), h=13 + rnd.uniform(0, 5), trunk_r=0.7, canopy_r=7, bark=bark, leaf=leaf, seed=i)
    # cliff with stepped temple fortress and banners
    slate = k.mat_noise("slate", (0.1, 0.16, 0.15), (0.28, 0.33, 0.31), scale=0.12, bump=0.8)
    cliff = A3.crag(k, (0, 115, 0), (55, 22, 44), slate, seed=3, strength=0.24, size=0.3, name="cliff")
    k.tag(cliff, "cliff")
    stone = k.mat_noise("temple_stone", (0.42, 0.36, 0.28), (0.55, 0.47, 0.36), scale=1.0)
    T = []
    top = 39.0
    for i in range(5):                              # stepped plinth terraces
        s = 26 - i * 4
        T.append(k.box(f"terrace{i}", (s, s * 0.7, 2.2), (0, 104, top + 1.1 + i * 2.2), stone))
    T.append(k.spire((0, 104, top + 11), h=18, r=5, m=stone, name="shikhara"))
    for x in (-10, 10):
        T.append(k.spire((x, 100, top + 4.5), h=9, r=2.4, m=stone, name=f"subspire{x}"))
    for o in T:
        k.tag(o, "temple")
    for i, x in enumerate((-12, -6, 6, 12, 0)):
        b = k.kit("krk_ape_banner", (x, 96, top + (6 if x else 29)), face=0, scale=2.2)
        k.tag(b, "temple")
    # waterfall off the cliff's left shoulder
    water = k.mat("water", (0.85, 0.9, 0.92), 0.15, emit=(0.8, 0.88, 0.9), emit_strength=0.3)
    wf = A3.waterfall(k, (-19, 94, 34), 2, 3.0, water, n=6, seed=2)
    k.tag(wf, "waterfall")
    # infantry lines and elephants
    sil_p = k.mat("pandava_dark", (0.2, 0.16, 0.12), 0.8)
    k.soldier_line(-22, 22, 36, 26, kind="krk_pandava_archer", seed=1, face=180, tag_name="army")
    k.soldier_line(-24, 24, 40, 26, kind="krk_kaurava_soldier", seed=2, face=180, tag_name="army")
    k.soldier_line(-22, 22, 30, 22, kind="krk_kaurava_soldier_b", seed=3, face=0, tag_name="army")
    e = k.kit("krk_war_elephant", (-9, 26, 0), face=60)
    e2 = k.instance(e, (11, 28, 0), face=-70)
    e3 = k.instance(e, (2, 33, 0), face=200)
    for o in (e, e2, e3):
        k.tag(o, "elephant")
    # cavalry wings meeting in the foreground
    cp = k.kit("krk_pandava_cavalry", (-1.6, 12, 0), face=95)
    ck = k.kit("krk_kaurava_cavalry", (1.6, 12.5, 0), face=-85)
    C = [cp, ck]
    for i in range(12):
        C.append(k.instance(cp, (-3.2 - (i % 4) * 2.0 + rnd.uniform(-0.5, 0.5), 9 + (i // 4) * 2.6 + rnd.uniform(-0.6, 0.6), 0),
                            face=90 + rnd.uniform(-15, 15)))
        C.append(k.instance(ck, (3.2 + (i % 4) * 2.0 + rnd.uniform(-0.5, 0.5), 9.5 + (i // 4) * 2.6 + rnd.uniform(-0.6, 0.6), 0),
                            face=-90 + rnd.uniform(-15, 15)))
    for o in C:
        k.tag(o, "cavalry")
    # dust kicked up behind the clash (small, thin volume)
    for o in k.cloud_blobs((0, 18, 1.5), (12, 4, 1.0), 9, r=(1.8, 3.2), color=(0.75, 0.56, 0.34), density=0.25,
                           seed=5, name="dust"):
        k.tag(o, "dust")
    k.camera((0, -14, 20), (0, 50, 9), lens=28)
    k.post(mist=(70, 160, (0.5, 0.56, 0.58), 0.25), bloom=0.3, vignette=0.25, contrast=8, saturation=0.9)
