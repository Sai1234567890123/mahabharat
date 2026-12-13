"""agent 4 helpers (shared by agent 4's specs only)"""
import math
import random

from mathutils import Vector


def head_point(h, frac=0.5):
    """world point along the hero's head bone (0 = neck, 1 = crown top)"""
    r = h.rig
    pb = r.pose.bones["head"]
    a, b = r.matrix_world @ pb.head, r.matrix_world @ pb.tail
    return a.lerp(b, frac)


def obsidian_waves(k, center, spread, n, m, r=(1.0, 3.0), seed=0, name="obsidian", disp=0.6):
    """lumpy dark glossy sculptural masses (carved obsidian waves)"""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        rr = rnd.uniform(*r)
        c = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        o = k.sphere(f"{name}{i}", 1.0, c, m, seg=32,
                     scale=(rr * rnd.uniform(1.2, 2.4), rr * rnd.uniform(0.6, 1.0), rr * rnd.uniform(0.4, 0.9)))
        o.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.8, 0.8), rnd.uniform(0, math.pi))
        k.displace(o, strength=disp * rr, size=0.6 * rr, seed=seed + i)
        out.append(o)
    return out


def eclipse(k, center, r, face_to, corona=(1.0, 0.62, 0.25), strength=30.0, name="eclipse"):
    """black moon disc with a blazing corona ring and soft glow, facing face_to"""
    c = Vector(center)
    d = (Vector(face_to) - c).normalized()
    moon = k.disc(name + "_moon", r, (0, 0, 0), k.mat(name + "_black", (0.004, 0.003, 0.003), rough=0.4), rot=(90, 0, 0))
    ring = k.torus(name + "_ring", r * 1.0, r * 0.035, (0, 0.02, 0), k.emission(name + "_ring_m", corona, strength),
                   rot=(90, 0, 0), seg=128, minor=8)
    glow = k.disc(name + "_glow", r * 1.7, (0, 0.05, 0), k.glow_falloff(name + "_glow_m", corona, strength * 0.25, 1.6),
                  rot=(90, 0, 0), seg=96)
    e = k.join([moon, ring, glow], name)
    e.location = c
    e.rotation_euler = d.to_track_quat("-Y", "Z").to_euler()
    e.visible_shadow = False
    return e


