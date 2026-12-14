"""CON-0220 Extreme wide monumental establishing shot: two tiny champions atop a steel truss gantry over the neon-dusk
arena city of Indraprastha, a blazing electric-cyan arena flame rising behind them. 2.5D painted-matte anime look."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Monumental Truss Gantry Over Neon Arena City"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Monumental steel truss gantry with neon rim lights running into the frame", src="description / lighting_plan", tags=["gantry"], min=0.06),
    dict(item="Two tiny silhouetted champions facing off atop the gantry", src="description", tags=["champions"], min=0.003),
    dict(item="Sprawling dusk arena city with warm window pinpoints far below", src="description / lighting_plan", tags=["city"], min=0.2),
    dict(item="Blazing electric-cyan holographic arena flame", src="lighting_plan", tags=["flame"], min=0.02),
    dict(item="Dramatic canted high-angle extreme wide establishing sweep", src="camera_plan", cam=dict(lens_max=28, z_min=3.5)),
    dict(item="Twilight slate-blue sky and navy shadow pierced by electric-cyan flame and neon truss rims", src="lighting_plan / palette", visual=True),
    dict(item="Stylized 2.5D painted-matte look; champions read as silhouettes against the flame", src="style", visual=True),
]
VISUAL = {
    5: "pass: slate-blue to lavender twilight sky over a navy city with sparse warm window pinpoints far below; the swaying electric-cyan flame column and the cyan/magenta neon strips along the truss carry the light",
    6: "partial: posterize + kuwahara give a painted-matte feel, the far champion is silhouetted against the base of the cyan flame and the near one against the lit deck; the flame column reads as one smooth swaying tongue (a little tentacle-like, no flicker detail) and the gantry dominates more than an extreme-wide would",
}


def build(k):
    import bpy
    import _agent1 as a1
    import _agent5 as a5
    rnd = random.Random(220)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.08, 0.2), horizon=(0.42, 0.36, 0.6), ground=(0.03, 0.03, 0.07), strength=1.0)

    # --- arena city far below (z = -30): lit-window blocks, stepped arena bowl, temple spires on the skyline
    Z = -60.0
    win_m = a1.lit_windows_mat("city_windows", wall=(0.05, 0.05, 0.12), lit=(1.0, 0.6, 0.24), scale=0.15, frac=0.16, strength=3.0)
    ground_m = k.mat("city_ground", (0.05, 0.05, 0.11), rough=0.9)
    FX, FY = 23.0, 78.0                                   # arena / flame centre
    city = [k.plane("city_floor", 600, 600, (0, 150, Z), ground_m)]
    city.append(a5.city_blocks_z(k, (0, 115, Z), (110, 85), n=700, h=(5, 18), m=win_m, avoid=[(FX, FY, 20)], seed=9))
    city.append(a5.city_blocks_z(k, (0, 260, Z), (220, 70), n=380, h=(6, 22), m=win_m, seed=10))
    stone_m = k.mat("arena_stone", (0.12, 0.11, 0.2), rough=0.7)
    for i, (R, h) in enumerate([(19, 1.5), (16.5, 3.0), (14, 4.5), (11.5, 6.0)]):
        city.append(k.torus(f"arena_tier{i}", R, 1.3, (FX, FY, Z + h), stone_m, seg=72, minor=8))
    city.append(k.cyl("arena_floor", 10.5, 1.0, (FX, FY, Z), k.mat("arena_sand", (0.3, 0.32, 0.45), rough=0.9), seg=48))
    spire_m = k.mat("spire_m", (0.07, 0.06, 0.14), rough=0.7)
    for i, (x, y, hh) in enumerate([(-45, 150, 58), (-14, 185, 70), (52, 165, 62), (80, 215, 50), (-85, 210, 46)]):
        city.append(k.spire((x, y, Z), h=hh, r=hh * 0.09, m=spire_m, name=f"spire{i}"))
    pin_a = k.emission("pin_amber", (1.0, 0.6, 0.2), 6.0)
    pin_m = k.emission("pin_mag", (1.0, 0.2, 0.7), 5.0)
    for i in range(70):
        px, py = rnd.uniform(-70, 90), rnd.uniform(35, 200)
        city.append(k.sphere(f"lamp{i}", 1.0, (px, py, Z + rnd.uniform(3, 14)), pin_m if i % 5 == 0 else pin_a, seg=8))
    for o in city:
        if o is not None:
            k.tag(o, "city")

    # --- blazing electric-cyan arena flame: tall soft column + tongues + thin emissive rings (no face-on discs)
    core = k.glow_falloff("flame_core", (0.45, 0.95, 1.0), 1.5, 1.4)
    outer = k.glow_falloff("flame_outer", (0.1, 0.65, 1.0), 1.2, 1.8)
    fl = []
    for j in range(32):                                 # wavering stacked column: tapering, swaying lobes
        zz = 3.0 + j * 2.6
        f = max(0.18, 1.0 - zz / 95.0) ** 0.7
        sway = 2.8 * math.sin(zz / 11.0) + rnd.uniform(-0.8, 0.8)
        fl.append(k.sphere(f"flame_lobe{j}", 9.0 * f, (FX + sway, FY, Z + zz), outer, seg=20, scale=(1, 1, 1.8)))
        if zz < 70:
            fl.append(k.sphere(f"flame_core{j}", 3.6 * f, (FX + sway * 0.8, FY - 2.5, Z + zz), core, seg=16, scale=(1, 1, 2.2)))
    for i in range(9):                                  # flickering tongues around the base, leaning out
        a = 2 * math.pi * i / 9
        hh = rnd.uniform(26, 52)
        t = k.sphere(f"tongue{i}", 3.4, (0, 0, 0), outer, seg=16, scale=(1, 1, hh / 6.8))
        t.location = (FX + 7.5 * math.cos(a), FY + 7.5 * math.sin(a), Z + hh * 0.5)
        t.rotation_euler = (math.radians(12 * math.sin(a)), math.radians(-12 * math.cos(a)), 0)
        fl.append(t)
    ring_m = k.emission("holo_ring", (0.3, 0.92, 1.0), 3.0)
    for i, (R, z) in enumerate([(11.0, 3.0), (8.5, 24.0), (6.0, 45.0)]):
        fl.append(k.torus(f"holo_ring{i}", R, 0.18, (FX, FY, Z + z), ring_m, seg=96, minor=6))
    for o in fl:
        o.visible_shadow = False
        k.tag(o, "flame")
    cl = k.light("POINT", (FX, FY, Z + 18), color=(0.2, 0.85, 1.0), energy=4.0e5, size=6.0)
    cl.visible_camera = False

    # --- monumental steel deck-truss gantry along +Y, deck top at z=0; neon strips along both deck edges
    steel = k.mat("truss_lavender", (0.34, 0.32, 0.5), rough=0.5, metal=0.5)
    deck_m = k.mat("deck_m", (0.5, 0.47, 0.64), rough=0.85)
    cyan_m = k.emission("neon_cyan", (0.2, 0.9, 1.0), 4.0)
    mag_m = k.emission("neon_mag", (1.0, 0.2, 0.75), 3.5)
    Y0, Y1, W = -6.0, 46.0, 3.2
    L_ = Y1 - Y0
    yc = (Y0 + Y1) / 2
    g = [k.box("deck", (W, L_, 0.3), (0, yc, -0.15), deck_m)]
    for sx in (-1, 1):
        g.append(k.box(f"chord_top{sx}", (0.3, L_, 0.3), (sx * W / 2, yc, -0.3), steel))
        g.append(k.box(f"chord_bot{sx}", (0.35, L_, 0.35), (sx * W / 2, yc, -4.0), steel))
        g.append(k.box(f"rail{sx}", (0.06, L_, 0.06), (sx * W / 2, yc, 1.0), steel))
        g.append(k.box(f"neon_top{sx}", (0.1, L_, 0.08), (sx * (W / 2 + 0.17), yc, -0.2), cyan_m))
        g.append(k.box(f"neon_bot{sx}", (0.1, L_, 0.08), (sx * (W / 2 + 0.2), yc, -4.0), mag_m))
        y = Y0
        i = 0
        while y < Y1:
            g.append(k.box(f"vert{sx}_{i}", (0.22, 0.22, 3.7), (sx * W / 2, y, -2.15), steel))
            g.append(k.box(f"post{sx}_{i}", (0.05, 0.05, 1.0), (sx * W / 2, y, 0.5), steel))
            ang = math.degrees(math.atan2(4.0, 3.7)) * (1 if i % 2 == 0 else -1)
            g.append(k.box(f"diag{sx}_{i}", (0.18, 0.18, 5.3), (sx * W / 2, y + 2.0, -2.15), steel, rot=(ang, 0, 0)))
            y += 4.0
            i += 1
    for y in range(int(Y0), int(Y1), 8):
        g.append(k.box(f"cross{y}", (W, 0.2, 0.2), (0, y, -4.0), steel))
    for y in (Y0 + 1.0, Y1 - 1.0):
        for sx in (-1, 1):
            g.append(k.box(f"pylon{y}_{sx}", (1.2, 1.2, 60.0 + 4.0), (sx * 2.2, y, (Z - 4.0) / 2), steel))
    for o in g:
        k.tag(o, "gantry")

    # --- two tiny champions facing off mid-span (one rig + one kit soldier, black silhouettes)
    sil = k.emission("champ_sil", (0.004, 0.005, 0.012), 1.0)
    k.hero("karna", (0.0, 16.0, 0.0), face=180, pose_name="sword_draw", scale=1.0, tag_name="champions", silhouette=sil)
    c2 = k.kit("krk_kaurava_soldier_b", (0.15, 19.0, 0.0), face=0, scale=1.0, m=sil)
    k.tag(c2, "champions")

    # dusk fill: magenta rim from the left, cool slate key from above
    k.sun(azimuth=200, elevation=12, color=(0.75, 0.6, 1.0), strength=0.5, angle=2.0)
    sp = k.light("SPOT", (-10, 8, 8), color=(1.0, 0.3, 0.8), energy=6000, size=1.0, target=(0, 17, 0), spot=50)
    sp.visible_camera = False

    k.camera((-5.0, 4.0, 7.0), (2.0, 30.0, -1.0), lens=24, roll=-10)
    k.post(mist=(40, 220, (0.24, 0.24, 0.46), 0.55), bloom=0.45, bloom_threshold=1.0, posterize=12, kuwahara=3, ink=0.5,
           contrast=8, vignette=0.28, saturation=1.1)
