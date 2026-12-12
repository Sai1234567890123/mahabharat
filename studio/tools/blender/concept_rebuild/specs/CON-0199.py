"""CON-0199 STORY: high-key poster. Arjuna alone, seen from a low three-quarter back angle, Gandiva planted
vertically in his extended right hand, against a blown-out white solar void; scorching saffron-amber rim light
carves his silhouette, bow edge and hair; drifting ash and sparks over a dark rust ground strip at his feet."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Story: Gandiva in the White Light"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone archer (Arjuna), full body, standing boldly", src="description / shot_scale", tags=["arjuna"],
         min=0.05),
    dict(item="Tall recurve bow (Gandiva) planted vertically in his extended right hand", src="description / assets",
         tags=["bow"], min=0.004),
    dict(item="Stark white-out sky filling the frame behind him", src="lighting / palette", tags=["sky"], min=0.35),
    dict(item="Drifting ash / ember sparks and dust at the base", src="vfx / atmosphere", tags=["embers"], min=0.002),
    dict(item="Low-angle three-quarter back view, static poster framing", src="camera_angle",
         cam=dict(z_max=1.0, pitch_min=3)),
    dict(item="Blown-out warm white backlight carving a burnt-orange rim along body, hair, dhoti and bow",
         src="lighting", visual=True),
    dict(item="Stark warm white, burnt saffron-orange, rust-brown and dark umber only", src="palette", visual=True),
    dict(item="Transcendent, triumphant high-key poster minimalism", src="story / atmosphere", visual=True),
]
VISUAL = {
    5: "partial: warm white void behind him and a burnt-orange rim on arms, shoulders and bow limb; the rim is thin on the hair and dhoti",
    6: "pass: warm white sky, saffron-orange glow, rust-brown ground and dark umber figure and ridge only",
    7: "partial: clean lone-archer poster read with drifting sparks; the ground band takes more of the frame than a pure white-void poster",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A1
    import _agent3 as A3
    from moves import arm
    rnd = random.Random(19)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(1.0, 0.97, 0.9), horizon=(1.0, 0.95, 0.85), ground=(0.3, 0.15, 0.08), strength=0.35)
    # white solar void behind him (camera looks toward -Y)
    sky = k.emission("void", (1.0, 0.96, 0.88), 3.0)
    k.tag(k.plane("sky", 120, 70, (0, -25, 20), sky, rot=(90, 0, 0)), "sky")
    # dark rust ground strip, falling off into the glare
    k.ground(size=200, c1=(0.06, 0.025, 0.012), c2=(0.14, 0.06, 0.025), scale=0.8, bump=0.5)
    # low dark rust rise on the horizon (keeps the lower third grounded under the white void)
    ridge = k.mat("ridge", (0.1, 0.04, 0.015), 0.9)
    k.tag(k.join([k.sphere(f"ridge{i}", 1.0, (-30 + i * 8 + rnd.uniform(-2, 2), -21, -0.4), ridge, seg=20,
                           scale=(rnd.uniform(7, 10), 2.0, rnd.uniform(2.2, 2.8))) for i in range(8)], "ridge"), "ground")
    # the archer: faces -Y into the light, right arm out and down gripping the planted bow
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="stand", tag_name="arjuna")
    arm(h, "R", (0.9, -0.15, -0.35), (0.85, -0.3, -0.3), (0.8, -0.3, -0.4))
    arm(h, "L", (0.3, 0.1, -0.95), (0.25, 0.1, -0.95), (0.2, 0.05, -0.95))
    h.fingers("R", 85)
    h.turn("head", "X", -8)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A3.no_hero_subsurf()
    hand = A1.bone_pt(h, ["hand_fk.R", "hand_ik.R"], "tail") or Vector((-0.55, 0, 0.85))
    wood = k.mat("gandiva", (0.12, 0.05, 0.02), 0.4)
    gold = k.mat("gandiva_str", (0.9, 0.6, 0.25), 0.3, metal=1.0)
    bh = max(1.9, 2 * hand.z - 0.1)
    sx = 1 if hand.x < 0 else -1
    bw = k.bow((hand.x + sx * 0.18 * bh, hand.y, hand.z), h=bh, rot=(0, 0, 0 if sx > 0 else 180), m=wood, string_m=gold, name="bow")
    k.tag(bw, "bow")
    # burnt-orange rim from the void side, left and right of him
    k.light("SPOT", (-2.2, -2.5, 2.4), color=(1.0, 0.42, 0.08), energy=4000, size=0.3, target=(0, 0, 1.1), spot=45)
    k.light("SPOT", (2.0, -2.6, 2.0), color=(1.0, 0.5, 0.12), energy=3500, size=0.3, target=(0, 0, 1.1), spot=45)
    k.light("POINT", (0.5, 3.0, 1.0), color=(0.5, 0.3, 0.2), energy=8, size=2.0)
    # ash and sparks drifting around his lower legs, dust wisps on the ground
    k.tag(k.motes((0, -0.3, 0.5), (1.6, 1.2, 0.5), n=140, r=(0.006, 0.018), color=(1.0, 0.45, 0.1), strength=12,
                  seed=3, name="embers"), "embers")
    ash = k.mat("ash", (0.08, 0.05, 0.04), 0.9)
    A = [k.sphere(f"ash{i}", rnd.uniform(0.006, 0.014),
                  (rnd.uniform(-1.8, 1.8), rnd.uniform(-1.5, 1.0), rnd.uniform(0.2, 2.4)), ash, seg=6) for i in range(60)]
    k.tag(k.join(A, "ash"), "embers")
    wisp = k.glow_falloff("wisp", (1.0, 0.5, 0.2), 0.25, 2.0)
    for i in range(2):
        k.tag(k.sphere(f"wisp{i}", 1.0, (rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 0.5), 0.1), wisp, seg=16,
                       scale=(1.6, 0.8, 0.25)), "dust")
    # low three-quarter back angle, looking slightly up at the towering bow
    k.camera((1.9, 4.4, 0.95), (-0.1, 0, 1.22), lens=40)
    k.post(bloom=0.2, bloom_threshold=1.6, kuwahara=4, vignette=0.15, tint=(1.0, 0.75, 0.5, 0.1), saturation=1.05,
           contrast=10)
