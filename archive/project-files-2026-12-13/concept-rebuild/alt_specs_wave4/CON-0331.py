"""CON-0331 Vanavas forest mood board / chapter-card transition: a locked-off 2D parallax diorama split into three
stacked horizontal panels: storm-grey rain-lashed pines (top), crimson night camp lit by a row of campfire flames
(middle), olive-gold forest clearing with floating slate-blue cards (bottom). Flat cel-shaded 2D look."""
import math
TITLE = "Vanavas mood board: rain pines / crimson campfire night / golden forest panels"
CHECKLIST = [
    dict(item="Storm-grey rain panel with blue pines", src="description / lighting", tags=["rain_band"], min=0.2, where="upper_half"),
    dict(item="Diagonal white rain streaks", src="vfx", tags=["rain"], min=0.005),
    dict(item="Dark crimson night panel with orange campfire flames", src="lighting / vfx", tags=["fire"], min=0.01),
    dict(item="Olive-gold forest clearing panel", src="palette / description", tags=["gold_band"], min=0.2, where="bottom"),
    dict(item="Floating rectangular card overlays", src="vfx", tags=["cards"], min=0.01),
    dict(item="Exile figure (Arjuna) silhouetted by the fire", src="hero focus", tags=["figure"], min=0.001),
    dict(item="Eye-level locked-off diorama framing", src="camera", cam=dict(pitch_min=-3, pitch_max=3)),
    dict(item="Four panel light states: golden haze, storm grey-blue, crimson night with orange fire, slate mist", src="lighting / palette", visual=True),
]
TARGET_CELL = (7, 2)
VISUAL = {7: "partial: three stacked panels give golden forest, storm grey-blue rain and crimson campfire night states; flat emissive 2D cards read clean but simple (no separate slate-mist lakeside panel)"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import bpy
    import _agent5 as A
    rnd = random.Random(331)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), strength=0.0)
    W = 21.4

    def backdrop(nm, z0, z1, bottom, top, tagn, strength=1.0):
        h = z1 - z0
        p = k.plane(nm, W + 2, h, (0, 20, (z0 + z1) / 2), A.gradient_emit(nm + "_m", bottom, top, strength, axis="Y", lo=-h / 2, hi=h / 2, noise=0.15), rot=(90, 0, 0))
        k.tag(p, tagn)
        return p

    def pine(nm, x, z, h, y, m, tagn):
        c = k.cyl(nm, h * 0.28, h, (x, y, z), m, seg=10, r2=0.0, smooth=False)
        c.scale = (1, 0.05, 1)
        k.tag(c, tagn)
        t = k.box(nm + "_t", (h * 0.04, 0.05, h * 0.25), (x, y, z - h * 0.1), m)
        k.tag(t, tagn)

    # ---- top panel: storm rain over slate-blue pines (z 2.1..6)
    backdrop("rain_sky", 2.1, 6.0, (0.12, 0.16, 0.18), (0.38, 0.44, 0.47), "rain_band", 1.0)
    for layer, (y, col) in enumerate(((15, (0.2, 0.26, 0.28)), (10, (0.1, 0.15, 0.17)), (5, (0.03, 0.06, 0.07)))):
        m = k.emission(f"rpine{layer}", col, 1.0)
        for i in range(14):
            x = -11 + i * 1.7 + rnd.uniform(-0.5, 0.5)
            pine(f"rp{layer}_{i}", x, 2.3 + layer * 0.05, rnd.uniform(1.8, 3.4) - layer * 0.3, y, m, "rain_band")
    k.tag(k.box("rain_meadow", (W + 2, 3, 0.9), (0, 3, 2.5), k.emission("rmeadow", (0.05, 0.08, 0.08), 1.0)), "rain_band")
    rain_m = k.emission("rain_m", (0.85, 0.9, 0.95), 2.0)
    for i in range(240):
        x = rnd.uniform(-11, 11); z = rnd.uniform(2.3, 5.8)
        k.tag(k.box(f"rain{i}", (0.022, 0.01, rnd.uniform(0.3, 0.7)), (x, 1.0, z), rain_m, rot=(0, -20, 0)), "rain")

    # ---- middle panel: crimson night camp, row of campfire flames (z -1.9..1.9)
    backdrop("night_sky", -1.9, 1.9, (0.05, 0.004, 0.01), (0.2, 0.015, 0.03), "night_band", 1.0)
    trunk = k.emission("trunk_m", (0.05, 0.005, 0.01), 1.0)
    for i in range(16):
        x = -10.5 + i * 1.4 + rnd.uniform(-0.3, 0.3)
        k.tag(k.box(f"trunk{i}", (rnd.uniform(0.15, 0.35), 0.05, 3.8), (x, 12, 0), trunk), "night_band")
    k.tag(k.box("log_row", (16, 0.3, 0.25), (0, 4, -1.2), k.emission("log_m", (0.25, 0.04, 0.02), 1.0)), "night_band")
    k.tag(k.box("night_ground", (W + 2, 3, 0.7), (0, 3, -1.55), k.emission("ng_m", (0.06, 0.01, 0.01), 1.0)), "night_band")
    fo = k.emission("flame_o", (1.0, 0.35, 0.05), 6.0)
    fy = k.emission("flame_y", (1.0, 0.85, 0.3), 10.0)
    for i in range(9):
        x = -7.5 + i * 1.9 + rnd.uniform(-0.3, 0.3); h = rnd.uniform(0.9, 1.9)
        o = k.cyl(f"flame{i}", 0.35, h * 1.3, (x, 3.8, -1.15), fo, seg=10, r2=0.0)
        o.scale = (1, 0.1, 1)
        k.tag(o, "fire")
        y = k.cyl(f"flamey{i}", 0.13, h * 0.55, (x, 3.6, -1.15), fy, seg=10, r2=0.0)
        y.scale = (1, 0.1, 1)
        k.tag(y, "fire")
    for i in range(40):
        k.tag(k.sphere(f"ember{i}", 0.03, (rnd.uniform(-8, 8), 3.5, rnd.uniform(-0.6, 1.6)), fy, seg=6), "fire")
    # exile figure seated by the fire (flat silhouette)
    sil = k.emission("fig_m", (0.01, 0.0, 0.0), 1.0)
    for nm, sz, loc in (("fig_body", (0.55, 0.05, 0.8), (-3.0, 2.5, -0.95)), ("fig_head", (0.28, 0.05, 0.3), (-3.0, 2.5, -0.38)),
                        ("fig_bow", (0.04, 0.05, 1.3), (-2.65, 2.5, -0.75))):
        k.tag(k.box(nm, sz, loc, sil), "figure")

    # ---- bottom panel: olive-gold forest clearing with floating slate-blue cards (z -6..-2.1)
    backdrop("gold_sky", -6.0, -2.1, (0.06, 0.05, 0.01), (0.3, 0.25, 0.05), "gold_band", 1.0)
    for layer, (y, col) in enumerate(((14, (0.2, 0.17, 0.03)), (9, (0.45, 0.37, 0.07)), (5, (0.9, 0.72, 0.2)))):
        m = k.emission(f"gpine{layer}", col, 1.0)
        for i in range(10):
            x = -6 + i * 1.35 + rnd.uniform(-0.4, 0.4)
            pine(f"gp{layer}_{i}", x, -5.6 + layer * 0.2, rnd.uniform(1.4, 2.6), y, m, "gold_band")
    dark = k.emission("gold_dark", (0.03, 0.03, 0.01), 1.0)
    for x in (-10, -8.6, -7.4, 7.6, 8.8, 10.2):
        k.tag(k.box(f"gtrunk{x}", (0.4, 0.05, 4.2), (x, 2, -4.0), dark), "gold_band")
    k.tag(k.box("gold_ground", (W + 2, 3, 0.8), (0, 3, -5.65), k.emission("gg_m", (0.07, 0.06, 0.015), 1.0)), "gold_band")
    cm = k.emission("card_m", (0.2, 0.35, 0.5), 1.4)
    ce = k.emission("card_edge", (0.6, 0.75, 0.85), 1.5)
    for i in range(8):
        x = -5 + (i % 4) * 2.6 + rnd.uniform(-0.3, 0.3); z = -2.8 - (i // 4) * 1.0 + rnd.uniform(-0.15, 0.15)
        k.tag(k.box(f"card{i}", (0.9, 0.02, 0.6), (x, 0.5, z), cm), "cards")
        k.tag(k.box(f"cardb{i}", (0.96, 0.02, 0.66), (x, 0.55, z), ce), "cards")

    # panel dividers (thin black bars)
    blk = k.emission("bar_m", (0, 0, 0), 1.0)
    for z in (2.0, -2.0):
        k.box(f"divider{z}", (W + 2, 0.05, 0.18), (0, 0.0, z), blk)
    cam = k.camera((0, -40, 0), (0, 0, 0), lens=50)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = W
    k.post(posterize=10, ink=0.6, contrast=6, saturation=1.1, vignette=0.15, bloom=0.3)
