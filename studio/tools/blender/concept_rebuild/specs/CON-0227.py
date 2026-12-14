"""CON-0227 Sumi-e ink-wash transition: a lone warrior above a vast ink-black army that dissolves into bold
calligraphic dry-brush strokes sweeping across a warm, backlit rice-paper sky over layered misty peaks."""
import math
import pathlib
import random
import sys
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Sumi-e Ink-Wash Battle & Calligraphic Slash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Ink-black warrior and silhouetted battle army mass below", src="description / style", tags=["army"], min=0.05, where="bottom"),
    dict(item="Frame-filling diagonal calligraphic sumi-ink brush strokes across sky", src="description / camera_plan", tags=["brushstrokes"], min=0.08),
    dict(item="Warm backlit rice-paper cream sky and misty parchment ground", src="lighting_plan", tags=["parchment"], min=0.30),
    dict(item="Misty layered ink-wash peaks fading into the paper", src="style / vfx", tags=["peaks"], min=0.06),
    dict(item="Whip-fast diagonal ink-scroll composition", src="camera_plan", cam=dict(lens_max=36)),
    dict(item="Backlit translucent rice-paper cream/ochre glow behind opaque black ink strokes", src="lighting_plan", visual=True),
    dict(item="Traditional Chinese shui-mo / sumi-e ink-wash martial-philosophical aesthetic", src="style / palette", visual=True),
]
VISUAL = {5: "partial: warm ochre glow sits behind the opaque black strokes upper right over cream paper, but it is a soft gradient, not a strong backlit translucency, and most of the paper stays grey-cream",
          6: "pass: layered ink-wash peaks bleeding into paper mist, an ink-black army with banners and elephants, dry-brush strokes rising out of its right wing and a lone swordsman read as a shui-mo scroll; the foreground ground-wash is a heavy flat band that cuts the warrior at the waist"}


