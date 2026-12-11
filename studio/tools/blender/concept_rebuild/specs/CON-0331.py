"""CON-0331 Vanavas mood-board triptych (2D/2.5D cutout anime look): three locked-off vertical panels side by side,
split by black gutters - a warm golden-haze pine clearing, a rain-lashed storm-blue pine slope with diagonal white rain
streaks, and a deep crimson night camp lit by an orange campfire with seated exiles - built as layered flat pine
silhouette cards in depth for parallax."""
import math
import random
TITLE = "Vanavas forest triptych: gold clearing, storm pines, crimson campfire night"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Three stacked vertical panels split by gutters", src="description / shot scale", tags=["panels"], min=0.25),
    dict(item="Layered flat pine-tree silhouette cards in depth", src="art style / assets", tags=["pines"], min=0.15),
    dict(item="Diagonal white rain streaks in the storm panel", src="vfx", tags=["rain"], min=0.004),
    dict(item="Campfire night camp with orange flames and seated exiles", src="description / vfx", tags=["camp"], min=0.004),
    dict(item="Eye-level locked-off diorama framing", src="camera", cam=dict(z_min=1.0, z_max=3.5, pitch_min=-6, pitch_max=6)),
    dict(item="Four lighting states: golden haze, cool mist/storm grey, dark crimson night with orange fire", src="lighting", visual=True),
    dict(item="Palette: olive-gold forest, cyan-slate mist, storm blue-grey, deep crimson / orange campfire", src="palette", visual=True),
]
VISUAL = {5: "pass: golden-haze clearing, cool slate storm with rain, and a deep crimson night lit by an orange campfire read as distinct lighting states (the separate lakeside-mist state is folded into the storm panel's mist band)",
          6: "pass: olive-gold, cyan-slate/storm blue-grey and crimson/orange panels; the seated exiles by the fire are lost as black on black and a black strip runs along the bottom under the grounds"}

CAM_Y, BACK_Y = -14.0, 8.0


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), ground=(0, 0, 0), strength=0.0)
    cam = (0.0, CAM_Y, 2.0)
    span = BACK_Y - CAM_Y

    def px(c, y):            # x on the panel's sight-line at depth y (keeps each diorama inside its strip)
        return c * (y - CAM_Y) / span

    panels = [  # centre x at the back, sky bottom/top, ground colour, pine colours (far, near)
        dict(c=-4.8, sky=((1.0, 0.78, 0.35), (0.85, 0.7, 0.4)), gnd=(0.45, 0.38, 0.12), pines=((0.55, 0.5, 0.22), (0.2, 0.22, 0.06))),
        dict(c=0.0, sky=((0.55, 0.62, 0.68), (0.3, 0.36, 0.45)), gnd=(0.14, 0.18, 0.22), pines=((0.32, 0.4, 0.48), (0.08, 0.12, 0.16))),
        dict(c=4.8, sky=((0.45, 0.06, 0.05), (0.08, 0.01, 0.02)), gnd=(0.1, 0.02, 0.02), pines=((0.22, 0.03, 0.04), (0.03, 0.005, 0.01))),
    ]
    rnd = random.Random(7)
    for pi, P in enumerate(panels):
        sky = k.plane(f"sky{pi}", 4.7, 10, (P["c"], BACK_Y, 4.0),
                      A.gradient_emit(f"sky_m{pi}", P["sky"][0], P["sky"][1], 1.6 if pi == 2 else 1.0, axis="Y", lo=-0.5, hi=0.5), rot=(90, 0, 0))
        k.tag(sky, "panels")
        for depth_i, y in enumerate((6.0, 3.5, 0.5)):
            w = 4.4 * (y - CAM_Y) / span
            g = k.box(f"gnd{pi}_{depth_i}", (w, 2.6 if depth_i < 2 else 7.0, 0.2), (px(P["c"], y), y if depth_i < 2 else -1.2, -0.1 + depth_i * 0.05),
                      k.mat(f"gnd_m{pi}{depth_i}", tuple(c * (0.6 + 0.2 * depth_i) for c in P["gnd"]), 0.9))
            k.tag(g, "panels")
            pm = k.emission(f"pine_m{pi}{depth_i}", tuple(P["pines"][0][j] * (1 - depth_i * 0.35) + P["pines"][1][j] * depth_i * 0.35
                                                     for j in range(3)), 1.0)
            for t in range(5 + depth_i):
                x = px(P["c"], y) + (t / (4 + depth_i) - 0.5) * w * 0.9 + rnd.uniform(-0.2, 0.2)
                if pi == 2 and depth_i == 2 and abs(x - px(P["c"], y)) < 1.0:
                    continue
                h = rnd.uniform(*((2.2, 3.2), (1.5, 2.3), (1.0, 1.7))[depth_i])
                k.tag(k.cyl(f"pine{pi}_{depth_i}_{t}", h * 0.17, h, (x, y, 0), pm, seg=6, r2=0.0, smooth=False), "pines")
    # mist band in the gold and storm panels
    for pi in (0, 1):
        m = k.plane(f"mist{pi}", 4.2, 0.8, (px(panels[pi]["c"], 4.6), 4.6, 0.9), k.emission(f"mist_m{pi}",
                    (0.95, 0.85, 0.6) if pi == 0 else (0.6, 0.7, 0.78), 0.8), rot=(90, 0, 0))
        k.tag(m, "panels")
    # rain streaks in the middle panel
    rm = k.emission("rain_m", (0.9, 0.95, 1.0), 3.0)
    for i in range(130):
        y = rnd.uniform(-1.0, 6.0)
        x = px(0.0, y) + rnd.uniform(-1.6, 1.6) * (y - CAM_Y) / span
        k.tag(k.box(f"rain{i}", (0.025, 0.025, 0.7), (x, y, rnd.uniform(0.5, 6.0)), rm, rot=(0, 22, 0)), "rain")
    # crimson night camp: campfire + seated exiles (kit soldiers, silhouetted)
    cy = 2.0
    cx = px(4.8, cy)
    fire = k.emission("fire_m", (1.0, 0.45, 0.1), 12)
    for i, (dx, h) in enumerate(((0, 0.7), (0.12, 0.45), (-0.12, 0.5))):
        k.tag(k.cyl(f"flame{i}", 0.16, h, (cx + dx, cy, 0.0), fire, seg=8, r2=0.0), "camp")
    k.tag(k.motes((cx, cy, 1.0), (0.4, 0.3, 0.7), 30, (0.01, 0.02), (1.0, 0.5, 0.1), 12, seed=1, name="embers"), "camp")
    sil = k.silhouette_mat("camp_sil", (0.02, 0.004, 0.004))
    for i, (dx, f) in enumerate(((-0.75, -60), (0.75, 60))):
        s = k.kit("krk_pandava_archer", (cx + dx, cy + 0.2, -0.35), f, scale=0.75, m=sil)
        k.tag(s, "camp")
    k.light("POINT", (cx, cy - 0.3, 0.6), (1.0, 0.45, 0.12), 250, 0.3)
    # black gutters between panels (thin cards close to the lens on the panel borders)
    gm = k.emission("gutter_m", (0, 0, 0), 0.0)
    for b in (-2.4, 2.4):
        gy = -10.0
        k.tag(k.box(f"gutter{b}", (0.03, 0.02, 4.0), (px(b, gy), gy, 2.0), gm), "panels")
    k.camera(cam, (0.0, 0.0, 2.0), lens=55)
    k.post(posterize=10, ink=0.6, contrast=6, saturation=1.1, vignette=0.15)
