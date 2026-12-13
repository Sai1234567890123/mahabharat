"""CON-0300 Astra mantra-transmission (Drona / Parashurama imparting divine weapon, or Indra's Shakti dart): tight
medium chest-to-waist shot focusing on hands channeling a glowing electric cyan-blue energy spark between two figures
in low-key emerald-indigo twilight forest shadow."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Astra Mantra-Transmission: Cyan Energy Spark Between Hands"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Initiate warrior on the left extending hands toward the spark", src="original_shot_description", tags=["warrior"], min=0.08, where="left"),
    dict(item="Preceptor figure on the right channeling the mantra", src="original_shot_description", tags=["guru"], min=0.07, where="right"),
    dict(item="Glowing electric cyan-blue divine energy spark between their hands", src="original_shot_description / lighting_plan", tags=["astra_spark"], min=0.012, where="center"),
    dict(item="Low-key emerald-indigo twilight forest trunks behind", src="lighting_plan", tags=["forest"], min=0.16),
    dict(item="Tight eye-level medium two-shot framing chest-to-waist", src="original_shot_description / camera_plan", cam=dict(lens_min=45)),
    dict(item="Low-key emerald-indigo twilight shadow broken only by intense localized cyan-blue emissive glow on arms and chest", src="lighting_plan", visual=True),
]
VISUAL = {
    5: 'fail: the cyan glow is a giant face-on halo disc filling the frame; no low-key emerald-indigo shadow remains and the arms/chest barely read',
}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    k.render_setup(samples=24, style="photoreal", exposure=0.1)
    k.world_sky(zenith=(0.012, 0.032, 0.055), horizon=(0.025, 0.075, 0.095), ground=(0.01, 0.02, 0.03), strength=0.8)
    k.sun(azimuth=170, elevation=25, color=(0.18, 0.42, 0.68), strength=0.8, angle=20)
    # low-key emerald-indigo twilight forest behind
    bark_m = k.mat_noise("twilight_bark", (0.015, 0.03, 0.035), (0.04, 0.065, 0.075), scale=2.0, rough=0.9, bump=0.6)
    leaf_m = k.mat("twilight_leaf", (0.015, 0.045, 0.04), rough=0.85)
    forest = [k.ground(size=120, c1=(0.015, 0.03, 0.035), c2=(0.03, 0.06, 0.055), scale=0.8, bump=0.5)]
    for i, (tx, ty) in enumerate([(-2.8, 3.8), (2.9, 4.2), (-0.9, 6.5), (1.2, 6.8)]):
        tr, ca = k.tree((tx, ty, 0), h=10, trunk_r=0.55, canopy_r=4.2, bark=bark_m, leaf=leaf_m, seed=300 + i, roots=6, name=f"tw_t{i}")
        forest += [tr, ca]
    for o in forest:
        k.tag(o, "forest")
    # warrior at left channeling inward
    k.hero("karna", (-0.65, 0.0, 0.0), -80, "mudra", scale=1.0, tag_name="warrior")
    # preceptor / guru at right channeling toward the center spark
    guru_skin = k.mat("guru_bronze", (0.38, 0.2, 0.12), rough=0.45)
    guru_cloth = k.mat("guru_dhoti", (0.72, 0.66, 0.56), rough=0.8)
    gu = a4.sage(k, (0.68, 0.05, 0.0), face=80, seated=False, skin=guru_skin, cloth=guru_cloth, beard=True, look_up=-8, palms=True, scale=1.04, name="preceptor")
    k.tag(gu, "guru")
    # intense localized electric cyan-blue energy spark between their hands
    sp_pos = Vector((0.0, -0.22, 1.24))
    cam = Vector((0.0, -2.15, 1.26))
    core_m = k.emission("astra_core", (0.75, 0.96, 1.0), 28.0)
    cyan_m = k.emission("astra_arc", (0.1, 0.82, 1.0), 14.0)
    sp = [
        k.sphere("spark_core", 0.075, tuple(sp_pos), core_m, seg=18),
        k.halo(sp_pos, 0.42, color=(0.15, 0.88, 1.0), strength=10.0, face_to=cam, rings=2, rays=12, name="spark_halo"),
        k.torus("mantra_ring", 0.22, 0.008, tuple(sp_pos), cyan_m, rot=(68, 20, 0), seg=48, minor=6),
        k.motes(tuple(sp_pos), (0.35, 0.2, 0.28), n=65, r=(0.005, 0.015), color=(0.25, 0.92, 1.0), strength=14.0, seed=300),
    ]
    for o in sp:
        o.visible_shadow = False
        k.tag(o, "astra_spark")
    # localized cyan-blue key light radiating from the spark onto both chests & arms
    k.light("POINT", tuple(sp_pos), color=(0.15, 0.86, 1.0), energy=180, size=0.18)
    k.camera(tuple(cam), (0.0, 0.0, 1.24), lens=50, dof_target=tuple(sp_pos), fstop=2.8)
    k.post(mist=(4, 24, (0.02, 0.06, 0.09), 0.45), bloom=0.75, bloom_threshold=0.9, vignette=0.4, contrast=10, saturation=1.15)
