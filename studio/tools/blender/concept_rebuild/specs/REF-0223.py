"""REF-0223 Padma prop study (reel rebuild, original scene): a multi-layered soft-pink lotus asset (for Krishna / palace
ponds) with a central golden seed-pod bud, inspected in a dark matte-grey viewport-style studio on a faint grid, three-
quarter top-down orbit view, soft studio/matcap-like lighting (9:16)."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Padma Lotus Prop Study"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Finished multi-layered pink lotus asset as the subject", src="end_beats / blender_tasks", tags=["lotus"], min=0.12, where="center"),
    dict(item="Central stamen / seed-pod bud", src="middle_beats", tags=["bud"], min=0.004),
    dict(item="Dark matte grey viewport backdrop with a faint grid floor", src="palette / atmosphere", tags=["backdrop"], min=0.4),
    dict(item="Three-quarter top-down orbit view of the asset", src="camera_angle", cam=dict(pitch_max=-25)),
    dict(item="Soft even studio / matcap-style shading, no VFX", src="lighting / vfx_elements", visual=True),
    dict(item="Blender dark grey, clay white, soft lotus pink, orange accent palette", src="palette", visual=True),
]
VISUAL = {4: "pass: soft even three-light studio shading like a viewport matcap, no VFX",
          5: "pass: dark #303030-like grey with lighter grid lines, clay-white outer petals grading to soft pink, orange-gold seed pod; no presenter/webcam half (deliberately left out)"}
CAM = (0.0, -1.0, 1.35)


def build(k):
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.03, 0.03), horizon=(0.035, 0.035, 0.035), ground=(0.03, 0.03, 0.03), strength=1.0)
    import bpy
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
    br.inputs["Mortar"].default_value = (0.07, 0.07, 0.07, 1)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    k.tag(k.plane("grid_floor", 40, 40, (0, 0, 0), g), "backdrop")
    k.tag(k.plane("backdrop_wall", 40, 20, (0, 6, 4), k.mat("ui_grey", (0.03, 0.03, 0.03), 0.9), rot=(90, 0, 0)), "backdrop")
    # lotus: three rings of cupped petals (outer splayed, inner upright), pink shading to white base
    pink = k.mat("lotus_pink", (0.75, 0.22, 0.3), 0.45)
    pale = k.mat("lotus_pale", (0.9, 0.6, 0.65), 0.45)
    green = k.mat("sepal_green", (0.1, 0.3, 0.08), 0.6)
    P = []
    for ring, (n, L, tilt, off, m) in enumerate(((10, 0.26, 72, 0.0, pale), (9, 0.24, 48, 0.17, pink), (7, 0.19, 24, 0.31, pink))):
        for i in range(n):
            a = 2 * math.pi * (i + off * n) / n
            p = k.sphere(f"petal{ring}_{i}", 1.0, (0, 0, 0), m, seg=16, scale=(0.36 * L, L, 0.07 * L))
            p.location = (-math.sin(a) * L * 0.75 * math.sin(math.radians(tilt)),
                          -math.cos(a) * L * 0.75 * math.sin(math.radians(tilt)) * -1,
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
    gold = k.mat("pod_gold", (0.95, 0.55, 0.08), 0.4)
    B = [k.cyl("seed_pod", 0.07, 0.13, (0, 0, 0.12), gold, seg=20, r2=0.09)]
    for i in range(14):
        a = 2 * math.pi * i / 14
        B.append(k.cyl(f"stamen{i}", 0.006, 0.07, (math.cos(a) * 0.1, math.sin(a) * 0.1, 0.16),
                       k.mat("stamen", (1.0, 0.8, 0.2), 0.5), seg=6, rot=(math.degrees(-math.sin(a)) * 0.4, math.degrees(math.cos(a)) * 0.4, 0)))
    for o in B:
        k.tag(o, "bud")
    k.light("AREA", (-1.2, -1.0, 2.0), color=(1, 1, 1), energy=120, size=2.5, target=(0, 0, 0.15))
    k.light("AREA", (1.4, -0.4, 1.2), color=(1, 0.95, 0.9), energy=40, size=2.0, target=(0, 0, 0.15))
    k.light("AREA", (0.2, 1.5, 1.0), color=(0.9, 0.95, 1.0), energy=40, size=1.5, target=(0, 0, 0.2))
    k.camera(CAM, (0.0, 0.0, 0.17), lens=42)
    k.post(vignette=0.1, contrast=4)
