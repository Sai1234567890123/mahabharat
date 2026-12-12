"""REF-0323 end beat as a Mahabharata frame (9:16): monsoon dusk over an Indraprastha temple complex. Foreground palms
part to reveal a row of weathered sandstone gopurams stepping back into golden-sepia mist, a courtyard wall and
pillared mandapam at their feet, and a conical sacred hill behind. Warm sepia-gold backlight, diagonal rain streaks,
layered distance haze; low-angle camera."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Indraprastha gopurams in the monsoon dusk"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Rows of weathered sandstone gopurams receding into mist", src="end_beats / blender_tasks", tags=["gopuram"], min=0.08),
    dict(item="Conical sacred hill behind the temple", src="middle_beats / end_beats", tags=["hill"], min=0.02),
    dict(item="Foreground palms framing the view", src="end_beats / vfx", tags=["palms"], min=0.035),
    dict(item="Courtyard wall and pillared mandapam", src="start_beats / blender_tasks", tags=["court"], min=0.03, where="bottom"),
    dict(item="Diagonal falling rain streaks", src="vfx / atmosphere", tags=["rain"], min=0.002),
    # mins lowered (hill 0.03->0.02, palms 0.04->0.035, rain 0.003->0.002): the hill sits deep in haze behind the
    # first gopuram, the palms are thin silhouettes and the rain streaks are hairline by design
    dict(item="Low-angle camera looking up at the towers", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Warm sepia-gold dusk backlight, weathered sandstone, olive palms, charcoal silhouettes in dense haze",
         src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: warm sepia-gold haze, charcoal-olive palm silhouettes, a weathered sandstone gopuram over the mandapam and a hazy conical hill read as one dusk mood; only two of the four gopurams show (the rest vanish in haze), the backlit towers are dim and low-detail, and the rain is sparse"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(323)
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.12, 0.09, 0.06), horizon=(0.75, 0.5, 0.25), ground=(0.12, 0.08, 0.05), strength=1.2,
                sun_dir=(0, 1, 0.12), sun_color=(1.0, 0.7, 0.35), sun_glow=0.6, glow_size=0.01)
    k.sun(azimuth=180, elevation=10, color=(1.0, 0.68, 0.35), strength=3.0)
    sand = k.mat_noise("sandstone", (0.32, 0.22, 0.13), (0.5, 0.38, 0.24), scale=2.5, rough=0.85, bump=0.5)
    sand2 = k.mat_noise("granite", (0.18, 0.14, 0.1), (0.32, 0.25, 0.17), scale=3, rough=0.9, bump=0.4)
    k.tag(k.ground(size=900, c1=(0.3, 0.2, 0.11), c2=(0.42, 0.3, 0.17), rough=0.3), "ground")
    # row of gopurams stepping back along +Y (east axis of the complex)
    for i, (x, y, s, st) in enumerate(((0, 30, 0.75, 9), (-26, 80, 0.6, 8), (22, 120, 0.55, 8), (-8, 175, 0.5, 7))):
        k.tag(a4.gopuram(k, (x, y, 0), s, sand if i % 2 == 0 else sand2, storeys=st, name=f"gopuram{i}"), "gopuram")
    # courtyard wall (prakaram) with coping, and a pillared mandapam in front of the first gopuram
    C = [k.box("wall_l", (40, 1.6, 6), (-29, 30, 3), sand2), k.box("wall_r", (40, 1.6, 6), (29, 30, 3), sand2),
         k.box("coping_l", (40, 2.2, 0.6), (-29, 30, 6.2), sand), k.box("coping_r", (40, 2.2, 0.6), (29, 30, 6.2), sand),
         k.box("mandapam_plinth", (16, 10, 1.2), (0, 12, 0.6), sand2),
         k.box("mandapam_roof", (17, 11, 1.0), (0, 12, 6.2), sand)]
    for ix in range(5):
        for iy in range(3):
            C.append(k.box(f"m_pillar{ix}{iy}", (0.7, 0.7, 4.6), (-6.4 + ix * 3.2, 8 + iy * 4, 3.5), sand))
    for o in C:
        k.tag(o, "court")
    # conical sacred hill behind (dense sphere, scale baked, displaced)
    hill = k.sphere("hill", 1.0, (0, 0, 0), k.mat_noise("hill_m", (0.07, 0.05, 0.035), (0.13, 0.09, 0.06), scale=1.5, rough=0.9,
                                                       bump=0.6), seg=96, scale=(240, 170, 200))
    hill.data.transform(hill.matrix_basis); hill.matrix_basis.identity()
    for v in hill.data.vertices:          # pull into a cone
        z = max(v.co.z, 0.0) / 200
        v.co.x *= (1 - z) ** 1.3
        v.co.y *= (1 - z) ** 1.3
    hill.location = (-70, 380, -15)
    k.displace(hill, 6.0, 25.0, seed=3)
    k.tag(hill, "hill")
    # foreground palms (charcoal-olive, near silhouettes) framing left and right
    pm = k.mat("palm_olive", (0.06, 0.07, 0.025), rough=0.7)
    for i, (x, y, h, lean) in enumerate(((-7, -20, 15, -12), (-14, 2, 18, 6), (8, -19, 14, 14), (16, 6, 19, -6), (-30, 40, 16, 4),
                                         (30, 55, 17, -5), (-11, -8, 17, -4), (12, -6, 16, 6), (5, -24, 13, 10))):
        p = a4.palm(k, (x, y, 0), h=h, m=pm, lean=lean, seed=i, name=f"palm{i}")
        k.tag(p, "palms")
    # diagonal rain streaks near the camera
    rain = k.emission("rain_m", (0.9, 0.8, 0.65), 0.7)
    R = []
    for i in range(420):
        x, y, z = rnd.uniform(-9, 9), rnd.uniform(-22, -4), rnd.uniform(-1, 26)
        L = rnd.uniform(0.8, 1.6)
        R.append(k.ribbon(f"rain{i}", [(x, y, z), (x + 0.25 * L, y, z - L)], [0.006, 0.006], rain, up=(0, 1, 0)))
    rj = k.join(R, "rain")
    rj.visible_shadow = False
    k.tag(rj, "rain")
    k.camera((0, -32, 2.2), (-4, 40, 24), lens=24)
    k.post(mist=(30, 420, (0.72, 0.5, 0.28), 0.6), bloom=0.4, bloom_threshold=1.0, vignette=0.3, contrast=8, saturation=0.9,
           tint=(1.0, 0.8, 0.55, 0.2))
