"""REF-0183 Indraprastha night skyline in 2.5D matte style (reel 9:16): a low sweeping angle along a lavender-steel truss
bridge spanning toward a dense violet-indigo city of towers and shikharas, a magenta-pink glow on the horizon, a glowing
cyan royal crest on the tallest spire, and a rim-lit Arjuna standing on the bridge. Cool indigo night bounce with
magenta / cyan emissive accents; posterized painterly finish."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Indraprastha violet skyline from the truss bridge"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dense violet-indigo palace city skyline", src="mahabharata_application / palette", tags=["city"], min=0.2),
    dict(item="Lavender-steel truss bridge sweeping into frame", src="start_beats", tags=["bridge"], min=0.08),
    dict(item="Glowing cyan crest on the tallest tower", src="start_beats / vfx", tags=["crest"], min=0.003),
    dict(item="Rim-lit hero on the bridge", src="middle_beats", tags=["arjuna"], min=0.008),
    dict(item="Low angle along the bridge", src="camera_angle", cam=dict(pitch_min=0, pitch_max=25)),
    dict(item="Cool indigo night with magenta / cyan emissive rims", src="lighting", visual=True),
    dict(item="Palette: violet-indigo, lavender steel, electric cyan, neon magenta", src="palette", visual=True),
]
VISUAL = {5: "pass: cool indigo night with a magenta horizon band, cyan spill on the bridge deck and a glowing cyan crest emblem on the tallest spire",
          6: "partial: violet-indigo, lavender steel, electric cyan and magenta all present; the crest bloom posterizes into wide rings, the near right truss reads as a dark blob and Arjuna is a dark silhouette with only faint rims"}


def build(k):
    import math
    import random
    import _s1 as S
    k.render_setup(samples=20, style="painterly", exposure=0.3)
    k.world_sky(zenith=(0.04, 0.03, 0.15), horizon=(0.7, 0.25, 0.55), ground=(0.03, 0.02, 0.08), strength=1.2)
    k.sun(160, 8, (1.0, 0.4, 0.7), 1.5)
    tower = k.mat_noise("tower_m", (0.05, 0.04, 0.14), (0.12, 0.1, 0.28), scale=2, rough=0.7)
    city = k.city_blocks((0, 140), (90, 60), n=220, h=(8, 45), m=tower, seed=4, name="city")
    C = [city]
    win = k.emission("windows", (1.0, 0.55, 0.85), 6)
    C.append(k.motes((0, 130, 18), (80, 50, 16), n=700, r=(0.15, 0.35), color=(1.0, 0.6, 0.9), strength=8, seed=2, name="city_lights"))
    for i, (x, y, h) in enumerate(((-18, 110, 55), (12, 120, 75), (35, 150, 50), (-40, 160, 60))):
        C.append(k.spire((x, y, 0), h=h, r=h * 0.12, m=tower, tiers=9, name=f"spire{i}"))
    S.tag_all(C, "city")
    cm = k.emission("crest_m", (0.1, 0.95, 1.0), 40)
    crest = [k.torus("crest_ring", 6.0, 1.1, (12, 118, 81), cm, rot=(90, 0, 0), seg=48),
             k.light("POINT", (12, 116, 79), (0.1, 0.9, 1.0), 40000, 3)]
    crest.append(k.torus("crest_inner", 2.6, 0.7, (12, 118, 81), cm, rot=(90, 0, 0), seg=32))
    S.tag_all([crest[0], crest[2]], "crest")
    # truss bridge from lower left to mid right
    steel = k.mat("lavender_steel", (0.55, 0.5, 0.8), rough=0.4, metal=0.6)
    B = []
    p0, p1 = (-14, -4, 6), (22, 70, 6)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dx, dy))
    ux, uy = dx / L, dy / L
    nx, ny = uy, -ux
    for s in (-1, 1):
        for zz in (0, 3.5):
            B.append(k.cyl(f"chord{s}{zz}", 0.2, L, (p0[0] + nx * s * 2.2, p0[1] + ny * s * 2.2, p0[2] + zz), steel, seg=8,
                           rot=(-90, 0, -ang)))
    n = 28
    for i in range(n):
        t = i / n
        bx, by = p0[0] + dx * t, p0[1] + dy * t
        for s in (-1, 1):
            B.append(k.cyl(f"post{i}{s}", 0.12, 3.5, (bx + nx * s * 2.2, by + ny * s * 2.2, p0[2]), steel, seg=6))
            B.append(k.cyl(f"diag{i}{s}", 0.1, 4.4, (bx + nx * s * 2.2, by + ny * s * 2.2, p0[2]), steel, seg=6,
                           rot=(-math.degrees(math.atan2(L / n, 3.5)), 0, -ang)))
    B.append(k.box("deck", (4.6, L, 0.3), (p0[0] + dx / 2, p0[1] + dy / 2, p0[2] - 0.15), steel, rot=(0, 0, -ang)))
    S.tag_all(B, "bridge")
    # hero on the bridge, rim lit cyan / magenta
    hx, hy = p0[0] + dx * 0.035, p0[1] + dy * 0.035
    h = k.hero("arjuna", (hx, hy, p0[2]), -ang + 180 + 30, "stand")
    k.light("SPOT", (hx + 6, hy + 8, p0[2] + 4), (0.2, 0.9, 1.0), 3000, 0.4, target=(hx, hy, p0[2] + 1), spot=25)
    k.light("SPOT", (hx - 6, hy + 6, p0[2] + 3), (1.0, 0.2, 0.7), 3000, 0.4, target=(hx, hy, p0[2] + 1), spot=25)
    k.tag(k.plane("river", 600, 600, (0, 100, 0.2), k.mat("river_m", (0.08, 0.04, 0.2), rough=0.08, metal=0.3)), "city")
    k.camera((-14.5, -9, 7.4), (2, 40, 17), lens=24)
    k.post(mist=(30, 200, (0.35, 0.15, 0.45), 0.55), bloom=0.6, bloom_threshold=0.8, kuwahara=4, posterize=14, saturation=1.2,
           contrast=8)
