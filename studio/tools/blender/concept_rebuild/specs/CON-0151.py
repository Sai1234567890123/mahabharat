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
    6: "partial: charcoal storm sky, white bolts and a gold Indra with halo read well; Airavata renders cool grey-white rather than ivory-pink and the gold saddle cloth is a plain slab; one extra tusk pair juts sideways",
}


def build(k):
    import _agent2 as A
    import bpy
    from mathutils import Vector

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.04, 0.06), horizon=(0.16, 0.17, 0.19), ground=(0.05, 0.05, 0.06), strength=0.9,
                sun_dir=(0.25, 0.85, 0.3), sun_color=(1.0, 0.82, 0.48), sun_glow=0.8, glow_size=0.02)
    k.sun(azimuth=-135, elevation=28, color=(1.0, 0.85, 0.56), strength=1.6, angle=4.0)

    k.ground(size=350, c1=(0.06, 0.06, 0.08), c2=(0.14, 0.14, 0.16), scale=0.45, rough=0.88, bump=0.45)

    # Airavata: kit war elephant at true scale (6.9 m to the canopy top; head toward local -Y, back ~3.0 m,
    # howdah floor ~3.2 m). Re-skinned ivory-pink (kit(m=) re-skins the howdah too).
    ivory_skin = k.mat("airavata_skin", (0.82, 0.70, 0.66), rough=0.6, spec=0.35)
    tusk_m = k.mat("airavata_tusk", (0.95, 0.92, 0.85), rough=0.3, spec=0.6)
    gold = k.mat("indra_gold", (0.9, 0.66, 0.2), rough=0.45, metal=0.9)
    F = 18.0
    el_loc = Vector((0.0, 2.2, 0.0))
    rz = lambda x, y, z: el_loc + Vector((x * math.cos(math.radians(F)) - y * math.sin(math.radians(F)),
                                          x * math.sin(math.radians(F)) + y * math.cos(math.radians(F)), z))
    el = k.kit("krk_war_elephant", tuple(el_loc), face=F, scale=1.0, m=ivory_skin)
    AV = [el, k.box("saddle_gold", (2.12, 1.7, 1.0), tuple(rz(0, 0.8, 2.55)), gold, rot=(0, 0, F))]
    # second pair of tusks (four-tusked Airavata), pointing forward and down from beside the trunk root
    for sx in (-0.42, 0.42):
        t = k.cyl(f"tusk_ex{sx}", 0.07, 1.1, tuple(rz(sx, -2.45, 1.75)), tusk_m, seg=12, r2=0.012, rot=(105, 0, F + sx * 30))
        AV.append(t)
    for o in AV:
        k.tag(o, "airavata")

    # Lord Indra standing on Airavata's neck in front of the howdah, Vajra raised
    h = k.hero("karna", tuple(rz(0, -1.1, 3.02)), face=F, pose_name="arms_raised", scale=1.12, silhouette=gold, tag_name="indra")
    hp, _ = A.hand_pos(h, "R")
    vajra_em = k.emission("vajra_glow", (1.0, 0.86, 0.32), 4.0)
    vj = k.cyl("vajra_shaft", 0.035, 0.85, tuple(hp), gold, seg=10, rot=(15, -20, 0))
    vj_tip1 = k.sphere("vajra_t1", 0.11, (hp.x - 0.12, hp.y - 0.05, hp.z + 0.5), vajra_em, seg=10, scale=(0.6, 0.6, 1.6))
    for o in (vj, vj_tip1):
        k.tag(o, "indra")
    bpy.context.view_layer.update()
    head = (h.rig.matrix_world @ h.pb["head"].matrix).translation

    # golden halo behind Indra's crown (low strength: a strong face-on halo renders as a solid disc)
    cam = (-1.3, -4.3, 0.9)
    hl = k.halo((head.x, head.y + 0.35, head.z + 0.1), 0.85, color=(1.0, 0.78, 0.22), strength=2.2, face_to=cam, rings=2, rays=14,
                name="indra_halo")
    hl.visible_shadow = False
    k.tag(hl, "halo")

    # Dense cumulonimbus thunderheads behind, low cloud banks around the feet
    cl1 = A.solid_clouds((0.0, 14.0, 6.5), (14.0, 3.5, 2.4), n=14, r=(2.4, 4.6), c1=(0.1, 0.11, 0.14),
                         c2=(0.26, 0.28, 0.32), seed=151, emit=0.35, name="thunderheads")
    cl2 = A.solid_clouds((0.0, 3.5, 0.35), (6.0, 2.5, 0.3), n=7, r=(1.0, 1.9), c1=(0.16, 0.17, 0.21),
                         c2=(0.3, 0.32, 0.38), seed=2, emit=0.3, name="ground_clouds")
    for o in (cl1, cl2):
        k.tag(o, "clouds")

    # jagged bolts in front of the thunderheads (they hid the old ones at y 13-14.5)
    bolt_em = k.emission("indra_bolt", (0.92, 0.97, 1.0), 12.0)
    LT = [
        k.ribbon("ibolt1", [(-6.8, 9.0, 10.5), (-5.9, 9.0, 7.8), (-6.6, 9.0, 5.2), (-5.7, 9.0, 2.6), (-6.2, 9.0, 0.8)], [0.32, 0.26, 0.2, 0.12, 0.03], bolt_em, up=(0, 1, 0)),
        k.ribbon("ibolt1b", [(-6.6, 9.0, 5.2), (-7.6, 9.0, 3.9), (-7.9, 9.0, 2.4)], [0.16, 0.1, 0.02], bolt_em, up=(0, 1, 0)),
        k.ribbon("ibolt2", [(6.0, 9.5, 11.0), (5.2, 9.5, 8.2), (5.9, 9.5, 5.5), (5.0, 9.5, 2.8), (5.4, 9.5, 1.0)], [0.3, 0.24, 0.18, 0.1, 0.03], bolt_em, up=(0, 1, 0)),
    ]
    for o in LT:
        o.visible_shadow = False
        k.tag(o, "lightning")

    k.light("POINT", (0.0, 10.0, 8.0), color=(0.75, 0.9, 1.0), energy=5000, size=1.5)
    k.light("POINT", (head.x, head.y - 0.6, head.z + 0.3), color=(1.0, 0.78, 0.28), energy=60, size=0.4)
    k.light("AREA", (-3.0, -4.5, 2.5), color=(0.75, 0.82, 0.95), energy=260, size=3.5, target=(0, 2.2, 3.0))

    k.camera(cam, (0.35, 1.5, 3.45), lens=28)
    k.post(mist=(14, 95, (0.2, 0.22, 0.26), 0.4), bloom=0.6, contrast=10, saturation=1.05, vignette=0.25)
