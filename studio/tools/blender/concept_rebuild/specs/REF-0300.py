"""REF-0300 typography-only reel: rebuilt as an original minimalist gold-on-black Mahabharata episode title card
(9:16). Warm metallic-gold serif lettering set on the left half of a pitch-black card, with a faint gold
Sudarshana emblem and a few drifting gold flecks. No UI, no captions, nothing of the reel's own text."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Gold-on-Black Episode Title Card: The Vow of Bhishma"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warm metallic-gold serif title lettering, readable at thumbnail size", src="lighting / palette", tags=["title"], min=0.03),
    dict(item="Lettering set on the left half of the card", src="lighting", tags=["title"], min=0.03, where="left"),
    dict(item="Pitch-black card background", src="palette", tags=["backdrop"], min=0.5),
    dict(item="Minimal gold accent: emblem rule and drifting flecks only", src="blender_tasks / atmosphere", tags=["emblem"], min=0.003),
    dict(item="Flat frontal 2D card framing", src="camera_angle", cam=dict(pitch_min=-3, pitch_max=3)),
    dict(item="Pure black with warm gold emissive serif lettering, no 3D environment", src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {5: "pass: pitch-black card, warm emissive gold serif lettering stacked on the left with a faint chakra emblem and sparse flecks; no environment"}

FONT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
FONT_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"


def text(k, body, loc, size, font, m, name, extrude=0.02, align="LEFT", spacing=1.0):
    import bpy
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font if os.path.exists(font) else FONT)
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = extrude * 0.4
    cu.align_x = align
    cu.space_character = spacing
    o = bpy.data.objects.new(name, cu)
    k.link(o)
    o.location = loc
    o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(m)
    return o


def build(k):
    import _agent4 as a4
    rnd = random.Random(1)
    k.render_setup(samples=16, style="3d", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), strength=0.0)
    back = k.mat_noise("black_card", (0.004, 0.004, 0.004), (0.012, 0.011, 0.01), scale=40, rough=0.9, bump=0.05)
    k.tag(k.plane("backdrop", 12, 20, (0, 0.3, 0), back, rot=(90, 0, 0)), "backdrop")
    gold = k.mat("gold_metal", (1.0, 0.72, 0.32), rough=0.25, metal=1.0, emit=(1.0, 0.68, 0.28), emit_strength=1.6)
    T = []
    T.append(text(k, "THE", (-2.25, 0, 2.45), 0.45, FONT, gold, "t_the", spacing=1.3))
    T.append(text(k, "VOW", (-2.3, 0, 1.25), 1.15, FONT_B, gold, "t_vow"))
    T.append(text(k, "OF", (-2.25, 0, 0.6), 0.45, FONT, gold, "t_of", spacing=1.3))
    T.append(text(k, "BHISHMA", (-2.3, 0, -0.35), 0.7, FONT_B, gold, "t_bhishma", spacing=0.95))
    T.append(text(k, "MAHABHARATA  -  EPISODE IV", (-2.25, 0, -0.85), 0.16, FONT, gold, "t_ep", spacing=1.25))
    for o in T:
        k.tag(o, "title")
    # gold rule and a faint Sudarshana emblem upper left, flecks
    em = [k.box("rule", (2.2, 0.02, 0.025), (-1.15, 0, 2.3), gold),
          a4.chakra(k, (-1.75, 0.1, 3.4), 0.38, (-1.75, -10, 3.4), color=(1.0, 0.7, 0.3), strength=2.5, name="emblem_chakra")]
    for o in em:
        k.tag(o, "emblem")
    k.tag(k.motes((-0.6, -0.1, 0.5), (2.2, 0.1, 3.2), n=60, r=(0.004, 0.014), color=(1.0, 0.75, 0.35), strength=6, seed=3,
                  name="emblem_flecks"), "emblem")
    k.light("AREA", (-3.0, -4, 3.5), color=(1.0, 0.85, 0.6), energy=600, size=3, target=(-1, 0, 0.5))
    k.light("AREA", (2.5, -3, -1), color=(1.0, 0.6, 0.3), energy=200, size=2, target=(-1, 0, 0.5))
    k.camera((-0.5, -12, 1.0), (-0.5, 0, 1.0), lens=55)
    k.post(bloom=0.5, bloom_threshold=0.7, vignette=0.2, contrast=6)
