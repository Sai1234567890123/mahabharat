"""CON-0151 Indra / Swarga / Khandava-Dahan confrontation staging (Arjuna & Krishna vs Indra on Airavata).
Photorealistic mythological cinema: Lord Indra in hammered gold armor & Vajra atop colossal four-tusked pale-ivory
elephant Airavata amidst dense storm clouds, jagged vertical lightning bolts, and golden crown halo."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Lord Indra Riding Four-Tusked Airavata in Storm Clouds"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lord Indra in golden armor wielding glowing Vajra atop Airavata", src="original_shot_description / style", tags=["indra"], min=0.02),
    dict(item="Colossal four-tusked pale-ivory Airavata elephant with gold saddle cloth", src="original_shot_description / style", tags=["airavata"], min=0.12),
    dict(item="Jagged vertical lightning bolts behind storm cloud banks", src="lighting_plan / vfx_elements", tags=["lightning"], min=0.008),
    dict(item="Dense cumulonimbus thunderhead clouds around the mount", src="style / atmosphere", tags=["clouds"], min=0.10),
    dict(item="Radiant golden halo around Indra's crown and Vajra", src="style lighting / vfx_elements", tags=["halo"], min=0.012),
    dict(item="Strong heroic low-angle looking upward at Indra and Airavata", src="camera_plan / camera_angle", cam=dict(lens_max=34, z_max=1.3, pitch_min=8)),
    dict(item="Dark storm-charcoal sky lit by electric lightning vs warm ivory Airavata and burnished gold", src="style lighting / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.04, 0.05, 0.08), horizon=(0.24, 0.25, 0.28), ground=(0.05, 0.05, 0.06), strength=0.95,
                sun_dir=(0.25, 0.85, 0.3), sun_color=(1.0, 0.82, 0.48), sun_glow=1.6, glow_size=0.2)
    k.sun(azimuth=-135, elevation=28, color=(1.0, 0.85, 0.56), strength=4.2, angle=4.0)

    k.ground(size=350, c1=(0.06, 0.06, 0.08), c2=(0.14, 0.14, 0.16), scale=0.45, rough=0.88, bump=0.45)

    # Colossal four-tusked pale-ivory Airavata elephant
    ivory_skin = k.mat("airavata_skin", (0.92, 0.86, 0.84), rough=0.58, spec=0.35)
    tusk_m = k.mat("airavata_tusk", (0.98, 0.96, 0.9), rough=0.25, spec=0.7)
    gold = k.mat("indra_gold", (0.96, 0.72, 0.18), rough=0.24, metal=0.92)
    el = k.kit("krk_war_elephant", (0.0, 2.2, 0.0), face=18, scale=1.45, m=ivory_skin)
    # Extra sculpted ivory tusks (4-tusked Airavata) & hammered gold saddle blanket
    AV = [
        el,
        k.box("saddle_gold", (1.6, 2.2, 0.45), (-0.15, 2.35, 3.1), gold, rot=(0, 0, 18)),
        k.cyl("tusk_exL", 0.075, 1.35, (-0.85, 0.2, 1.65), tusk_m, seg=12, r2=0.012, rot=(68, 0, 32)),
        k.cyl("tusk_exR", 0.075, 1.35, (0.05, -0.08, 1.65), tusk_m, seg=12, r2=0.012, rot=(68, 0, 4)),
    ]
    for o in AV:
        k.tag(o, "airavata")

    # Lord Indra in golden armor riding Airavata, wielding glowing Vajra
    h = k.hero("karna", (-0.15, 2.25, 3.25), face=18, pose_name="arms_raised", scale=1.05, silhouette=gold, tag_name="indra")
    hp, _ = A.hand_pos(h, "R")
    vajra_em = k.emission("vajra_glow", (1.0, 0.86, 0.32), 20.0)
    vj = k.cyl("vajra_shaft", 0.03, 0.85, tuple(hp), gold, seg=10, rot=(15, -20, 0))
    vj_tip1 = k.sphere("vajra_t1", 0.09, (hp.x - 0.12, hp.y - 0.05, hp.z + 0.45), vajra_em, seg=10, scale=(0.6, 0.6, 1.6))
    for o in (vj, vj_tip1):
        k.tag(o, "indra")

    # Radiant golden halo behind Indra's crown
    cam = (-1.6, -6.2, 0.9)
    hl = k.halo((-0.15, 2.65, 4.95), 1.15, color=(1.0, 0.78, 0.22), strength=12, face_to=cam, rings=2, rays=14, name="indra_halo")
    hl.visible_shadow = False
    k.tag(hl, "halo")

    # Dense cumulonimbus thunderhead clouds & jagged lightning bolts
    cl1 = A.solid_clouds((0.0, 14.0, 6.5), (14.0, 3.5, 2.4), n=14, r=(2.4, 4.6), c1=(0.1, 0.11, 0.14),
                         c2=(0.26, 0.28, 0.32), seed=151, emit=0.45, name="thunderheads")
    cl2 = A.solid_clouds((0.0, 2.5, 0.45), (5.5, 2.5, 0.5), n=8, r=(1.2, 2.4), c1=(0.18, 0.2, 0.25),
                         c2=(0.35, 0.38, 0.44), seed=2, emit=0.45, name="ground_clouds")
    for o in (cl1, cl2):
        k.tag(o, "clouds")

    bolt_em = k.emission("indra_bolt", (0.92, 0.97, 1.0), 34.0)
    LT = [
        k.ribbon("ibolt1", [(-5.5, 13.0, 10.5), (-4.6, 13.0, 7.6), (-5.3, 13.0, 4.8), (-4.5, 13.0, 1.5)], [0.18, 0.12, 0.08, 0.02], bolt_em, up=(0, 1, 0)),
        k.ribbon("ibolt2", [(5.2, 14.5, 11.0), (4.4, 14.5, 8.0), (5.0, 14.5, 5.2), (4.2, 14.5, 1.8)], [0.16, 0.11, 0.07, 0.02], bolt_em, up=(0, 1, 0)),
    ]
    for o in LT:
        o.visible_shadow = False
        k.tag(o, "lightning")

    k.light("POINT", (0.0, 11.0, 8.0), color=(0.75, 0.9, 1.0), energy=8000, size=1.5)
    k.light("POINT", (-0.15, 2.0, 4.8), color=(1.0, 0.78, 0.28), energy=380, size=0.4)
    k.light("AREA", (-2.5, -4.5, 2.2), color=(0.75, 0.82, 0.95), energy=220, size=3.5, target=(0, 2.2, 2.2))

    k.camera(cam, (0.0, 2.0, 2.75), lens=28)
    k.post(mist=(14, 95, (0.2, 0.22, 0.26), 0.4), bloom=0.72, contrast=10, saturation=1.05, vignette=0.25)
