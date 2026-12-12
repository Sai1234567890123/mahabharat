"""REF-0254 (reel, middle beats): promo-teaser card. Krishna (rig) as a black-and-white pen-and-ink drawing on a
spiral-notebook page, locked frontal medium bust, a cosmic ink mandala halo behind his head, a crimson aura licking
up behind his shoulders, and harsh modern glitch compositing over the drawing: neon-cyan scanline bars, red slices
and a few HUD tick marks. Our own Krishna and kit only; no reel text or designs. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Teaser: Ink Krishna, Glitched"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Pen-and-ink Krishna, medium bust, centred", src="art_style / shot_scale", tags=["krishna"], min=0.15,
         where="center"),
    dict(item="Cosmic mandala halo behind him (ink line-art)", src="blender_tasks", tags=["mandala"], min=0.03),
    dict(item="Cyan scanline glitch bars and red overlays over the drawing", src="middle_beats / vfx",
         tags=["glitch"], min=0.015),
    dict(item="Spiral-notebook page (white paper, ruled lines, wire coil)", src="art_style", tags=["paper"], min=0.25),
    dict(item="Wire spiral binding along the page edge", src="art_style", tags=["spiral"], min=0.004),
    dict(item="Locked frontal medium bust", src="camera_angle", cam=dict(pitch_min=-6, pitch_max=6, lens_min=40)),
    dict(item="Stark black ink, notebook white, blood crimson, neon cyan, burnt orange", src="palette", visual=True),
    dict(item="High-contrast B&W ink chiaroscuro cut by red duotone and cyan glitch", src="lighting / atmosphere",
         visual=True),
]
VISUAL = {
    6: "pass: black ink hatch Krishna on notebook white, crimson and burnt-orange aura flames, neon-cyan and red glitch bars",
    7: "partial: crisp B&W hatch chiaroscuro with red aura and cyan bars; no full red duotone or white-flash beat in a single still",
}


def build(k):
    import bpy
    import _agent3 as A3
    import _agent4 as D
    rnd = random.Random(254)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    bpy.context.scene.view_settings.view_transform = "Standard"
    k.world_sky(zenith=(1, 1, 1), horizon=(1, 1, 1), ground=(1, 1, 1), strength=1.0)
    paper_c = (0.95, 0.94, 0.9)
    paper = k.emission("paper", paper_c, 1.0)
    P = [k.plane("page", 3, 4, (0, 0.6, 1.5), paper, rot=(90, 0, 0))]
    rule = k.emission("rule", (0.55, 0.7, 0.85), 1.0)
    for i in range(30):
        P.append(k.box(f"rule{i}", (2.0, 0.002, 0.003), (0.1, 0.59, 0.75 + i * 0.055), rule))
    P.append(k.box("margin", (0.004, 0.002, 3.0), (-0.24, 0.589, 1.5), k.emission("margin_m", (0.8, 0.15, 0.15), 1.0)))
    k.tag(k.join(P, "paper"), "paper")
    # wire coil along the left page edge, with punched holes
    wire = k.mat("wire", (0.25, 0.25, 0.27), 0.3, metal=1.0)
    hole = k.emission("hole", (0.1, 0.1, 0.1), 1.0)
    S = []
    for i in range(22):
        z = 0.85 + i * 0.06
        S.append(k.torus(f"coil{i}", 0.03, 0.004, (-0.36, 0.58, z), wire, rot=(75, 0, -10), seg=24, minor=6))
        S.append(k.disc(f"hole{i}", 0.009, (-0.335, 0.585, z - 0.01), hole, rot=(90, 0, 0), seg=12))
    k.tag(k.join(S, "spiral"), "spiral")
    # ink Krishna (emission cross-hatch shader keyed from upper left)
    ink = D.ink_hatch_mat("ink_krishna", (-0.55, -0.6, 0.6), tone=0.3, scale=60, paper=paper_c)
    h = k.hero("krishna", (0, 0, 0), face=0, pose_name="stand", silhouette=ink)
    k.tag(h.rig, "krishna")
    # cosmic mandala halo: concentric ink rings, petal ring, ray spokes, star dots
    blk = k.emission("ink_line", (0.02, 0.02, 0.02), 1.0)
    c = (0, 0.3, 1.72)
    M = []
    for r in (0.2, 0.24, 0.33, 0.36, 0.45):
        M.append(k.torus(f"ring{r}", r, 0.0035, c, blk, rot=(90, 0, 0), seg=96, minor=4))
    for i in range(24):
        a = 2 * math.pi * i / 24
        M.append(k.torus(f"petal{i}", 0.045, 0.003, (c[0] + math.cos(a) * 0.285, c[1], c[2] + math.sin(a) * 0.285), blk,
                         rot=(90, 0, 0), seg=24, minor=4, scale=(1.0, 1.0, 1.0)))
        r0, r1 = 0.37, 0.44 + 0.03 * (i % 2)
        M.append(k.ribbon(f"ray{i}", [(c[0] + math.cos(a) * r0, c[1], c[2] + math.sin(a) * r0),
                                      (c[0] + math.cos(a) * r1, c[1], c[2] + math.sin(a) * r1)], [0.006, 0.002], blk,
                          up=(0, 1, 0)))
    for i in range(70):
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.47, 0.75)
        M.append(k.sphere(f"star{i}", rnd.uniform(0.003, 0.008), (c[0] + math.cos(a) * r, c[1] + 0.01, c[2] + math.sin(a) * r),
                          blk, seg=6))
    k.tag(k.join(M, "mandala"), "mandala")
    # crimson aura licking up behind his shoulders (red overlay beat)
    red = k.emission("aura_red", (0.75, 0.02, 0.04), 1.0)
    org = k.emission("aura_org", (0.95, 0.35, 0.05), 1.0)
    F = []
    for i in range(8):
        x = -0.32 + i * 0.09
        F.append(A3.flame_shape(k, f"aura{i}", (x, 1.15), 0.45 + 0.2 * math.cos(x * 4), 0.09, red, sway=0.3,
                                phase=i * 1.1, lean=-x * 0.5, y=0.2))
        F.append(A3.flame_shape(k, f"auro{i}", (x, 1.15), 0.22 + 0.1 * math.cos(x * 4), 0.05, org, sway=0.35,
                                phase=i * 1.1 + 0.4, lean=-x * 0.5, y=0.19))
    for o in F:
        k.tag(o, "aura")
    # glitch compositing: neon-cyan scanline bars, red slices, HUD ticks (thin cards just in front of the drawing)
    cyan = k.emission("glitch_cyan", (0.0, 0.95, 1.0), 2.5)
    crim = k.emission("glitch_red", (0.9, 0.03, 0.06), 2.0)
    G = []
    for i in range(10):    # keep the face band (z 1.5-1.8) clear so Krishna reads at thumbnail size
        z = rnd.choice((rnd.uniform(1.1, 1.48), rnd.uniform(1.82, 2.05)))
        w = rnd.uniform(0.08, 0.4)
        G.append(k.box(f"scan{i}", (w, 0.001, rnd.uniform(0.002, 0.007)), (rnd.uniform(-0.25, 0.25), -0.3, z),
                       cyan if i % 3 else crim))
    for i, z in enumerate((1.2, 1.95)):
        G.append(k.box(f"slab{i}", (0.6, 0.001, 0.016), (rnd.uniform(-0.1, 0.1), -0.31, z), crim if i == 1 else cyan))
    for i in range(10):
        G.append(k.box(f"tick{i}", (0.012, 0.001, 0.003), (0.2, -0.3, 1.9 - i * 0.012), cyan))
    for o in G:
        o.visible_shadow = False
        k.tag(o, "glitch")
    k.camera((0, -1.45, 1.55), (0, 0, 1.55), lens=50)
    k.post(contrast=10, vignette=0.1)
