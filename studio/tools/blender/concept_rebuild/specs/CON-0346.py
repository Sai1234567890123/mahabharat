"""CON-0346 Padma prop modelling screencast (3D lookdev, 16:9): a finished multi-layer soft-pink lotus prop (for Krishna,
Lakshmi or palace ponds) with a golden seed-pod bud, tumbled in a dark #303030 Blender-style viewport over a faint grid,
one outer petal picked out with an orange selection outline, a darker header strip and properties side panel framing the
viewport. Three-quarter top-down orbit view, flat matcap-like studio light, no VFX."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Padma lotus prop in the modelling viewport"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Finished multi-petal pink lotus asset as the subject", src="description / required_assets", tags=["lotus"], min=0.08, where="center"),
    dict(item="Central stamen / seed-pod bud", src="description", tags=["bud"], min=0.003),
    dict(item="Orange selection highlight on a petal", src="palette", tags=["selection"], min=0.0008),
    dict(item="Dark grey viewport with faint grid floor", src="palette / lighting", tags=["backdrop"], min=0.3),
    dict(item="Viewport UI chrome (header strip, side panel)", src="art_style / animation", tags=["ui"], min=0.04),
    dict(item="Three-quarter top-down orbit view", src="camera_plan", cam=dict(pitch_max=-25)),
    dict(item="Soft even matcap-like studio shading; dark grey, clay white, lotus pink, orange", src="lighting / palette", visual=True),
]
VISUAL = {6: "pass: soft even matcap-like three-light shading, no VFX; #303030-style grey viewport with grid and red/green axes, clay-white outer petals grading to soft pink, orange-gold pod and an orange selection outline; the live-action webcam presenter half is deliberately left out"}
CAM = (0.0, -1.3, 1.4)
LENS = 40


def build(k):
    import bpy
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.03, 0.03), horizon=(0.035, 0.035, 0.035), ground=(0.03, 0.03, 0.03), strength=1.0)
    g = bpy.data.materials.new("viewport_grid")
    g.use_nodes = True
    nt = g.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br.offset = 0.0
    for n, v in (("Scale", 2.0), ("Mortar Size", 0.01), ("Brick Width", 0.5), ("Row Height", 0.5)):
        br.inputs[n].default_value = v
    br.inputs["Color1"].default_value = (0.03, 0.03, 0.03, 1)
    br.inputs["Color2"].default_value = (0.03, 0.03, 0.03, 1)
    br.inputs["Mortar"].default_value = (0.075, 0.075, 0.075, 1)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    k.tag(k.plane("grid_floor", 40, 40, (0, 0, 0), g), "backdrop")
    k.tag(k.plane("backdrop_wall", 40, 20, (0, 6, 4), k.mat("ui_grey", (0.03, 0.03, 0.03), 0.9), rot=(90, 0, 0)), "backdrop")
    # red X / green Y axis lines on the grid
    k.tag(k.plane("axis_x", 40, 0.006, (0, 0, 0.001), k.emission("axx", (0.6, 0.12, 0.12), 0.6)), "backdrop")
    k.tag(k.plane("axis_y", 0.006, 40, (0, 0, 0.001), k.emission("axy", (0.25, 0.5, 0.12), 0.6)), "backdrop")
    pink = k.mat("lotus_pink", (0.78, 0.2, 0.28), 0.45)
    pale = k.mat("lotus_pale", (0.9, 0.62, 0.66), 0.45)
    green = k.mat("sepal_green", (0.1, 0.3, 0.08), 0.6)
    P = []
    for ring, (n, L, tilt, off, m) in enumerate(((10, 0.26, 72, 0.0, pale), (9, 0.24, 48, 0.17, pink), (7, 0.19, 24, 0.31, pink))):
        for i in range(n):
            a = 2 * math.pi * (i + off * n) / n
            p = k.sphere(f"petal{ring}_{i}", 1.0, (0, 0, 0), m, seg=16, scale=(0.36 * L, L, 0.07 * L))
            p.location = (-math.sin(a) * L * 0.75 * math.sin(math.radians(tilt)),
                          math.cos(a) * L * 0.75 * math.sin(math.radians(tilt)),
                          0.08 + L * 0.75 * math.cos(math.radians(tilt)) * 0.9)
            p.rotation_euler = (math.radians(90 - tilt), 0, a)
            P.append(p)
    for i in range(6):
        a = 2 * math.pi * i / 6
        s = k.sphere(f"sepal{i}", 1.0, (math.sin(a) * 0.2, math.cos(a) * 0.2, 0.05), green, seg=12, scale=(0.07, 0.22, 0.015))
        s.rotation_euler = (math.radians(-8), 0, -a)
        P.append(s)
    for o in P:
        k.tag(o, "lotus")
    # orange selection outline: a slightly larger wire shell around the front outer petal
    sel_src = min(P[:10], key=lambda o: o.location.y)
    sel = sel_src.copy()
    sel.data = sel_src.data.copy()
    bpy.context.collection.objects.link(sel)
    sel.name = "selected_petal"
    sel.scale = [v * 1.04 for v in sel_src.scale]
    wm = sel.modifiers.new("wire", "WIREFRAME")
    wm.thickness = 0.006
    sel.data.materials.clear()
    sel.data.materials.append(k.emission("sel_orange", (1.0, 0.45, 0.05), 3.0))
    sel.visible_shadow = False
    k.tag(sel, "selection")
    gold = k.mat("pod_gold", (0.95, 0.55, 0.08), 0.4)
    B = [k.cyl("seed_pod", 0.07, 0.13, (0, 0, 0.12), gold, seg=20, r2=0.09)]
    stm = k.mat("stamen", (1.0, 0.8, 0.2), 0.5)
    for i in range(14):
        a = 2 * math.pi * i / 14
        B.append(k.cyl(f"stamen{i}", 0.006, 0.07, (math.cos(a) * 0.1, math.sin(a) * 0.1, 0.16), stm, seg=6,
                       rot=(math.degrees(-math.sin(a)) * 0.4, math.degrees(math.cos(a)) * 0.4, 0)))
    for o in B:
        k.tag(o, "bud")
    k.light("AREA", (-1.2, -1.0, 2.0), color=(1, 1, 1), energy=120, size=2.5, target=(0, 0, 0.15))
    k.light("AREA", (1.4, -0.4, 1.2), color=(1, 0.95, 0.9), energy=40, size=2.0, target=(0, 0, 0.15))
    k.light("AREA", (0.2, 1.5, 1.0), color=(0.9, 0.95, 1.0), energy=40, size=1.5, target=(0, 0, 0.2))
    cam = k.camera(CAM, (0.0, 0.05, 0.14), lens=LENS)
    # viewport chrome parented to the camera (flat emissive panels just past the near clip)
    d = 0.3
    hw = d * 18 / LENS
    hh = hw * 9 / 16
    ui = k.emission("ui_panel", (0.075, 0.075, 0.075), 1.0)
    ui2 = k.emission("ui_header", (0.11, 0.11, 0.11), 1.0)
    ui_line = k.emission("ui_line", (0.2, 0.2, 0.2), 1.0)
    panels = [("hdr", 2 * hw, 0.08 * hh, (0, hh * 0.96, -d), ui2),
              ("side", 0.24 * hw, 2 * hh, (hw * 0.88, 0, -d), ui),
              ("tools", 0.06 * hw, 1.2 * hh, (-hw * 0.95, hh * 0.25, -d), ui)]
    for j in range(7):
        panels.append((f"row{j}", 0.18 * hw, 0.012 * hh, (hw * 0.88, hh * (0.75 - j * 0.12), -d + 0.0005), ui_line))
    for nm, w, h, loc, m in panels:
        p = k.plane("ui_" + nm, w, h, loc, m)
        p.parent = cam
        p.visible_shadow = False
        k.tag(p, "ui")
    k.post(vignette=0.05, contrast=4)
