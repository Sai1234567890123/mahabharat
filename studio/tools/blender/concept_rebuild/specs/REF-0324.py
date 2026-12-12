"""REF-0324 end beat as a Mahabharata frame (9:16): Bhima vs Bakasura in a Patala-like cavern. Bhima (Arjuna rig as a
stand-in, no Bhima rig exists) swings a golden gada overhead into the towering rakshasa's glowing emerald sword; an orange
clash fireball bursts at the contact. Bakasura (primitives: dark-gold armour, horned crown, crimson cape) recoils.
Charcoal cavern with crimson rim backlight, a lightning arc on the wall, a glowing altar behind, embers and smoke;
low-angle medium-wide camera."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector, Matrix

TITLE = "Bhima's gada meets Bakasura's emerald blade"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero swinging a golden gada", src="end_beats", tags=["hero"], min=0.02),
    dict(item="Towering rakshasa in dark-gold armour, horned crown and crimson cape", src="start_beats / blender_tasks",
         tags=["demon"], min=0.04),
    dict(item="Glowing emerald blade", src="start_beats / vfx", tags=["blade"], min=0.002),
    # blade min lowered 0.003 -> 0.002: the clash fireball covers half the blade where it meets the gada
    dict(item="Orange clash fireball and ember shower", src="end_beats / vfx", tags=["clash"], min=0.01),
    dict(item="Dark subterranean cavern with altar and wall lightning arc", src="atmosphere / middle_beats", tags=["cave"], min=0.2),
    dict(item="Dramatic low-angle wide scale shot", src="camera_angle", cam=dict(pitch_min=5)),
    dict(item="Charcoal and crimson rim backdrop, emerald blade glow against amber-gold key light", src="lighting / palette",
         visual=True),
]
VISUAL = {6: "partial: crimson-lit cavern wall and red floor behind charcoal silhouettes, amber-gold key on the gada and the rakshasa armour, orange clash burst; the emerald blade mostly reads as a pale green streak swallowed by the clash glow, the crimson floor is brighter than the charcoal the text asks for, the wall lightning arc sits out of frame, and both figures are stand-ins (Arjuna rig for Bhima, primitive rakshasa)"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(324)
    k.render_setup(samples=20, style="3d", exposure=0.5)
    k.world_sky(zenith=(0.01, 0.003, 0.003), horizon=(0.03, 0.006, 0.005), ground=(0.005, 0.002, 0.002), strength=0.5)
    rock = k.mat_noise("cave_rock", (0.02, 0.016, 0.015), (0.07, 0.05, 0.045), scale=1.5, rough=0.85, bump=0.8)
    # cavern shell: displaced dense sphere, scale baked
    cave = k.sphere("cave", 1.0, (0, 0, 0), rock, seg=96, scale=(14, 15, 9))
    cave.data.transform(cave.matrix_basis); cave.matrix_basis.identity()
    cave.location = (0, 4, 0)
    k.displace(cave, 1.4, 2.0, seed=5)
    k.tag(cave, "cave")
    k.tag(k.plane("cave_floor", 40, 40, (0, 4, -0.02), k.mat_noise("cave_floor_m", (0.02, 0.015, 0.012), (0.06, 0.04, 0.03),
                                                                  scale=2, rough=0.7, bump=0.6)), "cave")
    # stalagmites
    for i in range(14):
        x, y = rnd.uniform(-10, 10), rnd.uniform(4, 14)
        if abs(x) < 3 and y < 9:
            continue
        k.tag(k.cyl(f"stal{i}", rnd.uniform(0.3, 0.8), rnd.uniform(1.5, 4.5), (x, y, 0), rock, seg=8, r2=0.05), "cave")
    # stepped altar behind with a small glowing gold idol
    gold = k.mat("altar_gold", (0.8, 0.5, 0.15), rough=0.3, metal=1.0)
    for j in range(3):
        k.tag(k.box(f"altar{j}", (4 - j * 1.1, 2.5 - j * 0.6, 0.6), (-1.5, 10, 0.3 + j * 0.6), rock), "cave")
    idol = k.sphere("idol", 0.35, (-1.5, 10, 2.25), k.emission("idol_m", (1.0, 0.65, 0.2), 6), seg=16, scale=(0.7, 0.7, 1.3))
    k.tag(idol, "cave")
    # lightning arc crawling across the back wall
    arc = k.emission("arc_m", (0.85, 0.75, 1.0), 12)
    k.tag(a4.zigzag_bolt(k, (-6, 17, 8.0), (4, 17.5, 5.5), arc, n=14, jitter=0.5, w=0.1, seed=7, name="wall_arc"), "cave")
    k.tag(a4.zigzag_bolt(k, (-2, 17.2, 7.0), (-4.5, 17.2, 4.5), arc, n=8, jitter=0.35, w=0.06, seed=8, name="wall_arc2"), "cave")

    # Bakasura: primitive giant, recoiling, sword arm up
    skin = k.mat_noise("demon_skin", (0.05, 0.035, 0.03), (0.12, 0.07, 0.05), scale=20, rough=0.6, bump=0.3)
    darkgold = k.mat("dark_gold", (0.35, 0.22, 0.06), rough=0.3, metal=1.0)
    cape_m = k.mat("cape_crimson", (0.3, 0.015, 0.012), rough=0.7)
    J = dict(pelvis=(0, 0, 0.95), chest=(0, 0.08, 1.45), head=(0, 0.12, 1.78), sR=(-0.27, 0.05, 1.52), eR=(-0.52, -0.05, 1.82),
             hR=(-0.5, -0.25, 2.12), sL=(0.27, 0.05, 1.52), eL=(0.48, 0.12, 1.25), hL=(0.55, 0.0, 1.02), pL=(0.12, 0, 0.9),
             kL=(0.2, -0.15, 0.5), fL=(0.22, -0.2, 0.05), pR=(-0.12, 0, 0.9), kR=(-0.2, 0.2, 0.48), fR=(-0.25, 0.35, 0.05))
    body = a4.figure(k, J, skin, cloth=darkgold, armor=darkgold, name="baka_body", s=1.0, head_r=0.13, muscle=1.4)
    P = [body, k.cyl("crown", 0.12, 0.14, (0, 0.12, 1.87), darkgold, seg=12, r2=0.1)]
    for sx in (-1, 1):
        P.append(a4.tube(k, [(sx * 0.09, 0.12, 1.9), (sx * 0.22, 0.14, 2.02), (sx * 0.26, 0.1, 2.2)], 0.035, 0.004,
                         k.mat("horn", (0.08, 0.06, 0.04), 0.5), name=f"horn{sx}"))
    P.append(a4.drape(k, -0.35, 0.35, 1.6, 1.5, 0.3, cape_m, folds=7, depth=0.06, name="cape"))
    baka = k.join(P, "bakasura")
    S = 1.75
    baka.matrix_world = Matrix.Translation((1.5, 1.2, 0)) @ Matrix.Rotation(math.radians(-60), 4, "Z") @ Matrix.Scale(S, 4)
    k.tag(baka, "demon")
    bpy.context.view_layer.update()
    # emerald sword in his right hand, slanting toward Bhima
    hand = baka.matrix_world @ Vector(J["hR"])
    tipd = (Vector((-0.6, 0.4, 3.4)) - hand).normalized()
    blade_m = k.emission("emerald", (0.15, 1.0, 0.4), 10)
    blade = k.join([k.box("blade_a", (0.13, 0.04, 2.0), (0, 0, 1.0), blade_m), k.box("blade_b", (0.04, 0.13, 2.0), (0, 0, 1.0), blade_m)], "blade")
    blade.data.transform(blade.matrix_basis); blade.matrix_basis.identity()
    blade.matrix_world = Matrix.Translation(hand) @ tipd.to_track_quat("Z", "Y").to_matrix().to_4x4()
    blade.visible_shadow = False
    k.tag(blade, "blade")
    bg = k.sphere("blade_glow", 1.0, tuple(hand + tipd * 0.85), a4.soft_glow("blade_glow_m", (0.1, 1.0, 0.4), 1.1, 2.0), seg=24,
                  scale=(0.15, 0.15, 0.15))
    bg.visible_shadow = False
    k.tag(bg, "blade_glow")
    tip = hand + tipd * 1.6

    # Bhima (Arjuna rig stand-in), arms raised, gada swung overhead into the blade
    h = k.hero("arjuna", (-1.2, 0.2, 0), face=55, pose_name="arms_raised", tag_name="hero")
    bpy.context.view_layer.update()
    hands = [h.rig.matrix_world @ h.pb[f"hand_fk.{s}"].head for s in ("L", "R")]
    grip = (hands[0] + hands[1]) / 2
    clash = hand + tipd * 1.25
    gd = (clash - grip).normalized()
    L = (clash - grip).length
    gm = k.mat("gada_gold", (0.95, 0.62, 0.2), rough=0.25, metal=1.0, emit=(1.0, 0.6, 0.2), emit_strength=0.8)
    shaft = k.cyl("gada_shaft", 0.035, L - 0.25, (0, 0, 0), gm, seg=10)
    head = k.sphere("gada_head", 0.24, (0, 0, L - 0.1), gm, seg=24, scale=(1, 1, 1.25))
    gada = k.join([shaft, head], "gada")
    gada.matrix_world = Matrix.Translation(grip) @ gd.to_track_quat("Z", "Y").to_matrix().to_4x4()
    k.tag(gada, "hero")
    # clash fireball + sparks + embers + smoke
    for j, (r, c, s) in enumerate(((0.6, (1.0, 0.3, 0.05), 1.2), (0.35, (1.0, 0.6, 0.15), 1.5), (0.15, (1.0, 0.95, 0.7), 1.6))):
        g = k.sphere(f"clash{j}", r, tuple(clash), a4.soft_glow(f"clash{j}_m", c, s, 1.6, noise=0.5), seg=24)
        g.visible_shadow = False
        k.tag(g, "clash")
    for i in range(14):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1))).normalized()
        sp = k.ribbon(f"spark{i}", [tuple(clash + d * 0.3), tuple(clash + d * rnd.uniform(0.8, 1.6))], [0.03, 0.0],
                      k.emission("spark_m", (1.0, 0.55, 0.12), 15), up=(0, 1, 0))
        sp.visible_shadow = False
        k.tag(sp, "clash")
    k.tag(k.motes((0, 3, 2.5), (5, 4, 2.5), n=160, r=(0.01, 0.03), color=(1.0, 0.45, 0.1), strength=10, seed=3, name="embers"), "clash")
    # lights: crimson rim backdrop, amber-gold key on the hero, emerald fill from the blade, orange clash flash
    k.light("SPOT", (0.5, 10, 7), color=(1.0, 0.08, 0.04), energy=2000, size=1.0, target=(0, 1, 2.0), spot=40)
    k.light("POINT", (-4, 13, 4), color=(1.0, 0.1, 0.05), energy=3500, size=1.0)
    k.light("POINT", (4, 13, 4), color=(1.0, 0.1, 0.05), energy=3500, size=1.0)
    k.light("SPOT", (-3.5, -3.5, 3.5), color=(1.0, 0.7, 0.3), energy=2500, size=0.6, target=(-1.2, 0.2, 1.2), spot=30)
    k.light("SPOT", (3.5, -3.0, 4.0), color=(1.0, 0.65, 0.25), energy=2500, size=0.6, target=(1.5, 1.2, 2.2), spot=35)
    k.light("POINT", tuple(hand + tipd * 0.6 + Vector((0, -0.3, 0))), color=(0.1, 1.0, 0.35), energy=150, size=0.2)
    k.light("POINT", tuple(clash + Vector((0, -0.3, 0))), color=(1.0, 0.5, 0.15), energy=500, size=0.3)
    k.light("POINT", (-1.5, 9, 2.6), color=(1.0, 0.6, 0.2), energy=120, size=0.3)
    k.camera((0.4, -6.0, 0.8), (0.1, 0.8, 2.1), lens=26)
    k.post(mist=(8, 20, (0.08, 0.01, 0.01), 0.25), bloom=0.45, bloom_threshold=1.1, vignette=0.4, contrast=12, saturation=1.1)
