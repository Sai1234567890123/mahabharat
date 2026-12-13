"""CON-0227 Sumi-e ink-wash transition: silhouetted battle mass dissolving into bold calligraphic brush strokes across sky."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Sumi-e Ink-Wash Battle & Calligraphic Slash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Ink-black warrior and silhouetted battle army mass below", src="description / style", tags=["army"], min=0.05, where="bottom"),
    dict(item="Frame-filling diagonal calligraphic sumi-ink brush strokes across sky", src="description / camera_plan", tags=["brushstrokes"], min=0.08),
    dict(item="Warm backlit rice-paper cream sky and misty parchment ground", src="lighting_plan", tags=["parchment"], min=0.45),
    dict(item="Whip-fast diagonal ink-scroll composition", src="camera_plan", cam=dict(lens_max=36)),
    dict(item="Backlit translucent rice-paper cream/ochre glow behind opaque black ink strokes", src="lighting_plan", visual=True),
    dict(item="Traditional Chinese shui-mo / sumi-e ink-wash martial-philosophical aesthetic", src="style / palette", visual=True),
]
VISUAL = {4: "partial: warm paper glow sits behind opaque black ink strokes and silhouettes, but the paper reads pale grey-cream with little ochre and no visible backlit translucency",
          5: "partial: diagonal sumi strokes, splatter and an ink-black army read as an ink-wash scroll; the strokes are uniform 3D ribbons without dry-brush texture or wash gradients"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(227)
    k.render_setup(samples=20, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.74, 0.68, 0.56), horizon=(0.88, 0.80, 0.64), ground=(0.65, 0.58, 0.48), strength=0.95)

    # Warm rice-paper parchment backdrop & misty ground (keeps lower third below white-void threshold)
    paper = k.mat_noise("rice_paper", (0.64, 0.56, 0.44), (0.78, 0.70, 0.56), scale=2.5, rough=0.95, bump=0.15)
    k.tag(k.plane("scroll_ground", 120, 120, (0, 20, 0), paper), "parchment")
    k.tag(k.plane("scroll_sky", 80, 40, (0, 28, 14), k.emission("paper_glow", (0.86, 0.78, 0.62), 1.3), rot=(90, 0, 0)), "parchment")

    # Silhouetted ink-black army mass & foreground lone hero
    ink = k.silhouette_mat("sumi_ink", (0.01, 0.01, 0.012))
    hero = k.hero("karna", (-2.4, 2.2, 0.0), face=-72, pose_name="sword_draw", tag_name="army", silhouette=ink)
    hero.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    k.soldier_line(-8.0, 9.0, 6.5, 14, kind="krk_kaurava_soldier", m=ink, seed=4, jitter=1.4, tag_name="army")
    k.soldier_line(-9.0, 10.0, 9.5, 16, kind="krk_pandava_archer", m=ink, seed=7, jitter=1.6, tag_name="army")

    # Frame-filling calligraphic sumi-ink brush strokes sweeping diagonally across sky
    grey_ink = k.mat("dry_brush", (0.14, 0.13, 0.12), rough=0.95)
    strokes = [
        ([(-6.2, 4.0, 0.4), (-1.5, 4.2, 2.1), (3.5, 4.4, 3.6), (7.5, 4.6, 4.6)], [0.1, 0.78, 0.6, 0.07], ink),
        ([(-5.5, 5.2, 4.2), (-0.8, 5.0, 2.8), (4.2, 4.8, 1.5), (7.2, 4.8, 0.8)], [0.07, 0.6, 0.48, 0.08], ink),
        ([(-4.5, 5.8, 1.5), (0.5, 5.8, 3.0), (5.5, 5.8, 4.2)], [0.05, 0.36, 0.05], grey_ink),
        ([(-3.5, 6.2, 3.8), (1.0, 6.2, 1.8), (6.0, 6.2, 0.6)], [0.04, 0.24, 0.04], grey_ink),
    ]
    for i, (pts, ws, m) in enumerate(strokes):
        rb = k.ribbon(f"brush_{i}", pts, ws, m, up=(0, -1, 0))
        rb.visible_shadow = False
        k.tag(rb, "brushstrokes")
    # Ink splatter dots along diagonal
    for i in range(28):
        ix, iz = rnd.uniform(-5.5, 5.5), rnd.uniform(0.8, 4.5)
        dot = k.disc(f"inkdot_{i}", rnd.uniform(0.03, 0.11), (ix, 4.5, iz), ink if i % 2 == 0 else grey_ink, rot=(90, 0, 0), seg=10)
        dot.visible_shadow = False
        k.tag(dot, "brushstrokes")

    k.sun(azimuth=175, elevation=25, color=(1.0, 0.90, 0.70), strength=2.6, angle=12.0)
    k.camera((0.0, -7.5, 1.4), (0.0, 4.0, 2.0), lens=28)
    k.post(mist=(12, 55, (0.84, 0.76, 0.60), 0.5), kuwahara=6, ink=0.8, ink_color=(0.02, 0.02, 0.02),
           saturation=0.8, contrast=14, vignette=0.22)
