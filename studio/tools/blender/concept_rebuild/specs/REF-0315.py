"""REF-0315 as a Mahabharata frame (9:16): the drone approach to Badarikashrama. High aerial three-quarter view down
across a mist-filled Himalayan gorge toward a sheer dark crag whose summit carries a tiny whitewashed hermitage and
shrine, rock-cut steps clinging to the ridge. Low golden-hour sun off to the side throws long horizontal amber shafts
over layered slate-blue valley mist; distant ranges fade behind, a lone bird crosses the gulf."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Drone Approach to Badarikashrama"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sheer jagged dark rock crag rising from the gorge", src="blender_tasks / start_beats", tags=["crag"], min=0.1),
    dict(item="Tiny whitewashed summit hermitage and shrine", src="end_beats / blender_tasks", tags=["shrine"], min=0.003),
    dict(item="Layered slate-blue valley mist", src="start_beats / vfx", tags=["mist"], min=0.15),
    dict(item="Distant low mountain ranges", src="blender_tasks", tags=["ranges"], min=0.04),
    dict(item="Horizontal golden sun shafts", src="lighting / vfx", tags=["rays"], min=0.02),
    dict(item="High aerial three-quarter view looking slightly down", src="camera_angle", cam=dict(z_min=40, pitch_max=-3, pitch_min=-30)),
    dict(item="Low golden-hour sun: amber rim on the crest, cool slate-blue shadowed valleys", src="lighting", visual=True),
    dict(item="Slate-blue mist, amber-gold light, charcoal rock, cloud cream, crisp white temple", src="palette", visual=True),
]
VISUAL = {6: "partial: low warm sun from the right with an amber edge on the crag and the summit, cool blue mist filling the gorge; the fake sun shafts read as two solid yellow bars instead of soft horizontal rays, and the sky is washed cream",
          7: "partial: charcoal crag, white summit shrine with rock-cut steps, slate-blue mist and distant ranges read; amber light on the cliff is thin, the cream cloud bands get lost in the hazy sky, and the crag is a cluster of faceted cones rather than jagged sculpted rock"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(315)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    sun_dir = Vector((1.0, 0.55, 0.12)).normalized()
    k.world_sky(zenith=(0.08, 0.15, 0.32), horizon=(0.8, 0.55, 0.3), ground=(0.12, 0.15, 0.2), strength=1.4,
                sun_dir=sun_dir, sun_color=(1.0, 0.7, 0.35), sun_glow=4.0, glow_size=0.12)
    k.sun(azimuth=119, elevation=7, color=(1.0, 0.66, 0.32), strength=8.0)
    rock = k.mat_noise("crag_rock", (0.03, 0.028, 0.028), (0.1, 0.085, 0.075), scale=2.5, rough=0.85, bump=0.8)
    far = k.mat("far_range", (0.2, 0.26, 0.36), rough=0.9)
    k.ground(c1=(0.05, 0.07, 0.1), c2=(0.08, 0.1, 0.13), scale=0.5)
    # the crag: a cluster of sheer faceted rock spires, summit at ~(0, 140, 76)
    C = Vector((0, 140, 0))
    P = [k.cyl("crag_main", 16, 76, tuple(C), rock, seg=6, r2=5, smooth=False)]
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(10, 26)
        o = k.cyl(f"crag_sp{i}", rnd.uniform(7, 13), rnd.uniform(30, 64), tuple(C + Vector((math.cos(a) * d, math.sin(a) * d, 0))),
                  rock, seg=rnd.choice((5, 6, 7)), r2=rnd.uniform(0.8, 3), smooth=False)
        o.rotation_euler = (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), rnd.uniform(0, 1))
        P.append(o)
    crag = k.join(P, "crag")
    k.tag(crag, "crag")
    top = C + Vector((0, 0, 75.5))
    # summit hermitage: white walls, small shrines, one shikhara, rock-cut steps down the ridge
    white = k.mat("whitewash", (0.88, 0.86, 0.8), rough=0.7)
    S = [k.box("court_wall", (8, 8, 1.2), tuple(top + Vector((0, 0, 0.6))), white),
         k.box("shrine_hall", (3.5, 3, 2.6), tuple(top + Vector((-1.2, 1.0, 1.3))), white),
         k.box("hut", (2.2, 2, 1.8), tuple(top + Vector((2.4, -1.8, 0.9))), white)]
    S.append(k.spire(tuple(top + Vector((-1.2, 1.0, 2.6))), h=4.5, r=1.4, m=white, tiers=6, name="summit_shikhara"))
    for o in S:
        k.tag(o, "shrine")
    k.cyl("summit_cap", 6.5, 1.5, tuple(top + Vector((0, 0, -0.8))), rock, seg=9)
    for i in range(14):
        dz = 1.0 + i * 1.3
        rr = 5.2 + 11 * dz / 76 + 0.4                 # hug the tapering main spire's face
        a = math.radians(225 - i * 6)
        p = top + Vector((math.cos(a) * rr, math.sin(a) * rr, -dz))
        k.tag(k.box(f"step{i}", (1.8, 1.2, 0.4), tuple(p), k.mat("stepstone", (0.4, 0.36, 0.3), rough=0.9)), "shrine")
    k.grass((0, 140), (6, 6), n=300, h=(0.3, 0.7), m=k.mat("scrub", (0.12, 0.12, 0.05)), seed=2)
    # nearer dark ridge in the lower left and distant ranges behind
    k.tag(k.mountains((-75, 175, 0), 90, 58, depth=10, m=rock, seed=7, name="near_ridge", peaks=4), "crag")
    k.tag(k.mountains((40, 420, 0), 700, 85, depth=40, m=far, seed=5, name="far_ranges", peaks=11), "ranges")
    # layered slate-blue valley mist (soft glow cards) and cream cloud bands warmed by the sun
    for i in range(6):
        z = 14 + i * 7
        d = k.disc(f"mist{i}", 160, (rnd.uniform(-20, 20), 150 + i * 25, z),
                   a4.soft_glow(f"mist{i}_m", (0.42, 0.52, 0.66), 0.55, 0.7, noise=0.5))
        d.scale = (1.4, 0.9, 1)
        k.tag(d, "mist")
    for i in range(3):
        d = k.disc(f"cloud{i}", 120, (60 + i * 40, 260 + i * 60, 60 + i * 8),
                   a4.soft_glow(f"cloud{i}_m", (1.0, 0.82, 0.6), 0.6, 1.2, noise=0.6))
        d.scale = (1.6, 0.5, 1)
        k.tag(d, "mist")
    # horizontal amber sun shafts raking across the gorge from frame right
    for r in k.light_rays((260, 240, 62), (-40, 125, 48), n=7, length=300, spread=3, width=(1.0, 3.0), color=(1.0, 0.75, 0.42),
                          strength=0.5, seed=4, name="rays"):
        k.tag(r, "rays")
    # a lone bird crossing the gulf
    b = k.ribbon("bird", [(-1.6, 0, 0.4), (0, 0, 0), (1.6, 0, 0.4)], [0.25, 0.4, 0.05], k.mat("bird", (0.02, 0.02, 0.02)), up=(0, 1, 0))
    b.location = (-14, 92, 84)
    b.scale = (1.5, 1.5, 1.5)
    k.tag(b, "bird")
    k.camera((-30, 55, 98), (0, 140, 70), lens=32)
    k.post(mist=(60, 300, (0.4, 0.5, 0.66), 0.15), bloom=0.4, bloom_threshold=1.0, vignette=0.25, contrast=8, saturation=1.05)
