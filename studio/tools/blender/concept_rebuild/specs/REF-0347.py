"""REF-0347 as a Mahabharata frame (9:16): the divine-vision mode for Arjuna receiving the Pashupatastra. Shiva in his
Tandava stance as a pitch-black ink silhouette, frontal and symmetrical, glowing white eyes and third eye, hair
flaring like black solar flames, crescent moon, trishul raised in one hand and damaru in the other; behind him an
ochre sun-disc with radiating ink hatch strokes on a crimson-to-violet wash, purple star streaks, and his bare foot
on black water spreading glowing ripple rings."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Tandava vision: ink-black Shiva, white eyes"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Pitch-black full-body dance silhouette, centred", src="art_style / animation_style / lighting",
         tags=["shiva"], min=0.03, where="center"),
    dict(item="Glowing pure-white eyes and third eye", src="lighting / vfx_elements", tags=["eyes"], min=0.0002),
    # min 0.0002: three eye points on a full-body figure at 180x320 ID resolution are only a few pixels each
    dict(item="Trishul and damaru held aloft", src="start_beats / end_beats", tags=["weapons"], min=0.002),
    dict(item="Expanding water ripple rings at the stepping foot", src="end_beats / vfx_elements", tags=["ripples"], min=0.01),
    dict(item="Crosshatched aura strokes and ochre disc behind the figure", src="vfx_elements / art_style", tags=["aura"],
         min=0.05),
    dict(item="Iconic symmetrical frontal staging", src="camera_angle", cam=dict(pitch_min=-6, pitch_max=6)),
    dict(item="Extreme chiaroscuro: black ink against crimson, magenta and burnt-ochre washes, white sparks",
         src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: black ink silhouette (Arjuna rig, no Shiva rig) against a crimson-to-violet wash with an ochre disc and radiating hatch strokes reads strongly; the white eyes are small glints at thumbnail size and the ripple rings are bright and thick in the lower third"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(347)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.0, 0.06), horizon=(0.2, 0.01, 0.02), ground=(0.01, 0.0, 0.0), strength=1.0)
    ink = k.emission("ink", (0.0, 0.0, 0.0), 0.0)
    # crimson -> magenta -> violet wash backdrop with an ochre glow low down
    wash = a4.ramp_mat("wash", [(0.0, (0.9, 0.35, 0.03)), (0.3, (0.75, 0.03, 0.04)), (0.62, (0.55, 0.02, 0.3)),
                                (1.0, (0.12, 0.01, 0.25))], axis="Y", emit=1.6)
    bgp = k.plane("wash", 22, 30, (0, 9, 6), wash, rot=(90, 0, 0))
    bgp.visible_shadow = False
    # Shiva silhouette (Arjuna rig re-skinned pitch black: no Shiva rig exists)
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="arms_raised", silhouette=ink, tag_name="shiva")
    bpy.context.view_layer.update()
    hp = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    hands = [h.rig.matrix_world @ h.pb[f"hand_fk.{s}"].head for s in ("L", "R")]
    hl, hr = sorted(hands, key=lambda v: v.x)
    # flaring flame hair: tapered black tubes radiating from the crown
    for i in range(14):
        a = math.radians(15 + i * 150 / 13)
        d = Vector((math.cos(a), 0, math.sin(a)))
        p0 = hp + Vector((0, 0.05, 0.12))
        L = rnd.uniform(0.5, 0.95)
        pts = [p0 + d * L * t + Vector((0.12 * math.sin(t * 5 + i), 0.05, 0.08 * t)) for t in (0, 0.33, 0.66, 1.0)]
        k.tag(a4.tube(k, pts, 0.05, 0.004, ink, name=f"flame{i}", seg=8), "shiva")
    # crescent moon in the hair
    moon = k.emission("moon", (1.0, 0.95, 0.85), 5)
    mc = hp + Vector((0.17, -0.12, 0.34))
    mo = k.disc("moon", 0.085, tuple(mc), moon, rot=(90, 0, 0), seg=32)
    mo.visible_shadow = False
    k.tag(mo, "eyes")
    k.disc("moon_bite", 0.075, tuple(mc + Vector((0.035, -0.01, 0.025))), ink, rot=(90, 0, 0), seg=32)
    # glowing white eyes + third eye
    eye = k.emission("eye_white", (1.0, 1.0, 1.0), 30)
    f = hp + Vector((0, -0.13, 0.11))
    for sx in (-1, 1):
        k.tag(k.sphere(f"eye{sx}", 0.034, tuple(f + Vector((sx * 0.05, -0.03, 0))), eye, seg=12, scale=(1.6, 0.5, 0.7)), "eyes")
    k.tag(k.sphere("third_eye", 0.026, tuple(f + Vector((0, -0.03, 0.075))), eye, seg=12, scale=(0.6, 0.5, 1.6)), "eyes")
    # trishul in the right-of-frame hand, damaru in the other
    tri = a4.trishul(k, (hr.x, hr.y, hr.z - 1.1), 2.0, ink, name="trishul")
    k.tag(tri, "weapons")
    dam = [k.cyl("dam_a", 0.1, 0.13, (hl.x, hl.y, hl.z + 0.08), ink, r2=0.02, rot=(0, 90, 0)),
           k.cyl("dam_b", 0.1, 0.13, (hl.x, hl.y, hl.z + 0.08), ink, r2=0.02, rot=(0, -90, 0))]
    for o in dam:
        k.tag(o, "weapons")
    # ochre sun-disc behind the head and radiating crosshatch aura strokes
    ochre = k.emission("ochre_disc", (1.0, 0.36, 0.03), 1.1)
    dc = Vector((0, 3.0, hp.z + 0.3))
    k.tag(k.disc("sun_disc", 1.5, tuple(dc), ochre, rot=(90, 0, 0), seg=96), "aura")
    ringm = k.emission("aura_ring", (1.0, 0.85, 0.5), 4)
    k.tag(k.torus("aura_ring", 1.55, 0.03, tuple(dc - Vector((0, 0.02, 0))), ringm, rot=(90, 0, 0), seg=128, minor=6), "aura")
    for i in range(72):
        a = 2 * math.pi * i / 72 + rnd.uniform(-0.02, 0.02)
        d = Vector((math.cos(a), 0, math.sin(a)))
        r0 = 1.65 + rnd.uniform(0, 0.2)
        r1 = r0 + rnd.uniform(0.6, 1.8)
        st = k.ribbon(f"hatch{i}", [tuple(dc + d * r0 - Vector((0, 0.05, 0))), tuple(dc + d * r1 - Vector((0, 0.05, 0)))],
                      [0.035, 0.0], ink, up=(0, 1, 0))
        k.tag(st, "aura")
    for i in range(36):           # cross strokes over the inner wash
        a = 2 * math.pi * i / 36 + 0.04
        d = Vector((math.cos(a), 0, math.sin(a)))
        t = Vector((-d.z, 0, d.x))
        p = dc + d * 2.3 - Vector((0, 0.06, 0))
        k.tag(k.ribbon(f"xh{i}", [tuple(p - t * 0.35), tuple(p + t * 0.35)], [0.02, 0.02], ink, up=(0, 1, 0)), "aura")
    # black water with glowing ripple rings from the planted foot
    water = k.mat("ink_water", (0.004, 0.0, 0.004), rough=0.08, spec=0.6)
    k.plane("water", 40, 40, (0, 0, -0.02), water)
    rip = k.emission("ripple", (1.0, 0.75, 0.45), 2.5)
    for j, r in enumerate((0.45, 0.85, 1.35, 1.95, 2.7)):
        tr = k.torus(f"ripple{j}", r, 0.01 + 0.004 * j, (0.12, -0.1, 0.0), rip, seg=128, minor=6, scale=(1, 0.85, 1))
        tr.visible_shadow = False
        k.tag(tr, "ripples")
    # purple star streaks and white sparks
    k.motes((0, 4.0, 4.5), (5.0, 1.5, 4.0), n=160, r=(0.015, 0.04), color=(0.65, 0.35, 1.0), strength=10, seed=3, name="stars")
    k.motes((0, 1.5, 2.0), (2.5, 1.0, 2.0), n=50, r=(0.01, 0.025), color=(1.0, 0.95, 0.9), strength=12, seed=5, name="sparks")
    k.camera((0, -6.2, 1.55), (0, 0, 1.6), lens=34)
    k.post(bloom=0.35, bloom_threshold=1.2, vignette=0.4, contrast=14, saturation=1.15)
