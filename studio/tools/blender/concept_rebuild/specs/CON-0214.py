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
    5: 'partial: crimson beam and cobalt filigree rings light the figure, but the disc washes the centre pink so the void reads only at the edges',
    6: 'partial: glowing sacred-geometry rings read, but the look is clean neon with no folkloric grit and the hero renders pale blue-white',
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
    crim_em = k.emission("crimson_beam", (1.0, 0.08, 0.12), 18.0)
    core_em = k.emission("beam_white", (1.0, 0.72, 0.65), 22.0)
    b_main = k.cyl("plasma_beam", 0.055, 8.5, (-0.25, 0.02, -0.2), crim_em, seg=14)
    b_core = k.cyl("plasma_core", 0.022, 8.5, (-0.25, 0.01, -0.2), core_em, seg=10)
    prong_l = k.cyl("trishul_L", 0.025, 0.55, (-0.42, 0.02, 2.25), crim_em, seg=8, r2=0.004, rot=(0, -18, 0))
    prong_r = k.cyl("trishul_R", 0.025, 0.55, (-0.08, 0.02, 2.25), crim_em, seg=8, r2=0.004, rot=(0, 18, 0))
    for o in (b_main, b_core, prong_l, prong_r):
        o.visible_shadow = False
        k.tag(o, "beam")

    # Concentric sacred-geometry halos (crimson, cobalt, electric lime)
    cam_pos = (0.75, -3.8, 1.15)
    h1 = k.halo((0.0, 1.3, 1.45), 1.45, (1.0, 0.12, 0.18), strength=10.0, face_to=cam_pos, rings=2, rays=12, name="tandava_halo")
    h2 = k.torus("lime_ring", 1.15, 0.018, (0.0, 1.1, 1.45), k.emission("lime_fil", (0.35, 1.0, 0.32), 10.0), rot=(78, 12, 0), seg=64, minor=6)
    h3 = k.torus("cobalt_ring", 1.72, 0.022, (0.0, 1.4, 1.45), k.emission("cob_fil", (0.2, 0.55, 1.0), 9.0), rot=(85, -18, 0), seg=64, minor=6)
    for o in (h1, h2, h3):
        o.visible_shadow = False
        k.tag(o, "halos")

    # Gold-white flying sparks
    sp = k.motes((0.0, 0.5, 1.4), (1.8, 1.2, 1.4), n=160, r=(0.006, 0.018), color=(1.0, 0.85, 0.45), strength=14.0, seed=14, name="tandava_sparks")
    k.tag(sp, "sparks")

    k.light("POINT", (-0.25, -0.25, 1.45), color=(1.0, 0.12, 0.16), energy=750, size=0.3)
    k.light("SPOT", (-2.2, 2.5, 2.8), color=(0.25, 0.58, 1.0), energy=1200, size=0.5, target=(0.0, 0.5, 1.3), spot=45)

    k.camera(cam_pos, (0.0, 0.5, 1.35), lens=32, roll=-10)
    k.post(bloom=0.85, bloom_threshold=0.78, posterize=12, ink=0.8, ink_color=(0.01, 0.005, 0.01), contrast=14, vignette=0.45)
