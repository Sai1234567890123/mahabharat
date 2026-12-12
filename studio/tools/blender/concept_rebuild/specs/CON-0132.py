"""CON-0132 Story beat reference for Day 17 Karna vs Arjuna bow-duel (cutting Gandiva's string 11 times).
Hybrid live-action/comic-panel medium-close-up portrait of Karna with fiery red-orange 2D flame aura, golden Surya
solar halo ring, drawn golden bow, and his chariot silhouetted behind."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Day 17 Bow Duel Karna Portrait with Fiery Flame Aura"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna in intense medium-close-up duel portrait", src="original_shot_description", tags=["karna"], min=0.06),
    dict(item="Drawn golden bow and arrow poised in duel stance", src="required_assets / style", tags=["bow"], min=0.008),
    dict(item="Fiery red-orange 2D painted flame aura behind Karna", src="original_shot_description / style", tags=["aura"], min=0.03),
    dict(item="Golden solar halo ring framing Karna", src="style vfx_elements", tags=["halo"], min=0.015),
    dict(item="Royal war chariot silhouetted behind", src="old_frame / story_purpose", tags=["chariot"], min=0.03),
    dict(item="Eye-level tight duel portrait framing", src="camera_plan", cam=dict(lens_min=38, z_min=1.1, z_max=1.7)),
    dict(item="High-contrast warm key light with saturated crimson, flame orange, saffron gold, and dark inks", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.05)
    k.world_sky(zenith=(0.12, 0.03, 0.02), horizon=(0.75, 0.24, 0.06), ground=(0.08, 0.03, 0.02), strength=1.0,
                sun_dir=(-0.2, 1.0, 0.15), sun_color=(1.0, 0.55, 0.15), sun_glow=2.4, glow_size=0.18)
    k.sun(azimuth=-135, elevation=24, color=(1.0, 0.72, 0.35), strength=4.2, angle=3.0)

    k.ground(size=250, c1=(0.12, 0.05, 0.03), c2=(0.24, 0.09, 0.04), scale=0.45, bump=0.35)

    # Karna drawing golden Vijaya bow in intense MCU
    h = k.hero("karna", (0.0, 0.0, 0.0), face=-20, pose_name="bow_full_draw", scale=1.0, tag_name="karna")
    L, _ = A.hand_pos(h, "L")
    R, _ = A.hand_pos(h, "R")
    d = (L - R).normalized()
    yaw = math.degrees(math.atan2(-d.y, -d.x))
    gold = k.mat("duel_gold", (0.98, 0.74, 0.18), rough=0.22, metal=0.9)
    tip_em = k.emission("tip_fire", (1.0, 0.85, 0.28), 18.0)
    bw = k.bow(tuple(L), h=1.65, m=gold, rot=(0, 0, yaw), draw=max(0.1, (R - L).length - 0.1), name="vijaya")
    arr = k.arrow(tuple(R), tuple(L + d * 0.4), r=0.015, m=gold, head_m=tip_em, name="duel_arrow")
    for o in (bw, arr):
        k.tag(o, "bow")

    # Chariot silhouetted behind left
    ch = k.kit("krk_rank_chariot", (-2.1, 4.4, 0.0), face=25, scale=1.0, m=k.silhouette_mat((0.12, 0.05, 0.03)))
    k.tag(ch, "chariot")

    # Golden solar halo ring + fiery red-orange 2D flame aura behind Karna
    cam = (-0.42, -2.5, 1.38)
    hl = k.halo((0.0, 0.55, 1.48), 0.72, color=(1.0, 0.75, 0.18), strength=10, face_to=cam, rings=2, rays=12, name="duel_halo")
    k.tag(hl, "halo")

    AU = []
    for i, (dx, h_fl, w) in enumerate([(-0.45, 1.5, 0.32), (-0.18, 1.8, 0.38), (0.18, 1.8, 0.36), (0.48, 1.45, 0.3)]):
        AU += A.flame_ribbon([(dx * 0.7, 0.38, 0.65), (dx * 0.95, 0.42, 0.65 + h_fl * 0.45),
                              (dx * 1.15, 0.44, 0.65 + h_fl * 0.8), (dx * 1.05, 0.45, 0.65 + h_fl)],
                             w, name=f"aura{i}", up=(0, 1, 0))
    for o in AU:
        k.tag(o, "aura")

    k.light("AREA", (1.2, -2.2, 1.8), color=(1.0, 0.8, 0.48), energy=150, size=1.6, target=(0, 0, 1.4))
    k.light("POINT", (0.0, 0.6, 1.45), color=(1.0, 0.38, 0.06), energy=260, size=0.3)

    k.camera(cam, (0.0, 0.0, 1.45), lens=46)
    k.post(mist=(10, 65, (0.45, 0.14, 0.04), 0.38), bloom=0.75, posterize=8, ink=0.85, contrast=12, saturation=1.18, vignette=0.25)
