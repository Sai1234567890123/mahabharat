"""REF-0079 (reel: single-take whip-track, an armoured foe tumbles out of a dust cloud past the lens to reveal a caped
hero leaping in with a lightning-charged axe swing) as a Mahabharata frame: in a dark smoky Kurukshetra arena, a
pale-olive armoured Kaurava soldier, just smashed aside, tumbles foreshortened past the foreground while Bhima (the
Arjuna rig standing in, no Bhima rig), crimson cape flaring, leaps in behind with his golden gada raised for the
counter-blow. Jagged cyan astra lightning arcs crackle on the ground where the foe landed, with a white strike flash,
rolling brown dust, flying sparks and white vertical speed-lines on the weapon. Warm amber light spills from a doorway
on the left. Tilted Dutch angle, 2D cel look with ink. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Bhima leaps through the lightning as the foe tumbles past"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bhima leaping in, crimson cape, gada raised for the strike", src="start_beats / mahabharata_application",
         tags=["bhima"], min=0.04),
    dict(item="Armoured foe tumbling foreshortened past the foreground", src="start_beats / shot_scale",
         tags=["foe"], min=0.05),
    dict(item="Jagged cyan lightning arcs with a white strike flash", src="vfx_elements / start_beats",
         tags=["lightning"], min=0.005),
    dict(item="Rolling brown impact dust cloud", src="vfx_elements / atmosphere", tags=["dust"], min=0.05),
    dict(item="Warm amber doorway glow on the left of a dark arena", src="lighting", tags=["doorway"], min=0.01,
         where="left"),
    dict(item="White vertical speed-lines on the weapon strike", src="vfx_elements / atmosphere",
         tags=["speedlines"], min=0.003),
    dict(item="Tilted Dutch angle", src="camera_angle", cam=dict(pitch_min=-5)),
    dict(item="Charcoal arena, brown dust, pale olive armour, crimson cape, cyan lightning, amber portal; inked cel look",
         src="palette / art_style", visual=True),
]
VISUAL = {
    7: "partial: charcoal arena, amber doorway on the left, cyan lightning with white flash, crimson cape and white speed-lines all read; the brown dust posterizes into muddy red-olive bands, the foreground foe is a dark olive blur more than a readable tumbling body, Bhima is small",
}


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent1 as A
    rnd = random.Random(79)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.03, 0.035), horizon=(0.07, 0.06, 0.055), ground=(0.03, 0.03, 0.03), strength=0.9)
    k.ground(c1=(0.05, 0.045, 0.04), c2=(0.09, 0.08, 0.07), scale=0.8, bump=0.3)

    # arena: charcoal stone walls behind, a doorway opening on the left with amber light
    stone = k.mat_noise("arena_stone", (0.06, 0.06, 0.065), (0.13, 0.12, 0.12), scale=2.5, rough=0.95, bump=0.4)
    W = [k.box("wall_back", (24, 1.0, 9), (2, 9, 4.5), stone),
         k.box("wall_left_a", (1.0, 10, 9), (-3.1, 5.0, 4.5), stone)]
    for i, x in enumerate((-1.5, 2.5, 6.5)):
        W.append(k.pillar((x, 8.0, 0), h=8.5, r=0.5, m=stone, bands=3, name=f"arena_p{i}"))
    for o in W:
        k.tag(o, "arena")
    # doorway: tall opening cut as an amber-glowing panel set into the left wall
    door = k.box("doorway", (0.1, 2.4, 4.2), (-2.55, 3.0, 2.1), k.emission("door_m", (1.0, 0.55, 0.18), 3.0))
    k.tag(door, "doorway")
    k.tag(k.box("door_lintel", (0.6, 3.2, 0.5), (-2.6, 3.0, 4.45), stone), "arena")
    k.light("AREA", (-2.2, 3.0, 2.2), color=(1.0, 0.55, 0.2), energy=900, size=2.5, target=(0, 1.5, 1.2))
    k.light("SPOT", (-2.0, -4.0, 6.0), color=(0.8, 0.82, 0.9), energy=2600, size=0.5, target=(0.3, 0.2, 2.0), spot=22)
    k.light("SPOT", (3.0, -5.0, 2.0), color=(0.9, 0.85, 0.75), energy=500, size=0.5, target=(0.75, -1.7, 1.0), spot=25)

    # Bhima, airborne, both hands high on the gada, legs tucked
    h = k.hero("arjuna", (0.35, 0.3, 0.8), face=-25, pose_name="stand", tag_name="bhima")
    h.move("foot_ik.L", (0.15, -0.35, 0.45))
    h.move("foot_ik.R", (-0.15, 0.3, 0.15))
    h.turn("chest", "X", 12, keep=True)
    for s in "LR":
        arm(h, s, (0.3, 0.1, 0.9), (-0.3, 0.25, 0.9), (-0.3, 0.35, 0.88))
        h.fingers(s, 85)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    hand = A.bone_pt(h, ["hand_fk.R", "hand.R"], "tail") or Vector((0.4, 2.2, 3.0))
    gold = k.mat("gada_gold", (0.85, 0.6, 0.18), 0.35, 1.0)
    gdir = Vector((0.15, 0.55, 1.0)).normalized()
    k.tag(A.gada(k, tuple(hand), 1.5, gold, dir=tuple(gdir)), "bhima")
    # crimson cape flaring back from the shoulders
    sh = Vector((0.35, 0.3, 0.8 + 1.5))
    cape_pts = [sh + Vector((0, 0.15, 0)), sh + Vector((0.25, 0.7, -0.1)), sh + Vector((0.55, 1.3, -0.45)),
                sh + Vector((0.9, 1.8, -0.9))]
    cape = k.ribbon("cape", cape_pts, [0.4, 0.55, 0.65, 0.55], k.mat("cape_red", (0.7, 0.03, 0.03), 0.7), up=(0, 0, 1))
    cape.rotation_euler = (0, 0, 0)
    k.tag(cape, "bhima")

    # white vertical speed-lines along the gada's coming arc
    white = k.emission("speed_m", (1.0, 1.0, 1.0), 2.0)
    S = []
    tip = Vector(hand) + gdir * 1.5
    for i in range(14):
        x = tip.x + rnd.uniform(-0.6, 0.6)
        z0 = tip.z + rnd.uniform(-0.4, 0.6)
        S.append(k.ribbon(f"spd{i}", [Vector((x, tip.y - 0.3, z0)), Vector((x, tip.y - 0.3, z0 - rnd.uniform(1.0, 2.2)))],
                          [rnd.uniform(0.02, 0.045), 0.0], white, up=(0, -1, 0)))
    sp = k.join(S, "speedlines")
    sp.visible_shadow = False
    k.tag(sp, "speedlines")

    # foe: pale-olive armoured soldier tumbling head-first past the lens (foreground right)
    olive = k.mat("olive_armor", (0.55, 0.55, 0.36), 0.5, 0.2)
    foe = k.kit("krk_kaurava_soldier", (0.75, -1.7, 1.0), face=30, scale=0.7, m=olive)
    foe.rotation_euler = (math.radians(115), math.radians(25), math.radians(30))
    k.tag(foe, "foe")

    # impact point: cyan lightning arcs + white flash on the ground
    I = Vector((-1.3, 1.6, 0.05))
    cyan = k.emission("bolt_m", (0.3, 0.95, 1.0), 3.0)
    L = []
    for i in range(7):
        a = 2 * math.pi * i / 7 + rnd.uniform(-0.3, 0.3)
        end = I + Vector((math.cos(a) * rnd.uniform(1.2, 2.2), math.sin(a) * rnd.uniform(0.6, 1.4), rnd.uniform(0.6, 2.4)))
        L.append(A.bolt(k, tuple(I), tuple(end), cyan, width=0.07, jag=0.15, segs=10, seed=i, branches=1,
                        name=f"arc{i}"))
    L.append(A.bolt(k, (-1.6, 2.0, 7.5), tuple(I), cyan, width=0.12, jag=0.1, segs=14, seed=21, branches=2,
                    name="strike"))
    L.append(k.sphere("flash", 0.3, tuple(I + Vector((0, 0, 0.25))), k.emission("flash_m", (1, 1, 1), 3.0), seg=12,
                      scale=(1.6, 1.0, 0.8)))
    for o in L:
        o.visible_shadow = False
        k.tag(o, "lightning")
    pl = k.light("POINT", tuple(I + Vector((0, -0.5, 0.8))), color=(0.4, 0.9, 1.0), energy=500, size=0.2)
    pl.visible_camera = False
    pl.visible_glossy = False

    # rolling brown dust around the impact and behind
    dust_m = k.glow_falloff("dust_m", (0.3, 0.19, 0.11), 0.7, 1.6)
    D = []
    for i in range(12):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.8, 3.2)
        D.append(k.sphere(f"dust{i}", rnd.uniform(0.5, 1.0), tuple(I + Vector((math.cos(a) * r * 0.8, abs(math.sin(a)) * r + 1.2, 0.3))),
                          dust_m, seg=16, scale=(1.3, 1.0, 0.8)))
    for i in range(6):
        D.append(k.sphere(f"dustb{i}", rnd.uniform(1.8, 2.6), (rnd.uniform(-4, 5), rnd.uniform(5, 7.5), rnd.uniform(1, 3.5)),
                          dust_m, seg=16))
    dd = k.join(D, "dust")
    dd.visible_shadow = False
    k.tag(dd, "dust")
    em = A.embers(k, (0, 1.2, 1.5), (2.5, 1.5, 1.5), n=60, color=(1.0, 0.7, 0.3), strength=2.5, seed=9,
                  length=(0.05, 0.14), width=(0.015, 0.03))
    k.tag(em, "sparks")

    k.camera((0.45, -4.0, 1.2), (-0.1, 0.7, 1.95), lens=24, roll=12)
    k.post(bloom=0.4, bloom_threshold=0.9, posterize=9, ink=0.8, vignette=0.3, saturation=1.1, contrast=8)
