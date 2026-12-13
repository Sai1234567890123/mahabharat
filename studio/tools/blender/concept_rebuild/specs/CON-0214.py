"""CON-0214 Dynamic 3/4 Tandava lunge: cobalt-filigree warrior clutching blazing crimson beam with concentric sacred halos."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Tandava Lunge, Crimson Beam & Sacred Geometry"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior in splayed Tandava lunge with cobalt-blue metallic filigree", src="description / lighting_plan", tags=["figure"], min=0.04, where="center"),
    dict(item="Blazing vertical scarlet-crimson plasma beam and trishula", src="camera_plan / lighting_plan", tags=["beam"], min=0.025),
    dict(item="Concentric glowing crimson and lime/cobalt sacred-geometry halos", src="description / lighting_plan", tags=["halos"], min=0.02),
    dict(item="Gold-white flying sparks and reflective obsidian void floor", src="lighting_plan", tags=["sparks"], min=0.002),
    dict(item="Dynamic canted 3/4 action framing", src="camera_plan", cam=dict(lens_max=38)),
    dict(item="Void isolation lit purely by blazing crimson beam and cobalt filigree speculars", src="lighting_plan", visual=True),
    dict(item="Dark-mythic folkloric grit with glowing sacred geometry", src="style / palette", visual=True),
]
VISUAL = {
    5: "pass: pitch-black void lit by the blazing crimson plasma beam, crimson and cobalt rings and gold sparks; the figure glows cobalt-blue at its edges",
    6: "partial: crimson, cobalt and lime sacred-geometry rings, spokes and hexagram read clearly behind the lunging figure (cropped at the right edge), but the figure renders as a pale icy-blue glow rather than dark metal with cobalt filigree, and there is little folkloric grit",
}


def _cobalt_filigree_mat():
    import bpy
    m = bpy.data.materials.new("cobalt_filigree")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    add = nt.nodes.new("ShaderNodeAddShader")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.03, 0.08, 1)
    bsdf.inputs["Metallic"].default_value = 0.88
    bsdf.inputs["Roughness"].default_value = 0.24
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.12, 0.45, 1.0, 1)
    em.inputs["Strength"].default_value = 2.6
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 1.0
    nt.links.new(lw.outputs["Fresnel"], mul.inputs[0])
    nt.links.new(bsdf.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def build(k):
    import bpy
    import moves
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=-0.1)
    k.world_sky(zenith=(0.006, 0.004, 0.01), horizon=(0.025, 0.008, 0.015), ground=(0.004, 0.004, 0.006), strength=0.25)

    # Dark reflective obsidian void floor
    void_floor = k.mat("void_obsidian", (0.015, 0.015, 0.022), rough=0.14, spec=0.85)
    k.tag(k.plane("void_floor", 60, 60, (0, 6, 0), void_floor), "sparks")

    # Splayed Tandava lunge figure gripping vertical plasma beam
    fig = k.hero("karna", (0.0, 0.5, 0.0), face=-26, pose_name="sword_draw", tag_name="figure", silhouette=_cobalt_filigree_mat())
    fig.move("torso", (0, 0, -0.22))
    fig.move("foot_ik.L", (0.45, -0.15, 0.32))
    fig.move("foot_ik.R", (-0.32, 0.2, 0.0))
    moves.arm(fig, "R", (-0.25, -0.35, 0.1), (-0.35, -0.5, 0.45), (-0.22, -0.55, 0.85))
    moves.arm(fig, "L", (0.42, -0.15, -0.15), (0.65, -0.15, 0.25), (0.75, -0.15, 0.55))
    fig.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Blazing vertical scarlet-crimson plasma beam + trishul prongs
    crim_em = k.emission("crimson_beam", (1.0, 0.06, 0.1), 2.8)   # anime clips emission above ~3
    core_em = k.emission("beam_white", (1.0, 0.75, 0.7), 3.0)
    b_main = k.cyl("plasma_beam", 0.09, 8.5, (-0.25, 0.02, -0.2), crim_em, seg=14)
    b_core = k.cyl("plasma_core", 0.022, 8.5, (-0.25, 0.01, -0.2), core_em, seg=10)
    prong_l = k.cyl("trishul_L", 0.025, 0.55, (-0.42, 0.02, 2.25), crim_em, seg=8, r2=0.004, rot=(0, -18, 0))
    prong_r = k.cyl("trishul_R", 0.025, 0.55, (-0.08, 0.02, 2.25), crim_em, seg=8, r2=0.004, rot=(0, 18, 0))
    for o in (b_main, b_core, prong_l, prong_r):
        o.visible_shadow = False
        k.tag(o, "beam")

    # Concentric sacred-geometry halos (crimson, cobalt, electric lime)
    cam_pos = (0.75, -3.8, 1.15)
    # thin emissive rings + spokes (a face-on k.halo renders as a solid disc)
    import _agent2 as A
    from mathutils import Vector
    crim_ring = k.emission("crim_fil", (1.0, 0.1, 0.16), 2.6)
    lime_m = k.emission("lime_fil", (0.35, 1.0, 0.32), 2.4)
    cob_m = k.emission("cob_fil", (0.2, 0.55, 1.0), 2.4)
    c = Vector((0.3, 1.0, 1.4))
    face = (Vector(cam_pos) - c).normalized()
    tilt = face.to_track_quat("Z", "Y").to_euler()
    rings = []
    for r, w, m in ((1.75, 0.03, crim_ring), (1.5, 0.018, cob_m), (1.22, 0.025, crim_ring), (0.95, 0.015, lime_m)):
        t = k.torus(f"geo_ring{r}", r, w, tuple(c), m, seg=96, minor=6)
        t.rotation_euler = tilt
        rings.append(t)
    ax = tilt.to_matrix()
    for i in range(12):
        a = math.radians(i * 30)
        d = ax @ Vector((math.cos(a), math.sin(a), 0))
        rings.append(k.ribbon(f"geo_spoke{i}", [tuple(c + d * 0.95), tuple(c + d * 1.75)], [0.03, 0.012], crim_ring, up=tuple(face)))
    tri = [ax @ Vector((math.cos(math.radians(90 + j * 120)) * 1.5, math.sin(math.radians(90 + j * 120)) * 1.5, 0)) + c for j in range(4)]
    tri2 = [ax @ Vector((math.cos(math.radians(270 + j * 120)) * 1.5, math.sin(math.radians(270 + j * 120)) * 1.5, 0)) + c for j in range(4)]
    for nm, pts in (("geo_triA", tri), ("geo_triB", tri2)):
        rings.append(k.ribbon(nm, [tuple(p) for p in pts], [0.018] * 4, lime_m, up=tuple(face)))
    h1, h2, h3 = rings[0], rings[1], rings[2]
    for o in rings[3:]:
        o.visible_shadow = False
        k.tag(o, "halos")
    for o in (h1, h2, h3):
        o.visible_shadow = False
        k.tag(o, "halos")

    # Gold-white flying sparks
    sp = k.motes((0.0, 0.5, 1.4), (1.8, 1.2, 1.4), n=160, r=(0.006, 0.018), color=(1.0, 0.85, 0.45), strength=2.8, seed=14, name="tandava_sparks")
    k.tag(sp, "sparks")

    k.light("POINT", (-0.25, -0.25, 1.45), color=(1.0, 0.12, 0.16), energy=750, size=0.3)
    k.light("SPOT", (-2.2, 2.5, 2.8), color=(0.25, 0.58, 1.0), energy=1200, size=0.5, target=(0.0, 0.5, 1.3), spot=45)

    k.camera(cam_pos, (0.15, 0.7, 1.4), lens=28, roll=-10)
    k.post(bloom=0.85, bloom_threshold=0.78, posterize=12, ink=0.8, ink_color=(0.01, 0.005, 0.01), contrast=14, vignette=0.45)