def sage(k, loc, face=0.0, seated=True, skin=None, cloth=None, beard=True, look_up=25.0, palms=True, scale=1.0,
         name="sage", seed=0):
    """simple painted-tableau sage / rishikumara: dhoti, bare torso, head tilted up, white beard, joined palms"""
    import bpy
    rnd = random.Random(seed)
    skin = skin or k.mat(f"{name}_skin", (0.42 * rnd.uniform(0.8, 1.1), 0.17, 0.07), rough=0.45)
    cloth = cloth or k.mat(f"{name}_cloth", (0.85, 0.8, 0.68), rough=0.8)
    hair = k.mat(f"{name}_hair", (0.85, 0.83, 0.8) if beard else (0.04, 0.03, 0.02), rough=0.7)
    s = scale
    P = []
    base = 0.0 if seated else 0.45
    if seated:
        P.append(k.sphere(name + "_lap", 0.34 * s, (0, -0.1 * s, 0.16 * s), cloth, scale=(1.3, 1.0, 0.5)))
    else:
        P.append(k.cyl(name + "_dhoti", 0.2 * s, 0.9 * s, (0, 0, 0), cloth, r2=0.17 * s))
    z0 = (0.28 if seated else 0.9) * s
    P.append(k.cyl(name + "_torso", 0.17 * s, 0.5 * s, (0, 0, z0), skin, r2=0.2 * s))   # kit cyl grows from its base
    P.append(k.sphere(name + "_shoulders", 0.2 * s, (0, 0, z0 + 0.5 * s), skin, scale=(1.1, 0.6, 0.35)))
    hz = z0 + 0.72 * s
    head = [k.sphere(name + "_head", 0.11 * s, (0, 0, 0), skin, scale=(0.9, 1.0, 1.15)),
            k.sphere(name + "_knot", 0.06 * s, (0, 0.04 * s, 0.13 * s), hair)]
    if beard:
        head.append(k.cyl(name + "_beard", 0.085 * s, 0.22 * s, (0, -0.07 * s, -0.12 * s), hair, r2=0.01 * s,
                          rot=(-15, 0, 0)))
    else:
        head.append(k.sphere(name + "_hair", 0.115 * s, (0, 0.03 * s, 0.03 * s), hair, scale=(0.95, 1.0, 1.0)))
    hj = k.join(head, name + "_headj")
    hj.location = (0, 0, hz)
    hj.rotation_euler = (math.radians(look_up), 0, 0)
    P.append(hj)
    P.append(k.sphere(name + "_tilak", 0.012 * s, (0, -0.105 * s, hz + 0.06 * s), k.emission("tilak", (0.9, 0.05, 0.02), 1.0)))
    if palms:
        for sx in (-1, 1):
            P.append(k.ribbon(name + f"_arm{sx}", [(sx * 0.2 * s, 0, z0 + 0.45 * s), (sx * 0.16 * s, -0.22 * s, z0 + 0.2 * s),
                                                   (0, -0.3 * s, z0 + 0.4 * s)], [0.06 * s, 0.05 * s, 0.04 * s], skin, up=(0, 1, 0)))
        P.append(k.sphere(name + "_palms", 0.05 * s, (0, -0.3 * s, z0 + 0.46 * s), skin, scale=(0.5, 0.6, 1.4)))
    P.append(k.ribbon(name + "_sash", [(-0.17 * s, -0.12 * s, z0 + 0.5 * s), (0.18 * s, -0.12 * s, z0 + 0.05 * s)],
                      [0.035 * s, 0.035 * s], cloth, up=(0, 1, 0)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def magma_mat(k, name="magma", rock=(0.012, 0.01, 0.012), lava=(1.0, 0.32, 0.05), strength=12.0, scale=3.0, width=0.06):
    """obsidian rock with glowing voronoi crack network"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (*rock, 1)
    bs.inputs["Roughness"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = scale
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = width
    mr.inputs["From Max"].default_value = 0.0
    nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(mr.outputs["Result"], mul.inputs[0])
    nt.links.new(nz.outputs["Fac"], mul.inputs[1])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = strength * 2
    nt.links.new(mul.outputs[0], st.inputs[0])
    bs.inputs["Emission Color"].default_value = (*lava, 1)
    nt.links.new(st.outputs[0], bs.inputs["Emission Strength"])
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.5
    nt.links.new(vo.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


def titan(k, m, eye_m, name="titan"):
    """hulking horned rock demon lunging along +X (built at origin, ~7 m long): returns joined object"""
    P = [k.sphere(name + "_torso", 1.0, (0, 0, 0), m, scale=(1.9, 1.3, 1.5)),
         k.sphere(name + "_chest", 1.0, (1.1, 0, 0.5), m, scale=(1.3, 1.5, 1.2)),
         k.sphere(name + "_head", 0.65, (2.4, 0, 1.0), m, scale=(1.0, 0.85, 0.95))]
    for s in (-1, 1):
        P.append(k.cyl(name + f"_horn{s}", 0.18, 1.3, (2.3, s * 0.55, 1.9), m, r2=0.01, rot=(s * -35, 25, 0)))
        P.append(k.sphere(name + f"_eye{s}", 0.09, (2.95, s * 0.22, 1.15), eye_m, scale=(0.6, 1.4, 0.7)))
        # arms reaching forward
        P.append(k.cyl(name + f"_uarm{s}", 0.45, 2.2, (2.0, s * 1.4, 0.2), m, r2=0.35, rot=(s * 20, 70, 0)))
        P.append(k.cyl(name + f"_farm{s}", 0.35, 2.0, (3.6, s * 1.6, 0.0), m, r2=0.28, rot=(s * 10, 95, 0)))
        P.append(k.sphere(name + f"_fist{s}", 0.45, (4.6, s * 1.6, -0.1), m))
        # legs trailing behind
        P.append(k.cyl(name + f"_thigh{s}", 0.55, 2.4, (-1.8, s * 0.7, -0.9), m, r2=0.4, rot=(0, 120, 0)))
        P.append(k.cyl(name + f"_shin{s}", 0.4, 2.2, (-3.6, s * 0.75, -0.6), m, r2=0.25, rot=(0, 75, 0)))
    for o in P:
        if not o.name.startswith(name + "_eye") and not o.name.startswith(name + "_horn"):
            k.displace(o, strength=0.15, size=0.4)
    return k.join(P, name)


def spiral_galaxy(k, center, r, face_to, color=(0.55, 0.45, 1.0), core=(1.0, 0.85, 0.6), arms=3, strength=3.0, name="galaxy",
                  tilt=60.0):
    """flat glowing spiral: soft disc + log-spiral emissive arms + bright core"""
    c = Vector(center)
    P = [k.disc(name + "_disc", r, (0, 0, 0), soft_glow(name + "_disc_m", color, strength * 0.5, 1.5, noise=0.6), rot=(90, 0, 0)),
         k.sphere(name + "_core", r * 0.08, (0, 0, 0), k.glow_falloff(name + "_core_m", core, strength * 4, 1.0))]
    am = k.glow_falloff(name + "_arm_m", color, strength, 0.8)
    for a in range(arms):
        pts, ws = [], []
        for i in range(40):
            t = i / 39
            ang = 2 * math.pi * a / arms + t * 3.6
            rr = r * (0.08 + 0.9 * t)
            pts.append((math.cos(ang) * rr, 0, math.sin(ang) * rr))
            ws.append(r * 0.12 * (1 - t * 0.7))
        P.append(k.ribbon(name + f"_arm{a}", pts, ws, am, up=(0, 1, 0)))
    g = k.join(P, name)
    g.location = c
    g.rotation_euler = (Vector(face_to) - c).to_track_quat("-Y", "Z").to_euler()
    g.rotation_euler.rotate_axis("X", math.radians(tilt))
    g.visible_shadow = False
    return g


def chakra(k, center, r, face_to, color=(1.0, 0.75, 0.3), strength=15.0, teeth=16, name="chakra"):
    """Sudarshana disc: rim, hub, spokes and teeth, emissive gold"""
    c = Vector(center)
    em = k.emission(name + "_m", color, strength)
    P = [k.torus(name + "_rim", r, r * 0.08, (0, 0, 0), em, rot=(90, 0, 0), seg=96, minor=8),
         k.torus(name + "_inner", r * 0.45, r * 0.05, (0, 0, 0), em, rot=(90, 0, 0), seg=64, minor=6)]
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        P.append(k.ribbon(name + f"_t{i}", [(math.cos(a) * r, 0, math.sin(a) * r), (math.cos(a + 0.12) * r * 1.3, 0, math.sin(a + 0.12) * r * 1.3)],
                          [r * 0.12, 0.0], em, up=(0, 1, 0)))
        if i % 2 == 0:
            P.append(k.ribbon(name + f"_s{i}", [(math.cos(a) * r * 0.45, 0, math.sin(a) * r * 0.45), (math.cos(a) * r, 0, math.sin(a) * r)],
                              [r * 0.04, r * 0.04], em, up=(0, 1, 0)))
    g = k.join(P, name)
    g.location = c
    g.rotation_euler = (Vector(face_to) - c).to_track_quat("-Y", "Z").to_euler()
    g.visible_shadow = False
    return g


def soft_glow(name, color, strength=2.0, power=2.0, noise=0.0):
    """radial soft glow for flat discs / squashed spheres: bright centre fading to fully transparent edge
    (Generated coords, so any mesh size works); noise > 0 breaks it into nebula wisps"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY_ADD"
    vm.inputs[1].default_value = (2, 2, 2); vm.inputs[2].default_value = (-1, -1, -1)
    nt.links.new(tc.outputs["Generated"], vm.inputs[0])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    nt.links.new(vm.outputs[0], ln.inputs[0])
    inv = nt.nodes.new("ShaderNodeMapRange"); inv.inputs["From Min"].default_value = 1.0; inv.inputs["From Max"].default_value = 0.0
    nt.links.new(ln.outputs["Value"], inv.inputs["Value"])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = power
    nt.links.new(inv.outputs["Result"], pw.inputs[0])
    f = pw.outputs[0]
    if noise > 0:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value = 0.35; cr.inputs["From Max"].default_value = 0.75
        nt.links.new(nz.outputs["Fac"], cr.inputs["Value"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "FLOAT"; mx.inputs["Factor"].default_value = noise
        mx.inputs["A"].default_value = 1.0
        nt.links.new(cr.outputs["Result"], mx.inputs["B"])
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        nt.links.new(f, mm.inputs[0]); nt.links.new(mx.outputs["Result"], mm.inputs[1])
        f = mm.outputs[0]
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color[:3], 1)
    sm = nt.nodes.new("ShaderNodeMath"); sm.operation = "MULTIPLY"; sm.inputs[1].default_value = strength
    nt.links.new(f, sm.inputs[0]); nt.links.new(sm.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(f, mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except AttributeError:
        pass
    return m


def pyramid_roof(k, loc, base=16.0, h=14.0, tiers=12, m=None, name="jagmohan"):
    """Odisha pidha deul: stacked receding horizontal cornice slabs with a bell-shaped top"""
    x, y, z = loc
    P = [k.box(name + "_walls", (base, base, h * 0.45), (0, 0, h * 0.225), m)]
    zz = h * 0.45
    th = h * 0.45 / tiers
    for i in range(tiers):
        f = 1 - i / tiers
        s = base * (0.35 + 0.7 * f)
        P.append(k.box(name + f"_slab{i}", (s, s, th * 0.6), (0, 0, zz + th * 0.3), m))
        P.append(k.box(name + f"_rec{i}", (s * 0.92, s * 0.92, th * 0.4), (0, 0, zz + th * 0.8), m))
        zz += th
    P.append(k.sphere(name + "_bell", base * 0.2, (0, 0, zz + base * 0.05), m, seg=16, scale=(1, 1, 0.6)))
    P.append(k.cyl(name + "_kalasha", base * 0.04, h * 0.1, (0, 0, zz + base * 0.15), m, seg=8, r2=0.01))
    o = k.join(P, name)
    o.location = (x, y, z)
    return o


def palm(k, loc, h=14.0, m=None, lean=8.0, seed=0, name="palm"):
    rnd = random.Random(seed)
    P = []
    pts, ws = [], []
    top = Vector((math.sin(math.radians(lean)) * h, 0, h))
    for i in range(8):
        t = i / 7
        pts.append(Vector((top.x * t ** 1.5, 0, h * t)))
    for i in range(7):
        a, b = pts[i], pts[i + 1]
        c = k.cyl(name + f"_tr{i}", 0.25 * h / 14 * (1 - i * 0.06), (b - a).length, (0, 0, 0), m, seg=8)
        c.location = a          # kit cyl grows from its base
        c.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        P.append(c)
    for j in range(11):
        ang = 2 * math.pi * j / 11 + rnd.uniform(-0.2, 0.2)
        L = rnd.uniform(3.5, 5.0) * h / 14
        d = Vector((math.cos(ang), math.sin(ang), 0))
        fp = [top, top + d * L * 0.5 + Vector((0, 0, 0.6)), top + d * L + Vector((0, 0, -1.2))]
        P.append(k.ribbon(name + f"_fr{j}", fp, [0.15 * h / 14, 0.6 * h / 14, 0.05], m, up=(0, 0, 1)))
    o = k.join(P, name)
    o.location = loc
    return o


def tube(k, pts, r0, r1, m, name="tube", seg=10):
    """tapered tube through points (tusks, rails): chain of cylinders, joined"""
    P = []
    n = len(pts) - 1
    for i in range(n):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        r = r0 + (r1 - r0) * i / max(1, n - 1)
        rr = r0 + (r1 - r0) * (i + 1) / max(1, n)
        c = k.cyl(f"{name}{i}", r, (b - a).length * 1.02, (0, 0, 0), m, seg=seg, r2=rr)
        c.location = a          # kit cyl grows from its base
        c.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        P.append(c)
    return k.join(P, name)


def tusk(k, base, h, m, curl=0.5, side=1, r=0.6, name="tusk"):
    pts = []
    for i in range(13):
        t = i / 12
        ang = t * math.pi * curl
        pts.append(Vector(base) + Vector((side * h * 0.35 * (1 - math.cos(ang)), -h * 0.15 * math.sin(ang), h * t)))
    return tube(k, pts, r, r * 0.08, m, name=name)


def figurine(k, loc, s, m, rnd, name="fig"):
    """tiny carved deity / dancer for relief walls: plinth, legs, hips, torso, head, crown, arms, prabhavali halo"""
    x, y, z = loc
    P = [k.box(name + "_pl", (0.5 * s, 0.35 * s, 0.1 * s), (x, y, z + 0.05 * s), m),
         k.cyl(name + "_legs", 0.13 * s, 0.38 * s, (x, y, z + 0.1 * s), m, seg=8, r2=0.1 * s),
         k.sphere(name + "_hips", 0.15 * s, (x, y, z + 0.5 * s), m, seg=10, scale=(1.1, 0.7, 0.8)),
         k.cyl(name + "_body", 0.1 * s, 0.3 * s, (x, y, z + 0.5 * s), m, seg=8, r2=0.14 * s),
         k.sphere(name + "_chest", 0.13 * s, (x, y, z + 0.76 * s), m, seg=10, scale=(1.2, 0.7, 0.7)),
         k.sphere(name + "_head", 0.085 * s, (x, y, z + 0.92 * s), m, seg=10),
         k.cyl(name + "_crown", 0.075 * s, 0.2 * s, (x, y, z + 0.98 * s), m, seg=6, r2=0.015 * s),
         k.disc(name + "_halo", 0.3 * s, (x, y + 0.12 * s, z + 0.85 * s), m, rot=(90, 0, 0), seg=16)]
    a = rnd.uniform(-60, 60)
    for sx in (-1, 1):
        P.append(k.cyl(name + f"_arm{sx}", 0.035 * s, 0.34 * s, (x + sx * 0.14 * s, y, z + 0.8 * s), m, seg=6,
                       rot=(0, sx * (100 + a * 0.6), 0)))
        P.append(k.cyl(name + f"_arm2{sx}", 0.03 * s, 0.3 * s, (x + sx * 0.12 * s, y - 0.02 * s, z + 0.78 * s), m, seg=6,
                       rot=(0, sx * (150 + a * 0.4), 0)))
    return P


def mural_mat(name, palette, scale=6.0, rough=0.8, seed=0.0, warp=1.5):
    """painted fresco: warped voronoi patches coloured from palette (list of rgb) + fine pigment noise"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wn = nt.nodes.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = scale * 0.5
    wn.noise_dimensions = "4D"
    wn.inputs["W"].default_value = seed
    mix = nt.nodes.new("ShaderNodeVectorMath"); mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = (warp * 0.1, warp * 0.1, warp * 0.1)
    nt.links.new(wn.outputs["Color"], mix.inputs[0])
    nt.links.new(tc.outputs["Object"], mix.inputs[2])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale
    nt.links.new(mix.outputs[0], vo.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    n = len(palette)
    while len(els) < n:
        els.new(0.5)
    for i, c in enumerate(palette):
        els[i].position = i / n
        els[i].color = (*c, 1)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vo.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], ramp.inputs["Fac"])
    fn = nt.nodes.new("ShaderNodeTexNoise"); fn.inputs["Scale"].default_value = scale * 12
    mul = nt.nodes.new("ShaderNodeMixRGB"); mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 0.35
    nt.links.new(ramp.outputs[0], mul.inputs[1])
    nt.links.new(fn.outputs["Color"], mul.inputs[2])
    nt.links.new(mul.outputs[0], bs.inputs["Base Color"])
    edge = nt.nodes.new("ShaderNodeTexVoronoi"); edge.feature = "DISTANCE_TO_EDGE"; edge.inputs["Scale"].default_value = scale
    nt.links.new(mix.outputs[0], edge.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.15
    nt.links.new(edge.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


def bolt(k, p0, p1, m, r=0.03, jag=0.35, segs=14, branches=3, depth=2, rnd=None, name="bolt"):
    """jagged branching lightning: poly curve with bevel, recursive forks; returns list of objects"""
    import bpy
    rnd = rnd or random.Random(0)
    a, b = Vector(p0), Vector(p1)
    L = (b - a).length
    pts = [a]
    for i in range(1, segs):
        t = i / segs
        off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * jag * L / segs * 2.5
        pts.append(a.lerp(b, t) + off)
    pts.append(b)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 1
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        sp.points[i].radius = 1.0 - 0.7 * i / len(pts)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    o.visible_shadow = False
    out = [o]
    if depth > 0:
        for j in range(branches):
            s = pts[rnd.randint(2, len(pts) - 3)]
            d = (b - a).normalized()
            side = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.3))).normalized()
            e = s + (d * 0.4 + side).normalized() * L * rnd.uniform(0.2, 0.45)
            out += bolt(k, s, e, m, r * 0.6, jag, max(5, segs // 2), branches - 1, depth - 1, rnd, f"{name}_{j}")
    return out
