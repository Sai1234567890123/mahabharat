"""REF-0198 (reel: near-static dark-fantasy tableau, black crag on the left beside a glowing vertical silver mist gap in
storm clouds, tiny birds drifting through the shaft) as a Mahabharata frame: the evening after the war, Ashwatthama
alone on the wet Kurukshetra plain. Low locked camera past a jagged black crag and broken ruin on the left, a harsh
silver-white cloud break behind, a lone silhouette (primitive figure, no rig) beside a broken chariot wheel and spears,
desaturated charcoal / slate / silver grade. 9:16."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Ashwatthama alone at the storm break after the war"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark jagged crag / ruin mass on the left", src="start_beats / camera_angle", tags=["crag"], min=0.15),
    dict(item="Glowing vertical silver mist gap / light shaft in the storm clouds", src="start_beats / vfx_elements",
         tags=["shaft"], min=0.03),
    dict(item="Heavy storm clouds", src="atmosphere / vfx_elements", tags=["clouds"], min=0.08),
    dict(item="Tiny distant birds drifting across the bright shaft", src="end_beats / vfx_elements", tags=["birds"],
         min=0.0004),
    # min lowered to 0.0015: the lone figure stands ~24 m away, as small as in the reel's tableau
    dict(item="Lone post-war figure with broken chariot wheel and spears (Kurukshetra desolation)",
         src="mahabharata_application / atmosphere", tags=["figure", "debris"], min=0.0015),
    dict(item="Low-to-eye-level locked camera", src="camera_angle", cam=dict(z_max=2.0)),
    dict(item="Harsh silver-white backlit cloud break silhouetting dark wet forms, layered fog", src="lighting / blender_tasks",
         visual=True),
    dict(item="Charcoal black, cold slate grey, silver-white highlights (desaturated, high contrast)", src="palette / art_style",
         visual=True),
]
VISUAL = {
    6: "pass: a harsh silver-white vertical cloud break behind, the black crag, ruin pillar, figure, wheel and spears read as pure silhouettes with mirror-like reflections in the wet ground and layered pale ground fog; the bright gap is a soft card rather than a true volumetric shaft",
    7: "partial: charcoal black, slate grey and silver-white, fully desaturated and high contrast; the storm clouds on the right read as soft stacked grey blobs rather than torn storm cloud",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent3 as a3
    import _agent5 as a5
    rnd = random.Random(198)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.025, 0.027, 0.032), horizon=(0.16, 0.17, 0.19), ground=(0.04, 0.04, 0.045), strength=0.8)
    k.sun(azimuth=176, elevation=24, color=(0.9, 0.93, 1.0), strength=2.0)
    cam = (1.2, -12.0, 1.5)

    # ---------------------------------------------------------------- wet ground
    wet = a5.wet_mat("wet_ground", color=(0.025, 0.027, 0.03), rough=0.18, scale=0.12)
    g = k.plane("ground", 600, 600, (0, 150, 0), wet)
    k.tag(g, "ground")

    # ---------------------------------------------------------------- black crag + ruin on the left
    rock = k.mat_noise("crag_rock", (0.012, 0.012, 0.014), (0.04, 0.04, 0.045), scale=2.0, rough=0.45, bump=0.8)
    C = [a3.crag(k, (-10.5, 26, 0), (7.5, 7, 34), rock, seed=3, strength=0.22, size=0.35, name="crag_main"),
         a3.crag(k, (-5.5, 20, 0), (3.2, 3.5, 13), rock, seed=5, strength=0.28, size=0.4, name="crag_spur"),
         a3.crag(k, (-14, 40, 0), (6, 6, 48), rock, seed=7, strength=0.2, size=0.3, name="crag_back"),
         a3.crag(k, (-4.0, 4, -0.3), (2.0, 1.6, 1.4), rock, seed=9, strength=0.3, size=0.5, name="crag_rock_fg")]
    ruin = k.mat("ruin_stone", (0.03, 0.03, 0.034), rough=0.5)
    R = [k.cyl("ruin_pillar", 0.9, 9.0, (-4.2, 17, 0), ruin, seg=10, r2=0.75),
         k.box("ruin_lintel", (3.5, 1.2, 0.9), (-5.0, 17, 9.3), ruin, rot=(0, 14, 0))]
    for o in C + R:
        k.tag(o, "crag")

    # ---------------------------------------------------------------- storm clouds + the vertical silver gap
    gap_m = a5.mist_card_mat("gap_m", color=(0.92, 0.95, 1.0), alpha=0.95, strength=4.0, scale=0.05)
    gap = a5.flat_panel(k, "shaft", 26, 220, (6, 200, 70), cam, gap_m)
    gap2_m = a5.mist_card_mat("gap2_m", color=(0.85, 0.9, 0.98), alpha=0.5, strength=2.0, scale=0.08)
    gap2 = a5.flat_panel(k, "shaft2", 60, 200, (5, 180, 60), cam, gap2_m)
    for o in (gap, gap2):
        o.visible_shadow = False
        k.tag(o, "shaft")
    CL = []
    CL += a1.cloud_cards(k, (-55, 190, 70), (30, 10, 60), 30, r=(10, 22), c1=(0.012, 0.013, 0.016), c2=(0.04, 0.043, 0.048),
                         strength=1.0, seed=2, name="clouds_l", squash=0.4, power=2.2)
    CL += a1.cloud_cards(k, (60, 190, 70), (28, 10, 60), 30, r=(10, 22), c1=(0.015, 0.016, 0.02), c2=(0.055, 0.06, 0.065),
                         strength=1.0, seed=4, name="clouds_r", squash=0.4, power=2.2)
    CL += a1.cloud_cards(k, (5, 185, 150), (60, 8, 20), 16, r=(14, 26), c1=(0.01, 0.01, 0.012), c2=(0.03, 0.032, 0.035),
                         strength=1.0, seed=6, name="clouds_top", squash=0.4, power=2.2)
    for o in CL:
        k.tag(o, "clouds")

    # ---------------------------------------------------------------- ground fog layers
    fog_m = a5.mist_card_mat("fog_m", color=(0.6, 0.64, 0.7), alpha=0.3, strength=0.35, scale=0.06)
    for i, (y, w, hh, z) in enumerate(((10, 30, 2.0, 0.7), (30, 70, 5, 2.0), (70, 160, 12, 5), (120, 300, 25, 10))):
        f = a5.flat_panel(k, f"fog{i}", w, hh, (rnd.uniform(-2, 2), y, z), cam, fog_m)
        f.visible_shadow = False
        k.tag(f, "fog")

    # ---------------------------------------------------------------- lone figure + war debris
    sil = k.silhouette_mat("figure_m", (0.008, 0.008, 0.009))
    fig, _ = a5.shadow_figure(k, "ashwatthama", (2.6, 12, 0), 1.8, sil, face_to=(5, 200))
    k.tag(fig, "figure")
    staff = k.cyl("staff", 0.03, 2.3, (2.95, 11.9, 0), sil, seg=6, rot=(0, 6, 0))
    k.tag(staff, "figure")
    D = [a1.broken_wheel(k, (-0.6, 8.5, 0.6), r=1.1, face=80, tilt=(0, 8, 0), keep=0.6, m=sil, name="wheel", seed=3)]
    for i in range(7):
        x = rnd.uniform(-2.5, 6.5)
        y = rnd.uniform(7, 16)
        L = rnd.uniform(2.2, 3.2)
        s = k.cyl(f"spear{i}", 0.025, L, (x, y, -0.2), sil, seg=6, rot=(rnd.uniform(-25, 25), rnd.uniform(-25, 25), 0))
        D.append(s)
    for o in D:
        k.tag(o, "debris")

    # ---------------------------------------------------------------- birds in the shaft
    bm = k.silhouette_mat("bird_m", (0.01, 0.01, 0.012))
    b = a1.flock(k, (5, 45, 17), (4, 4, 6), 12, span=(1.4, 2.2), m=bm, seed=5, name="birds")
    k.tag(b, "birds")

    k.camera(cam, (1.5, 20, 6.5), lens=32)
    k.post(mist=(30, 220, (0.3, 0.32, 0.35), 0.3), bloom=0.35, vignette=0.35, saturation=0.15, contrast=14)
