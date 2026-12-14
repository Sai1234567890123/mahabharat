"""CON-0216 Epic cosmic scale: Suryadev's single-wheel golden chariot and white steeds against giant curved Sun horizon."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Suryadev Single-Wheel Chariot & Solar Horizon"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Suryadev's golden single-wheel chariot and charioteer surging across sun", src="description / assets", tags=["chariot"], min=0.025),
    dict(item="Team of crisp white steeds pulling diagonally upward", src="description / lighting_plan", tags=["steeds"], min=0.02),
    dict(item="Giant curved molten horizon of the Sun filling lower sky", src="description / lighting_plan", tags=["sun_horizon"], min=0.25, where="bottom"),
    dict(item="Erupting solar prominences and fiery ember/dust trail", src="camera_plan / style", tags=["embers"], min=0.008),
    dict(item="Canted low-to-high diagonal wide cosmic tracking framing", src="camera_plan", cam=dict(lens_max=30)),
    dict(item="Incandescent molten solar rim glow contrasting against deep void black space", src="lighting_plan", visual=True),
    dict(item="Photorealistic epic cosmic CGI with churning solar plasma and white horses", src="style / palette", visual=True),
]
VISUAL = {5: "pass: churning red-orange solar surface brightening to a molten amber rim band under the limb glow, against deep black starfield; the gold car is under-lit from the sun",
          6: "partial: molten plasma with granulation, looping prominences and a white lead steed read as epic cosmic CGI; the kit team shows mainly the near horse, the kit chariot keeps its two wheels beside the added Surya wheel, and Surya is the Karna rig"}


def _sun_mat():
    """churning molten plasma: distorted noise through a red -> amber -> white-gold ramp, granulation, brighter toward the limb"""
    import bpy
    m = bpy.data.materials.new("solar_plasma")
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.09
    nz.inputs["Detail"].default_value = 10; nz.inputs["Distortion"].default_value = 2.5; nz.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 0.9
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.18
    nt.links.new(vo.outputs["Distance"], mx.inputs[0]); nt.links.new(nz.outputs["Fac"], mx.inputs[2])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cols = [(0.4, (0.25, 0.015, 0.0)), (0.52, (0.9, 0.12, 0.0)), (0.64, (1.0, 0.36, 0.02)), (0.76, (1.0, 0.62, 0.12)), (0.88, (1.0, 0.88, 0.55))]
    ramp.color_ramp.elements[0].position = cols[0][0]; ramp.color_ramp.elements[0].color = (*cols[0][1], 1)
    ramp.color_ramp.elements[1].position = cols[-1][0]; ramp.color_ramp.elements[1].color = (*cols[-1][1], 1)
    for p, c in cols[1:-1]:
        e = ramp.color_ramp.elements.new(p); e.color = (*c, 1)
    nt.links.new(mx.outputs[0], ramp.inputs["Fac"])
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.2
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY_ADD"; st.inputs[1].default_value = 1.4; st.inputs[2].default_value = 0.9
    nt.links.new(lw.outputs["Fresnel"], st.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"]); nt.links.new(st.outputs[0], em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def _corona_mat():
    """see-through shell that glows only where it is seen edge-on: a molten rim band above the limb"""
    import bpy
    m = bpy.data.materials.new("corona")
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 6.0
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    sc = nt.nodes.new("ShaderNodeMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = 2.5
    nt.links.new(pw.outputs[0], sc.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.55, 0.12, 1)
    nt.links.new(sc.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def _prominence(k, name, base_a, base_b, height, r, m, wobble=0.3, seed=0):
    """magnetic plasma loop: a bevelled curve arching from base_a to base_b"""
    import bpy
    import random
    from mathutils import Vector
    rnd = random.Random(seed)
    a, b = Vector(base_a), Vector(base_b)
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); n = 28
    sp.points.add(n)
    for i in range(n + 1):
        t = i / n
        p = a.lerp(b, t)
        p.z += height * math.sin(math.pi * t) + rnd.uniform(-wobble, wobble)
        p.y += rnd.uniform(-wobble, wobble) * 0.5
        sp.points[i].co = (p.x, p.y, p.z, 1)
    cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    o.visible_shadow = False
    return o


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="3d", exposure=-0.2)
    k.world_sky(zenith=(0.004, 0.004, 0.008), horizon=(0.03, 0.012, 0.008), ground=(0.02, 0.008, 0.002),
                strength=0.45, stars=3.0, star_color=(0.9, 0.92, 1.0))

    # Giant curved Sun horizon sphere surging below/behind
    sun_m = _sun_mat()
    sun_sphere = k.sphere("sun_horizon", 62.0, (0.0, 32.0, -58.5), sun_m, seg=48)
    k.tag(sun_sphere, "sun_horizon")
    k.sphere("sun_corona", 63.2, (0.0, 32.0, -58.5), _corona_mat(), seg=64)

    # Suryadev's golden single-wheel chariot + prominent glowing spoked wheel + Surya rider
    gold_ch = k.mat("surya_gold", (0.95, 0.68, 0.14), rough=0.5, metal=0.95)
    ch = k.kit("krk_rank_chariot", (0.6, 5.5, 2.2), face=308, scale=0.95, m=gold_ch)   # car and team both run toward screen left
    single_wheel = k.wheel((0.65, 5.15, 2.25), r=1.15, spokes=12, m=gold_ch, rim_m=gold_ch, face=308, name="surya_wheel")
    surya = k.hero("karna", (0.75, 5.8, 2.55), face=308, pose_name="arms_raised", scale=0.95, tag_name="chariot")
    surya.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    for o in (ch, single_wheel):
        k.tag(o, "chariot")

    # Team of crisp white steeds pulling diagonally forward-left
    white_horse = k.mat("white_steeds", (0.96, 0.96, 0.98), rough=0.35, spec=0.7)
    team = k.kit("krk_horse_team", (0.6, 5.5, 2.6), face=308, scale=0.95, m=white_horse)   # team sits ahead of the car origin
    k.tag(team, "steeds")

    # Erupting solar prominence arcs & fiery ember trail
    prom_m = k.emission("prominence", (1.0, 0.28, 0.02), 2.6)
    prom_core = k.emission("prom_core", (1.0, 0.5, 0.08), 2.4)
    p1 = _prominence(k, "prom1", (-11.0, 20.0, 1.2), (-4.0, 22.0, 1.6), 7.5, 0.6, prom_m, 0.25, 1)
    p2 = _prominence(k, "prom2", (6.0, 18.0, 1.0), (12.0, 21.0, 0.6), 5.0, 0.5, prom_m, 0.2, 2)
    p3 = _prominence(k, "prom3", (-2.5, 26.0, 2.5), (2.5, 27.0, 2.7), 3.2, 0.25, prom_core, 0.3, 3)
    p4 = _prominence(k, "prom4", (-9.0, 19.0, 1.4), (-6.0, 21.5, 1.6), 4.0, 0.2, prom_core, 0.35, 4)
    em = k.motes((0.0, 5.0, 2.5), (5.0, 3.5, 2.0), n=160, r=(0.015, 0.045), color=(1.0, 0.72, 0.22), strength=6.0, seed=16, name="solar_embers")
    for o in (p1, p2, p3, p4, em):
        o.visible_shadow = False
        k.tag(o, "embers")

    # Intense molten solar under-lighting + rim glow
    k.light("AREA", (0.0, 8.0, -2.0), color=(1.0, 0.62, 0.18), energy=2500, size=10.0, target=(0.0, 5.0, 3.5))
    k.light("SPOT", (-3.5, 10.0, 5.5), color=(1.0, 0.82, 0.42), energy=1200, size=1.5, target=(-0.5, 4.5, 2.8), spot=55)

    k.light("SPOT", (6.0, -6.0, 9.0), color=(0.92, 0.95, 1.0), energy=2200, size=1.0, target=(-1.5, 5.5, 3.0), spot=40).visible_camera = False  # cool key keeps the steeds white
    k.camera((3.8, -4.5, 0.85), (-0.5, 7.0, 3.2), lens=24, roll=10)
    k.post(bloom=0.6, bloom_threshold=1.0, contrast=14, vignette=0.4, saturation=1.15)
