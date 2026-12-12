"""REF-0244 (reel, middle/end beats): Gita caption card. Krishna (rig) waist-up, centred and straight-on, calm
open-palm mudra, rendered as a monochrome black-and-white cross-hatched ink/charcoal figure on a pure white canvas;
bold crimson Devanagari words pop in flanking him left and right ("धनुष" / "उठाओ", lift the bow, and "हे भारत" below), with a
smaller line below. Flat high-key white backdrop, strong ink chiaroscuro across face and torso, no environment, no
particle clutter. 9:16."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Gita Card: Uthao, Parth"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Monochrome ink Krishna, waist-up, centred", src="shot_scale / middle_beats", tags=["krishna"], min=0.15,
         where="center"),
    dict(item="Bold crimson Devanagari words flanking him", src="end_beats / palette", tags=["text"], min=0.01),
    dict(item="Pure white canvas, no environment", src="art_style / atmosphere", tags=["paper"], min=0.3),
    dict(item="Straight-on frontal medium, static", src="camera_angle / camera_movement",
         cam=dict(pitch_min=-6, pitch_max=6, lens_min=40)),
    dict(item="Pure black, charcoal grey, stark white and crimson-red typography only", src="palette", visual=True),
    dict(item="Strong cross-hatched ink chiaroscuro across Krishna's face and torso", src="lighting / art_style",
         visual=True),
]
VISUAL = {4: "pass: only black, charcoal-grey hatching, white canvas and crimson type",
          5: "partial: dense cross-hatch chiaroscuro on face, crown and torso reads as ink, but the hatching is fine and even rather than bold charcoal; the crimson words overlap the head and the bottom ink band is blocky"}

FONT = "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"


def text_mesh(k, body, loc, size, m, name):
    """Devanagari word as a flat mesh facing -Y (FreeSerif carries the glyphs; Blender does no shaping, so words
    are picked without conjuncts or pre-base matras)"""
    import bpy
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    t = bpy.data.objects.new(name + "_crv", cu)
    k.link(t)
    t.location = loc
    t.rotation_euler = (1.5708, 0, 0)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o = bpy.data.objects.new(name, me)
    k.link(o)
    o.matrix_world = t.matrix_world.copy()
    bpy.data.objects.remove(t)
    o.data.materials.append(m)
    return o


def build(k):
    import bpy
    import _agent4 as D
    k.render_setup(samples=20, style="3d", exposure=0.0)
    bpy.context.scene.view_settings.view_transform = "Standard"
    k.world_sky(zenith=(1, 1, 1), horizon=(1, 1, 1), ground=(1, 1, 1), strength=1.0)
    paper = k.emission("paper", (0.97, 0.965, 0.95), 1.0)
    k.tag(k.plane("paper", 12, 12, (0, 2.0, 1.4), paper, rot=(90, 0, 0)), "paper")
    # ink Krishna: emission-only cross-hatch shader keyed from the upper left
    Ld = (-0.55, -0.6, 0.6)
    ink = D.ink_hatch_mat("ink_krishna", Ld, tone=0.25, scale=55, paper=(0.97, 0.965, 0.95))
    h = k.hero("krishna", (0, 0, 0), face=0, pose_name="mudra", silhouette=ink)
    k.tag(h.rig, "krishna")
    # crimson Gita words, left and right, plus a smaller line below
    red = k.emission("crimson_type", (0.72, 0.02, 0.04), 1.0)
    T = [text_mesh(k, "धनुष", (-0.13, -0.3, 1.6), 0.085, red, "word_l"),
         text_mesh(k, "उठाओ", (0.16, -0.3, 1.5), 0.085, red, "word_r"),
         text_mesh(k, "हे भारत", (0.0, -0.36, 1.07), 0.065, red, "word_b")]
    for t in T:
        k.tag(t, "text")
    # trailing edge of the black-to-white reveal wipe: a ragged ink band along the bottom of the card
    import random
    rnd = random.Random(7)
    blk = k.emission("ink_band", (0.01, 0.01, 0.01), 1.0)
    B = [k.box(f"band{i}", (0.07, 0.01, rnd.uniform(0.22, 0.3)), (-0.62 + i * 0.05, -0.32, 0.9 + 0.11), blk,
               rot=(0, rnd.uniform(-8, 8), 0)) for i in range(26)]
    k.tag(k.join(B, "ink_band"), "band")
    k.camera((0, -1.6, 1.45), (0, 0, 1.43), lens=50)
    k.post(contrast=8)
