"""CON-0109 Bridges S1E01 & EP01: Dawn counsel amidst thick battlefield smoke. Overcast ashy battle fog broken by
a piercing golden sunrise beam illuminating sage & warrior silhouettes, saffron robes, and a glowing arrow tip."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Dawn Counsel Amidst Battlefield Smoke (Sage and Warrior)"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior silhouette holding bow and glowing-tipped arrow", src="style / description", tags=["warrior"], min=0.025),
    dict(item="Sage figure in saffron-ochre robes backlit by rising sun", src="camera_plan / style", tags=["sage"], min=0.02),
    dict(item="Dense layered ash-grey battlefield smoke banks", src="lighting_plan / vfx_elements", tags=["smoke"], min=0.08),
    dict(item="Piercing golden sunrise beam / sun-rays", src="lighting / vfx_elements", tags=["sunbeam"], min=0.03),
    dict(item="Slightly low heroic angle tracking through smoke", src="camera_angle", cam=dict(lens_min=28, z_max=1.5, pitch_min=0)),
    dict(item="Ash grey battle fog contrasting sharply with radiant solar gold rim light", src="lighting_plan / palette", visual=True),
    dict(item="Exhaustion turning to spiritual renewal and sacred resolve", src="story_purpose / atmosphere", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.14, 0.14, 0.16), horizon=(0.92, 0.58, 0.2), ground=(0.06, 0.05, 0.05), strength=1.1,
                sun_dir=(0.08, 1.0, 0.09), sun_color=(1.0, 0.68, 0.25), sun_glow=3.8, glow_size=0.16)
    k.sun(azimuth=175, elevation=7, color=(1.0, 0.68, 0.25), strength=6.5, angle=2.5)

    k.ground(size=350, c1=(0.09, 0.08, 0.08), c2=(0.18, 0.15, 0.13), scale=0.4, bump=0.45)

    # Warrior (rigged Arjuna) on left at bow draw with glowing arrow tip
    h = k.hero("arjuna", (-0.75, 0.4, 0.0), face=130, pose_name="bow_full_draw", scale=1.0, tag_name="warrior")
    L, _ = A.hand_pos(h, "L")
    R, _ = A.hand_pos(h, "R")
    d = (L - R).normalized()
    yaw = math.degrees(math.atan2(-d.y, -d.x))
    bw = k.bow(tuple(L), h=1.65, m=k.mat("bow_gold", (0.75, 0.52, 0.16), rough=0.3, metal=0.8),
               rot=(0, 0, yaw), draw=max(0.1, (R - L).length - 0.1), name="gandiva")
    arr = k.arrow(tuple(R), tuple(L + d * 0.35), r=0.014,
                  m=k.mat("arr_shaft", (0.3, 0.2, 0.1), rough=0.4),
                  head_m=k.emission("arr_glow", (1.0, 0.78, 0.22), 18.0))
    for o in (h.rig, bw, arr):
        k.tag(o, "warrior")

    # Sage figure on right in saffron-orange robes, backlit silhouette facing Arjuna
    saffron = k.mat("sage_saffron", (0.82, 0.32, 0.06), rough=0.72)
    skin_d = k.mat("sage_skin", (0.28, 0.16, 0.1), rough=0.55)
    hair_d = k.mat("sage_hair", (0.04, 0.035, 0.035), rough=0.85)
    SG = [
        k.cyl("sage_robe", 0.28, 1.32, (0.78, 1.15, 0.0), saffron, seg=20, r2=0.19),
        k.sphere("sage_chest", 0.22, (0.78, 1.15, 1.38), saffron, seg=16, scale=(1.1, 0.85, 1.0)),
        k.ribbon("sage_drape", [(0.58, 1.1, 1.52), (0.82, 0.98, 1.25), (1.02, 1.12, 0.82)], [0.22, 0.26, 0.2], saffron, up=(0, 1, 0)),
        k.sphere("sage_head", 0.13, (0.78, 1.12, 1.66), skin_d, seg=16),
        k.sphere("sage_bun", 0.075, (0.82, 1.21, 1.76), hair_d, seg=12),
        k.cyl("sage_staff", 0.022, 1.85, (1.04, 0.95, 0.0), k.mat("staff_w", (0.22, 0.12, 0.06), rough=0.7), seg=10),
    ]
    sg = k.join(SG, "sage")
    k.tag(sg, "sage")

    # Battlefield wreckage silhouette in background
    k.kit("krk_chariot_wreck", (4.5, 11.0, 0), 35, 1.0, k.silhouette_mat())
    k.soldier_line(-18, 18, 18, 16, kind="krk_kaurava_soldier", m=k.silhouette_mat(), seed=9)

    # Layered ash-grey battle smoke banks
    sm1 = A.solid_clouds((-3.5, 5.5, 1.1), (3.5, 2.0, 0.8), n=8, r=(1.4, 2.4), c1=(0.24, 0.24, 0.26), c2=(0.38, 0.38, 0.4), seed=1, emit=0.45, name="smokeL")
    sm2 = A.solid_clouds((3.8, 7.0, 1.3), (3.5, 2.5, 0.9), n=8, r=(1.5, 2.6), c1=(0.26, 0.25, 0.26), c2=(0.42, 0.39, 0.36), seed=2, emit=0.45, name="smokeR")
    sm3 = A.haze_card("smoke_fg", (0.0, -1.6, 0.45), (9.0, 1.6), color=(0.42, 0.4, 0.4), alpha=0.22, rot=(85, 0, 0), strength=0.6)
    for o in (sm1, sm2, sm3):
        k.tag(o, "smoke")

    # Piercing golden sunrise beam / rays
    rays = k.light_rays((0.9, 20.0, 5.0), (-0.2, -2.0, 0.8), n=12, length=28, spread=9.0, width=(0.6, 2.4),
                        color=(1.0, 0.72, 0.26), strength=4.2, seed=109, name="sunbeam")
    for r in rays:
        k.tag(r, "sunbeam")

    # Sunrise rim & ash fill lights
    k.light("SPOT", (1.2, 6.5, 2.6), color=(1.0, 0.65, 0.22), energy=2600, size=0.4, target=(0.0, 0.8, 1.4), spot=42)
    k.light("AREA", (-1.5, -3.5, 1.8), color=(0.55, 0.58, 0.66), energy=75, size=2.5, target=(0.0, 0.8, 1.3))

    k.camera((-0.15, -4.3, 1.12), (0.0, 1.5, 1.48), lens=38)
    k.post(mist=(6, 46, (0.36, 0.34, 0.33), 0.52), bloom=0.75, contrast=12, saturation=0.98, vignette=0.28)
