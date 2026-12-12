"""REF-0042 Ganga descent onto Shiva (reel 9:16, painterly oil look): a colossal umber-skinned Shiva figure on a jagged
precipice lifts one arm as a white torrent pours from the top of frame into his fanned matted locks; a tiny vermilion-
robed Bhagiratha kneels on dark rocks below; slate-blue storm mountains, spray mist and a top-down heavenly shaft.
No Shiva rig exists: the Krishna rig (arms raised) stands in, recoloured bronze-umber; hair locks are ribbons."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ganga Pours into Shiva's Locks"
CHECKLIST = [
    dict(item="Colossal Shiva figure with uplifted arm, centre", src="middle/end beats", tags=["shiva"], min=0.04),
    dict(item="White cascade pouring vertically from the top of frame", src="start beats / lighting", tags=["torrent"], min=0.06, where="upper_half"),
    dict(item="Swirling matted locks fanned across the storm", src="end beats / vfx", tags=["locks"], min=0.01),
    dict(item="Tiny vermilion-robed sage kneeling on dark rocks below", src="middle/end beats / palette", tags=["sage"], min=0.0005),
    dict(item="Jagged charcoal rocky precipice", src="blender_tasks / palette", tags=["rocks"], min=0.06),
    dict(item="Full-canvas low-angle monumental perspective", src="camera_angle", cam=dict(pitch_min=0)),
    dict(item="Top-down heavenly shaft on white foam vs slate mountain shadow", src="lighting", visual=True),
    dict(item="Painterly oil look, slate-blue / foam white / bronze-umber / vermilion", src="palette / art_style", visual=True),
]
TARGET_CELL = (4, 5)
VISUAL = {6: "partial: bright white top-down torrent against slate-grey sky and charcoal rock; shaft lacks a radiant mist column and the storm mountains are flat", 7: "partial: kuwahara gives a soft painted look in slate/foam/umber, vermilion sage cut at the left edge; Shiva is a recoloured Krishna rig, smaller in frame than the reel's canvas-filling torso, locks read as dark ribbons"}


def build(k):
    import _s2
    import random
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.1)
    k.world_sky(zenith=(0.12, 0.15, 0.2), horizon=(0.35, 0.4, 0.46), ground=(0.1, 0.1, 0.11), strength=1.0)
    k.light("AREA", (0, 2, 30), color=(1.0, 0.97, 0.92), energy=4e4, size=6, target=(0, 2, 6))          # heavenly shaft
    k.light("AREA", (-10, -12, 8), color=(0.6, 0.68, 0.8), energy=3000, size=12, target=(0, 0, 5))      # cool fill
    umber = k.mat_noise("umber_skin", (0.2, 0.1, 0.05), (0.38, 0.22, 0.12), scale=6, rough=0.55, bump=0.2)
    h = k.hero("krishna", (0.6, 3, 3.2), face=15, pose_name="arms_raised", scale=3.2, tag_name="shiva", silhouette=umber)
    head = _s2.bone(h, "head") if "head" in h.pb else Vector((0.6, 3, 9))
    hr = _s2.hand(h, "R")
    rock = k.mat_noise("charcoal_rock", (0.04, 0.04, 0.045), (0.14, 0.14, 0.15), scale=1.5, rough=0.9, bump=0.8)
    R = [_s2.crag(k, (0.5, 3.5, 1.4), (7, 5, 3.6), rock, seed=1, name="precipice"),
         _s2.crag(k, (-2.6, 0.2, 0.4), (3, 3, 1.6), rock, seed=2, name="ledge"),
         _s2.rocks(k, (0, 0, 0.2), (7, 4, 0.3), 20, r=(0.6, 1.4), m=rock, seed=3, name="boulders")]
    _s2.tag_all(k, R, "rocks")
    k.ground(c1=(0.06, 0.06, 0.07), c2=(0.18, 0.19, 0.21), scale=0.5)
    # torrent: many white strands from above the frame converging on the raised hands / head
    rnd = random.Random(2)
    foam = k.emission("foam_m", (0.95, 0.97, 1.0), 2.5)
    foam2 = k.emission("foam2_m", (0.75, 0.82, 0.9), 1.2, alpha=0.6)
    T = []
    for i in range(55):
        x0 = hr.x + rnd.uniform(-2.0, 2.0)
        top = Vector((x0, 3.0 + rnd.uniform(-0.5, 0.5), 30))
        bot = Vector((hr.x + rnd.uniform(-1.4, 1.4), 3.0 + rnd.uniform(-0.5, 0.5), hr.z + rnd.uniform(0.0, 2.0)))
        pts = [top.lerp(bot, t) + Vector((rnd.uniform(-0.15, 0.15), 0, 0)) for t in (0, 0.3, 0.6, 0.85, 1.0)]
        T.append(k.ribbon(f"strand{i}", pts, [rnd.uniform(0.15, 0.5)] * 5, foam if i % 3 else foam2, up=(0, 1, 0)))
    # spray / mist where the water hits and at the base
    T.append(_s2.blobs(k, "spray_top", tuple(hr + Vector((0, 1.0, 1.0))), (2.2, 0.5, 0.8), 12, (0.4, 0.9), foam2, seed=4))
    _s2.tag_all(k, T, "torrent")
    k.tag(_s2.blobs(k, "spray_base", (0, 6, 1.5), (8, 2, 0.8), 22, (0.8, 1.6), foam2, seed=5), "mist")
    # matted locks fanned out from the head across the storm
    hair = k.mat("locks_m", (0.06, 0.035, 0.02), 0.5)
    Lk = []
    for i in range(16):
        a = rnd.uniform(-1.2, 1.2)
        p0 = head + Vector((0, 0.3, 0.3))
        pts = [p0 + Vector((math_sin(a) * 1.4 * t + math_sin(t * 6 + i) * 0.4 * t, 0.4, -2.5 * t - abs(a) * t))
               for t in (0, 0.25, 0.5, 0.75, 1.0)]
        pts = [p0 + Vector((s_ * 3.0 * a, 0.4, -s_ * 4.0 + 0.6 * math_sin(s_ * 5 + i))) for s_ in (0, 0.25, 0.5, 0.75, 1.0)]
        Lk.append(k.ribbon(f"lock{i}", pts, [0.35, 0.3, 0.25, 0.15, 0.02], hair, up=(0, 1, 0)))
    _s2.tag_all(k, Lk, "locks")
    # tiny Bhagiratha kneeling on the lower-left ledge, vermilion robe
    verm = k.mat("vermilion", (0.85, 0.12, 0.04), 0.6)
    sage = _s2.figure(k, (-2.2, 0.0, 1.1), verm, face=200, h=1.7, pose="kneel", name="bhagiratha")
    k.tag(sage, "sage")
    # slate mountains + storm clouds behind
    mtn = k.mat_noise("slate_mtn", (0.16, 0.19, 0.24), (0.34, 0.38, 0.44), scale=0.3, rough=0.9)
    k.mountains((0, 80, 0), 160, 35, depth=30, m=mtn, seed=3)
    _s2.solid_clouds(k, (0, 60, 32), (40, 6, 8), n=18, r=(6, 11), c1=(0.18, 0.21, 0.26), c2=(0.42, 0.46, 0.52), seed=1,
                     emit=0.4)
    k.camera((0.0, -6.5, 2.0), (0.3, 3, 7.4), lens=24)
    k.post(mist=(20, 80, (0.45, 0.5, 0.56), 0.35), bloom=0.4, bloom_threshold=1.0, kuwahara=6, vignette=0.3, contrast=6)


def math_sin(x):
    import math
    return math.sin(x)
