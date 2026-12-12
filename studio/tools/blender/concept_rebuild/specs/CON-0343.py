"""CON-0343 Brahmashira planar fracture lookdev (Forest ruins, 3D VFX screencast): a rear 3/4 clay viewport view of an
old timber-and-stone fortress gate wall split along a single plane by a passing astra - an emissive cyan-white
fracture seam slicing through it, Voronoi-like chunks drifting apart along the cut, a directional debris wake - on a
deep space-black / charcoal backdrop, framed by a dark viewport UI border with orange highlight buttons."""
TITLE = "Brahmashira planar shockwave slicing a fortress wall (clay viewport)"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Clay-shaded fortress wall / gate mesh being fractured", src="required_assets / story_purpose", tags=["wall"], min=0.12),
    dict(item="Emissive cyan-white planar fracture seam", src="vfx / lighting", tags=["seam"], min=0.01),
    dict(item="Rigid-body chunks and directional debris wake", src="vfx", tags=["debris"], min=0.01),
    dict(item="The astra that cuts the plane", src="story_purpose", tags=["astra"], min=0.002),
    dict(item="Charcoal viewport UI frame with orange highlight buttons", src="style / palette", tags=["ui"], min=0.03),
    dict(item="Rear 3/4 orbit view of the mesh", src="camera", cam=dict(lens_min=24, lens_max=60)),
    dict(item="Flat matte clay viewport lighting plus self-lit cyan plasma rim", src="lighting", visual=True),
    dict(item="Palette charcoal #1E1E1E, neutral grey, space black, cyan #7DF9FF, orange UI", src="palette", visual=True),
]
VISUAL = {6: "partial: matte grey clay on the intact lower half with a hard self-lit cyan-white seam along the cut; the sheared upper chunks fall into dark shadow instead of staying flat-matcap lit",
          7: "partial: charcoal UI border, near-black space backdrop, neutral grey clay and cyan #7DF9FF seam read; orange shows only on one tool button and the timeline bar, and the UI is a thin frame rather than a full Houdini layout (no text, by design)"}


