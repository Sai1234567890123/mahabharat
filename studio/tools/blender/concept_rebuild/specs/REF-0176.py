"""REF-0176 cosmic-creation showcase as a Mahabharata frame (9:16): the Kshira Sagara before Krishna's Vishwaroopa.
Its opening slide, a cosmic ocean of dark sapphire waves veined with golden starlight running to a luminous
amber-gold horizon, spiral galaxies and floating worlds overhead, and the glowing rose-gold cosmic lotus (slide 2)
opening on the water. A tiny sage (Narada) on a wet basalt rock in the foreground gives the scale."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kshira Sagara: the cosmic ocean, its lotus and the watching sage"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Cosmic ocean of dark sapphire waves to the horizon", src="start_beats / vfx_elements", tags=["ocean"], min=0.25),
    dict(item="Spiral galaxy nebulae in the sky", src="start_beats / vfx_elements", tags=["galaxy"], min=0.04),
    dict(item="Floating worlds above the ocean", src="start_beats", tags=["worlds"], min=0.01),
    dict(item="Glowing pink-gold cosmic lotus", src="middle_beats / lighting", tags=["lotus"], min=0.01),
    dict(item="Tiny sage watching from a wet basalt shore", src="middle_beats / end_beats", tags=["sage", "basalt"], min=0.002),
    dict(item="Vast cosmic horizon wide", src="camera_angle / shot_scale", cam=dict(lens_max=30, z_max=3.0)),
    dict(item="Luminous golden horizon glow, star-veined waves, emissive lotus core, cool starlight on wet stone", src="lighting / vfx_elements", visual=True),
    dict(item="Deep sapphire, nebula violet, rose-gold, celestial amber, wet basalt charcoal; infinite still awe", src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: luminous amber horizon glow, emissive rose-gold lotus with its reflection and golden veins on the waves read; the veins form a regular voronoi net (cracked tiles) rather than flowing starlight, and the cool starlight on the basalt is faint", 7: "partial: deep sapphire water, violet galaxy arms, rose-gold lotus and charcoal basalt read with a still, vast mood; the sky band is more orange than celestial amber and the sage is a tiny dark-red blob"}


def ocean_mat(k, name="cosmic_ocean"):
    """dark glossy sapphire water with thin golden starlight veins (voronoi edges, masked by noise) in emission"""
    import bpy
    m = k.mat(name, (0.01, 0.04, 0.16), 0.2)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.9, 0.35, 0.9)
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 1.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (1, 1, 1, 1)
    cr.color_ramp.elements[1].position = 0.02; cr.color_ramp.elements[1].color = (0, 0, 0, 1)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.08
    nr = nt.nodes.new("ShaderNodeValToRGB")
    nr.color_ramp.elements[0].position = 0.45; nr.color_ramp.elements[1].position = 0.65
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
    gold = nt.nodes.new("ShaderNodeMix"); gold.data_type = "RGBA"; gold.blend_type = "MULTIPLY"; gold.inputs[0].default_value = 1.0
    gold.inputs[7].default_value = (1.0, 0.72, 0.3, 1)
    L = nt.links.new
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], vo.inputs["Vector"])
    L(vo.outputs["Distance"], cr.inputs["Fac"]); L(tc.outputs["Object"], nz.inputs["Vector"]); L(nz.outputs["Fac"], nr.inputs["Fac"])
    L(cr.outputs["Color"], mul.inputs[6]); L(nr.outputs["Color"], mul.inputs[7])
    L(mul.outputs[2], gold.inputs[6]); L(gold.outputs[2], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 2.2
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.4
    nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 1.5
    L(nz2.outputs["Fac"], bmp.inputs["Height"]); L(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def build(k):
    import math
    import random
    import bmesh
    import bpy
    import _s2
    import _agent4 as S
    from mathutils import Vector
    rnd = random.Random(176)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.01, 0.04), horizon=(0.9, 0.55, 0.22), ground=(0.02, 0.02, 0.05), strength=1.0, stars=0.6,
                sun_dir=(0.1, 1.0, 0.02), sun_color=(1.0, 0.7, 0.35), sun_glow=3.0, glow_size=0.012)
    cam = Vector((0.0, -6.0, 1.7))
    # the cosmic ocean: dense grid, cloud-noise swells, star-veined sapphire material
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=220, y_segments=220, size=150)
    sea = k.mesh_obj("ocean", bm, ocean_mat(k))
    sea.location = (0, 140, -0.3)
    tex = bpy.data.textures.new("swell", "CLOUDS"); tex.noise_scale = 5.0
    d = sea.modifiers.new("swell", "DISPLACE"); d.texture = tex; d.strength = 1.4; d.mid_level = 0.5
    for f in sea.data.polygons:
        f.use_smooth = True
    sub = sea.modifiers.new("smooth", "SUBSURF"); sub.levels = sub.render_levels = 1
    k.tag(sea, "ocean")
    # luminous horizon glow band and a faint violet nebula haze above it
    hz = _s2.card(k, "horizon_glow", (0, 260, 6), (600, 26), (1.0, 0.6, 0.25), strength=1.6, alpha=0.6)
    # spiral galaxies and floating worlds overhead
    gal = [S.spiral_galaxy(k, (-6, 170, 70), 45, tuple(cam), color=(0.55, 0.35, 1.0), core=(1.0, 0.8, 0.6), strength=2.4, tilt=50),
           S.spiral_galaxy(k, (28, 210, 40), 18, tuple(cam), color=(0.35, 0.55, 1.0), strength=2.0, tilt=35, name="galaxy2")]
    _s2.tag_all(k, gal, "galaxy")
    W = []
    for i, (p, r, c) in enumerate((((14, 90, 26), 5.0, (0.35, 0.22, 0.5)), ((-16, 120, 16), 3.0, (0.6, 0.4, 0.22)),
                                   ((5, 60, 30), 1.6, (0.25, 0.45, 0.6)), ((-7, 75, 40), 2.2, (0.5, 0.3, 0.35)))):
        W.append(k.sphere(f"world{i}", r, p, k.mat_noise(f"world_m{i}", c, tuple(min(1, v * 1.8) for v in c), scale=3, rough=0.7), seg=32))
    W.append(k.torus("world_ring", 8.0, 0.5, (14, 90, 26), k.mat("ring_m", (0.8, 0.6, 0.4), 0.5, emit=(1.0, 0.7, 0.4), emit_strength=0.6),
                     rot=(72, 0, 18), seg=64, minor=6))
    _s2.tag_all(k, W, "worlds")
    # rose-gold cosmic lotus opening on the water, mid distance
    lc = Vector((2.5, 30, 0.6))
    petal = k.mat("lotus_petal", (1.0, 0.45, 0.55), 0.4, emit=(1.0, 0.45, 0.5), emit_strength=1.2)
    inner = k.mat("lotus_inner", (1.0, 0.75, 0.45), 0.4, emit=(1.0, 0.7, 0.35), emit_strength=2.0)
    P = []
    for ring, (n, rr, tilt, m) in enumerate(((12, 2.0, 35, petal), (10, 1.4, 55, petal), (8, 0.8, 72, inner))):
        for j in range(n):
            a = 2 * math.pi * (j + 0.5 * ring) / n
            p = k.sphere(f"petal{ring}_{j}", 1.0, (0, 0, 0), m, seg=16, scale=(0.42 * rr, 0.18 * rr, 1.0 * rr))
            p.location = lc + Vector((math.cos(a) * rr * 0.9, math.sin(a) * rr * 0.9, 0.6 * rr))
            p.rotation_euler = (0, math.radians(tilt), a)
            P.append(p)
    P.append(k.sphere("lotus_core", 0.7, tuple(lc + Vector((0, 0, 0.6))), k.glow_falloff("lotus_core_m", (1.0, 0.8, 0.4), 1.5, 1.0), seg=24))
    _s2.tag_all(k, P, "lotus")
    k.light("POINT", tuple(lc + Vector((0, 0, 1.5))), color=(1.0, 0.55, 0.5), energy=4000, size=1.0)
    # wet basalt shore rocks in the foreground and the tiny sage seated on the largest
    basalt = k.mat_noise("wet_basalt", (0.012, 0.012, 0.016), (0.05, 0.05, 0.06), scale=4, rough=0.15, bump=0.6)
    R = [S.rock_mass(k, "basalt0", (-1.6, 1.5, -0.6), (2.2, 1.6, 1.2), basalt, disp=0.4, size=0.8, seed=1, flat_top=0.6),
         S.rock_mass(k, "basalt1", (1.9, 0.6, -0.5), (1.2, 1.0, 0.8), basalt, disp=0.3, size=0.6, seed=2),
         S.rock_mass(k, "basalt2", (3.2, 5.0, -0.6), (1.0, 0.9, 0.7), basalt, disp=0.3, size=0.5, seed=3)]
    _s2.tag_all(k, R, "basalt")
    sage = S.sage(k, (-1.6, 1.6, 0.13), face=-160, seated=True, look_up=20, scale=0.9, name="narada")
    _s2.tag_all(k, sage if isinstance(sage, (list, tuple)) else [sage], "sage")
    # cool starlight from above-left onto the wet stone, warm horizon backlight
    k.sun(azimuth=175, elevation=6, color=(1.0, 0.65, 0.35), strength=2.0)
    k.light("AREA", (-8, -4, 9), color=(0.45, 0.55, 1.0), energy=1500, size=8, target=(-1, 2, 0))
    k.motes((0, 30, 14), (30, 25, 12), n=300, r=(0.03, 0.08), color=(1.0, 0.85, 0.6), strength=6, seed=176, name="stardust")
    k.camera(tuple(cam), (0.5, 60, 9.0), lens=24)
    k.post(bloom=0.7, bloom_threshold=1.0, vignette=0.35, contrast=8, saturation=1.15)
