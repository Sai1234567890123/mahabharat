"""CON-0289 Vijayanagara / Hastinapura carved granite bas-relief frieze study: straight-on eye-level architectural
macro photograph of carved sandstone-buff plinth moldings, hamsa swan band, running vine-scroll, and figurative
deity/dancer reliefs carved under crisp raking afternoon sunlight with olive moss flecks and terracotta ground."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Carved Sandstone Plinth Frieze: Raking Afternoon Sunlight Study"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Weathered sandstone-buff and granite plinth wall with chisel-textured courses", src="original_shot_description / lighting_plan", tags=["plinth"], min=0.30),
    dict(item="Carved figurative bas-relief deities and dancers across the main register", src="original_shot_description / style", tags=["reliefs"], min=0.10),
    dict(item="Ornate upper hamsa frieze and lower running vine-scroll moldings", src="style shot_scale", tags=["moldings"], min=0.08),
    dict(item="Terracotta courtyard ground with flecks of olive moss at the plinth base", src="style palette", tags=["ground"], min=0.04, where="bottom"),
    dict(item="Straight-on eye-level architectural detail lens", src="camera_plan / style", cam=dict(lens_min=35)),
    dict(item="Crisp directional afternoon sunlight raking across weathered granite to carve deep umber chisel shadows", src="lighting_plan", visual=True),
]
VISUAL = {5: "partial: warm directional afternoon light on buff stone with cast shadows under the figures, but the sun is too frontal for true raking light and crevices read mid-umber, not deep; moss flecks read as flat green pads"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(289)
    k.render_setup(samples=24, style="photoreal", exposure=-0.1)
    k.world_sky(zenith=(0.24, 0.46, 0.78), horizon=(0.8, 0.75, 0.64), ground=(0.26, 0.14, 0.08), strength=0.35)
    # crisp directional afternoon sunlight raking diagonally to carve deep undercut shadows
    k.sun(azimuth=76, elevation=40, color=(1.0, 0.84, 0.6), strength=5.5, angle=0.6)   # grazes the wall face from the side
    # terracotta courtyard ground + olive moss flecks
    terra_m = k.mat_noise("terracotta_soil", (0.24, 0.1, 0.05), (0.42, 0.2, 0.1), scale=1.5, rough=0.92, bump=0.6)
    moss_m = k.mat_noise("olive_moss", (0.12, 0.2, 0.06), (0.22, 0.28, 0.1), scale=6.0, rough=0.85, bump=0.4)
    gr = [k.plane("terra_ground", 60, 60, (0, 0, 0.0), terra_m)]
    for i in range(90):   # tiny olive moss flecks, clustered toward the plinth foot and the base step
        mx = rnd.uniform(-3.4, 3.4)
        my = -0.62 - abs(rnd.gauss(0, 0.35))
        gr.append(k.sphere(f"moss{i}", rnd.uniform(0.012, 0.04), (mx, my, 0.005), moss_m, seg=6, scale=(1.5, 1.0, 0.35)))
    for o in gr:
        k.tag(o, "ground")
    # weathered sandstone-buff & granite taupe architectural plinth courses
    stone_m = k.mat_noise("sandstone_granite", (0.3, 0.21, 0.13), (0.58, 0.45, 0.3), scale=7.0, rough=0.88, bump=1.0)
    taupe_m = k.mat_noise("granite_taupe", (0.22, 0.18, 0.14), (0.44, 0.37, 0.28), scale=9.0, rough=0.9, bump=1.0)
    plinth = [
        k.box("plinth_core", (12.0, 1.6, 3.6), (0, 0.75, 1.8), stone_m),
        k.box("base_step", (12.0, 2.2, 0.32), (0, 0.5, 0.16), taupe_m),
        k.box("lower_cornice", (12.0, 2.0, 0.22), (0, 0.52, 0.65), stone_m),
        k.box("upper_cornice", (12.0, 2.05, 0.24), (0, 0.5, 2.15), stone_m),
        k.box("top_parapet", (12.0, 1.9, 0.35), (0, 0.58, 2.85), taupe_m),
    ]
    for i in range(-4, 5):
        plinth.append(k.pillar((i * 1.15, -0.05, 0.76), h=1.15, r=0.09, m=taupe_m, bands=3, name=f"pilaster{i}"))
    for o in plinth:
        k.tag(o, "plinth")
    # ornate upper hamsa frieze & lower running vine-scroll moldings
    mold = [
        a4.scroll_band(k, -4.5, 4.5, -0.08, 0.32, 0.75, taupe_m, name="lower_scroll"),
        a4.hamsa_frieze(k, -4.5, 4.5, -0.08, 2.28, 0.85, stone_m, name="upper_hamsa"),
    ]
    for o in mold:
        k.tag(o, "moldings")
    # carved figurative bas-relief register: central Ganesha flanked by dancers and rearing yalis
    rel = [a4.ganesha(k, (0.0, -0.04, 0.76), 1.05, stone_m, name="central_ganesha")]
    for sx in (-1, 1):
        rel += a4.figurine(k, (sx * 1.72, -0.06, 0.78), 1.08, stone_m, rnd, name=f"dancer_in_{sx}")
        rel += a4.figurine(k, (sx * 2.85, -0.06, 0.78), 1.05, stone_m, rnd, name=f"dancer_out_{sx}")
        rel.append(a4.yali(k, (sx * 0.86, -0.06, 0.76), 0.55, taupe_m, name=f"yali_{sx}"))
    for o in rel:
        k.tag(o, "reliefs")
    k.camera((0.45, -5.2, 1.0), (0.25, 0.0, 0.95), lens=38, dof_target=(0.0, -0.05, 1.2), fstop=8.0)
    k.post(vignette=0.22, contrast=14, saturation=1.08)
