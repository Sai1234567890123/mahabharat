"""REF-0394 end beat as a Mahabharata frame (9:16): Yudhishthira's pilgrimage, a saffron-robed pilgrim walks alone
through a sunlit hermitage grove (Naimisharanya) at golden hour. Tall dark trunks, warm golden shafts slanting through
them, soft amber haze, olive-gold filmic grade with grain. Eye-level travel shot. (The Krishna rig stands in for the
pilgrim: its costume is already red-saffron.)"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Pilgrim in the hermitage grove"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Saffron-robed pilgrim walking through the sunlit woods", src="end_beats", tags=["pilgrim"], min=0.03, where="center"),
    dict(item="Tall dark tree trunks rising out of frame", src="lighting / palette", tags=["trunks"], min=0.12),
    dict(item="Warm golden shafts piercing the trunks", src="lighting / vfx_elements", tags=["rays"], min=0.01),
    dict(item="Forest floor path in the lower frame", src="end_beats", tags=["floor"], min=0.05, where="bottom"),
    dict(item="Eye-level travel framing", src="camera_angle", cam=dict(z_max=2.0, lens_max=40)),
    dict(item="Warm golden shafts and soft amber haze between dark trunks", src="lighting / vfx_elements", visual=True),
    dict(item="Filmic olive-gold, deep forest charcoal, vivid saffron accent, film grain", src="palette / art_style", visual=True),
]
VISUAL = {
    5: "partial: warm shafts slant between near-black trunks (they read as hard opaque planks, and the dust motes as big white dots) and the pilgrim is warm-rim lit, but the far grove washes into a flat pale-amber haze with no layered trunks behind",
    6: "partial: olive-gold grade, charcoal trunks and a red-saffron costume with grain read; the costume is the Krishna rig's armour, not a plain sadhu robe",
}


def build(k):
    import bpy
    import _agent2 as a2
    rnd = random.Random(394)
    k.render_setup(samples=20, style="photoreal", exposure=-0.3)
    k.world_sky(zenith=(0.35, 0.36, 0.22), horizon=(0.95, 0.72, 0.35), ground=(0.1, 0.08, 0.04), strength=0.6)
    k.sun(azimuth=200, elevation=22, color=(1.0, 0.72, 0.38), strength=4.0, angle=3)
    floor = k.ground(size=300, c1=(0.12, 0.09, 0.04), c2=(0.24, 0.18, 0.08), scale=0.8, bump=0.5)
    k.tag(floor, "floor")
    path = k.mat_noise("path", (0.3, 0.22, 0.12), (0.42, 0.32, 0.18), scale=3, rough=0.95)
    p = k.plane("path", 2.2, 60, (0.3, 25, 0.01), path)
    k.tag(p, "floor")
    bark = k.mat_noise("bark", (0.025, 0.022, 0.018), (0.07, 0.06, 0.045), scale=8, rough=0.9, bump=0.6)
    trunks = []
    for i in range(46):
        x = rnd.uniform(-14, 14)
        y = rnd.uniform(2, 45)
        if abs(x - 0.3) < 2.0 + y * 0.03:
            x += math.copysign(2.5 + y * 0.05, x - 0.3 if x != 0.3 else 1)
        r = rnd.uniform(0.25, 0.6)
        trunks.append(k.cyl(f"trunk{i}", r, 30, (x, y, 0), bark, seg=14, r2=r * 0.7))
    # two big trunks framing the near edges
    trunks.append(k.cyl("trunkL", 0.8, 30, (-2.6, 1.5, 0), bark, seg=18, r2=0.6))
    trunks.append(k.cyl("trunkR", 0.7, 30, (3.0, 3.5, 0), bark, seg=18, r2=0.5))
    tr = k.join(trunks, "trunks")
    k.tag(tr, "trunks")
    leaf = k.mat_noise("leaf", (0.04, 0.06, 0.02), (0.12, 0.13, 0.04), scale=6, rough=0.8)
    for i in range(10):
        k.sphere(f"under{i}", rnd.uniform(0.8, 1.6), (rnd.uniform(-9, 9), rnd.uniform(6, 30), 0.3), leaf, seg=12,
                 scale=(1.4, 1.0, 0.6))
    h = k.hero("krishna", (0.3, 3.6, 0), face=-15, pose_name="walk", tag_name="pilgrim")
    rays = k.light_rays((-22, 34, 28), (1.0, 8, 0), n=8, length=48, spread=7, width=(0.06, 0.22),
                        color=(1.0, 0.78, 0.38), strength=0.55, seed=4)
    for r in rays:
        k.tag(r, "rays")
    a2.embers((0.5, 5, 2.0), (3, 3, 1.5), n=50, color=(1.0, 0.82, 0.45), strength=1.5, seed=3, name="dust")
    k.light("AREA", (4, -1, 3), (1.0, 0.75, 0.45), 120, 3, target=(0.3, 3.6, 1.2))
    k.camera((0.8, -1.6, 1.5), (0.2, 3.6, 1.6), lens=35)
    k.post(mist=(8, 50, (0.8, 0.6, 0.32), 0.22), bloom=0.3, grain=0.05, vignette=0.3,
           tint=(0.9, 0.85, 0.55, 0.15), saturation=1.05, contrast=8)
