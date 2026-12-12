"""REF-0082 (reel: colossal cosmic deity with a starfield body opens a giant palm to reveal a tiny warrior standing on
its fingers, golden galaxy spark, purple-blue nebula void) as a Mahabharata frame: Krishna's Vishwaroopa. Out of a
deep void of violet-blue nebula, the colossal Krishna, his body an indigo starfield with a violet fresnel rim, golden
crown and glowing white eyes, extends a giant open palm toward us; a tiny black silhouette of Arjuna (the Arjuna rig in
black) stands on it, dwarfed. A miniature golden galaxy spins just above the palm and golden stardust drifts. The
reel's tusked asura is dropped: Arjuna is the humbled warrior. Extreme low angle for scale. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vishwaroopa: Arjuna on the cosmic palm"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal starry cosmic palm, open and huge in frame", src="end_beats / blender_tasks", tags=["palm"],
         min=0.12),
    dict(item="Tiny warrior silhouette standing on the palm", src="end_beats / shot_scale", tags=["arjuna"],
         min=0.002),
    dict(item="Miniature spinning golden galaxy orb", src="vfx_elements / start_beats", tags=["galaxy"], min=0.004),
    dict(item="Colossal cosmic Krishna rising behind: starfield body, golden crown, glowing eyes",
         src="middle_beats / art_style", tags=["krishna"], min=0.1),
    dict(item="Swirling purple-blue nebula clouds in a deep void", src="atmosphere", tags=["nebula"], min=0.04),
    dict(item="Drifting golden stardust", src="atmosphere / vfx_elements", tags=["stardust"], min=0.001),
    dict(item="Extreme low angle emphasising the infinite size against the tiny figure", src="camera_angle",
         cam=dict(pitch_min=8)),
    dict(item="Chiaroscuro: void black, ultraviolet and sapphire starlight, pure white glow, golden galaxy core",
         src="lighting / palette", visual=True),
]
VISUAL = {
    7: "partial: void black with violet-sapphire nebula, white stars, glowing white eyes and a golden spiral galaxy read clearly; the cosmic body and palm are smooth blobby primitives (no sculpted Krishna/hand), the palm glows a flat saturated blue rather than an internal starfield, and there is no warm bronze rim chiaroscuro (asura dropped)",
}


def build(k):
    import bpy
    from mathutils import Vector, Matrix
    import _agent1 as A
    rnd = random.Random(82)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.01), horizon=(0.01, 0.0, 0.02), ground=(0.0, 0.0, 0.0), strength=1.0, stars=1.0,
                star_color=(0.8, 0.8, 1.0))

    body_m = A.star_mat("cosmic_body", base=(0.01, 0.01, 0.05), glow=(0.22, 0.12, 0.65), scale=55, strength=1.3,
                        star_strength=10.0)
    hand_m = A.star_mat("cosmic_hand", base=(0.015, 0.02, 0.07), glow=(0.15, 0.25, 0.75), scale=14, strength=1.0,
                        star_strength=10.0, nebula_scale=0.6)

    # colossal Krishna behind: torso, shoulders, neck, head, crown, glowing eyes (all starfield)
    K = []
    K.append(k.sphere("k_torso", 9.0, (0, 46, 7), body_m, seg=40, scale=(1.35, 0.7, 1.3)))
    K.append(k.cyl("k_neck", 2.6, 6.0, (0, 46, 15.5), body_m, seg=24))
    K.append(k.sphere("k_head", 4.6, (0, 45, 24.5), body_m, seg=40, scale=(0.9, 0.95, 1.12)))
    gold = k.mat("crown_gold", (0.9, 0.62, 0.18), 0.3, 1.0, emit=(1.0, 0.7, 0.25), emit_strength=1.2)
    K.append(k.cyl("k_crown", 3.3, 4.2, (0, 45.5, 28.2), gold, seg=24, r2=2.2))
    K.append(k.cyl("k_crown_tip", 1.0, 2.2, (0, 45.5, 32.3), gold, seg=12, r2=0.0))
    K.append(k.torus("k_crown_band", 3.4, 0.35, (0, 45.5, 28.3), gold, seg=48, minor=8))
    eye = k.emission("eye_white", (1.0, 1.0, 1.0), 12.0)
    for sx in (-1, 1):
        K.append(k.sphere(f"k_eye{sx}", 0.55, (sx * 1.5, 40.8, 25.2), eye, seg=16, scale=(1.3, 0.5, 0.6)))
    # the colossal right arm reaches forward from his shoulder; the hand's own wrist cylinder is the forearm end
    wrist = Vector((0.0, 7.0, 3.6))
    fore_end = wrist + Vector((0, 7.6, 0.6))
    K.append(A.limb(k, Vector((-9.0, 44.0, 12.5)), Vector((-5.0, 28.0, 2.0)), fore_end, body_m, r=2.1, name="k_arm"))
    for o in K:
        k.tag(o, "krishna")

    # the giant palm, upturned, fingers toward the camera-left
    s = 5.0
    face, tilt = 180.0, -14.0
    hand = A.colossal_hand(k, tuple(wrist), s, hand_m, name="palm", curl=0.32, spread=0.14, face=face, tilt=tilt)
    k.tag(hand, "palm")
    bpy.context.view_layer.update()
    mw = hand.matrix_world
    stand = mw @ Vector((0.05 * s, 0.55 * s, 0.155 * s))

    # tiny Arjuna silhouette on the palm
    blk = k.emission("arjuna_black", (0.0, 0.0, 0.0), 1.0)
    h = k.hero("arjuna", tuple(stand), face=-10, pose_name="arms_raised", silhouette=blk, tag_name="arjuna")
    rim = k.light("SPOT", tuple(stand + Vector((0, 6, 4))), color=(0.6, 0.5, 1.0), energy=150, size=0.3,
                  target=tuple(stand + Vector((0, 0, 1))), spot=20)

    # golden galaxy orb just above the palm
    core = k.emission("gal_core", (1.0, 0.8, 0.4), 8.0)
    armm = k.emission("gal_arm", (1.0, 0.65, 0.25), 5.0)
    gc = stand + Vector((1.7, 0.4, 2.8))
    cam_loc = Vector((-0.8, -6.0, 3.3))
    g = A.galaxy(k, tuple(gc), 1.4, core, armm, face_to=tuple(cam_loc), arms=3, n=320, seed=3)
    k.tag(g, "galaxy")
    gg = k.sphere("gal_glow", 0.8, tuple(gc), k.glow_falloff("gal_glow_m", (1.0, 0.7, 0.3), 1.2, 2.2), seg=24)
    gg.visible_shadow = False
    k.tag(gg, "galaxy_glow")
    gl = k.light("POINT", tuple(gc), color=(1.0, 0.72, 0.35), energy=1500, size=0.5)
    gl.visible_camera = False
    gl.visible_glossy = False

    # nebula clouds (violet / sapphire) behind and around, and golden stardust
    N = A.cloud_cards(k, (0, 60, 18), (40, 8, 22), 16, r=(10, 20), c1=(0.35, 0.1, 0.7), c2=(0.1, 0.25, 0.9),
                      strength=0.35, seed=4, name="nebula", squash=0.6, power=1.8)
    for o in N:
        k.tag(o, "nebula")
    k.tag(k.motes(tuple(stand + Vector((0, 3, 4))), (8, 6, 7), n=260, r=(0.02, 0.07), color=(1.0, 0.75, 0.3),
                  strength=6.0, seed=7, name="stardust"), "stardust")

    k.camera(tuple(cam_loc), (0.0, 5.0, 6.2), lens=30, roll=-4)
    k.post(bloom=0.7, saturation=1.15, contrast=10, vignette=0.4)