def build(k):
    import math, random
    import bpy
    from mathutils import Vector
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.004, 0.006), horizon=(0.02, 0.02, 0.025), ground=(0.012, 0.012, 0.014), strength=1.0, stars=0.4)
    clay = k.mat("clay", (0.5, 0.5, 0.5), 0.9)
    clay2 = k.mat("clay_dark", (0.36, 0.36, 0.37), 0.9)
    cyan = k.emission("seam_cyan", (0.49, 0.97, 1.0), 14)
    core = k.emission("seam_core", (0.9, 1.0, 1.0), 30)
    # matcap-like flat lighting: soft key + fill + rim, no strong shadows
    k.light("AREA", (-12, -14, 14), (1, 1, 1), 2500, 10, target=(0, 0, 3))
    k.light("AREA", (14, -6, 6), (0.85, 0.9, 1.0), 900, 10, target=(0, 0, 3))
    # wall of chunks: 14 m wide, 7 m high, 1.4 m thick, cut by a tilted plane n.p = 0
    n = Vector((0.35, 0.0, 1.0)).normalized()
    rnd = random.Random(3)
    W, H, T = 14.0, 7.0, 1.4
    x = -W / 2
    wall, debris = [], []
    while x < W / 2:
        w = rnd.uniform(0.6, 1.4)
        z = 0.0
        while z < H:
            h = rnd.uniform(0.5, 1.2)
            c = Vector((x + w / 2, 0, z + h / 2))
            d = n.dot(c - Vector((0, 0, 3.4)))
            m = clay if (int(x * 3) + int(z * 3)) % 3 else clay2
            if d > 0:     # upper half: sheared along the cut, drifting up and away, tumbling
                off = Vector((1.2 + 0.4 * d, 0.6 + 0.3 * d, 0.5 + 0.25 * d)) * (0.6 + rnd.uniform(0, 0.4))
                o = k.box(f"chunk_{len(wall)}", (w * 0.96, T * rnd.uniform(0.8, 1.0), h * 0.96), tuple(c + off), m,
                          rot=(rnd.uniform(-12, 12) * d, rnd.uniform(-12, 12) * d, rnd.uniform(-8, 8) * d))
            else:
                o = k.box(f"chunk_{len(wall)}", (w * 0.98, T, h * 0.98), tuple(c), m)
            wall.append(o)
            z += h
        x += w
    # timber gate beams in the lower half
    wood = k.mat("clay_wood", (0.44, 0.43, 0.42), 0.85)
    for i in range(5):
        wall.append(k.box(f"beam{i}", (0.25, 0.3, 3.0), (-1.2 + i * 0.6, -0.85, 1.5), wood))
    wj = k.join(wall, "wall")
    k.tag(wj, "wall")
    # glowing seam: thin sheet along the cut plane through the wall, plus hot core line
    seam = k.box("seam", (W + 2.5, T + 0.5, 0.12), (0, 0, 3.4), cyan, rot=(0, math.degrees(math.atan2(0.35, 1.0)), 0))
    seam.visible_shadow = False
    sc2 = k.box("seam_core", (W + 3.0, T + 0.6, 0.015), (0, 0, 3.4), core, rot=(0, math.degrees(math.atan2(0.35, 1.0)), 0))
    sc2.visible_shadow = False
    k.tag(seam, "seam"); k.tag(sc2, "seam")
    k.light("AREA", (0, -3, 3.4), (0.49, 0.97, 1.0), 250, 4, target=(0, 0, 3.4))
    # debris wake: small chunks streaming off the cut along the astra direction
    D = []
    for i in range(160):
        t = rnd.uniform(0, 1)
        p = Vector((-W / 2 + t * (W + 10), rnd.uniform(-1.5, 2.5) + t * 2, 3.4 - (-W / 2 + t * W) * 0.35 + rnd.uniform(-0.6, 1.4)))
        s = rnd.uniform(0.05, 0.25)
        D.append(k.box(f"deb{i}", (s, s * 1.3, s * 0.8), tuple(p), clay if i % 4 else cyan, rot=(rnd.uniform(0, 90),) * 3))
    dj = k.join(D, "debris")
    k.tag(dj, "debris")
    # the astra: a glowing arrow flying out the far side along the plane
    a0 = Vector((W / 2 + 4, 1.5, 3.4 - (W / 2 + 4) * 0.35))
    ar = k.arrow(tuple(a0 - Vector((2.4, 0, -0.84))), tuple(a0), r=0.04, m=core, head_m=core)
    k.tag(ar, "astra")
    tr = A.beam(k, "astra_trail", tuple(a0 - Vector((22, 0, -7.7))), tuple(a0 - Vector((2.4, 0, -0.84))), 0.01, 0.12,
                k.glow_falloff("trail_m", (0.49, 0.97, 1.0), 6.0, 1.5))
    k.tag(tr, "astra")
    # grey viewport floor grid
    gm = k.mat("grid_floor", (0.05, 0.05, 0.055), 0.9)
    k.plane("floor", 80, 80, (0, 0, -0.01), gm)
    lm = k.emission("grid_line", (0.12, 0.12, 0.13), 1.0)
    for i in range(-10, 11):
        k.box(f"gx{i}", (40, 0.02, 0.01), (0, i * 2, 0.0), lm)
        k.box(f"gy{i}", (0.02, 40, 0.01), (i * 2, 0, 0.0), lm)
    # camera: rear 3/4, slightly low, orbiting the wall
    cam = Vector((10.5, 14.0, 4.6))
    look = Vector((0.5, 0.2, 3.2))
    k.camera(tuple(cam), tuple(look), lens=30)
    # screencast UI frame near the lens: charcoal border panels + orange buttons
    co = bpy.context.scene.camera
    bpy.context.view_layer.update()
    mw = co.matrix_world
    ui = k.emission("ui_charcoal", (0.012, 0.012, 0.012), 1.0)
    ui2 = k.emission("ui_panel", (0.03, 0.03, 0.032), 1.0)
    org = k.emission("ui_orange", (1.0, 0.35, 0.05), 2.0)
    hw, hh = 0.5 * 36 / 30, 0.5 * 20.25 / 30      # half frame size at 1 m
    U = []

    def panel(name, x0, x1, y0, y1, m):
        o = k.plane(name, (x1 - x0) * hw * 2, (y1 - y0) * hh * 2, (0, 0, 0), m)
        o.location = mw @ Vector(((x0 + x1) * hw, (y0 + y1) * hh, -1.0))
        o.rotation_euler = co.rotation_euler
        U.append(o)
    panel("ui_top", -0.5, 0.5, 0.44, 0.5, ui)
    panel("ui_left", -0.5, -0.4, -0.5, 0.44, ui2)
    panel("ui_bottom", -0.4, 0.5, -0.5, -0.42, ui)
    for i in range(4):
        panel(f"ui_btn{i}", -0.48 + i * 0.07, -0.43 + i * 0.07, 0.453, 0.487, org if i == 1 else ui2)
    for i in range(7):
        panel(f"ui_tool{i}", -0.49, -0.41, 0.36 - i * 0.07, 0.31 - i * 0.07, org if i == 3 else ui)
    panel("ui_timeline", -0.38, 0.12, -0.47, -0.455, org)
    for o in U:
        o.visible_shadow = False
        k.tag(o, "ui")
    k.post(bloom=0.8, bloom_threshold=1.0, contrast=8, vignette=0.0)
