"""CON-0048 2-Frame Graphic Outline Impact Cut: brief black-void smash cut tracing the creature/hero silhouette in
glowing vermilion & white jagged contours on peak roar/strike. 2D Anime / Cel-Shaded Sakuga."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "2-Frame Graphic Outline Impact Cut"
CHECKLIST = [
    dict(item="Giant winged creature silhouette on pitch-black void", src="description / assets", tags=["creature"], min=0.06, where="center"),
    dict(item="Glowing vermilion & white jagged graphic outline contours", src="description / lighting", tags=["outlines"], min=0.025),
    dict(item="Jagged starburst impact spikes radiating around silhouette", src="vfx / animation", tags=["impact"], min=0.02),
    dict(item="Snap smash-cut wide-medium camera", src="camera", cam=dict(lens_max=34)),
    dict(item="Compositor outline emission on black void with visceral graphic punch", src="lighting / style", visual=True),
]
TARGET_CELL = (6, 0)
VISUAL = {
    4: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.004, 0.006), horizon=(0.015, 0.008, 0.010), ground=(0.003, 0.003, 0.004), strength=0.4)
    k.ground(c1=(0.008, 0.008, 0.010), c2=(0.012, 0.010, 0.012), scale=0.5)

    # Pitch-black creature silhouette (Garuda with wings spread wide)
    sil_m = k.silhouette_mat("impact_black", (0.008, 0.008, 0.010))
    garuda = a1.garuda_figure(k, (0.0, 3.0, 4.2), sil_m, sil_m, gold_m=sil_m, face=0.0, flap=26.0, bank=(-10, 0, 0), name="impact_garuda")
    k.tag(garuda, "creature")

    # Glowing vermilion & stark white jagged graphic contours tracing wings, torso, and talons
    verm_em = k.emission("outline_vermilion", (1.0, 0.16, 0.05), 22.0)
    white_em = k.emission("outline_white", (1.0, 0.96, 0.94), 24.0)
    contours = []
    rnd = random.Random(48)
    for sx in (-1, 1):
        # Upper wing leading & feather contours
        pts_u = [(sx * (0.4 + t * 4.8), 2.9 - t * 0.2, 4.5 + t * 2.2 + 0.12 * math.sin(t * 18)) for t in [i / 14.0 for i in range(15)]]
        contours.append(k.ribbon(f"wing_verm{sx}", pts_u, [0.065] * len(pts_u), verm_em, up=(0, -1, 0)))
        pts_w = [(sx * (0.4 + t * 4.6), 2.85 - t * 0.2, 4.35 + t * 2.0 + 0.10 * math.cos(t * 16)) for t in [i / 12.0 for i in range(13)]]
        contours.append(k.ribbon(f"wing_white{sx}", pts_w, [0.04] * len(pts_w), white_em, up=(0, -1, 0)))
        # Wingtip jagged feather rays
        for f in range(5):
            fx = sx * (3.2 + f * 0.42)
            fz = 5.4 + f * 0.35
            contours.append(k.ribbon(f"f_ray{sx}_{f}", [(fx, 2.9, fz), (fx + sx * 1.1, 3.2, fz - 0.55)], [0.05, 0.005],
                                     verm_em if f % 2 == 0 else white_em, up=(0, -1, 0)))
    # Central crest & talon graphic arcs
    contours.append(k.smear((0.0, 2.6, 4.2), 1.35, -35, 215, width=0.09, color=(1.0, 0.18, 0.06), strength=18.0, plane_rot=(90, 0, 0), name="crest_arc"))
    for o in contours:
        o.visible_shadow = False
        k.tag(o, "outlines")

    # Jagged impact starburst behind silhouette
    sb = a1.starburst(k, (0.0, 4.2, 4.2), r_outer=6.5, r_inner=2.2, n_spikes=20, m=verm_em, seed=48, face_to=(0, -7.2, 2.5), name="cut_starburst")
    k.tag(sb, "impact")

    k.light("AREA", (0.0, 5.5, 4.5), color=(1.0, 0.22, 0.08), energy=1200, size=3.0, target=(0.0, 3.0, 4.2))
    k.camera((0.0, -7.2, 2.5), (0.0, 3.0, 4.2), lens=28, roll=-5)
    k.post(bloom=0.95, bloom_threshold=0.80, posterize=8, ink=1.0, ink_color=(1.0, 0.20, 0.06), vignette=0.35, contrast=18)
