"""CON-0184 Medium-close cosmic portrait: Shiva chest-up extending upturned palm, glowing with galaxies and star bokeh."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Cosmic Shiva Portrait with Upturned Palm"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Cosmic deity framed chest-up with bioluminescent galaxy-vein shader", src="description / lighting", tags=["deity"], min=0.14, where="center"),
    dict(item="Open upturned palm extended toward camera with hovering galaxy swirl", src="description / camera", tags=["galaxy"], min=0.008),
    dict(item="Shaivite crescent moon, tripundra, and rudraksha iconography", src="description / style", tags=["iconography"], min=0.002),
    dict(item="Warm champagne-gold starlight bokeh orbs blooming behind shoulders", src="lighting / palette", tags=["bokeh"], min=0.015),
    dict(item="Eye-level symmetrical portrait framing with shallow DOF", src="camera", cam=dict(lens_min=42, dof=True)),
    dict(item="Internal electric indigo/violet nebula glow against warm champagne-gold star bokeh", src="lighting", visual=True),
    dict(item="High-gloss mythic cinema cosmic aesthetic", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def _cosmic_body_mat():
    import bpy
    m = bpy.data.materials.new("cosmic_shiva")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    add = nt.nodes.new("ShaderNodeAddShader")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.015, 0.012, 0.05, 1)
    bsdf.inputs["Roughness"].default_value = 0.25
    bsdf.inputs["Specular IOR Level"].default_value = 0.7

    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 7.5
    nz.inputs["Detail"].default_value = 10.0
    nz.inputs["Distortion"].default_value = 1.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = (0.02, 0.01, 0.08, 1)
    ramp.color_ramp.elements[1].position = 0.74
    ramp.color_ramp.elements[1].color = (0.38, 0.32, 1.0, 1)

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    em_veins = nt.nodes.new("ShaderNodeEmission")
    em_veins.inputs["Strength"].default_value = 3.2
    em_rim = nt.nodes.new("ShaderNodeEmission")
    em_rim.inputs["Color"].default_value = (0.72, 0.80, 1.0, 1)
    em_rim.inputs["Strength"].default_value = 2.8

    mix_em = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em_veins.inputs["Color"])
    nt.links.new(lw.outputs["Fresnel"], mix_em.inputs["Fac"])
    nt.links.new(em_veins.outputs[0], mix_em.inputs[1])
    nt.links.new(em_rim.outputs[0], mix_em.inputs[2])
    nt.links.new(bsdf.outputs[0], add.inputs[0])
    nt.links.new(mix_em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def build(k):
    import bpy
    import moves
    import _agent3
    rnd = random.Random(31)
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.008, 0.006, 0.025), horizon=(0.035, 0.018, 0.08), ground=(0.004, 0.004, 0.012),
                strength=0.85, stars=3.5, star_color=(0.9, 0.88, 1.0))

    # Subtle cosmic nebula backdrop plane behind
    neb = k.mat_noise("cosmic_bg", (0.01, 0.008, 0.03), (0.09, 0.04, 0.22), scale=1.2, rough=0.95, bump=0.1)
    k.tag(k.plane("nebula_bg", 14, 10, (0, 6.5, 1.5), neb, rot=(90, 0, 0)), "bokeh")

    # Cosmic deity chest-up extending upturned palm forward
    shiva = k.hero("krishna", (0.0, 0.5, 0.0), face=0, pose_name="stand", tag_name="deity", silhouette=_cosmic_body_mat())
    moves.arm(shiva, "R", (-0.18, -0.35, -0.35), (-0.12, -0.68, -0.22), (-0.06, -0.88, -0.15))
    moves.arm(shiva, "L", (0.32, -0.1, -0.45), (0.35, -0.15, -0.7), (0.35, -0.18, -0.85))
    shiva.fingers("R", 5, spread=14)
    shiva.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Shaivite iconography: crescent moon on crown, tripundra brow marks, rudraksha garland
    moon_m = k.emission("crescent_moon", (0.92, 0.96, 1.0), 6.0)
    moon = k.smear((0.12, 0.34, 1.88), 0.085, 200, 380, width=0.025, color=(0.92, 0.96, 1.0), strength=6.0,
                   plane_rot=(85, 10, 0), name="crescent")
    ash_m = k.emission("tripundra_m", (0.85, 0.9, 1.0), 3.0)
    brows = [k.box(f"trip{i}", (0.065, 0.012, 0.006), (0.0, 0.355, 1.695 + i * 0.011), ash_m) for i in range(3)]
    bead_m = k.mat("rudraksha_m", (0.28, 0.14, 0.07), rough=0.6)
    beads = []
    for i in range(13):
        a = math.radians(-145 + i * 24)
        beads.append(k.sphere(f"bead{i}", 0.016, (math.sin(a) * 0.14, 0.42 - math.cos(a) * 0.12, 1.41 - math.cos(a) * 0.04), bead_m, seg=8))
    for o in [moon, *brows, *beads]:
        k.tag(o, "iconography")

    # Miniature galaxy swirl hovering above upturned palm
    palm_p = shiva.rig.matrix_world @ shiva.pb["DEF-hand.R"].tail
    gal_c = (palm_p.x, palm_p.y - 0.04, palm_p.z + 0.13)
    g1 = k.disc("gal_core", 0.14, gal_c, k.glow_falloff("gal_m", (1.0, 0.85, 0.55), 8.0, 1.4), rot=(72, 0, 12))
    g2 = k.torus("gal_arm1", 0.12, 0.012, gal_c, k.glow_falloff("gal_v", (0.55, 0.45, 1.0), 7.0, 1.2), rot=(72, 0, 12), seg=48, minor=6)
    g3 = k.motes(gal_c, (0.18, 0.1, 0.07), n=70, r=(0.003, 0.009), color=(1.0, 0.9, 0.65), strength=12.0, seed=5, name="gal_stars")
    for o in (g1, g2, g3):
        o.visible_shadow = False
        k.tag(o, "galaxy")

    # Champagne-gold starlight bokeh orbs behind shoulders
    bok_m = k.glow_falloff("bokeh_gold", (1.0, 0.82, 0.42), 5.5, 1.6)
    bok_v = k.glow_falloff("bokeh_violet", (0.62, 0.52, 1.0), 4.5, 1.6)
    for i in range(18):
        bx = rnd.choice((-1, 1)) * rnd.uniform(0.38, 1.25)
        by = rnd.uniform(1.6, 4.2)
        bz = rnd.uniform(1.05, 2.05)
        rr = rnd.uniform(0.05, 0.16)
        b = k.sphere(f"bokeh_{i}", rr, (bx, by, bz), bok_m if i % 3 != 0 else bok_v, seg=12)
        b.visible_shadow = False
        k.tag(b, "bokeh")

    k.light("AREA", (0.0, 2.4, 2.4), color=(0.55, 0.62, 1.0), energy=650, size=2.5, target=(0.0, 0.5, 1.5))
    k.light("POINT", (gal_c[0], gal_c[1] - 0.1, gal_c[2] + 0.08), color=(1.0, 0.84, 0.48), energy=45, size=0.12)

    k.camera((0.0, -2.05, 1.48), (0.0, 0.5, 1.48), lens=50, dof_target=(0.0, 0.1, 1.45), fstop=2.2)
    k.post(mist=(3, 18, (0.03, 0.02, 0.08), 0.35), bloom=0.8, bloom_threshold=0.75, contrast=10, vignette=0.4)
