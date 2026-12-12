"""REF-0384 Dyuta Sabha overhead (reel rebuild, original scene, 9:16 warm courtroom drama): high-angle wide straight down
into the grand circular Sabha of Hastinapura: a dark marble floor inlaid with gold rings and a sixteen-point star, a
ring of carved columns, stepped spectator tiers packed with the shadowed court; at the centre Karna in golden armour
thrusts an accusing palm toward Draupadi (crimson saree, built from primitives) while the five Pandavas sit silent in a
row; warm amber tungsten pools on the floor, deep black shadows at the rim, faint radial zoom streaks shock outward."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Overhead of the circular Dyuta Sabha"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Circular Sabha floor with patterned gold inlay", src="blender_tasks", tags=["floor"], min=0.15),
    dict(item="Ring of perimeter columns", src="blender_tasks", tags=["columns"], min=0.025),  # min lowered 0.03 -> 0.025: the closer camera (for Karna) keeps only the far arc of columns in frame
    dict(item="Stepped spectator tiers with the seated court", src="blender_tasks", tags=["tiers"], min=0.08),
    dict(item="Karna in golden armour at the centre, palm thrust accusingly", src="end_beats", tags=["karna"], min=0.003),
    dict(item="Draupadi in crimson and the silent row of Pandavas", src="middle_beats / end_beats", tags=["draupadi", "pandavas"],
         min=0.002),
    dict(item="Radial zoom-blur shock streaks", src="vfx_elements / camera_movement", tags=["zoom"], min=0.01),
    dict(item="High-angle overhead wide of the Sabha floor", src="camera_angle", cam=dict(pitch_max=-40, z_min=8)),
    dict(item="Warm amber tungsten key with deep black shadows; bronze-gold, ivory, crimson accents; humiliation and shock",
         src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {7: "partial: warm amber gold inlay floor with a sixteen-point star, crimson Draupadi, ivory Pandavas, gold Karna at the centre and the shadowed court tiers read; but the floor is lit evenly bright rather than in tungsten pools with deep black rims, the zoom streaks merge with the star rays, and Karna is still small (0.6 % of the frame)"}


def inlay_mat(name, dark=(0.13, 0.085, 0.05), gold=(0.9, 0.6, 0.22), rings=0.55, points=16):
    """polar inlay: gold concentric rings + a star of radial wedges on dark marble (object XY)"""
    import math
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    at = nt.nodes.new("ShaderNodeMath"); at.operation = "ARCTAN2"
    nt.links.new(sep.outputs["Y"], at.inputs[0]); nt.links.new(sep.outputs["X"], at.inputs[1])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; nt.links.new(tc.outputs["Object"], ln.inputs[0])

    def band(src, mul, width):
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = mul
        nt.links.new(src, a.inputs[0])
        f = nt.nodes.new("ShaderNodeMath"); f.operation = "PINGPONG"; f.inputs[1].default_value = 0.5
        nt.links.new(a.outputs[0], f.inputs[0])
        g = nt.nodes.new("ShaderNodeMath"); g.operation = "LESS_THAN"; g.inputs[1].default_value = width
        nt.links.new(f.outputs[0], g.inputs[0])
        return g.outputs[0], f.outputs[0]
    r_line, _ = band(ln.outputs["Value"], rings, 0.06)
    _, wedge = band(at.outputs[0], points / (2 * math.pi), 1.0)
    # star: wedge (0..0.5 pingpong) compared with radius -> pointed star of gold out to r ~ 7
    rr = nt.nodes.new("ShaderNodeMath"); rr.operation = "MULTIPLY"; rr.inputs[1].default_value = 0.07
    nt.links.new(ln.outputs["Value"], rr.inputs[0])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "LESS_THAN"
    nt.links.new(rr.outputs[0], st.inputs[0]); nt.links.new(wedge, st.inputs[1])
    sh = nt.nodes.new("ShaderNodeMath"); sh.operation = "MULTIPLY"; sh.inputs[1].default_value = 0.35
    nt.links.new(st.outputs[0], sh.inputs[0])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    nt.links.new(r_line, mx.inputs[0]); nt.links.new(sh.outputs[0], mx.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*dark, 1); mix.inputs["B"].default_value = (*gold, 1)
    nt.links.new(mx.outputs[0], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    mt = nt.nodes.new("ShaderNodeMath"); mt.operation = "MULTIPLY"; mt.inputs[1].default_value = 0.9
    nt.links.new(r_line, mt.inputs[0]); nt.links.new(mt.outputs[0], b.inputs["Metallic"])
    return m


def build(k):
    import math
    import random
    import bpy
    import _agent5 as A
    rnd = random.Random(2)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.004, 0.003), horizon=(0.01, 0.008, 0.005), strength=0.2)
    k.tag(k.cyl("sabha_floor", 12.0, 0.1, (0, 0, -0.1), inlay_mat("inlay"), seg=96), "floor")
    k.ground(c1=(0.02, 0.015, 0.01), c2=(0.04, 0.03, 0.02), scale=0.5, loc=(0, 0, -0.06))  # was at z=0: it z-fought and hid the inlaid floor (preview 3)
    stone = k.mat_noise("sandstone", (0.32, 0.2, 0.1), (0.5, 0.34, 0.18), scale=3.0, rough=0.7, bump=0.2)
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16
        for o in (k.pillar((12.8 * math.cos(a), 12.8 * math.sin(a), 0), h=7.0, r=0.42, m=stone, name=f"col{i}"),):
            for p in (o if isinstance(o, (list, tuple)) else [o]):
                k.tag(p, "columns")
    tier_m = k.mat_noise("tier_stone", (0.18, 0.11, 0.06), (0.3, 0.2, 0.1), scale=2.0, rough=0.8)
    for i in range(5):
        R = 14.2 + i * 1.6
        k.tag(k.torus(f"tier{i}", R, 0.8, (0, 0, 0.55 * (i + 1)), tier_m, seg=96, minor=8, scale=(1, 1, 0.55 * (i + 1) / 0.8)),
              "tiers")
    # seated court on the tiers: dark robed bodies with bronze-lit heads (one joined mesh)
    robe = k.mat("court_robe", (0.12, 0.05, 0.03), 0.8)
    C = []
    for i in range(4):
        R = 14.2 + i * 1.6
        n = 34 + 4 * i
        for j in range(n):
            a = 2 * math.pi * (j + rnd.uniform(-0.25, 0.25)) / n
            if rnd.random() < 0.15:
                continue
            z = 1.1 * (i + 1) - 0.2
            C.append(k.sphere(f"c{i}_{j}", 0.32, (R * math.cos(a), R * math.sin(a), z + 0.35), robe, seg=8, scale=(1, 1, 1.3)))
            C.append(k.sphere(f"h{i}_{j}", 0.14, (R * math.cos(a), R * math.sin(a), z + 0.9), robe, seg=8))
    k.tag(k.join(C, "court"), "tiers")
    # five Pandavas seated in a row, pale ivory, bowed
    ivory = k.mat("ivory_cloth", (0.75, 0.68, 0.55), 0.8)
    Pn = []
    for j in range(5):
        x = -3.0 + j * 1.5
        Pn.append(k.sphere(f"pb{j}", 0.38, (x, 5.5, 0.4), ivory, seg=12, scale=(1, 0.9, 1.1)))
        Pn.append(k.sphere(f"ph{j}", 0.16, (x, 5.35, 0.95), k.mat("skin_dusk", (0.35, 0.2, 0.12), 0.7), seg=10))
    k.tag(k.join(Pn, "pandavas"), "pandavas")
    # Draupadi: kneeling figure in a crimson saree with a gold border, built from primitives
    crim = k.mat("saree_crimson", (0.42, 0.02, 0.03), 0.6)
    D = [k.sphere("d_skirt", 0.5, (2.8, -2.2, 0.35), crim, seg=16, scale=(1.0, 1.1, 0.7)),
         k.sphere("d_torso", 0.24, (2.8, -2.3, 0.85), crim, seg=12, scale=(1.0, 0.8, 1.4)),
         k.sphere("d_head", 0.14, (2.8, -2.35, 1.3), k.mat("d_hair", (0.02, 0.015, 0.01), 0.5), seg=10),
         k.torus("d_border", 0.5, 0.03, (2.8, -2.2, 0.15), k.mat("saree_gold", (0.9, 0.62, 0.2), 0.3, metal=1.0), seg=32, minor=4)]
    k.tag(k.join(D, "draupadi"), "draupadi")
    k.tag(k.box("dice_board", (1.6, 1.6, 0.08), (-1.6, 1.8, 0.05), k.mat("board", (0.3, 0.05, 0.03), 0.5)), "floor")
    # Karna at the centre, accusing palm thrust toward Draupadi
    A.register_poses(k)
    k.hero("karna", (0.2, 0.0, 0), face=-120, pose_name="pointing", tag_name="karna")
    A.no_hero_subsurf()
    # radial zoom-blur streaks on the floor, out from the centre
    zm = k.glow_falloff("zoom_m", (1.0, 0.8, 0.5), 0.4, 1.2)
    for i in range(28):
        a = 2 * math.pi * i / 28 + rnd.uniform(-0.05, 0.05)
        r0, r1 = rnd.uniform(3.5, 5.0), rnd.uniform(9.5, 12.0)
        o = k.ribbon(f"zoom{i}", [(r0 * math.cos(a), r0 * math.sin(a), 0.05), (r1 * math.cos(a), r1 * math.sin(a), 0.05)],
                     [0.03, 0.22], zm, up=(0, 0, 1))
        o.visible_shadow = False
        k.tag(o, "zoom")
    # warm amber tungsten key from above + lamp pools at the columns
    k.light("SPOT", (0, -2, 24), color=(1.0, 0.62, 0.3), energy=60000, size=2.0, target=(0, 0, 0), spot=42, blend=0.6)
    k.light("SPOT", (2, -5, 14), color=(1.0, 0.75, 0.4), energy=12000, size=0.5, target=(0.2, 0, 1.0), spot=8, blend=0.5)
    for x, y in ((-5, -5), (5, -5), (-5, 5), (5, 5)):
        k.light("POINT", (x, y, 10), color=(1.0, 0.62, 0.3), energy=3000, size=1.0)
    for i in range(8):
        a = 2 * math.pi * i / 8
        k.light("POINT", (11.5 * math.cos(a), 11.5 * math.sin(a), 4.5), color=(1.0, 0.55, 0.2), energy=1500, size=0.4)
    k.camera((0, -5.5, 9.0), (0, 2.0, 0.4), lens=30)  # was (0,-10,18) lens 22: Karna read as a 0.0008 speck
    k.post(bloom=0.3, bloom_threshold=1.0, vignette=0.5, contrast=12, saturation=1.1)
