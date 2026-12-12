"""CON-0284 budget speed-line plate for a rapid-cut duel: Arjuna alone, medium-wide, slight low-angle three-quarter,
at full draw with a vivid crimson cape whipping back, emerald and gold accents. No painted environment: a dark
#1A1B1E grid plate with electric cobalt/cyan radial speed streaks converging behind him, a white arrow smear leaving
the bow. Hard two-tone cel key/rim, minimal fill; cel-anime posterize + ink."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Arjuna full draw on a speed-line plate"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Single combatant (Arjuna) medium-wide, dominant in frame", src="description", tags=["hero"], min=0.06,
         where="center"),
    dict(item="Vivid crimson cape", src="palette", tags=["cape"], min=0.01),
    dict(item="Electric cobalt/cyan radial speed-line streaks instead of an environment", src="vfx / palette", tags=["streaks"],
         min=0.05),
    dict(item="Dark #1A1B1E grid background plate", src="palette", tags=["grid"], min=0.2),
    dict(item="Arrow volley smear leaving the bow", src="assets / camera", tags=["arrow_fx"], min=0.004),
    dict(item="Slight low-angle three-quarter framing", src="camera", cam=dict(pitch_min=0, lens_min=30)),
    dict(item="Hard cel two-tone key/rim separation, minimal bounce; crimson, emerald, gold on dark cobalt", src="lighting / palette",
         visual=True),
    dict(item="Clean 2D cel-anime look, stripped down for impact readability", src="style", visual=True),
]
VISUAL = {6: "partial: hard warm key and cyan rims on Arjuna, vivid crimson cape, gold trim and a small emerald sash on cobalt/cyan streaks; the rig's costume stays mostly dark so the two-tone armour separation is weaker than asked",
          7: "pass: flat posterized cel tones, ink outlines and radial speed lines on a dark grid plate with no environment; arrow smear reads at thumbnail"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(284)
    k.render_setup(samples=20, style="anime", exposure=0.8)
    k.world_sky(zenith=(0.01, 0.011, 0.012), horizon=(0.01, 0.011, 0.012), ground=(0.01, 0.011, 0.012), strength=0.3)

    # dark grid plate behind the hero (emission, so it stays flat #1A1B1E)
    g = bpy.data.materials.new("grid")
    nt = g.node_tree
    bs = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick"); tc = nt.nodes.new("ShaderNodeTexCoord")
    br.offset = 0.0
    for n_, v in (("Scale", 1.0), ("Mortar Size", 0.012), ("Brick Width", 0.6), ("Row Height", 0.6)):
        br.inputs[n_].default_value = v
    br.inputs["Color1"].default_value = (0.009, 0.0095, 0.011, 1); br.inputs["Color2"].default_value = (0.009, 0.0095, 0.011, 1)
    br.inputs["Mortar"].default_value = (0.035, 0.055, 0.1, 1)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 1.0
    bs.inputs["Base Color"].default_value = (0, 0, 0, 1)
    bs.inputs["Roughness"].default_value = 1.0
    bs.inputs["Specular IOR Level"].default_value = 0.0   # spot hot-spot banded into a yellow blob
    k.tag(k.plane("grid", 40, 24, (0, 6, 2), g, rot=(90, 0, 0)), "grid")

    # radial speed streaks converging on a point behind the hero's draw hand
    focus = Vector((-0.6, 5.8, 1.6))
    cob = k.emission("cobalt", (0.08, 0.25, 1.0), 1.2)
    cyan = k.emission("cyan", (0.2, 0.9, 1.0), 1.4)
    for i in range(46):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = rnd.uniform(1.6, 3.5)
        r1 = r0 + rnd.uniform(4, 9)
        w = rnd.uniform(0.06, 0.22)
        p0 = focus + Vector((math.cos(a) * r0, -0.05, math.sin(a) * r0 * 0.75))
        p1 = focus + Vector((math.cos(a) * r1, -0.05, math.sin(a) * r1 * 0.75))
        k.tag(k.ribbon(f"streak{i}", [tuple(p0), tuple(p1)], [w * 0.15, w], cyan if i % 3 == 0 else cob, up=(0, 1, 0)),
              "streaks")

    # Arjuna at full draw, three-quarter to camera
    h = k.hero("arjuna", (0, 0, 0), face=-30, pose_name="bow_full_draw", tag_name="hero")
    bpy.context.view_layer.update()
    hp = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    # crimson cape: two folded panels hung behind the shoulders, swept back by the wind
    crimson = k.mat("crimson", (0.8, 0.02, 0.03), rough=0.5, emit=(0.8, 0.02, 0.03), emit_strength=0.35)
    back = Vector((math.sin(math.radians(30)), math.cos(math.radians(30)), 0))
    for j, (L, ax, off) in enumerate(((1.45, 50, 0.16), (1.2, 72, 0.24))):
        c = a4.drape(k, -0.3, 0.3, 0.0, L, 0.0, crimson, folds=5, depth=0.07, name=f"cape{j}")
        c.location = tuple(hp + back * off + Vector((0, 0, -0.24 - 0.04 * j)))
        c.rotation_euler = (math.radians(ax), 0, math.radians(-30))
        k.tag(c, "cape")
    # emerald + gold accents: arm guards and a sash
    em = k.mat("emerald", (0.02, 0.45, 0.18), rough=0.3, metal=0.4)
    gold = k.mat("gold", (0.9, 0.62, 0.15), rough=0.25, metal=1.0)
    k.tag(k.torus("sash", 0.17, 0.035, (hp.x, hp.y, hp.z - 0.62), em, scale=(1.1, 0.8, 1)), "hero")
    k.tag(k.torus("sash_trim", 0.18, 0.015, (hp.x, hp.y, hp.z - 0.56), gold, scale=(1.1, 0.8, 1)), "hero")

    # bow (Gandiva) at the left hand, string to the right hand, arrow smear leaving toward camera-left
    def bp(names, fb):
        for n_ in names:
            if n_ in h.rig.pose.bones:
                return h.rig.matrix_world @ h.rig.pose.bones[n_].head
        return fb
    hL = bp(["hand_fk.L", "hand.L"], hp + Vector((-0.6, -0.4, -0.1)))
    hR = bp(["hand_fk.R", "hand.R"], hp + Vector((0.1, 0.1, -0.1)))
    fwd = (hL - hR).normalized()
    up = Vector((0, 0, 1))
    bowm = k.mat("gandiva", (0.3, 0.12, 0.04), rough=0.4, metal=0.3)
    pts = [hL + up * (0.8 * t) + fwd * (-0.32 * t * t) for t in [i / 8 - 1 for i in range(17)]]
    k.tag(a4.tube(k, pts, 0.025, 0.025, bowm, name="bow"), "hero")
    strm = k.emission("string", (0.95, 0.9, 0.7), 1.5)
    k.tag(a4.tube(k, [pts[0], hR, pts[-1]], 0.006, 0.006, strm, name="string"), "hero")
    hand = hL
    tip = hand + fwd * 3.0 + Vector((0, 0, 0.05))
    k.tag(k.ribbon("arrow_smear", [tuple(hand), tuple(hand.lerp(tip, 0.5)), tuple(tip)], [0.02, 0.09, 0.04],
                   k.emission("smear_white", (0.9, 0.97, 1.0), 2.5), up=(0, -1, 0.3)), "arrow_fx")
    for j in range(3):
        o = Vector((0, 0, 0.1 * (j - 1)))
        k.tag(k.ribbon(f"arrow_trail{j}", [tuple(hand + o), tuple(tip + o * 3)], [0.005, 0.03], cyan, up=(0, -1, 0.3)),
              "arrow_fx")

    # hard cel key (warm) + strong cyan rim from behind, no fill
    k.sun(azimuth=-40, elevation=35, color=(1.0, 0.93, 0.85), strength=5.0)
    k.light("SPOT", (2.5, 3.0, 2.8), color=(0.4, 0.8, 1.0), energy=2500, target=tuple(hp), spot=35)
    k.light("SPOT", (-2.0, 3.0, 2.0), color=(0.5, 0.75, 1.0), energy=1500, target=tuple(hp), spot=35)

    k.camera((1.3, -3.9, 0.85), (-0.1, 0.0, 1.1), lens=35)
    k.post(posterize=8, ink=1.0, bloom=0.25, bloom_threshold=1.4, vignette=0.2, saturation=1.15, contrast=8)
