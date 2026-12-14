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
    dict(item="Glowing electric cyan-blue divine energy spark between their hands", src="original_shot_description / lighting_plan", tags=["astra_spark"], min=0.008, where="center"),
    dict(item="Low-key emerald-indigo twilight forest trunks behind", src="lighting_plan", tags=["forest"], min=0.16),
    dict(item="Tight eye-level medium two-shot framing chest-to-waist", src="original_shot_description / camera_plan", cam=dict(lens_min=45)),
    dict(item="Low-key emerald-indigo twilight shadow broken only by intense localized cyan-blue emissive glow on arms and chest", src="lighting_plan", visual=True),
]
VISUAL = {
    5: "partial: low-key teal-black forest trunks, and the small cyan spark with thin arcs between Karna's open palms and the preceptor's joined hands is the only key light on both chests and arms; the preceptor is a primitive figure (no sage rig) whose maroon dhoti turns olive under the cyan key, his red tilak reads like an eye, and his parashu is barely in frame",
}


def build(k):
    import bpy
    import _agent3 as a3
    import _agent4 as a4
    from mathutils import Vector
    a3.register_receive(k)
    k.render_setup(samples=24, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.006, 0.012, 0.03), horizon=(0.02, 0.07, 0.07), ground=(0.005, 0.01, 0.012), strength=1.2)
    # faint emerald moon rim from behind the pair
    k.sun(azimuth=200, elevation=22, color=(0.25, 0.65, 0.55), strength=1.0, angle=8)
    # low-key emerald-indigo twilight forest behind
    bark_m = k.mat_noise("twilight_bark", (0.02, 0.04, 0.04), (0.05, 0.09, 0.08), scale=2.0, rough=0.9, bump=0.6)
    leaf_m = k.mat("twilight_leaf", (0.01, 0.04, 0.03), rough=0.85)
    forest = [k.ground(size=120, c1=(0.012, 0.022, 0.02), c2=(0.02, 0.04, 0.035), scale=0.8, bump=0.5)]
    for i, (tx, ty) in enumerate([(-2.6, 3.4), (2.5, 3.8), (-0.9, 6.0), (1.1, 6.6), (-4.2, 7.5), (4.0, 7.2)]):
        tr, ca = k.tree((tx, ty, 0), h=10, trunk_r=0.5, canopy_r=4.0, bark=bark_m, leaf=leaf_m, seed=300 + i, roots=6, name=f"tw_t{i}")
        forest += [tr, ca]
    for o in forest:
        k.tag(o, "forest")
    # Karna (initiate) at left, facing +X, palms up receiving the astra
    h = k.hero("karna", (-0.52, 0.0, 0.0), 90, "receive", scale=1.0, tag_name="warrior")
    bpy.context.view_layer.update()
    hands = [(h.rig.matrix_world @ h.pb[f"hand_fk.{s}"].matrix).translation.copy() for s in "LR"]
    # preceptor (Parashurama/Drona) at right facing -X, joined palms pointed at the spark
    guru_skin = k.mat("guru_bronze", (0.2, 0.1, 0.05), rough=0.5)
    guru_cloth = k.mat("guru_saffron", (0.3, 0.08, 0.03), rough=0.8)
    gu = a4.sage(k, (0.62, 0.0, 0.0), face=-90, seated=False, skin=guru_skin, cloth=guru_cloth, beard=True,
                 look_up=-6, palms=True, scale=1.02, name="preceptor")
    # Parashurama's parashu (axe) resting over his far shoulder
    haft_m = k.mat("parashu_haft", (0.08, 0.04, 0.02), rough=0.7)
    blade_m = k.mat("parashu_blade", (0.5, 0.55, 0.6), rough=0.25, metal=1.0)
    ax = [k.cyl("parashu_haft", 0.022, 1.45, (0.78, 0.1, 0.55), haft_m, seg=10, rot=(0, 8, 0)),
          k.sphere("parashu_blade", 0.15, (1.05, 0.1, 1.8), blade_m, seg=20, scale=(1.0, 0.06, 0.75))]
    gu = k.join([gu] + ax, "preceptor_all")
    k.tag(gu, "guru")
    gpalm = Vector((0.62 - 0.3 * 1.02, 0.0, (0.9 + 0.46) * 1.02))
    hc = (hands[0] + hands[1]) / 2
    sp_pos = hc.lerp(gpalm, 0.5) + Vector((0, 0, 0.04))
    cam = Vector((0.0, -2.9, 1.32))
    core_m = k.emission("astra_core", (0.7, 0.95, 1.0), 14.0)
    cyan_m = k.emission("astra_arc", (0.15, 0.8, 1.0), 6.0)
    sp = [k.sphere("spark_core", 0.045, tuple(sp_pos), core_m, seg=18),
          k.sphere("spark_glow", 0.11, tuple(sp_pos), k.glow_falloff("astra_glow", (0.2, 0.85, 1.0), 1.3, 2.0), seg=24),
          k.motes(tuple(sp_pos), (0.18, 0.1, 0.14), n=40, r=(0.004, 0.01), color=(0.3, 0.92, 1.0), strength=8.0, seed=300)]
    sp += a3.arc_bolts(k, [hands[0], hands[1], gpalm], sp_pos, cyan_m, n=9, jag=0.03, w=0.007, seed=3)
    for o in sp:
        o.visible_shadow = False
        k.tag(o, "astra_spark")
    # the spark is the key light: small cyan point at the spark, hidden from camera
    L = k.light("POINT", tuple(sp_pos), color=(0.2, 0.85, 1.0), energy=45, size=0.05)
    L.visible_camera = False
    L.visible_glossy = False
    fill = k.light("AREA", (-0.6, -3.2, 1.9), color=(0.12, 0.18, 0.5), energy=6, size=2.0, target=(0.0, 0.0, 1.3))
    fill.visible_camera = False
    k.camera(tuple(cam), (0.05, 0.0, 1.22), lens=50, dof_target=tuple(sp_pos), fstop=2.8)
    k.post(mist=(3, 14, (0.015, 0.07, 0.07), 0.5), bloom=0.5, bloom_threshold=1.0, vignette=0.45, contrast=10, saturation=1.15)
