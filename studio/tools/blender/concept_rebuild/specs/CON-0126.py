"""CON-0126 Virata Parva solo-standoff pacing & dust-obscured whip-pan transitions. Crisp 2D anime cel-shaded
illustration: Arjuna standing alone facing opposing Kuru maharathis & army phalanx in hot desert ochre haze,
concentric ground shockwave rings, blowing sand plumes, crimson flags, and electric cyan Gandiva energy beam."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Virata Parva Solo Standoff Against Kuru Maharathis"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna solo in foreground drawing Gandiva toward the Kuru line", src="original_shot_description", tags=["arjuna"], min=0.03, where="left"),
    dict(item="Electric cyan energy beam and arrow burst from Gandiva", src="style vfx_elements", tags=["beam"], min=0.008),
    dict(item="Opposing Kuru maharathi chariots, army phalanx, and crimson flags", src="original_shot_description / required_assets", tags=["kuru_army"], min=0.04, where="right"),
    dict(item="Expanding concentric ground shockwave rings", src="style vfx_elements", tags=["shockwave"], min=0.006),
    dict(item="Blowing desert ochre dust plumes across the battlefield", src="lighting_plan / vfx_elements", tags=["dust"], min=0.03),
    dict(item="Dynamic low-angle solo-vs-army standoff framing", src="camera_angle", cam=dict(lens_max=36, z_max=1.5, pitch_min=0)),
    dict(item="High-noon sunlit desert ochre vs bright sky blue, crimson flags, and cyan energy burst", src="lighting / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.05)
    k.world_sky(zenith=(0.24, 0.54, 0.85), horizon=(0.94, 0.78, 0.48), ground=(0.45, 0.34, 0.16), strength=1.15,
                sun_dir=(0.15, 0.9, 0.45), sun_color=(1.0, 0.92, 0.72), sun_glow=2.0, glow_size=0.16)
    k.sun(azimuth=155, elevation=42, color=(1.0, 0.9, 0.68), strength=5.0, angle=2.0)

    k.ground(size=350, c1=(0.48, 0.34, 0.16), c2=(0.66, 0.5, 0.24), scale=0.45, rough=0.88, bump=0.4)

    # Arjuna solo in foreground-left aiming across at Kuru maharathis
    h = k.hero("arjuna", (-1.8, -0.5, 0.0), face=58, pose_name="bow_full_draw", scale=1.0, tag_name="arjuna")
    L, _ = A.hand_pos(h, "L")
    R, _ = A.hand_pos(h, "R")
    d = (L - R).normalized()
    yaw = math.degrees(math.atan2(-d.y, -d.x))
    gold = k.mat("gandiva_gold", (0.95, 0.72, 0.18), rough=0.25, metal=0.9)
    bw = k.bow(tuple(L), h=1.7, m=gold, rot=(0, 0, yaw), draw=max(0.1, (R - L).length - 0.1), name="gandiva")
    k.tag(bw, "arjuna")

    # Electric cyan energy beam shooting diagonally from Gandiva toward Kuru chariot
    cyan_em = k.emission("cyan_beam", (0.15, 0.95, 1.0), 18.0)
    white_em = k.emission("cyan_core", (0.85, 1.0, 1.0), 28.0)
    arr = k.arrow(tuple(R), tuple(L + d * 0.45), r=0.016, m=cyan_em, head_m=white_em, name="cyan_arr")
    b1 = k.ribbon("beam_outer", [tuple(L + d * 0.2), tuple(L + d * 3.5), tuple(L + d * 8.5)], [0.06, 0.28, 0.04], cyan_em, up=(0, 1, 0))
    b2 = k.ribbon("beam_inner", [tuple(L + d * 0.25), tuple(L + d * 3.5), tuple(L + d * 8.0)], [0.025, 0.12, 0.015], white_em, up=(0, 1, 0))
    b1.visible_shadow = b2.visible_shadow = False
    for o in (arr, b1, b2):
        k.tag(o, "beam")

    # Opposing Kuru maharathi chariots, army line, and crimson war banners
    crim = k.mat("kuru_crimson", (0.72, 0.06, 0.06), rough=0.65)
    bronze = k.mat("kuru_bronze", (0.45, 0.3, 0.14), rough=0.45, metal=0.6)
    KA = [
        k.kit("krk_rank_chariot_red", (3.6, 7.2, 0.0), face=198, scale=1.05),
        k.kit("krk_rank_chariot", (0.5, 10.5, 0.0), face=182, scale=1.0),
        k.kit("krk_rank_chariot_red", (7.2, 10.0, 0.0), face=205, scale=1.0),
    ]
    KA += k.soldier_line(-3, 12, 12.5, 18, kind="krk_kaurava_soldier", m=bronze, seed=126)
    for bx, by in [(2.2, 7.0), (5.5, 8.2), (8.4, 9.5)]:
        KA.append(k.cyl(f"k_pole_{bx}", 0.04, 4.2, (bx, by, 0), bronze, seg=8))
        KA.append(k.ribbon(f"k_flag_{bx}", [(bx, by, 4.1), (bx + 0.35, by, 3.0), (bx + 0.1, by, 2.0)], [0.45, 0.4, 0.12], crim, up=(0, 1, 0)))
    for o in KA:
        k.tag(o, "kuru_army")

    # Expanding concentric ground shockwave rings around Arjuna's stance
    for o in k.shock_rings((-1.8, -0.5, 0.08), [1.6, 2.8, 4.2], color=(0.25, 0.92, 1.0), strength=12, thick=0.05, name="shock"):
        k.tag(o, "shockwave")

    # Blowing desert ochre dust plumes
    dc = A.solid_clouds((1.8, 5.5, 0.7), (5.5, 2.8, 0.5), n=10, r=(1.1, 2.2), c1=(0.68, 0.52, 0.24),
                        c2=(0.88, 0.72, 0.38), seed=4, emit=0.5, name="desert_dust")
    k.tag(dc, "dust")

    k.light("POINT", tuple(L + d * 0.4), color=(0.2, 0.95, 1.0), energy=220, size=0.25)
    k.light("AREA", (-1.5, -3.5, 2.2), color=(1.0, 0.88, 0.62), energy=150, size=2.5, target=(-1.5, -0.4, 1.3))

    k.camera((-0.4, -5.2, 1.1), (0.8, 5.0, 1.6), lens=30)
    k.post(mist=(16, 100, (0.86, 0.72, 0.45), 0.32), bloom=0.7, posterize=9, ink=0.9, contrast=10, saturation=1.1, vignette=0.2)
