"""CON-0204 LOOK: a Blender modeling-viewport study for the Hastinapura Sabha. Elevated 3/4 view of a silver-grey clay
fluted column with a carved acanthus capital standing on a charcoal viewport grid, its active edge loops and flute
edges selected in bright orange-amber (Edit Mode). Behind it the finished render takes over: a towering obsidian
colonnade receding into emerald backlit mist toward a throne, crimson-pink lightning cracking overhead (16:9)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Look: Fluted Column in Edit Mode, Emerald Sabha Beyond"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Silver-grey clay fluted column with sculpted capital, the modeling subject", src="description / style",
         tags=["column"], min=0.08, where="center"),
    dict(item="Bright orange-amber active edge-loop selection on the column", src="palette / description",
         tags=["selection"], min=0.004),
    dict(item="Neutral charcoal Blender viewport grid floor", src="palette", tags=["grid_floor"], min=0.1),
    dict(item="Towering stone colonnade and throne of the assembled Sabha hall", src="description / style",
         tags=["colonnade"], min=0.06),
    dict(item="Crackling crimson-pink lightning", src="style vfx", tags=["lightning"], min=0.003),
    dict(item="Elevated 3/4 modeling-view camera", src="camera_plan", cam=dict(pitch_max=-10)),
    dict(item="Neutral clay viewport light on the column against emerald volumetric backlight", src="lighting",
         visual=True),
    dict(item="Charcoal grid, silver-grey clay, orange-amber selection; emerald, obsidian, crimson-pink, ivory-gold",
         src="palette", visual=True),
]
VISUAL = {
    6: "partial: neutral clay viewport light models the grey fluted column well; the emerald backlight reads as flat green mist cards and sky, not true volumetric fog",
    7: "pass: charcoal grid with red/green axes, silver-grey clay and orange-amber edge loops; emerald, obsidian columns and crimson-pink bolts behind; ivory-gold accents barely show and the capital is cropped at the top",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A1
    import _agent3 as A3
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.04, 0.025), horizon=(0.03, 0.16, 0.09), ground=(0.02, 0.02, 0.02), strength=1.0)
    cam = Vector((5.2, -7.2, 5.4))
    # viewport grid: charcoal floor with lighter grid lines and red/green axis lines
    k.tag(k.box("grid_base", (60, 60, 0.1), (0, 10, -0.05), k.mat("viewport_grey", (0.045, 0.045, 0.048), 0.9, spec=0.1)), "grid_floor")
    gl = k.emission("grid_line", (0.16, 0.16, 0.17), 1.0)
    L = []
    for i in range(-14, 15):
        L.append(k.box(f"gx{i}", (28, 0.025, 0.005), (0, i * 1.0 + 4, 0.003), gl))
        L.append(k.box(f"gy{i}", (0.025, 28, 0.005), (i * 1.0, 4, 0.003), gl))
    L.append(k.box("axis_x", (28, 0.04, 0.006), (0, 0, 0.004), k.emission("axis_r", (0.6, 0.12, 0.12), 1.2)))
    L.append(k.box("axis_y", (0.04, 28, 0.006), (0, 4, 0.004), k.emission("axis_g", (0.3, 0.55, 0.12), 1.2)))
    k.tag(k.join(L, "grid_lines"), "grid_floor")
    # clay fluted column: base mouldings, 20 flutes, acanthus-leaf capital, abacus
    clay = k.mat("clay", (0.55, 0.55, 0.56), 0.45, spec=0.5)
    C = [A3.lathe(k, (0, 0, 0), [(0, 0.75), (0.25, 0.75), (0.3, 0.62), (0.45, 0.66), (0.55, 0.52), (0.62, 0.5)], clay, seg=48, name="col_base"),
         k.box("col_plinth", (1.6, 1.6, 0.18), (0, 0, -0.0), clay),
         k.cyl("col_shaft", 0.46, 4.6, (0, 0, 0.62), clay, seg=40, r2=0.42)]
    nf = 20
    for i in range(nf):
        a = 2 * math.pi * i / nf
        C.append(k.cyl(f"fillet{i}", 0.045, 4.6, (math.cos(a) * 0.47, math.sin(a) * 0.47, 0.62), clay, seg=8, r2=0.04))
    ztop = 5.22
    C.append(k.torus("col_astragal", 0.45, 0.05, (0, 0, ztop), clay, seg=40, minor=8))
    C.append(k.cyl("bell", 0.44, 0.95, (0, 0, ztop), clay, seg=40, r2=0.62))
    for row, (zz, n, s) in enumerate(((ztop + 0.15, 8, 0.32), (ztop + 0.45, 8, 0.28))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * row) / n
            lf = k.sphere(f"acanthus{row}_{i}", s, (math.cos(a) * 0.5, math.sin(a) * 0.5, zz + s * 0.6), clay, seg=12,
                          scale=(0.45, 0.25, 1.0))
            lf.rotation_euler = (math.radians(-18) * 0, math.radians(22), a)
            C.append(lf)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        C.append(k.sphere(f"volute{i}", 0.13, (math.cos(a) * 0.68, math.sin(a) * 0.68, ztop + 1.0), clay, seg=12, scale=(1, 0.5, 1)))
    C.append(k.box("abacus", (1.55, 1.55, 0.2), (0, 0, ztop + 1.12), clay))
    k.tag(k.join(C, "column"), "column")
    # Edit Mode selection: orange-amber edge loops, selected flute edges and vertex dots
    om = k.emission("sel_orange", (1.0, 0.42, 0.04), 3.0)
    wm = k.emission("sel_white", (1.0, 0.85, 0.55), 3.0)
    S = []
    for j, zz in enumerate((1.6, 2.9, 4.2)):
        S.append(k.torus(f"loop{j}", 0.5, 0.016, (0, 0, zz), wm if j == 1 else om, seg=64, minor=4))
    for i in range(0, nf, 2):
        a = 2 * math.pi * i / nf
        if math.cos(a - math.radians(-55)) < 0.2:
            continue
        S.append(k.cyl(f"edge{i}", 0.012, 2.6, (math.cos(a) * 0.52, math.sin(a) * 0.52, 1.6), om, seg=4))
        for zz in (1.6, 2.9, 4.2):
            S.append(k.sphere(f"vtx{i}_{zz}", 0.03, (math.cos(a) * 0.52, math.sin(a) * 0.52, zz), om, seg=6))
    sel = k.join(S, "selection")
    sel.visible_shadow = False
    k.tag(sel, "selection")
    # the assembled Sabha: obsidian colonnade receding along +Y into emerald mist, throne at the far end
    obs = k.mat("obsidian", (0.03, 0.04, 0.035), 0.3, spec=0.6)
    gold = k.mat("ivory_gold", (0.8, 0.62, 0.3), 0.35, metal=0.8)
    P = []
    for i in range(7):
        for sx in (-1, 1):
            x, y = sx * 5.5 - 3.0, 10 + i * 6.0
            P.append(k.cyl(f"bcol{i}{sx}", 0.85, 16, (x, y, 0), obs, seg=20))
            P.append(k.box(f"bcap{i}{sx}", (2.2, 2.2, 0.6), (x, y, 16.3), obs))
            P.append(k.torus(f"bring{i}{sx}", 0.9, 0.08, (x, y, 15.4), gold, seg=24, minor=6))
    P.append(k.box("beam_l", (0.9, 46, 1.2), (-8.5, 28, 17.2), obs))
    P.append(k.box("beam_r", (0.9, 46, 1.2), (2.5, 28, 17.2), obs))
    P.append(k.box("dais", (7, 4, 1.2), (-3.0, 52, 0.6), obs))
    P.append(k.box("throne_seat", (2.2, 1.6, 1.0), (-3.0, 52, 1.7), obs))
    P.append(k.box("throne_back", (2.4, 0.4, 4.0), (-3.0, 52.8, 3.2), obs))
    P.append(k.torus("throne_halo", 1.5, 0.1, (-3.0, 52.6, 4.6), gold, rot=(90, 0, 0), seg=40, minor=6))
    k.tag(k.join(P, "colonnade"), "colonnade")
    for i in range(5):
        k.light("POINT", (-3.0, 14 + i * 8, 4), color=(0.15, 1.0, 0.45), energy=1800, size=3)
    k.light("POINT", (-3.0, 56, 6), color=(0.2, 1.0, 0.5), energy=6000, size=4)
    # emerald mist bank: soft noise cards between the columns (no volume)
    fog = A3.noise_emission_mat("emerald_mist", (0.02, 0.25, 0.12), (0.12, 0.7, 0.35), strength=1.0, scale=1.5, alpha=0.45)
    for i in range(5):
        f = k.plane(f"mist{i}", 30, 7, (-3.0, 16 + i * 8, 3.0), fog, rot=(90, 0, 0))
        f.visible_shadow = False
        k.tag(f, "mist")
    # crimson-pink lightning cracking overhead
    lm = k.emission("lightning_m", (1.0, 0.2, 0.45), 3.0)
    # bolts sit low, in front of the first mist card, left of the column (the pitched-down camera crops anything high)
    for j, (p0, p1) in enumerate((((-15, 13, 8.5), (-12, 12, 0.5)), ((-10, 14, 8.0), (-8.5, 13, 2.5)), ((-33, 52, 12), (-28, 49, 3.0)))):
        k.tag(A1.bolt(k, p0, p1, lm, width=0.3, jag=0.14, segs=12, seed=j + 3, branches=3, name=f"bolt{j}",
                      up=tuple(cam - Vector(p0))), "lightning")
    k.light("POINT", (-12, 15, 6), color=(1.0, 0.2, 0.4), energy=2500, size=2)
    # neutral clay viewport key + soft fill on the column (no area light in view)
    k.light("AREA", (6, -4, 10), color=(1.0, 1.0, 1.0), energy=900, size=5, target=(0, 0, 3))
    k.light("AREA", (-6, -6, 4), color=(0.85, 0.88, 0.95), energy=250, size=5, target=(0, 0, 3))
    k.camera(tuple(cam), (-0.6, 3.0, 2.6), lens=30)
    k.post(mist=(14, 60, (0.06, 0.35, 0.2), 0.45), bloom=0.5, bloom_threshold=1.2, contrast=8, saturation=1.1, vignette=0.25)
