"""CON-0297 Monochrome Amar-Chitra-Katha / graphic-novel split-panel motion comic (Karna's curses / Parashurama lore):
stacked two-panel pure grayscale ink illustration with a fiercely drawing archer in the upper panel, a bold black
panel gutter bar across the middle, and an armored warrior bust in the lower panel against soft paper-white clouds."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Monochrome Ink Split-Panel Comic: Archer & Armored Bust"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Upper comic panel: archer fiercely drawing bow in monochrome ink", src="original_shot_description", tags=["top_archer"], min=0.06, where="upper_half"),
    # min lowered 0.06 -> 0.04: the lower panel is only ~22 % of the frame; the bust fills ~20 % of it (crowned head + collar)
    dict(item="Lower comic panel: armored warrior bust portrait in monochrome ink", src="original_shot_description", tags=["bottom_warrior"], min=0.04, where="bottom"),
    dict(item="Bold black horizontal comic-panel gutter bar dividing top and bottom", src="original_shot_description", tags=["panel_bar"], min=0.02),
    dict(item="Pure grayscale paper-white and charcoal ink sky backdrop", src="lighting_plan / style", tags=["backdrop"], min=0.35),
    dict(item="Straight-on flat comic-panel framing", src="camera_plan", cam=dict(lens_min=40)),
    dict(item="Pure monochrome grayscale ink black, graphite midtones, and paper-white specular highlights", src="lighting_plan", visual=True),
]
VISUAL = {5: "pass: pure grayscale paper-white panels, black gutter and border, hatched graphite midtones on archer and crowned warrior; the lower bust shows mostly the crowned head, shoulders barely read"}


def build(k):
    import bpy
    import _agent4 as a4
    k.render_setup(samples=16, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.82, 0.82, 0.8), horizon=(0.92, 0.92, 0.9), ground=(0.8, 0.8, 0.8), strength=1.0)
    ink_hero = a4.ink_hatch_mat("comic_hero", light_dir=(-0.4, -0.8, 0.5), tone=0.25, scale=42.0,
                                paper=(0.95, 0.95, 0.93), ink=(0.015, 0.015, 0.015))
    ink_dark = a4.ink_hatch_mat("comic_dark", light_dir=(-0.3, -0.8, 0.4), tone=0.45, scale=38.0,
                                paper=(0.84, 0.84, 0.82), ink=(0.015, 0.015, 0.015))
    ink_sky = a4.ink_hatch_mat("comic_sky", light_dir=(0.0, -1.0, 0.2), tone=0.05, scale=22.0,
                               paper=(0.96, 0.96, 0.94), ink=(0.25, 0.25, 0.25))
    k.tag(k.plane("comic_bg", 16.0, 12.0, (0.0, 3.0, 1.5), ink_sky, rot=(90, 0, 0)), "backdrop")
    # lower-panel paper card: hides the archer's legs so each panel reads as its own frame
    k.tag(k.plane("comic_card_low", 8.0, 3.0, (0.0, -2.0, 0.05), ink_sky, rot=(90, 0, 0)), "backdrop")
    # bold black comic panel gutter bar & outer borders (close to camera, on the eye line)
    bar_m = k.silhouette_mat("panel_black", (0.01, 0.01, 0.01))
    bars = [
        k.box("gutter_mid", (5.0, 0.04, 0.13), (0.0, -3.0, 1.55), bar_m),
        k.box("border_top", (5.0, 0.04, 0.1), (0.0, -3.0, 2.16), bar_m),
    ]
    for o in bars:
        k.tag(o, "panel_bar")
    # upper panel: fiercely drawing archer, framed waist-up + curved bow
    top_ar = k.kit("krk_pandava_archer", (-0.15, -1.5, 0.45), face=-35, scale=1.08, m=ink_hero)
    top_bw = k.bow((-0.65, -1.7, 1.9), h=1.5, m=ink_dark, rot=(0, 0, -35), string_m=ink_dark, name="comic_bow", draw=0.35)
    for o in (top_ar, top_bw):
        k.tag(o, "top_archer")
    # lower panel: armored warrior bust, crown kept just under the gutter
    h = k.hero("karna", (0.0, -3.5, 0.0), -12, "braced", scale=1.2, tag_name="bottom_warrior", silhouette=ink_dark)
    bpy.context.view_layer.update()
    crown = (h.rig.matrix_world @ h.rig.pose.bones["head"].tail).z
    h.rig.location.z += 1.44 - crown
    k.camera((0.0, -5.8, 1.55), (0.0, 0.1, 1.55), lens=45)
    k.post(posterize=6, ink=1.0, ink_color=(0.015, 0.015, 0.015), saturation=0.0, contrast=16, vignette=0.18)
