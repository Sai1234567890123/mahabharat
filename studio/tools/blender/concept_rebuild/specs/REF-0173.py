"""REF-0173 Agneyastra vs Varunastra layout pass (reel 9:16, anime production layout / genga look): on paper-white
with a graphite perspective floor grid, a pale line-art Arjuna braces as a saturated orange fire spiral (Agneyastra)
crashes into a fan of jagged cyan ice crystals (Varunastra) above him, grey layout debris blocks flying. Flat cel-FX
colour coding on white, ink outlines from post. Original staging."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Astra clash layout: fire spiral vs ice crystals"
TARGET_CELL = (0, 5)
CHECKLIST = [
    dict(item="Line-art warrior bracing in the clash", src="start_beats / mahabharata_application", tags=["arjuna"], min=0.03),
    dict(item="Saturated orange fire spiral / flame slashes", src="vfx_elements / palette", tags=["fire"], min=0.05),
    dict(item="Jagged cyan ice crystal array", src="vfx_elements / palette", tags=["ice"], min=0.05),
    dict(item="Graphite perspective layout grid on paper white", src="art_style", tags=["grid"], min=0.1),
    dict(item="Grey-blocked flying debris", src="start_beats", tags=["debris"], min=0.01),
    dict(item="Wide extreme-perspective layout framing", src="camera_angle", cam=dict(lens_max=24)),
    dict(item="Flat layout light, orange / cyan / pink cel-FX colour coding on white", src="lighting / palette", visual=True),
]
VISUAL = {6: "pass: flat layout light on off-white paper with a graphite perspective grid; saturated orange/red fire spiral, cyan ice fan and a pink beam colour-code the clash; ink outlines; Arjuna rendered as pale clay line-art (no pencil genga texture)"}


def build(k):
    import math
    import random
    import _s1 as S
    sc = k.render_setup(samples=20, style="anime", exposure=0.0)
    sc.view_settings.view_transform = "Standard"
    k.world_sky(zenith=(0.72, 0.72, 0.7), horizon=(0.8, 0.79, 0.76), ground=(0.7, 0.7, 0.68), strength=1.0)
    k.sun(-30, 55, (1, 1, 1), 1.5)
    paper = k.emission("paper", (0.62, 0.62, 0.6), 1.0)
    G = [k.plane("paper_floor", 80, 80, (0, 20, 0), paper)]
    ink = k.emission("graphite", (0.25, 0.25, 0.3), 1.0)
    for i in range(-10, 11):
        G.append(k.box(f"gx{i}", (0.03, 60, 0.005), (i * 1.5, 20, 0.01), ink))
    for j in range(0, 30):
        G.append(k.box(f"gy{j}", (40, 0.03, 0.005), (0, -5 + j * 1.5, 0.01), ink))
    S.tag_all(G, "grid")
    clay = k.mat("clay_white", (0.85, 0.86, 0.9), rough=0.8)
    h = k.hero("arjuna", (-0.3, 1.2, 0), 160, "braced")
    S.silhouette(h, clay)
    # fire spiral from upper left
    F = []
    for j, (c, w) in enumerate((((1.0, 0.22, 0.0), 1.1), ((1.0, 0.5, 0.05), 0.55))):
        pts = [(-5 + t * 0.32 + math.cos(t * 0.6) * (2.2 - t * 0.08), 6 + math.sin(t * 0.6) * 0.6, 7.5 - t * 0.22 + math.sin(t * 0.6) * (2.2 - t * 0.08))
               for t in range(24)]
        F.append(k.ribbon(f"fire_spiral{j}", pts, [w * (0.3 + 0.7 * math.sin(math.pi * i / 23)) for i in range(24)],
                          k.emission(f"fire_m{j}", c, 1.6), up=(0, 1, 0)))
    for i in range(5):
        F.append(k.sphere(f"fire_blob{i}", 0.6 + 0.2 * i, (0.3 + i * 0.4, 6.2, 4.0 + (i % 2) * 0.6),
                          k.emission("fire_blob_m", (1.0, 0.3, 0.0), 1.6), seg=16, scale=(1, 0.5, 0.8)))
    S.tag_all(F, "fire")
    # ice crystal fan from the right
    rnd = random.Random(3)
    cy = k.emission("ice_m", (0.0, 0.6, 0.95), 1.4)
    cy2 = k.emission("ice_m2", (0.3, 0.85, 1.0), 1.4)
    I = []
    for i in range(22):
        L = rnd.uniform(1.5, 4.0)
        a = rnd.uniform(-60, 60)
        I.append(k.cyl(f"ice{i}", rnd.uniform(0.3, 0.6), L * 1.3, (4.5 + rnd.uniform(-1, 1), 6.5 + rnd.uniform(-1, 1), 4 + rnd.uniform(-1.5, 1.5)),
                       cy if i % 3 else cy2, seg=4, r2=0.0, rot=(rnd.uniform(-30, 30), -90 + a, 0), smooth=False))
    S.tag_all(I, "ice")
    pink = k.emission("pink_beam", (1.0, 0.35, 0.7), 3.0)
    k.tag(k.ribbon("pink_slash", [(-3, 5, 2), (0, 5.5, 3.5), (3, 6, 3)], [0.05, 0.25, 0.02], pink, up=(0, 1, 0)), "fire")
    grey = k.mat("layout_grey", (0.45, 0.45, 0.47), rough=1)
    D = [k.box(f"debris{i}", (rnd.uniform(0.3, 1.0), rnd.uniform(0.3, 0.8), rnd.uniform(0.2, 0.6)),
               (rnd.uniform(-3, 3), rnd.uniform(1, 7), rnd.uniform(0.5, 5)), grey,
               rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90))) for i in range(14)]
    S.tag_all(D, "debris")
    k.camera((0.4, -2.0, 0.5), (0.0, 4, 3.0), lens=18)
    k.post(posterize=10, ink=1.0, ink_color=(0.2, 0.2, 0.25), saturation=1.2, contrast=4)
