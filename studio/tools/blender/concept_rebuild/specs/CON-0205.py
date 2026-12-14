"""CON-0205 Mixed-media dark fantasy: painterly swooping dragon over smoky peaks and braced warrior under crimson sky."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Painterly Swooping Dragon & Blood-Crimson Sky"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Swooping winged dragon plunging from upper-left sky", src="description / style", tags=["dragon"], min=0.05, where="upper_half"),
    dict(item="Warrior braced on foreground crag facing the swooping dragon", src="style (shot_scale)", tags=["warrior"], min=0.03),
    dict(item="Jagged charcoal mountain peaks across blood-crimson horizon", src="style (palette/atmosphere)", tags=["peaks"], min=0.14),
    dict(item="Drifting battle smoke and winged swarm silhouettes", src="style (vfx_elements)", tags=["smoke"], min=0.02),
    dict(item="Dynamic low-angle upward fantasy swoop framing", src="camera", cam=dict(lens_max=34, z_max=1.2, pitch_min=8)),
    dict(item="Moody chiaroscuro with pale teal sky break and blood-crimson battle rim light", src="lighting", visual=True),
    dict(item="Tactile mixed-media dark-fantasy painterly look", src="style / palette", visual=True),
]
VISUAL = {
    5: "pass: pale slate-teal sky high up falling to a blood-crimson horizon, crimson rim light on the jagged charcoal peaks, the dragon and the warrior, deep shadow masses below; the teal break is a soft gradient, not a torn cloud gap",
    6: "partial: kuwahara-painted noise textures, ink edges and a primitive-built winged dragon with spread membrane wings give a painterly dark-fantasy read; no hand-made miniature or frame-by-frame 2D texture, and the far swarm reads as small grey squiggles",
}


def _swoop_dragon(k, loc, body_m, wing_m):
    parts = [
        k.sphere("dr_body", 0.55, (0, 0, 0), body_m, seg=14, scale=(0.8, 1.9, 0.7)),
        k.cyl("dr_neck", 0.25, 1.35, (0, -0.85, 0.1), body_m, seg=12, r2=0.18, rot=(-72, 0, 0)),
        k.sphere("dr_head", 0.28, (0, -2.15, -0.32), body_m, seg=14, scale=(0.75, 1.4, 0.7)),
        k.cyl("dr_tail", 0.22, 2.2, (0, 0.95, 0.15), body_m, seg=10, r2=0.04, rot=(78, 0, 0)),
    ]
    for side in (-1, 1):
        pts = [(side * 0.35, -0.2, 0.15), (side * 1.85, 0.1, 0.95), (side * 3.4, 0.55, 0.55), (side * 4.4, 1.1, -0.2)]
        parts.append(k.ribbon(f"dr_wing_{side}", pts, [0.8, 1.35, 0.95, 0.22], wing_m, up=(0, -1, 0)))
    d = k.join(parts, "dragon")
    d.location = loc
    d.rotation_euler = (math.radians(24), math.radians(18), math.radians(-32))
    return d


def build(k):
    import bpy
    import _agent1 as a1
    import _agent2 as A
    import _agent3
    import _agent4 as a4
    rnd = random.Random(205)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    # pale slate-teal break high in the sky over a blood-crimson horizon
    k.world_sky(zenith=(0.14, 0.40, 0.42), horizon=(0.62, 0.12, 0.08), ground=(0.03, 0.03, 0.04), strength=1.0)

    # dark crag ground, foreground crag for the warrior, jagged charcoal peaks (displaced dense spheres)
    k.ground(size=220, c1=(0.04, 0.035, 0.04), c2=(0.10, 0.07, 0.06), scale=1.5, rough=0.92, bump=0.5)
    pk_m = k.mat_noise("smoky_peaks", (0.03, 0.03, 0.04), (0.12, 0.08, 0.08), scale=0.5, rough=0.9, bump=0.8)
    PK = []
    for j, (x, y, sx, sz) in enumerate(((-30, 48, 5, 24), (-22, 56, 3.5, 30), (-12, 58, 5, 34), (-3, 54, 3, 24), (6, 52, 4.5, 28), (16, 60, 5, 31),
                                        (25, 55, 3.5, 23), (34, 50, 6, 21), (-44, 62, 6, 27), (46, 64, 6, 26))):
        PK.append(a4.crag_peak(k, (x, y, -2.0), sx * 2.4, sz * 0.9, pk_m, seed=40 + j, name=f"peak{j}",
                               lean=(rnd.uniform(-0.15, 0.15), 0.0)))
    for o in PK:
        k.tag(o, "peaks")
    crag = a1.boulder(k, (1.2, -0.6, -0.2), (1.6, 1.3, 0.55), pk_m, seed=3, name="crag")

    # the swooping dragon, plunging from the upper left toward the warrior, wings raised, jaws open
    dr_body = k.mat_noise("dragon_paint", (0.05, 0.03, 0.035), (0.22, 0.06, 0.05), scale=5.0, rough=0.55, bump=0.6)
    dr_wing = k.mat_noise("dragon_wing", (0.10, 0.025, 0.03), (0.26, 0.06, 0.05), scale=2.0, rough=0.7, bump=0.3)
    dr_bone = k.mat("dragon_horn", (0.30, 0.26, 0.22), rough=0.5)
    dr = a4.dragon(k, (-3.0, 8.0, 6.0), 1.15, dr_body, dr_wing, dr_bone, rot=(25, 10, 27), name="dragon", wing_up=40, jaw=28)
    k.tag(dr, "dragon")

    # braced warrior on the foreground crag, looking up at the dragon
    kar = k.hero("karna", (1.2, -0.6, 0.3), face=35, pose_name="sword_draw", tag_name="warrior")
    kar.turn("head", "X", -18)
    kar.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # drifting battle smoke banks low across the valley and a far winged swarm
    sm = A.cloud_bank((0.0, 30.0, 1.5), (26.0, 5.0, 1.0), n=12, r=(2.5, 5.0), m=k.mat("battle_smoke", (0.16, 0.08, 0.08), rough=1.0),
                      seed=205, squash=0.45, disp=1.0)
    sw = A.wing_swarm((6.0, 40.0, 15.0), (12.0, 3.0, 3.0), n=26, span=(0.6, 1.1), m=k.mat("swarm_m", (0.03, 0.02, 0.025), rough=1),
                      seed=205, name="swarm", face_to=(0, -1, 0))
    for o in [sm] + (sw if isinstance(sw, list) else [sw]):
        k.tag(o, "smoke")

    # blood-crimson battle rim from behind, cool slate-teal fill from the sky break, faint warm key on the warrior
    k.sun(azimuth=165, elevation=18, color=(1.0, 0.22, 0.12), strength=5.0, angle=4.0)
    k.light("AREA", (4.0, -3.0, 5.0), color=(0.4, 0.66, 0.70), energy=500, size=4.0, target=(-1.0, 4.0, 3.5)).visible_camera = False
    k.light("AREA", (-2.0, 2.0, 12.0), color=(0.45, 0.70, 0.72), energy=1500, size=6.0, target=(-3.2, 9.0, 6.0)).visible_camera = False

    k.camera((0.6, -5.0, 0.9), (-0.6, 4.0, 3.0), lens=24)
    k.post(mist=(14, 70, (0.46, 0.13, 0.10), 0.4), bloom=0.4, bloom_threshold=0.85, kuwahara=6, ink=0.6, contrast=10,
           saturation=1.05, vignette=0.32)
