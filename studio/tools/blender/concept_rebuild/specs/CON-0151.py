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
    6: 'pass: near-black indigo storm sky with branching white-cyan bolts and cloud flashes, ivory-pink Airavata lit warm against it, burnished gold Indra raising the glowing Vajra inside thin gold halo rings and spokes; the howdah reads as a plain white box and the caparison as flat gold-and-crimson panels',
}

# a3 redo (14 Dec): face-on halo disc replaced by thin gold rings + spokes (_agent4.ring_halo); gold slab saddle
# replaced by hanging gold-and-crimson caparison panels; sideways extra tusks replaced by short curved forward pair;
# darker indigo storm sky, branching bolts (_agent2.bolt) with cloud-interior flashes; warm key so Airavata reads
# ivory-pink instead of cool grey.


def build(k):
    import _agent2 as A
    import _agent4 as a4
    import bpy
    from mathutils import Vector

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.015, 0.018, 0.04), horizon=(0.08, 0.085, 0.12), ground=(0.03, 0.03, 0.04), strength=0.9)
    k.sun(azimuth=-135, elevation=28, color=(1.0, 0.80, 0.52), strength=2.2, angle=4.0)

    k.ground(size=350, c1=(0.04, 0.04, 0.05), c2=(0.10, 0.10, 0.12), scale=0.45, rough=0.88, bump=0.45)

    # Airavata: kit war elephant at true scale, re-skinned ivory-pink (kit(m=) re-skins the howdah too)
    ivory_skin = k.mat_noise("airavata_skin", (0.78, 0.62, 0.56), (0.92, 0.80, 0.72), scale=6.0, rough=0.6, bump=0.3)
    tusk_m = k.mat("airavata_tusk", (0.95, 0.92, 0.84), rough=0.3, spec=0.6)
    gold = k.mat("indra_gold", (0.9, 0.66, 0.2), rough=0.4, metal=0.9)
    crimson = k.mat("caparison_red", (0.35, 0.02, 0.03), rough=0.7)
    F = 18.0
    el_loc = Vector((0.0, 2.2, 0.0))
    rz = lambda x, y, z: el_loc + Vector((x * math.cos(math.radians(F)) - y * math.sin(math.radians(F)),
                                          x * math.sin(math.radians(F)) + y * math.cos(math.radians(F)), z))
    el = k.kit("krk_war_elephant", tuple(el_loc), face=F, scale=1.0, m=ivory_skin)
    AV = [el]
    # gold caparison hanging on both flanks with a crimson border
    for sx in (-1, 1):
        AV.append(k.box(f"caparison{sx}", (0.05, 1.9, 1.0), tuple(rz(sx * 1.1, 0.8, 2.45)), gold, rot=(0, sx * 6, F)))
        AV.append(k.box(f"caparison_hem{sx}", (0.06, 1.95, 0.18), tuple(rz(sx * 1.15, 0.8, 1.88)), crimson, rot=(0, sx * 6, F)))
    # second, shorter tusk pair (four-tusked Airavata) curving forward beside the main tusks
    for sx in (-1, 1):
        t = a4.tusk(k, tuple(rz(sx * 0.38, -2.35, 1.55)), 0.9, tusk_m, curl=0.45, side=sx, r=0.07, name=f"tusk_ex{sx}")
        t.data.transform(__import__("mathutils").Matrix.Translation(-Vector(rz(sx * 0.38, -2.35, 1.55))))
        t.location = rz(sx * 0.38, -2.35, 1.55)
        t.rotation_euler = (math.radians(100), 0, math.radians(F))  # +Z tusk -> forward, slightly down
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

    # golden halo behind Indra's crown: thin rings and spokes, not a disc
    cam = (-1.3, -4.3, 0.9)
    for o in a4.ring_halo(k, (head.x, head.y + 0.35, head.z + 0.1), cam, radii=((0.6, 0.026), (0.76, 0.014), (0.92, 0.03)),
                          color=(1.0, 0.78, 0.3), strength=2.5, rays=16, ray_r=0.98, ray_len=(0.5, 0.3), ray_w=0.028,
                          name="indra_halo"):
        o.visible_shadow = False
        k.tag(o, "halo")

    # dense thunderheads behind, low cloud banks around the feet
    cl1 = A.solid_clouds((0.0, 14.0, 6.5), (14.0, 3.5, 2.6), n=16, r=(2.4, 4.8), c1=(0.05, 0.055, 0.08),
                         c2=(0.17, 0.18, 0.24), seed=151, emit=0.25, name="thunderheads")
    cl2 = A.solid_clouds((0.0, 4.5, 0.35), (7.0, 2.5, 0.3), n=8, r=(1.0, 1.9), c1=(0.10, 0.11, 0.14),
                         c2=(0.22, 0.24, 0.30), seed=2, emit=0.2, name="ground_clouds")
    for o in (cl1, cl2):
        k.tag(o, "clouds")

    # branching bolts in front of the thunderheads, and flashes inside the clouds
    LT = [A.bolt((-6.6, 9.5, 11.5), (-5.6, 9.5, 0.5), n=16, amp=0.55, width=0.24, color=(0.85, 0.95, 1.0), strength=12, seed=1511,
                 name="ibolt1", branches=3),
          A.bolt((6.2, 10.0, 12.0), (4.8, 10.0, 1.0), n=16, amp=0.6, width=0.22, color=(0.85, 0.95, 1.0), strength=12, seed=1512,
                 name="ibolt2", branches=4),
          A.bolt((-1.5, 12.0, 13.0), (-3.0, 11.5, 7.5), n=10, amp=0.4, width=0.14, color=(0.85, 0.95, 1.0), strength=8, seed=1513,
                 name="ibolt3", branches=2)]
    for o in LT:
        k.tag(o, "lightning")
    for p, e in (((-5.5, 13.0, 8.0), 4000), ((5.0, 13.0, 9.0), 3500), ((0.0, 15.0, 10.0), 2500)):
        L = k.light("POINT", p, color=(0.7, 0.85, 1.0), energy=e, size=2.0)
        L.visible_camera = False

    gl = k.light("POINT", (head.x, head.y - 0.6, head.z + 0.3), color=(1.0, 0.78, 0.28), energy=60, size=0.4)
    key = k.light("AREA", (-4.0, -3.5, 4.5), color=(1.0, 0.82, 0.62), energy=700, size=3.0, target=(0, 1.0, 2.6))
    for L in (gl, key):
        L.visible_camera = False

    k.camera(cam, (0.35, 1.5, 3.45), lens=28)
    k.post(mist=(16, 95, (0.06, 0.07, 0.10), 0.4), bloom=0.5, contrast=12, saturation=1.05, vignette=0.3)