def build(k):
    import bpy
    import _agent1 as a1
    import _agent3
    rnd = random.Random(227)
    k.render_setup(samples=20, style="painterly", exposure=0.0, look="AgX - Base Contrast")
    k.world_sky(zenith=(0.80, 0.73, 0.60), horizon=(0.86, 0.79, 0.65), ground=(0.70, 0.63, 0.52), strength=1.0)

    # rice-paper sky: warm ochre backlight glow upper right, cream elsewhere (emission, light independent)
    sky = a1.radial_paper_mat("paper_sky", center_uv=(0.62, 0.45), inner=(1.0, 0.70, 0.34), outer=(0.83, 0.75, 0.60),
                              radius=0.34, strength=1.05, grain=0.06)
    k.tag(k.plane("scroll_sky", 260, 140, (0, 80, 30), sky, rot=(90, 0, 0)), "parchment")
    ground = a1.wash_mat("paper_ground", top=(0.80, 0.74, 0.62), bottom=(0.66, 0.60, 0.50), fade=(0.3, 0.55), streak=0.15,
                         axis="Y")
    k.tag(k.plane("scroll_ground", 260, 200, (0, 60, 0), ground), "parchment")

    # layered ink-wash peaks: each ridge dark at the crest, bleeding into paper mist toward its base
    ridges = [
        (74, -70, 60, [6, 14, 24, 17, 9, 20, 31, 22, 12, 8], (0.50, 0.48, 0.45), 0.0),
        (58, -60, 50, [4, 11, 7, 16, 21, 13, 6, 10, 15, 5], (0.32, 0.31, 0.30), 0.15),
        (44, -45, 45, [10, 6, 3.5, 7, 5, 3, 6, 9, 13, 8], (0.16, 0.155, 0.15), 0.25),
    ]
    for i, (y, x0, x1, top, col, f0) in enumerate(ridges):
        m = a1.wash_mat(f"ridge_ink{i}", top=col, bottom=(0.80, 0.74, 0.62), fade=(f0, 0.95), streak=0.25)
        k.tag(a1.paper_card(k, y, x0, x1, -1.0, top, m, name=f"ridge{i}", seed=i, n=60, rough=0.35), "peaks")

    # the army: ranks of ink-black soldiers, elephants and chariots with a forest of spears and banners
    ink = k.emission("sumi_ink", (0.012, 0.011, 0.010), 1.0)
    for j, (y, kind, n) in enumerate([(26, "krk_kaurava_soldier", 34), (22, "krk_pandava_archer", 30),
                                      (18.5, "krk_kaurava_soldier_b", 26)]):
        k.soldier_line(-22.0, 9.0 + 2 * j, y, n, kind=kind, m=ink, seed=11 + j, jitter=1.2, face=180, tag_name="army")
    for x, y in ((-13, 31), (6, 33)):
        k.tag(k.kit("krk_war_elephant", (x, y, 0), face=200, m=ink), "army")
    k.tag(k.kit("krk_rank_chariot", (-4, 29, 0), face=160, m=ink), "army")
    for i in range(46):
        x = rnd.uniform(-22, 16)
        y = rnd.uniform(18, 30)
        hgt = rnd.uniform(3.0, 5.5)
        lean = rnd.uniform(-6, 6)
        k.tag(k.box(f"spear{i}", (0.06, 0.06, hgt), (x, y, hgt / 2), ink, rot=(0, lean, 0)), "army")
        if i % 4 == 0:
            fl = k.ribbon(f"flag{i}", [(x, y, hgt - 0.1), (x + 0.7, y, hgt - 0.3), (x + 1.4, y, hgt - 0.2)],
                          [0.7, 0.5, 0.08], ink, up=(0, -1, 0))
            k.tag(fl, "army")

    # the right wing of the army dissolves: ink ascends from the ranks as calligraphic dry-brush strokes
    grey = k.emission("dry_brush_grey", (0.16, 0.15, 0.14), 1.0)
    wash = k.emission("wash_grey", (0.40, 0.38, 0.35), 1.0)
    strokes = [
        ([(12, 21, 0.8), (9, 21, 4.0), (1, 21, 8.2), (-9, 21, 10.8), (-18, 21, 11.4)], 3.0, 3),
        ([(16, 22, 1.0), (13, 22, 5.5), (7, 22, 10.2), (-1, 22, 12.6)], 1.7, 4),
        ([(-16, 24, 13.0), (-7, 24, 11.6), (2, 24, 7.6), (7, 24, 4.2)], 1.0, 5),
    ]
    for i, (ctrl, w, sd) in enumerate(strokes):
        for rb in a1.brush_stroke(k, ctrl, w, [ink, grey, wash], bristles=30, seed=sd, name=f"brush{i}",
                                  taper=(0.08, 0.22), dry=0.75):
            k.tag(rb, "brushstrokes")
    # flung ink droplets off the stroke heads (few, small)
    for i in range(22):
        t = rnd.random()
        x = 14 - 28 * t + rnd.uniform(-2, 2)
        z = 1.5 + 10 * math.sin(t * 1.6) + rnd.uniform(-2.0, 2.5)
        d = k.disc(f"inkdot{i}", rnd.uniform(0.06, 0.22), (x, 20.5, z), ink if i % 3 else grey, rot=(90, 0, 0), seg=10)
        d.scale = (1.0, rnd.uniform(0.6, 1.4), 1)
        k.tag(d, "brushstrokes")

    # foreground: a dark ink bank and the lone warrior on it, sword drawn, facing the dissolving army
    bank = a1.wash_mat("bank_ink", top=(0.02, 0.02, 0.02), bottom=(0.10, 0.09, 0.085), fade=(0.0, 0.7), streak=0.3)
    k.tag(a1.paper_card(k, -6.4, -9, 1.5, -2.0, [0.55, 0.95, 0.9, 0.75, 0.5, 0.1, -0.6], bank, name="bank", seed=3, n=40,
                        rough=0.08), "army")
    k.tag(a1.paper_card(k, -6.6, 2, 9, -2.0, [-1.9, -1.2, -0.7, -1.0, -0.2], bank, name="bank_r", seed=4, n=20,
                        rough=0.08), "army")
    hero = k.hero("karna", (-2.7, -6.0, 0.75), face=155, pose_name="sword_draw", tag_name="army", silhouette=ink)
    hero.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    hand = a1.bone_pt(hero, ["hand_fk.R", "hand_ik.R", "hand.R", "forearm_fk.R"], end="tail")
    tip = hand + Vector((1.05, 0.0, 0.75))
    k.tag(k.ribbon("blade", [hand, (hand + tip) / 2, tip], [0.07, 0.06, 0.01], ink, up=(0, -1, 0)), "army")
    k.tag(k.ribbon("blade_edge", [hand + Vector((0.12, -0.01, 0.1)), tip + Vector((0, -0.01, 0))], [0.018, 0.004],
                   k.emission("blade_silver", (0.85, 0.86, 0.88), 1.4), up=(0, -1, 0)), "army")
    # a broad horizontal ground wash under the warrior (one loaded brush pass)
    for rb in a1.brush_stroke(k, [(-7.5, -6.7, 0.35), (-3, -6.7, 0.55), (2.5, -6.7, 0.42), (6.5, -6.7, 0.25)], 0.9,
                              [ink, grey, wash], bristles=24, seed=9, name="groundwash", taper=(0.05, 0.15), dry=0.8):
        k.tag(rb, "brushstrokes")

    k.camera((0.0, -13.0, 1.9), (0.0, 30.0, 2.2), lens=30, shift=(0.0, 0.07))
    k.post(kuwahara=4, grain=0.03, vignette=0.28, tint=(1.0, 0.92, 0.78, 0.12), saturation=0.95, contrast=6)
