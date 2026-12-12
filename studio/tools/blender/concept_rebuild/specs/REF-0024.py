"""REF-0024 rebuild (9:16): Mahabharata FX-card look-dev. Arjuna (rig) crouches low on snowy ground in a narrow ruined
stone gully on a Himalayan night, one hand braced on the snow, the other thrust out as jagged neon-green astra lightning
cracks around him. All FX are flat cards: lightning ribbons, spark streaks and snow flecks (no simulations), with a green
point light at his hand for real bounce. Low-angle medium-full framing, character centred, heavy green bloom."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Astra lightning FX cards: crouched warrior in the snow"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior crouched low, centred, glowing eyes", src="start_beats / shot_scale", tags=["arjuna"], min=0.04, where="center"),
    dict(item="Jagged neon-green lightning bolts as flat cards", src="start_beats / vfx_elements / blender_tasks", tags=["lightning"], min=0.01),
    dict(item="Electric spark bursts around his hand", src="vfx_elements", tags=["sparks"], min=0.002),
    dict(item="Snow-dusted ground and falling snow flecks", src="start_beats / end_beats", tags=["snow"], min=0.06, where="bottom"),
    dict(item="Dark stone gully walls (the night alley)", src="atmosphere / lighting", tags=["walls"], min=0.1),
    dict(item="Low-angle hero crouch camera", src="camera_angle", cam=dict(z_max=1.2, pitch_min=1)),
    dict(item="Dark cool night lit almost only by neon-green card light; charcoal, slate, snow white, radioactive green", src="lighting / palette", visual=True),
    dict(item="Gritty electrified mood with heavy green bloom", src="atmosphere / vfx_elements", visual=True),
]
VISUAL = {6: "partial: dark night lit only by neon-green cards, but green bounce floods the snow so little snow white or charcoal remains",
          7: "pass: crouched dark warrior in a storm of flat green bolt and spark cards reads gritty and electrified; bolts cross his face, eyes not visible"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent1 as A
    from moves import arm
    rnd = random.Random(24)
    G = (0.35, 1.0, 0.2)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.01, 0.018), horizon=(0.03, 0.04, 0.06), ground=(0.02, 0.02, 0.03), strength=1.0)
    snow = k.mat_noise("snow", (0.38, 0.42, 0.46), (0.62, 0.66, 0.7), scale=3, rough=0.7, bump=0.4)
    k.tag(k.ground(c1=(0.38, 0.42, 0.46), c2=(0.6, 0.64, 0.68), scale=0.8, bump=0.5), "snow")
    for j in range(16):   # snow drifts and half-buried dark stones
        x, y = rnd.uniform(-3, 3), rnd.uniform(-1, 8)
        d = k.sphere(f"drift{j}", rnd.uniform(0.4, 1.0), (x, y, -0.2), snow, seg=12, scale=(1.6, 1.0, 0.4))
        k.tag(d, "snow")
    stone = k.mat_noise("gully_stone", (0.04, 0.045, 0.05), (0.13, 0.14, 0.15), scale=1.5, rough=0.85, bump=0.8)
    for sx in (-1, 1):
        for i in range(5):
            y = -1 + i * 3.2
            h = rnd.uniform(4.5, 8)
            w = A.boulder(k, (sx * rnd.uniform(3.0, 3.6), y, h * 0.45), (1.4, 1.8, h * 0.55), stone, seed=i + (sx > 0) * 9,
                          name=f"wall{sx}{i}")
            k.tag(w, "walls")
            cap = k.sphere(f"wallsnow{sx}{i}", 1.0, (w.location.x - sx * 0.3, y, h * 0.98), snow, seg=12, scale=(1.1, 1.6, 0.25))
            k.tag(cap, "snow")
    k.tag(k.box("back_ruin", (10, 1.5, 9), (0, 18, 4.5), stone), "walls")

    h = k.hero("arjuna", (0, 2.0, 0), face=0, pose_name="kneel", tag_name="arjuna")
    h.reset()
    h.move("torso", (0, 0.1, -0.5))
    h.move("foot_ik.R", (0.05, 0.45, 0)); h.move("foot_ik.L", (-0.05, -0.3, 0))
    h.turn("chest", "X", 18, keep=True)
    arm(h, "L", (0.35, -0.35, -0.85), (0.25, -0.45, -0.85), (0.15, -0.3, -0.95))     # hand braced on the snow
    arm(h, "R", (0.6, -0.6, 0.15), (0.45, -0.85, 0.25), (0.3, -0.9, 0.3))          # hand thrust out, channelling
    h.fingers("R", 10, spread=14); h.fingers("L", 30)
    h.turn("head", "X", -6)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.set_mat(h.rig, k.mat("arjuna_dark", (0.04, 0.045, 0.05), 0.5))    # dark masked silhouette, rim-lit by the lightning
    hd = A.bone_pt(h, ["head"]) or Vector((0, 2, 1.2))
    ht = A.bone_pt(h, ["head"], "tail") or hd + Vector((0, 0, 0.25))
    hand = A.bone_pt(h, ["hand_ik.R", "hand_fk.R", "hand.R"], "tail") or Vector((0.6, 1.4, 1.0))
    print("REF-0024 head", tuple(round(c, 2) for c in hd), "hand", tuple(round(c, 2) for c in hand))
    eye_m = k.emission("eyes_m", (0.4, 1.0, 0.75), 30.0)
    ec = hd.lerp(ht, 0.45) + Vector((0, -0.1, 0))
    for sx in (-1, 1):
        e = k.sphere(f"eye{sx}", 0.014, tuple(ec + Vector((sx * 0.035, 0, 0))), eye_m, seg=8, scale=(1.4, 0.5, 0.7))
        k.tag(e, "eyes")

    lm = k.emission("bolt_m", G, 9.0)
    lglow = k.glow_falloff("bolt_glow", G, 1.0, 2.0)
    hand = Vector(hand)
    bolts = [(hand, hand + Vector((1.6, -0.8, 3.2))), (hand + Vector((-0.2, 0, 0.1)), Vector((2.6, 0.5, 0.05))),
             (Vector((-1.8, 4.0, 7.5)), Vector((-0.6, 3.0, 0.05))), (Vector((1.5, 6.0, 8)), Vector((2.2, 5.0, 0.05))),
             (hand, hand + Vector((-2.4, -0.5, 1.6)))]
    for j, (a, b) in enumerate(bolts):
        k.tag(A.bolt(k, a, b, lm, width=0.06, jag=0.14, seed=j, branches=3, name=f"bolt{j}"), "lightning")
        g = A.bolt(k, a, b, lglow, width=0.14, jag=0.0, segs=3, seed=j, branches=0, name=f"boltglow{j}")
        k.tag(g, "lightning_glow")
    k.tag(A.embers(k, tuple(hand), (0.5, 0.5, 0.5), n=70, color=(0.7, 1.0, 0.5), strength=18, seed=2, length=(0.08, 0.3),
                   width=(0.01, 0.025), dir=(0.3, -1, 0.6), up=(0, 0, 1), name="sparks"), "sparks")
    k.light("POINT", tuple(hand + Vector((0.2, -0.4, 0.2))), color=G, energy=180, size=0.2)
    k.light("POINT", (1.8, 0.8, 2.5), color=G, energy=140, size=0.3)
    k.light("POINT", (-1.2, 3.5, 3.5), color=G, energy=160, size=0.3)
    k.light("POINT", (0, -1.5, 3), color=(0.5, 0.6, 0.8), energy=60, size=1.0)    # faint cool fill
    k.tag(k.motes((0, 2, 2.5), (3, 4, 3), n=260, r=(0.008, 0.02), color=(0.8, 0.85, 0.9), strength=1.5, name="snowfall"), "snow_fall")

    k.camera((0.2, -0.9, 0.5), (0, 2.4, 1.0), lens=28)
    k.post(bloom=0.6, bloom_threshold=1.0, vignette=0.4, saturation=1.1, contrast=12, grain=0.03)
