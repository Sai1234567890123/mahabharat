"""CON-0200 LOOK: Kamyaka forest-floor lookdev, locked 90-degree overhead. A weathered, hollow fallen trunk
(silver-taupe deadwood, split open along its top) lies across damp umber soil, ringed by dense sword-fern rosettes,
moss cushions, twigs and copper/russet leaf litter; a lost arrow lies in the leaves. Soft dappled canopy daylight:
warm sunlit pockets on the upper fronds, deep shadow in the undergrowth (canopy gobo above the camera)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Look: Kamyaka Forest Floor"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Weathered hollow fallen tree trunk across the frame", src="description", tags=["log"], min=0.08),
    dict(item="Dense sword-ferns surrounding the trunk", src="description / vfx", tags=["ferns"], min=0.15),
    dict(item="Copper/russet fallen leaf litter and twigs on damp soil", src="description / palette",
         tags=["leaves"], min=0.02),
    dict(item="Moss patches on wood and ground", src="vfx", tags=["moss"], min=0.006),
    dict(item="Locked 90-degree overhead bird's-eye view, no horizon", src="camera_plan", cam=dict(pitch_max=-80)),
    dict(item="Soft dappled canopy daylight: warm pockets on fronds, deep damp shadow", src="lighting", visual=True),
    dict(item="Pine/emerald greens, silver-taupe deadwood, dark umber soil, copper leaves", src="palette", visual=True),
    dict(item="Grounded photoreal micro-scatter (bark fissures, needles, leaves, moss)", src="vfx / art_style",
         visual=True),
]
VISUAL = {
    5: "partial: warm sun pockets on the log top and fronds against deep shadow at the right, but the sun reads as one hard patch more than dappled canopy light",
    6: "pass: emerald fern greens, silver-taupe deadwood, dark umber soil and copper leaf flecks all present",
    7: "partial: dense fern scatter and leaf litter read, but moss is flat round pads and the bark lacks fissures; stylised rather than Megascans photoreal",
}


def leaf_mat(name, color, sss=0.25):
    import bpy
    m = bpy.data.materials.new(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.55
    for key in ("Transmission Weight", "Transmission"):
        if key in b.inputs:
            b.inputs[key].default_value = sss
            break
    return m


def gobo_mat(name, scale=1.4):
    """canopy occluder: opaque dark leaf mass with noise holes (dappled sunlight)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"
    r.color_ramp.elements[1].position = 0.49
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0.02, 0.04, 0.02, 1)
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(r.outputs["Color"], mx.inputs["Fac"])
    nt.links.new(df.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def build(k):
    import bpy
    import _agent1 as A1
    rnd = random.Random(200)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.45, 0.4), horizon=(0.3, 0.38, 0.32), ground=(0.1, 0.1, 0.08), strength=0.6)
    soil = k.mat_noise("soil", (0.04, 0.025, 0.015), (0.1, 0.065, 0.04), scale=9, rough=0.9, bump=0.6)
    k.plane("soil", 30, 30, (0, 0, -0.01), soil)
    # fallen hollow trunk, diagonal, split open along the top
    bark = k.mat_noise("bark", (0.22, 0.2, 0.18), (0.48, 0.45, 0.4), scale=14, rough=0.85, bump=0.9, detail=10)
    rot_core = k.mat_noise("rot", (0.03, 0.02, 0.012), (0.12, 0.07, 0.035), scale=20, rough=0.95, bump=0.8)
    ang = 22
    L = [k.cyl("trunk", 0.42, 4.6, (0, 0, 0), bark, seg=28, r2=0.33, rot=(0, 90, 0))]
    L.append(k.sphere("hollow", 0.34, (0.2, 0, 0.36), rot_core, seg=24, scale=(5.2, 0.62, 0.35)))
    L.append(k.disc("end_rot", 0.3, (-0.002, 0, 0), rot_core, rot=(0, 90, 0)))
    L.append(k.cyl("branch", 0.09, 1.0, (1.4, 0.3, 0.3), bark, seg=10, r2=0.03, rot=(0, 70, 35)))
    log = k.join(L, "log")
    log.location = (-2.2, -0.55, 0.32)
    log.rotation_euler = (0, 0, math.radians(ang))
    k.tag(log, "log")
    # sword-fern rosettes (two opposed fans each), emerald / pine greens with a little transmission
    greens = [leaf_mat(f"fern{i}", c) for i, c in enumerate(((0.03, 0.16, 0.04), (0.05, 0.24, 0.05),
                                                              (0.02, 0.12, 0.05), (0.08, 0.26, 0.06)))]
    F = []
    spots = [(-2.3, 1.3), (-0.6, 1.5), (1.1, 1.6), (2.5, 1.1), (-2.9, -0.2), (2.6, -0.6), (-1.6, -1.6),
             (0.2, -1.5), (1.8, -1.7), (3.2, 0.5), (-3.3, 1.6), (0.4, 0.2), (-0.9, -0.6), (3.0, -1.6), (-3.2, -1.4)]
    for i, (x, y) in enumerate(spots):
        s = rnd.uniform(0.85, 1.3)
        z0 = rnd.uniform(0, 360)
        for j in range(3):
            F.append(k.fern_card((x, y, 0.08 + 0.05 * j), size=s * rnd.uniform(0.8, 1.0), m=rnd.choice(greens),
                                 rot=(90 + rnd.uniform(-12, 12), rnd.uniform(-8, 8), z0 + 120 * j),
                                 seed=i * 3 + j, fronds=7, name=f"fern{i}_{j}"))
    ferns = k.join(F, "ferns")
    k.tag(ferns, "ferns")
    # leaf litter (flat-ish copper/russet/ochre) and needles + twigs
    lv = A1.leaves(k, (0, 0, 0.02), (3.6, 2.1, 0.01), n=420, colors=((0.32, 0.08, 0.02), (0.45, 0.16, 0.04),
                                                                     (0.36, 0.24, 0.07), (0.2, 0.1, 0.04)),
                   size=0.09, seed=4, name="leaves")
    lv.scale = (1, 1, 0.08)
    k.tag(lv, "leaves")
    twig = k.mat("twig", (0.14, 0.1, 0.07), 0.8)
    T = [k.cyl(f"twig{i}", rnd.uniform(0.008, 0.02), rnd.uniform(0.3, 0.9),
               (rnd.uniform(-3.4, 3.4), rnd.uniform(-1.9, 1.9), 0.02), twig, seg=6,
               rot=(0, 90 + rnd.uniform(-5, 5), rnd.uniform(0, 180))) for i in range(45)]
    nd = k.mat("needle", (0.3, 0.2, 0.1), 0.8)
    T += [k.box(f"needle{i}", (0.06, 0.004, 0.004), (rnd.uniform(-3.4, 3.4), rnd.uniform(-1.9, 1.9), 0.012), nd,
                rot=(0, 0, rnd.uniform(0, 180))) for i in range(500)]
    k.tag(k.join(T, "twigs"), "leaves")
    # moss cushions on the trunk and ground
    moss = k.mat_noise("moss", (0.08, 0.2, 0.03), (0.2, 0.35, 0.06), scale=40, rough=0.95, bump=0.8)
    M = []
    for i in range(10):
        t = rnd.uniform(0.3, 4.2)
        a = math.radians(ang)
        M.append(k.sphere(f"mosslog{i}", rnd.uniform(0.12, 0.25),
                          (-2.2 + math.cos(a) * t, -0.55 + math.sin(a) * t + rnd.choice((-0.25, 0.25)), 0.62),
                          moss, seg=12, scale=(1.3, 0.8, 0.3)))
    for i in range(9):
        M.append(k.sphere(f"mossg{i}", rnd.uniform(0.15, 0.3), (rnd.uniform(-3.3, 3.3), rnd.uniform(-1.9, 1.9), 0.0),
                          moss, seg=12, scale=(1.2, 1.0, 0.25)))
    k.tag(k.join(M, "moss"), "moss")
    # a lost arrow in the leaf litter (Vana Parva hunting insert)
    shaft = k.mat("arrow_shaft", (0.5, 0.38, 0.22), 0.5)
    iron = k.mat("arrow_head", (0.2, 0.2, 0.2), 0.35, metal=1.0)
    k.tag(k.arrow((0.9, -0.9, 0.05), (2.0, -0.45, 0.05), r=0.01, m=shaft, head_m=iron, name="arrow"), "arrow")
    # dappled canopy light: warm sun through a leaf gobo above the camera, cool sky fill
    k.sun(azimuth=210, elevation=62, color=(1.0, 0.85, 0.6), strength=6.0, angle=1.0)
    k.plane("canopy", 40, 40, (0, 0, 9.0), gobo_mat("canopy_m"))
    k.light("AREA", (0, 0, 7.5), color=(0.75, 0.88, 0.8), energy=350, size=8.0, target=(0, 0, 0))
    k.camera((0, 0, 5.2), (0, 0.0001, 0), lens=30)
    k.post(vignette=0.25, saturation=1.05, contrast=8)
