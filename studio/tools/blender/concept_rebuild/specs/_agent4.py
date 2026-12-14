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


def palette_mat(name, colors, scale=4.0, kind="voronoi", rough=0.7, bump=0.2, grime=0.35, axis_scale=(1, 1, 1),
                metal=0.0, coords="Object", direction="X"):
    """dense multicoloured pattern (murals, painted walls, patterned drapes): a scalar pattern -> constant colour ramp
    over the given palette, darkened by a weathering noise. kind: voronoi (mosaic of pigment patches),
    stripes (woven bands), checker (block-print motifs)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = axis_scale
    nt.links.new(tc.outputs[coords], mp.inputs["Vector"])
    if kind == "voronoi":
        t = nt.nodes.new("ShaderNodeTexVoronoi"); t.inputs["Scale"].default_value = scale
        nt.links.new(mp.outputs[0], t.inputs["Vector"])
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(t.outputs["Color"], sep.inputs[0])
        fac = sep.outputs[0]
        ed = nt.nodes.new("ShaderNodeTexVoronoi"); ed.feature = "DISTANCE_TO_EDGE"; ed.inputs["Scale"].default_value = scale
        nt.links.new(mp.outputs[0], ed.inputs["Vector"])
        edge = ed.outputs["Distance"]
    elif kind == "stripes":
        t = nt.nodes.new("ShaderNodeTexWave"); t.inputs["Scale"].default_value = scale
        t.wave_profile = "SAW"; t.inputs["Distortion"].default_value = 0.0; t.bands_direction = direction
        nt.links.new(mp.outputs[0], t.inputs["Vector"])
        fac = t.outputs["Fac"]
        edge = None
    else:
        t = nt.nodes.new("ShaderNodeTexChecker"); t.inputs["Scale"].default_value = scale
        t.inputs["Color1"].default_value = (0.2, 0.2, 0.2, 1); t.inputs["Color2"].default_value = (0.8, 0.8, 0.8, 1)
        w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = scale * 0.5
        nt.links.new(mp.outputs[0], t.inputs["Vector"]); nt.links.new(mp.outputs[0], w.inputs["Vector"])
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
        mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 0.5
        nt.links.new(t.outputs["Fac"], ad.inputs[0]); nt.links.new(w.outputs["Fac"], mu.inputs[0])
        nt.links.new(mu.outputs[0], ad.inputs[1])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
        nt.links.new(ad.outputs[0], fr.inputs[0])
        fac = fr.outputs[0]
        edge = None
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "CONSTANT"
    els = r.color_ramp.elements
    n = len(colors)
    els[0].position = 0.0; els[0].color = (*colors[0][:3], 1)
    els[1].position = 1.0 / n; els[1].color = (*colors[1 % n][:3], 1)
    for i in range(2, n):
        e = els.new(i / n); e.color = (*colors[i][:3], 1)
    nt.links.new(fac, r.inputs["Fac"])
    col = r.outputs["Color"]
    # weathering / pigment grime
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale * 2.5; nz.inputs["Detail"].default_value = 8
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    gm = nt.nodes.new("ShaderNodeMapRange"); gm.inputs["To Min"].default_value = 1.0 - grime; gm.inputs["To Max"].default_value = 1.0
    nt.links.new(nz.outputs["Fac"], gm.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(col, mix.inputs["A"])
    cm = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(gm.outputs["Result"], cm.inputs[i])
    nt.links.new(cm.outputs[0], mix.inputs["B"])
    out_col = mix.outputs["Result"]
    if edge is not None:     # dark outline between pigment patches (painted line work)
        er = nt.nodes.new("ShaderNodeMapRange"); er.inputs["From Min"].default_value = 0.0; er.inputs["From Max"].default_value = 0.05
        er.inputs["To Min"].default_value = 0.15
        nt.links.new(edge, er.inputs["Value"])
        m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs["Factor"].default_value = 1.0
        cm2 = nt.nodes.new("ShaderNodeCombineColor")
        for i in range(3):
            nt.links.new(er.outputs["Result"], cm2.inputs[i])
        nt.links.new(out_col, m2.inputs["A"]); nt.links.new(cm2.outputs[0], m2.inputs["B"])
        out_col = m2.outputs["Result"]
    nt.links.new(out_col, b.inputs["Base Color"])
    if bump > 0:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def drape(k, x0, x1, top_z, length, y, m, folds=9, depth=0.12, name="drape", sag=0.0):
    """hanging cloth panel with vertical folds between x0 and x1 (a subdivided grid, displaced in y by a sine)"""
    import bmesh
    bm = bmesh.new()
    nx, nz = folds * 6, 10
    V = []
    for j in range(nz + 1):
        row = []
        z = top_z - length * j / nz
        for i in range(nx + 1):
            t = i / nx
            x = x0 + (x1 - x0) * t
            yy = y + depth * math.sin(t * folds * 2 * math.pi) * (0.4 + 0.6 * j / nz)
            zz = z - sag * math.sin(t * math.pi) * (1 - j / nz)
            row.append(bm.verts.new((x, yy, zz)))
        V.append(row)
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    return k.mesh_obj(name, bm, m, smooth=True)


def schist_mat(name="schist", dark=(0.035, 0.035, 0.04), light=(0.1, 0.098, 0.095), patina=(0.32, 0.2, 0.08), rough=0.28,
               scale=6.0, patina_amt=0.8, ao_dist=0.25):
    """polished dark chloritic schist (Hoysala soapstone): near-black grey with silvery sheen, warm ochre patina
    collecting in the recesses (ambient-occlusion driven)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.7
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 10
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*dark, 1); r.color_ramp.elements[1].color = (*light, 1)
    nt.links.new(nz.outputs["Fac"], r.inputs["Fac"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = ao_dist; ao.samples = 8
    inv = nt.nodes.new("ShaderNodeMapRange"); inv.inputs["From Min"].default_value = 1.0; inv.inputs["From Max"].default_value = 0.3
    inv.inputs["To Max"].default_value = patina_amt
    nt.links.new(ao.outputs["AO"], inv.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(inv.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(r.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (*patina, 1)
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = rough; rr.inputs["To Max"].default_value = 0.85
    nt.links.new(inv.outputs["Result"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15
    nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = scale * 8
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    nt.links.new(nz2.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def ganesha(k, loc, s, m, name="ganesha", face=0.0):
    """seated four-armed Ganesha relief figure (~s m tall), facing -Y, with a crown and an arched prabhavali"""
    P = []
    P.append(k.box(name + "_pitha", (1.0 * s, 0.45 * s, 0.12 * s), (0, 0, 0.06 * s), m))
    P.append(k.sphere(name + "_lap", 0.36 * s, (0, -0.05 * s, 0.2 * s), m, scale=(1.3, 0.8, 0.45)))
    P.append(k.sphere(name + "_belly", 0.27 * s, (0, -0.08 * s, 0.4 * s), m, scale=(1.0, 0.9, 1.0)))
    P.append(k.sphere(name + "_chest", 0.22 * s, (0, 0, 0.6 * s), m, scale=(1.2, 0.7, 0.8)))
    P.append(k.sphere(name + "_head", 0.17 * s, (0, -0.04 * s, 0.82 * s), m, scale=(1.0, 0.9, 1.05)))
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_ear{sx}", 0.17 * s, (sx * 0.2 * s, 0.02 * s, 0.82 * s), m, scale=(0.9, 0.25, 1.2)))
        P.append(tusk(k, (sx * 0.06 * s, -0.16 * s, 0.76 * s), 0.12 * s, m, curl=0.2, side=sx, r=0.018 * s, name=name + f"_tusk{sx}"))
        # four arms: lower pair forward, upper pair raised holding goad / noose
        P.append(tube(k, [(sx * 0.22 * s, 0, 0.62 * s), (sx * 0.34 * s, -0.08 * s, 0.45 * s), (sx * 0.2 * s, -0.25 * s, 0.38 * s)],
                      0.05 * s, 0.035 * s, m, name=name + f"_larm{sx}"))
        P.append(tube(k, [(sx * 0.24 * s, 0.02 * s, 0.66 * s), (sx * 0.42 * s, 0.0, 0.78 * s), (sx * 0.44 * s, -0.04 * s, 0.98 * s)],
                      0.045 * s, 0.03 * s, m, name=name + f"_uarm{sx}"))
        P.append(k.sphere(name + f"_hand{sx}", 0.045 * s, (sx * 0.44 * s, -0.04 * s, 1.0 * s), m))
        P.append(k.cyl(name + f"_goad{sx}", 0.012 * s, 0.25 * s, (sx * 0.44 * s, -0.04 * s, 1.0 * s), m, r2=0.004 * s, rot=(0, sx * 20, 0)))
    trunk = [(0, -0.2 * s, 0.8 * s), (0, -0.26 * s, 0.66 * s), (0.04 * s, -0.27 * s, 0.52 * s), (0.12 * s, -0.25 * s, 0.44 * s),
             (0.18 * s, -0.24 * s, 0.48 * s)]
    P.append(tube(k, trunk, 0.06 * s, 0.025 * s, m, name=name + "_trunk"))
    P.append(k.cyl(name + "_crown", 0.12 * s, 0.32 * s, (0, -0.02 * s, 0.93 * s), m, seg=12, r2=0.03 * s))
    for i in range(4):
        P.append(k.torus(name + f"_crownband{i}", 0.12 * s * (1 - i * 0.18), 0.012 * s, (0, -0.02 * s, (0.96 + i * 0.07) * s), m,
                         seg=24, minor=6))
    P.append(k.torus(name + "_necklace", 0.17 * s, 0.018 * s, (0, -0.1 * s, 0.6 * s), m, rot=(70, 0, 0), seg=32, minor=6))
    # prabhavali: arched frame with beads
    arcm = []
    for i in range(25):
        a = math.pi * i / 24
        p = (math.cos(a) * 0.62 * s, 0.1 * s, 0.25 * s + math.sin(a) * 0.95 * s)
        arcm.append(k.sphere(name + f"_bead{i}", 0.05 * s, p, m, seg=10))
    P += arcm
    P.append(k.sphere(name + "_kirti", 0.13 * s, (0, 0.06 * s, 1.27 * s), m, scale=(1.3, 0.6, 1.0)))
    P.append(k.sphere(name + "_rat", 0.07 * s, (0.3 * s, -0.25 * s, 0.07 * s), m, scale=(1.6, 0.8, 0.8)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def hamsa_frieze(k, x0, x1, y, z, s, m, name="hamsa"):
    """row of carved swans (hamsa) facing alternately, on a moulding band"""
    P = [k.box(name + "_band", (x1 - x0, 0.3 * s, 0.5 * s), ((x0 + x1) / 2, y + 0.12 * s, z + 0.25 * s), m)]
    x = x0 + 0.35 * s
    i = 0
    while x < x1 - 0.3 * s:
        d = 1 if i % 2 else -1
        P.append(k.sphere(f"{name}_b{i}", 0.16 * s, (x, y, z + 0.22 * s), m, seg=12, scale=(1.4, 0.7, 0.75)))
        P.append(tube(k, [(x + d * 0.15 * s, y - 0.02 * s, z + 0.25 * s), (x + d * 0.24 * s, y - 0.03 * s, z + 0.4 * s),
                          (x + d * 0.2 * s, y - 0.03 * s, z + 0.47 * s)], 0.035 * s, 0.025 * s, m, name=f"{name}_n{i}", seg=6))
        P.append(k.sphere(f"{name}_h{i}", 0.04 * s, (x + d * 0.24 * s, y - 0.03 * s, z + 0.48 * s), m, seg=8))
        P.append(k.cyl(f"{name}_t{i}", 0.06 * s, 0.18 * s, (x - d * 0.2 * s, y, z + 0.25 * s), m, seg=6, r2=0.005 * s,
                       rot=(0, -d * 60, 0)))
        x += 0.55 * s
        i += 1
    return k.join(P, name)


def scroll_band(k, x0, x1, y, z, s, m, name="scroll"):
    """running vine-scroll moulding: alternating half-tori"""
    P = [k.box(name + "_band", (x1 - x0, 0.25 * s, 0.4 * s), ((x0 + x1) / 2, y + 0.1 * s, z + 0.2 * s), m)]
    x, i = x0 + 0.2 * s, 0
    while x < x1 - 0.2 * s:
        P.append(k.torus(f"{name}{i}", 0.14 * s, 0.035 * s, (x, y - 0.02 * s, z + 0.2 * s), m, rot=(90, 0, 0), seg=20, minor=6))
        P.append(k.sphere(f"{name}c{i}", 0.05 * s, (x, y - 0.04 * s, z + 0.2 * s), m, seg=8))
        x += 0.3 * s
        i += 1
    return k.join(P, name)


def point_glows(k, pts, r=(0.03, 0.08), color=(0.0, 0.9, 1.0), strength=20.0, seed=0, name="glows"):
    """emissive pinpoints at given world points (glowworms, fireflies), one mesh"""
    import bmesh
    from mathutils import Matrix
    rnd = random.Random(seed)
    bm = bmesh.new()
    for p in pts:
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(*r), matrix=Matrix.Translation(Vector(p)))
    o = k.mesh_obj(name, bm, k.emission(name + "_m", color, strength))
    o.visible_shadow = False
    return o


def dome_points(center, radii, n, zmin=0.2, ymin=-1.0, inset=0.97, seed=0):
    """random points on the inside of an ellipsoid dome (upper part)"""
    rnd = random.Random(seed)
    out = []
    while len(out) < n:
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        if d.z < zmin or d.y < ymin:
            continue
        out.append(Vector(center) + Vector((d.x * radii[0], d.y * radii[1], d.z * radii[2])) * inset)
    return out


def ink_hatch_mat(name, light_dir=(-0.4, -0.5, 0.75), tone=0.0, scale=38.0, ao=0.6, paper=(0.93, 0.92, 0.88),
                  ink=(0.02, 0.02, 0.02), ao_dist=0.6):
    """black-and-white comic / woodcut ink shader for Cycles: a fake Lambert term (normal . light_dir) times
    ambient occlusion picks how many screen-space hatch layers print: light = paper, mid = single diagonal
    hatch, dark = cross-hatch, darkest = solid ink. Emission only (scene lights do not matter).
    tone shifts the whole object darker (>0) or lighter (<0)."""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    L = Vector(light_dir).normalized()
    dp = nt.nodes.new("ShaderNodeVectorMath"); dp.operation = "DOT_PRODUCT"; dp.inputs[1].default_value = tuple(L)
    nt.links.new(geo.outputs["Normal"], dp.inputs[0])
    lam = nt.nodes.new("ShaderNodeMapRange"); lam.inputs["From Min"].default_value = -0.2; lam.inputs["From Max"].default_value = 1.0
    nt.links.new(dp.outputs["Value"], lam.inputs["Value"])
    aon = nt.nodes.new("ShaderNodeAmbientOcclusion"); aon.inputs["Distance"].default_value = ao_dist; aon.samples = 8
    aor = nt.nodes.new("ShaderNodeMapRange"); aor.inputs["To Min"].default_value = 1.0 - ao
    nt.links.new(aon.outputs["AO"], aor.inputs["Value"])
    sh = nt.nodes.new("ShaderNodeMath"); sh.operation = "MULTIPLY"
    nt.links.new(lam.outputs["Result"], sh.inputs[0]); nt.links.new(aor.outputs["Result"], sh.inputs[1])
    shade = nt.nodes.new("ShaderNodeMath"); shade.operation = "SUBTRACT"; shade.use_clamp = True
    nt.links.new(sh.outputs[0], shade.inputs[0]); shade.inputs[1].default_value = tone
    dark = nt.nodes.new("ShaderNodeMath"); dark.operation = "SUBTRACT"; dark.inputs[0].default_value = 1.0
    nt.links.new(shade.outputs[0], dark.inputs[1])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ink_terms = []
    for i, (rot, thr0) in enumerate(((0.0, 0.35), (1.5708, 0.62), (0.785, 0.8))):
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, rot)
        mp.inputs["Scale"].default_value = (1.78, 1.0, 1.0)     # undo the 9:16 / 16:9 window stretch a little
        nt.links.new(tc.outputs["Window"], mp.inputs["Vector"])
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.bands_direction = "DIAGONAL"; wv.inputs["Scale"].default_value = scale
        wv.inputs["Distortion"].default_value = 0.6; wv.inputs["Detail"].default_value = 1.0
        nt.links.new(mp.outputs[0], wv.inputs["Vector"])
        # line width grows with darkness above this layer's threshold
        wd = nt.nodes.new("ShaderNodeMapRange"); wd.inputs["From Min"].default_value = thr0; wd.inputs["From Max"].default_value = 1.0
        wd.inputs["To Min"].default_value = 0.0; wd.inputs["To Max"].default_value = 0.85
        nt.links.new(dark.outputs[0], wd.inputs["Value"])
        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"
        nt.links.new(wv.outputs["Fac"], lt.inputs[0]); nt.links.new(wd.outputs["Result"], lt.inputs[1])
        ink_terms.append(lt.outputs[0])
    acc = ink_terms[0]
    for t in ink_terms[1:]:
        mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
        nt.links.new(acc, mx.inputs[0]); nt.links.new(t, mx.inputs[1])
        acc = mx.outputs[0]
    solid = nt.nodes.new("ShaderNodeMath"); solid.operation = "GREATER_THAN"; solid.inputs[1].default_value = 0.9
    nt.links.new(dark.outputs[0], solid.inputs[0])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    nt.links.new(acc, mx.inputs[0]); nt.links.new(solid.outputs[0], mx.inputs[1])
    col = nt.nodes.new("ShaderNodeMix"); col.data_type = "RGBA"
    nt.links.new(mx.outputs[0], col.inputs["Factor"])
    col.inputs["A"].default_value = (*paper, 1); col.inputs["B"].default_value = (*ink, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(col.outputs["Result"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def yali(k, loc, s, m, eye_m=None, face=0.0, name="yali"):
    """rearing Hoysala yali / lion (~2.2*s m tall) on its hind legs, facing -Y (toward the camera side), open jaws,
    bulging eyes, curled mane, raised fore-paws, curling tail; joined"""
    eye_m = eye_m or m
    P = [k.box(name + "_base", (1.2 * s, 0.9 * s, 0.25 * s), (0, 0, 0.125 * s), m)]
    for sx in (-1, 1):
        P.append(tube(k, [(sx * 0.22 * s, 0.1 * s, 0.25 * s), (sx * 0.25 * s, -0.1 * s, 0.6 * s), (sx * 0.22 * s, 0.05 * s, 0.95 * s)],
                      0.11 * s, 0.14 * s, m, name=name + f"_hleg{sx}"))
        P.append(k.sphere(name + f"_hpaw{sx}", 0.12 * s, (sx * 0.22 * s, -0.1 * s, 0.3 * s), m, scale=(1, 1.4, 0.6)))
    P.append(k.sphere(name + "_hip", 0.32 * s, (0, 0.05 * s, 1.0 * s), m, scale=(1.1, 0.9, 1.0)))
    P.append(k.sphere(name + "_chest", 0.36 * s, (0, -0.05 * s, 1.45 * s), m, scale=(1.1, 0.9, 1.1)))
    # mane: rings of curls around the neck
    for i in range(14):
        a = 2 * math.pi * i / 14
        P.append(k.torus(name + f"_curl{i}", 0.07 * s, 0.025 * s, (math.cos(a) * 0.34 * s, -0.12 * s, 1.85 * s + math.sin(a) * 0.32 * s), m,
                         rot=(90, 0, 0), seg=16, minor=6))
    P.append(k.sphere(name + "_mane", 0.36 * s, (0, 0.0, 1.85 * s), m, scale=(1.1, 0.7, 1.0)))
    # head: muzzle pushed forward, open jaws, bulging eyes, brow ridge, horns/ears
    P.append(k.sphere(name + "_head", 0.26 * s, (0, -0.2 * s, 1.9 * s), m, scale=(1.0, 1.0, 0.95)))
    P.append(k.sphere(name + "_upjaw", 0.17 * s, (0, -0.42 * s, 1.92 * s), m, scale=(1.0, 1.4, 0.55)))
    P.append(k.sphere(name + "_lojaw", 0.14 * s, (0, -0.4 * s, 1.72 * s), m, scale=(0.9, 1.3, 0.45), ))
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_eye{sx}", 0.075 * s, (sx * 0.12 * s, -0.38 * s, 2.05 * s), eye_m))
        P.append(k.torus(name + f"_brow{sx}", 0.09 * s, 0.022 * s, (sx * 0.12 * s, -0.38 * s, 2.07 * s), m, rot=(80, 0, 0), seg=16, minor=6))
        P.append(k.cyl(name + f"_horn{sx}", 0.05 * s, 0.3 * s, (sx * 0.17 * s, -0.15 * s, 2.1 * s), m, r2=0.005 * s, rot=(-30, sx * 35, 0)))
        P.append(k.cyl(name + f"_fang{sx}", 0.025 * s, 0.12 * s, (sx * 0.08 * s, -0.55 * s, 1.88 * s), m, r2=0.004 * s, rot=(180, 0, 0)))
        # raised forelegs clawing forward
        P.append(tube(k, [(sx * 0.3 * s, -0.1 * s, 1.6 * s), (sx * 0.42 * s, -0.4 * s, 1.55 * s), (sx * 0.35 * s, -0.6 * s, 1.75 * s)],
                      0.1 * s, 0.08 * s, m, name=name + f"_fleg{sx}"))
        P.append(k.sphere(name + f"_fpaw{sx}", 0.1 * s, (sx * 0.35 * s, -0.62 * s, 1.78 * s), m, scale=(1, 1.2, 0.8)))
    P.append(tube(k, [(0, 0.3 * s, 0.9 * s), (0.1 * s, 0.6 * s, 1.1 * s), (0.05 * s, 0.65 * s, 1.5 * s), (-0.1 * s, 0.45 * s, 1.6 * s)],
                  0.06 * s, 0.03 * s, m, name=name + "_tail"))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def jali_mat(name, color=(0.7, 0.5, 0.26), scale=6.0, hole=0.32, rough=0.8):
    """pierced stone screen: star/lattice holes cut by transparency (Object coords, screen faces -Y in XZ)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.radians(90), 0, math.radians(45))
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale; vo.inputs["Randomness"].default_value = 0.0
    vo.distance = "MANHATTAN"
    nt.links.new(mp.outputs[0], vo.inputs["Vector"])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = hole
    nt.links.new(vo.outputs["Distance"], lt.inputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lt.outputs[0], mx.inputs[0])
    nt.links.new(bs.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def spectral_mat(name, color=(0.0, 0.9, 1.0), strength=6.0, base=0.12, blend=0.25):
    """translucent astral-projection skin: transparent body with a bright fresnel rim (outline glow)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = blend
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = base
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color[:3], 1)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except AttributeError:
        pass
    return m


def trishul(k, base, h, m, name="trishul"):
    """upright trident: shaft, cross-bar, three prongs (outer ones curving out), damaru knot"""
    x, y, z = base
    P = [k.cyl(name + "_shaft", 0.025 * h / 2.6, h * 0.82, (x, y, z), m, seg=8)]
    zt = z + h * 0.82
    P.append(k.box(name + "_bar", (h * 0.18, 0.03, 0.04), (x, y, zt), m))
    P.append(k.cyl(name + "_mid", 0.02, h * 0.18, (x, y, zt), m, seg=6, r2=0.002))
    for sx in (-1, 1):
        P.append(k.ribbon(name + f"_p{sx}", [(x + sx * h * 0.09, y, zt), (x + sx * h * 0.11, y, zt + h * 0.07),
                                              (x + sx * h * 0.07, y, zt + h * 0.15)], [0.05, 0.04, 0.0], m, up=(0, 1, 0)))
    P.append(k.sphere(name + "_knot", 0.05, (x, y, zt - h * 0.08), m, seg=10, scale=(1, 1, 1.4)))
    return k.join(P, name)


def lathe_pillar(k, loc, h, m, name="lathe"):
    """Hoysala lathe-turned bell pillar: square plinth, stacked turned discs/bells, square bracket capital"""
    x, y, z = loc
    P = [k.box(name + "_plinth", (0.9, 0.9, 0.4), (x, y, z + 0.2), m)]
    prof = [(0.36, 0.0), (0.27, 0.15), (0.34, 0.1), (0.22, 0.6), (0.3, 0.15), (0.4, 0.25), (0.3, 0.15), (0.22, 0.9),
            (0.26, 0.1), (0.36, 0.3), (0.26, 0.1), (0.2, 0.6), (0.42, 0.2), (0.52, 0.25)]
    zz = z + 0.4
    sc = (h - 0.4) / sum(p[1] for p in prof)
    for i, (r, dh) in enumerate(prof):
        P.append(k.cyl(f"{name}_s{i}", r, dh * sc, (x, y, zz), m, seg=24, r2=prof[min(i + 1, len(prof) - 1)][0]))
        zz += dh * sc
    P.append(k.box(name + "_bracket", (1.2, 1.2, 0.25), (x, y, zz + 0.12), m))
    return k.join(P, name)


def gopuram(k, loc, s, m, storeys=8, name="gopuram", face=0.0):
    """Dravidian gateway tower: base block, receding storeys with cornices and kudu niches, barrel-vault crown,
    kalasha finials. s = metres per unit (s=1: 24 m wide, ~48 m tall)"""
    P = [k.box(f"{name}_base", (24 * s, 12 * s, 10 * s), (0, 0, 5 * s), m),
         k.box(f"{name}_door", (5 * s, 12.4 * s, 8 * s), (0, 0, 4 * s), k.mat(name + "_dark", (0.01, 0.008, 0.006), rough=0.9))]
    z = 10 * s
    for i in range(storeys):
        f = 1 - i / (storeys + 2)
        hh = 4.2 * s
        P.append(k.box(f"{name}_t{i}", (22 * s * f, 10 * s * f, hh), (0, 0, z + hh / 2), m))
        P.append(k.box(f"{name}_c{i}", (23 * s * f, 11 * s * f, 0.5 * s), (0, 0, z + hh), m))
        for j in range(-2, 3):        # kudu niches / pilasters on the front face
            P.append(k.box(f"{name}_n{i}_{j}", (1.4 * s * f, 0.6 * s, hh * 0.6), (j * 4.2 * s * f, -5 * s * f - 0.2 * s, z + hh * 0.5), m))
        z += hh
    P.append(k.cyl(f"{name}_vault", 2.6 * s, 10 * s, (-5 * s, 0, z + 1.6 * s), m, rot=(0, 90, 0)))
    for j in range(5):
        P.append(k.cyl(f"{name}_kal{j}", 0.35 * s, 2.4 * s, (-4 * s + j * 2 * s, 0, z + 3.6 * s), m, r2=0.05))
    g = k.join(P, name)
    g.location = loc
    g.rotation_euler = (0, 0, math.radians(face))
    return g


def flower_meadow(k, center, extent, n, m, r=(0.04, 0.09), seed=0, name="flowers"):
    """small pale flower heads scattered just above the ground (one mesh)"""
    import bmesh
    from mathutils import Matrix
    rnd = random.Random(seed)
    bm = bmesh.new()
    cx, cy = center
    for _ in range(n):
        p = Vector((cx + rnd.uniform(-extent[0], extent[0]), cy + rnd.uniform(-extent[1], extent[1]), rnd.uniform(0.15, 0.5)))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(*r), matrix=Matrix.Translation(p))
    return k.mesh_obj(name, bm, m)


def figure(k, J, skin, cloth=None, armor=None, name="fig", s=1.0, head_r=0.12, muscle=1.0):
    """primitive humanoid from a joint dict (local metres, figure ~1.8 m): keys pelvis chest head
    sL eL hL sR eR hR (shoulder/elbow/hand) pL kL fL pR kR fR (hip/knee/foot). Missing keys are skipped.
    cloth = dhoti around the pelvis and thighs, armor = breastplate shell. Returns the joined object."""
    V = {n: Vector(p) * s for n, p in J.items()}
    cloth = cloth or skin
    P = []
    mu = muscle * s
    if "pelvis" in V and "chest" in V:
        P.append(tube(k, [V["pelvis"], V["chest"]], 0.16 * mu, 0.2 * mu, armor or skin, name=name + "_torso", seg=14))
        P.append(k.sphere(name + "_chestb", 0.21 * mu, tuple(V["chest"]), armor or skin, seg=16, scale=(1.25, 0.8, 0.75)))
        P.append(k.sphere(name + "_hipb", 0.19 * mu, tuple(V["pelvis"]), cloth, seg=16, scale=(1.15, 0.9, 0.8)))
    if "head" in V:
        P.append(k.sphere(name + "_head", head_r * s, tuple(V["head"]), skin, seg=16, scale=(0.9, 1.0, 1.1)))
        if "chest" in V:
            P.append(tube(k, [V["chest"], V["head"]], 0.07 * mu, 0.06 * mu, skin, name=name + "_neck", seg=10))
    for a, b, c, r0 in (("sL", "eL", "hL", 0.075), ("sR", "eR", "hR", 0.075), ("pL", "kL", "fL", 0.1), ("pR", "kR", "fR", 0.1)):
        if a in V and b in V:
            leg = a.startswith("p")
            m1 = cloth if leg else skin
            P.append(tube(k, [V[a], V[b]], r0 * mu, r0 * 0.8 * mu, m1, name=f"{name}_{a}{b}", seg=10))
            if c in V:
                P.append(tube(k, [V[b], V[c]], r0 * 0.8 * mu, r0 * 0.55 * mu, skin, name=f"{name}_{b}{c}", seg=10))
                P.append(k.sphere(f"{name}_{c}x", (0.06 if not leg else 0.07) * mu, tuple(V[c]), skin, seg=10,
                                  scale=(1, 1.6, 0.7) if leg else (1, 1, 1)))
            if not leg:
                P.append(k.sphere(f"{name}_{a}d", 0.1 * mu, tuple(V[a]), armor or skin, seg=12))
    return k.join(P, name)


def zigzag_bolt(k, p0, p1, m, n=10, jitter=0.3, w=0.06, seed=0, name="bolt"):
    """jagged emissive lightning ribbon from p0 to p1 (seen from any side: two crossed ribbons)"""
    rnd = random.Random(seed)
    a, b = Vector(p0), Vector(p1)
    pts = [a.lerp(b, i / n) + (Vector([rnd.uniform(-jitter, jitter) for _ in range(3)]) if 0 < i < n else Vector()) for i in range(n + 1)]
    ws = [w * (1 - 0.6 * i / n) for i in range(n + 1)]
    r1 = k.ribbon(name + "_a", [tuple(p) for p in pts], ws, m, up=(0, 1, 0))
    r2 = k.ribbon(name + "_b", [tuple(p) for p in pts], ws, m, up=(1, 0, 0))
    o = k.join([r1, r2], name)
    o.visible_shadow = False
    return o


def wp_color(t):
    """Blender weight-paint ramp: 0 = cobalt blue, 0.25 cyan, 0.5 green, 0.75 yellow, 1 = red"""
    stops = [(0.0, (0.02, 0.04, 0.8)), (0.25, (0.0, 0.5, 0.75)), (0.5, (0.05, 0.7, 0.08)), (0.75, (0.85, 0.75, 0.02)),
             (1.0, (0.85, 0.03, 0.02))]
    t = max(0.0, min(1.0, t))
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            return tuple(a + (b - a) * f for a, b in zip(c0, c1))
    return stops[-1][1]


def cam_overlay(k, cam, rects, d=0.3, name="ui"):
    """flat emissive screen-space rectangles parented to the camera (viewport UI chrome). rects = list of
    (x0, y0, x1, y1, rgb, strength) in frame fractions (0,0 = bottom-left). Uses the camera's lens/sensor/aspect."""
    import bpy
    sc = bpy.context.scene
    asp = sc.render.resolution_y / sc.render.resolution_x
    hw = d * cam.data.sensor_width / 2 / cam.data.lens
    W, H = 2 * hw, 2 * hw * asp
    if asp > 1:     # portrait: sensor fits the height
        H, W = 2 * hw, 2 * hw / asp
    out = []
    for i, (x0, y0, x1, y1, col, st) in enumerate(rects):
        p = k.plane(f"{name}{i}", (x1 - x0) * W, (y1 - y0) * H, (0, 0, 0), k.emission(f"{name}{i}_m", col, st))
        p.parent = cam
        p.location = ((x0 + x1) / 2 * W - W / 2, (y0 + y1) / 2 * H - H / 2, -d + i * 1e-5)
        p.visible_shadow = False
        out.append(p)
    return out


def noise_emission_mat(name, c1, c2, strength=2.0, scale=2.0, alpha=1.0, detail=8.0, lo=0.35, hi=0.75):
    """(copied from _agent3 for REF-0327) emissive cloudy noise (nebula plates, cosmic body): noise -> ramp(c1..c2) -> emission, mixed with transparency
    by the same noise when alpha < 1"""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    rp = nt.nodes.new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].position, e[0].color = lo, (*c1, 1)
    e[1].position, e[1].color = hi, (*c2, 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(rp.outputs["Color"], em.inputs["Color"])
    if alpha >= 1.0:
        nt.links.new(em.outputs[0], out.inputs[0])
        return m
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = lo - 0.1
    mr.inputs["From Max"].default_value = hi + 0.1
    mr.inputs["To Max"].default_value = alpha
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def rock_mass(k, name, center, scale, m, disp=0.8, size=2.0, seed=0, seg=48, flat_top=None):
    """dense sphere with its scale baked in, then displaced (cliffs, canyon walls, ledges). flat_top = local z
    fraction (0..1) above which the crown is squashed flat"""
    import bmesh
    import bpy
    o = k.sphere(name, 1.0, (0, 0, 0), m, seg=seg)
    o.scale = scale
    bpy.context.view_layer.objects.active = o
    o.data.transform(o.matrix_basis); o.matrix_basis.identity()
    if flat_top is not None:
        zc = flat_top * scale[2]
        bm = bmesh.new(); bm.from_mesh(o.data)
        for v in bm.verts:
            if v.co.z > zc:
                v.co.z = zc + (v.co.z - zc) * 0.03
        bm.to_mesh(o.data); bm.free()
    o.location = center
    k.displace(o, strength=disp, size=size, seed=seed)
    return o


def stripe_mat(name, base=(0.9, 0.88, 0.84), stripe=(0.02, 0.02, 0.025), scale=3.0, width=0.18, rough=0.6):
    """white-tiger fur: distorted wave bands (Object coords along X)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = width; mr.inputs["From Max"].default_value = width + 0.05
    nt.links.new(wv.outputs["Fac"], mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (*stripe, 1); mx.inputs["B"].default_value = (*base, 1)
    nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    return m


def quadruped(k, loc, s, body_m, face=0.0, name="beast", head_m=None, eye_m=None, tail=True, kind="tiger"):
    """primitive big cat / crocodile body built along +X at origin then placed. s = body length scale (~2.2 m for s=1).
    kind 'tiger' = tall legs, round head; 'croc' = low, long snout and tail"""
    head_m = head_m or body_m
    P = []
    if kind == "croc":
        P.append(k.sphere(name + "_body", 1.0, (0, 0, 0.25 * s), body_m, seg=24, scale=(1.3 * s, 0.45 * s, 0.22 * s)))
        P.append(k.sphere(name + "_head", 1.0, (1.55 * s, 0, 0.25 * s), head_m, seg=20, scale=(0.35 * s, 0.25 * s, 0.14 * s)))
        P.append(k.sphere(name + "_snout", 1.0, (2.2 * s, 0, 0.22 * s), head_m, seg=16, scale=(0.55 * s, 0.13 * s, 0.08 * s)))
        P.append(tube(k, [Vector((-1.2 * s, 0, 0.25 * s)), Vector((-2.2 * s, 0.2 * s, 0.2 * s)), Vector((-3.0 * s, 0.5 * s, 0.15 * s))],
                      0.22 * s, 0.03 * s, body_m, name=name + "_tail"))
        for sx in (-1, 1):
            for lx in (0.8, -0.7):
                P.append(tube(k, [Vector((lx * s, sx * 0.35 * s, 0.2 * s)), Vector((lx * s + 0.1 * s, sx * 0.7 * s, 0.02 * s))],
                              0.09 * s, 0.06 * s, body_m, name=f"{name}_leg{sx}{lx}"))
            if eye_m:
                P.append(k.sphere(f"{name}_eye{sx}", 0.04 * s, (1.5 * s, sx * 0.14 * s, 0.38 * s), eye_m))
    else:
        P.append(k.sphere(name + "_body", 1.0, (0, 0, 0.95 * s), body_m, seg=24, scale=(0.95 * s, 0.38 * s, 0.38 * s)))
        P.append(k.sphere(name + "_chest", 1.0, (0.65 * s, 0, 1.0 * s), body_m, seg=20, scale=(0.45 * s, 0.4 * s, 0.45 * s)))
        P.append(k.sphere(name + "_head", 1.0, (1.2 * s, 0, 1.3 * s), head_m, seg=20, scale=(0.32 * s, 0.28 * s, 0.27 * s)))
        P.append(k.sphere(name + "_muzzle", 1.0, (1.45 * s, 0, 1.22 * s), head_m, seg=14, scale=(0.16 * s, 0.16 * s, 0.12 * s)))
        for sx in (-1, 1):
            P.append(k.sphere(f"{name}_ear{sx}", 0.08 * s, (1.1 * s, sx * 0.18 * s, 1.55 * s), head_m, scale=(0.6, 1, 1)))
            for lx in (0.7, -0.65):
                P.append(tube(k, [Vector((lx * s, sx * 0.22 * s, 0.95 * s)), Vector((lx * s + 0.05 * s, sx * 0.22 * s, 0.45 * s)),
                                  Vector((lx * s + 0.12 * s, sx * 0.22 * s, 0.05 * s))], 0.13 * s, 0.08 * s, body_m,
                              name=f"{name}_leg{sx}{lx}"))
            if eye_m:
                P.append(k.sphere(f"{name}_eye{sx}", 0.035 * s, (1.47 * s, sx * 0.12 * s, 1.36 * s), eye_m))
        if tail:
            P.append(tube(k, [Vector((-0.9 * s, 0, 1.1 * s)), Vector((-1.4 * s, 0, 1.2 * s)), Vector((-1.7 * s, 0, 1.6 * s))],
                          0.07 * s, 0.04 * s, body_m, name=name + "_tail"))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


# ---------------------------------------------------------------------------------------------- wave 13 helpers
FONT_SERIF_BOLD = "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"
FONT_SANS_BOLD = "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"


def text_mesh(k, body, loc, size, m, name, font=FONT_SERIF_BOLD, extrude=0.0, face=0.0):
    """flat (or extruded) text mesh standing up, reading toward -Y (copy of REF-0244's helper, plus font/extrude)"""
    import bpy
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    t = bpy.data.objects.new(name + "_crv", cu)
    k.link(t)
    t.location = loc
    t.rotation_euler = (math.pi / 2, 0, math.radians(face))
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o = bpy.data.objects.new(name, me)
    k.link(o)
    o.matrix_world = t.matrix_world.copy()
    bpy.data.objects.remove(t)
    o.data.materials.append(m)
    return o


def ramp_mat(name, stops, axis="Z", emit=1.0, rough=0.6, lo=0.0, hi=1.0, space="Generated"):
    """colour ramp along an object's Generated (or Object) axis: stops = [(pos, (r,g,b)), ...].
    emit > 0 -> pure emission of that strength (backdrops, weight-paint heatmaps); emit = 0 -> Principled base colour."""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs[space], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = lo
    mr.inputs["From Max"].default_value = hi
    nt.links.new(sep.outputs[axis], mr.inputs["Value"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    el = cr.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
    el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]:
        e = el.new(p)
        e.color = (*c, 1)
    nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
    if emit > 0:
        sh = nt.nodes.new("ShaderNodeEmission")
        sh.inputs["Strength"].default_value = emit
        nt.links.new(cr.outputs["Color"], sh.inputs["Color"])
    else:
        sh = nt.nodes.new("ShaderNodeBsdfPrincipled")
        sh.inputs["Roughness"].default_value = rough
        nt.links.new(cr.outputs["Color"], sh.inputs["Base Color"])
    nt.links.new(sh.outputs[0], out.inputs["Surface"])
    return m


def bone_octa(k, p0, p1, m, name="bone"):
    """Blender-style octahedral armature bone drawn as a mesh from p0 to p1"""
    from mathutils import Vector as V
    p0, p1 = V(p0), V(p1)
    d = p1 - p0
    L = d.length
    q = d.to_track_quat("Z", "Y")
    w = 0.1 * L
    verts = [(0, 0, 0), (w, 0, w), (0, w, w), (-w, 0, w), (0, -w, w), (0, 0, L)]
    faces = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)]
    import bpy
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    k.link(o)
    o.data.materials.append(m)
    o.rotation_euler = q.to_euler()
    o.location = p0
    return o


def hold_sword(k, h, side="R", length=1.1, m=None, dirn=None, name="sword"):
    """copy of _agent2.hold_sword: a sword in the hero's hand, blade continuing the forearm line (or along dirn)"""
    import bpy
    bpy.context.view_layer.update()
    pf = h.rig.matrix_world @ h.pb[f"forearm_fk.{side}"].matrix
    ph = h.rig.matrix_world @ h.pb[f"hand_fk.{side}"].matrix
    d = Vector(dirn).normalized() if dirn else (ph.translation - pf.translation).normalized()
    grip = ph.translation + d * 0.08
    s = k.sword((0, 0, 0), length, m, name=name)
    s.location = grip
    s.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return s, grip, grip + d * (length + 0.12)


def bake_hero(h):
    """copy of _agent2.bake_hero: freeze a posed hero into static world-space meshes (origin at the rig's feet)"""
    import bpy
    from mathutils import Matrix
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    objs = [o for o in h.rig.children_recursive if o.type == "MESH"]
    objs += [o for o in bpy.data.objects if o.type == "MESH" and any(md.type == "ARMATURE" and md.object == h.rig for md in o.modifiers)]
    base = h.rig.matrix_world.translation.copy()
    out = []
    for o in set(objs):
        if o.name.startswith("WGT") or o.hide_render:
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(Matrix.Translation(-base) @ o.matrix_world)
        out.append(me)
    return out


def place_baked(meshes, loc, face=0.0, name="baked", scale=1.0):
    """copy of _agent2.place_baked: an empty at loc/face holding one object per baked mesh"""
    import bpy
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    for i, me in enumerate(meshes):
        o = bpy.data.objects.new(f"{name}_{i}", me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(face))
    root.scale = (scale, scale, scale)
    return root


# ---------------------------------------------------------------------------------------------- wave 15 helpers
def register_namaste(k):
    """(copied from _agent5.register_poses3) 'namaste' pose: palms pressed before the chest, head slightly bowed"""

    def namaste(h):
        from moves import arm
        for s in "LR":
            arm(h, s, (0.3, -0.35, -0.88), (-0.62, -0.55, 0.55), (-0.25, -0.3, 0.92))
        h.fingers("L", 5); h.fingers("R", 5)
        h.turn("head", "X", 10)

    k.POSES["namaste"] = namaste


def no_hero_subsurf():
    """(copied from _agent5) drop hero render subsurf to save RAM"""
    import bpy
    for o in bpy.data.objects:
        for md in getattr(o, "modifiers", []):
            if md.type == "SUBSURF" and o.name.split("_")[0] in ("ARJUNA", "KARNA", "KRISHNA"):
                md.render_levels = 0


# ---------------------------------------------------------------------------------------------- wave 18 helpers
def wire_box(k, name, size, loc, m, thick=0.02, rot=(0, 0, 0)):
    """wireframe cube (rig control box / bounding-box gizmo): a box with a Wireframe modifier, applied"""
    import bpy
    o = k.box(name, size, loc, m, rot=rot)
    md = o.modifiers.new("wire", "WIREFRAME")
    md.thickness = thick
    md.use_replace = True
    o.visible_shadow = False
    return o


def axis_locator(k, loc, size=0.3, w=0.012, name="locator"):
    """RGB tri-axis empty drawn as three thin emissive bars (red X, green Y, blue Z), one mesh"""
    P = []
    for i, (ax, col) in enumerate((((1, 0, 0), (1.0, 0.1, 0.1)), ((0, 1, 0), (0.2, 1.0, 0.2)), ((0, 0, 1), (0.2, 0.4, 1.0)))):
        sz = [w, w, w]
        sz[i] = size
        c = [loc[j] + ax[j] * size / 2 for j in range(3)]
        P.append(k.box(f"{name}{i}", tuple(sz), tuple(c), k.emission(f"{name}_m{i}", col, 2.0)))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def line_bar(k, p0, p1, w, m, name="line"):
    """thin square bar from p0 to p1 (vector / constraint lines)"""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = k.box(name, (w, w, d.length), (0, 0, 0), m)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.location = (p0 + p1) / 2
    o.visible_shadow = False
    return o


def ring_halo(k, center, face_to, radii=((4.6, 0.09), (5.3, 0.05), (6.1, 0.12), (3.9, 0.04)), color=(1.0, 0.82, 0.42),
              strength=2.4, rays=24, ray_r=6.3, ray_len=(3.6, 2.4), ray_w=0.07, name="halo"):
    """thin emissive rings + ray spokes facing face_to (a face-on k.halo renders as a solid disc). Returns objects."""
    from mathutils import Vector
    hc = Vector(center)
    q = (Vector(face_to) - hc).to_track_quat("Z", "Y")
    hm = k.emission(name + "_m", color, strength)
    out = []
    for i, (R, w) in enumerate(radii):
        t = k.torus(f"{name}_ring{i}", R, w, (0, 0, 0), hm, seg=96, minor=6)
        t.rotation_euler = q.to_euler()
        t.location = hc
        out.append(t)
    for i in range(rays):
        a = 2 * math.pi * i / rays
        L = ray_len[i % 2]
        d = q @ Vector((math.cos(a), math.sin(a), 0))
        b = k.box(f"{name}_ray{i}", (ray_w, ray_w, L), tuple(hc + d * (ray_r + L / 2)), hm)
        b.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        out.append(b)
    return out


# ------------------------------------------------------------------ redo helpers (a4, 14 Dec)
def hollow_tube(k, y0, y1, r, m, center=(0.0, 1.5), sx=1.2, rings=28, seg=56, rough=0.28, mouth=0.35, seed=0,
                name="hollow", furrow=0.0):
    """open hollow trunk along +Y from y0 to y1: noisy, gnarled wall (radius r, x stretched by sx), ragged flared
    mouth at y1. Seen from inside it frames the view out of the mouth. Smooth-shaded, no faceted ribs."""
    import bmesh
    from mathutils import noise
    rnd = random.Random(seed)
    off = Vector((rnd.uniform(0, 50), rnd.uniform(0, 50), rnd.uniform(0, 50)))
    bm = bmesh.new()
    grid = []
    for i in range(rings + 1):
        t = i / rings
        y = y0 + (y1 - y0) * t
        row = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            p = Vector((math.cos(a) * 1.6, y * 0.35, math.sin(a) * 1.6)) + off
            n = noise.noise(p) * rough + noise.noise(p * 3.1) * rough * 0.35
            if furrow:  # bark furrows running along the trunk
                n += furrow * noise.noise(Vector((math.cos(a) * 7.0, y * 0.45, math.sin(a) * 7.0)) + off)
            flare = mouth * (t ** 6) * (1.0 + 0.8 * noise.noise(p * 2.0))
            rr = r * (1.0 + n + flare)
            row.append(bm.verts.new((center[0] + math.cos(a) * rr * sx, y, center[1] + math.sin(a) * rr)))
        grid.append(row)
    for i in range(rings):
        for j in range(seg):
            bm.faces.new((grid[i][j], grid[i][(j + 1) % seg], grid[i + 1][(j + 1) % seg], grid[i + 1][j]))
    return k.mesh_obj(name, bm, m, smooth=True)


def gobo_mat(name, color=(0.04, 0.08, 0.03), scale=0.25, hole=0.55):
    """leaf-canopy gobo: opaque where noise is high, fully transparent in the gaps (dappled sun through leaves)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfDiffuse")
    b.inputs["Color"].default_value = (*color, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8.0
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "CONSTANT"
    r.color_ramp.elements[1].position = hole
    r.color_ramp.elements[0].color = (1, 1, 1, 1)   # gaps: transparent
    r.color_ramp.elements[1].color = (0, 0, 0, 1)   # leaves: opaque
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], mx.inputs[0])
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def caustic_mat(name, deep=(0.05, 0.35, 0.40), line=(0.75, 1.0, 0.92), strength=3.0, scale=1.2, width=0.06):
    """water surface seen from below: teal base with bright Voronoi caustic web (emission on the cell edges)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.feature = "DISTANCE_TO_EDGE"
    v.inputs["Scale"].default_value = scale
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position = 0.0
    r.color_ramp.elements[1].position = width
    r.color_ramp.elements[0].color = (*line, 1)
    r.color_ramp.elements[1].color = (*deep, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
    nt.links.new(v.outputs["Distance"], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def fire_trail(k, pts, width, seed=0, name="fire", strength=(5.0, 3.2, 1.8), fade=True, up=(0, 1, 0)):
    """torch-swing fire trail: many short overlapping flame licks along pts (yellow core, orange, deep red edge),
    alpha-blended plain emission (no white glow_falloff rims), thinning and dimming toward the old end (pts[0])"""
    rnd = random.Random(seed)
    P = [Vector(p) for p in pts]
    layers = (((1.0, 0.78, 0.32), strength[0], 0.85, 0.3), ((1.0, 0.42, 0.06), strength[1], 0.55, 0.65),
              ((0.75, 0.12, 0.02), strength[2], 0.3, 1.0))
    mats = [k.emission(f"{name}_m{i}", c, s, alpha=a) for i, (c, s, a, _) in enumerate(layers)]
    out = []
    n = len(P)
    for i in range(1, n - 1):   # each lick spans its neighbours, so licks overlap into one continuous trail
        t = i / (n - 1) if fade else 1.0
        a, c, b = P[i - 1], P[i], P[i + 1]
        for li, (_, _, _, ws) in enumerate(layers):
            w = width * ws * (0.25 + 0.75 * t) * rnd.uniform(0.85, 1.1)
            jit = Vector([rnd.uniform(-0.015, 0.015) for _ in range(3)])
            o = k.ribbon(f"{name}_{i}_{li}", [a, c + jit, b], [w * 0.7, w, w * 0.7], mats[li], up=up)
            o.visible_shadow = False
            out.append(o)
    return out


def dragon(k, loc, s, body_m, wing_m, bone_m=None, rot=(0, 0, 0), name="dragon", wing_up=35.0, jaw=25.0):
    """winged dragon from primitives, head toward local -Y: chain-of-spheres S-curved neck, horned head with open jaw,
    tapering tail, bat wings (finger spars + triangle-fan membrane) raised by wing_up deg, tucked hind legs.
    Returns one joined object (mesh transformed in place, so it rotates about loc)."""
    import bmesh
    from mathutils import Euler, Matrix
    bone_m = bone_m or body_m
    V = Vector
    P = [k.sphere(name + "_body", 1.0, (0, 0, 0), body_m, seg=24, scale=(0.75 * s, 1.7 * s, 0.7 * s))]
    # neck: S-curve forward and down to the head
    neck = [V((0, -1.3, 0.25)), V((0, -2.0, 0.65)), V((0, -2.7, 0.7)), V((0, -3.3, 0.35)), V((0, -3.7, -0.1))]
    for i in range(16):
        t = i / 15
        seg = min(int(t * 4), 3)
        f = t * 4 - seg
        p = neck[seg].lerp(neck[seg + 1], f)
        P.append(k.sphere(f"{name}_n{i}", 0.42 * s * (1 - 0.45 * t), tuple(p * s), body_m, seg=14))
    hp = neck[-1] + V((0, -0.45, -0.1))
    P.append(k.sphere(name + "_skull", 0.36 * s, tuple(hp * s), body_m, seg=16, scale=(0.85, 1.5, 0.7)))
    jw = k.box(name + "_jaw", (0.4 * s, 0.85 * s, 0.12 * s), (0, 0, 0), body_m)
    jw.data.transform(Matrix.Translation((0, -0.42 * s, 0)))
    jw.rotation_euler = (math.radians(jaw), 0, 0)
    jw.location = tuple((hp + V((0, 0.15, -0.22))) * s)
    P.append(jw)
    for sx in (-1, 1):
        hn = k.cyl(f"{name}_horn{sx}", 0.09 * s, 0.9 * s, (0, 0, 0), bone_m, seg=8, r2=0.0)
        hn.rotation_euler = V((sx * 0.35, 0.9, 0.5)).to_track_quat("Z", "Y").to_euler()
        hn.location = tuple((hp + V((sx * 0.18, 0.3, 0.18))) * s)
        P.append(hn)
    # tail
    tail = [V((0, 1.5, 0.0)), V((0, 2.8, 0.3)), V((0.4, 4.0, 0.9)), V((1.1, 4.8, 0.7)), V((1.5, 5.4, 0.1))]
    for i in range(22):
        t = i / 21
        seg = min(int(t * 4), 3)
        f = t * 4 - seg
        p = tail[seg].lerp(tail[seg + 1], f)
        P.append(k.sphere(f"{name}_t{i}", 0.5 * s * (1 - 0.85 * t) + 0.03 * s, tuple(p * s), body_m, seg=12))
    # hind legs tucked back
    for sx in (-1, 1):
        P.append(k.sphere(f"{name}_thigh{sx}", 0.38 * s, (sx * 0.55 * s, 0.9 * s, -0.35 * s), body_m, seg=14, scale=(0.8, 1.3, 1.0)))
        P.append(k.cyl(f"{name}_shin{sx}", 0.14 * s, 1.0 * s, (sx * 0.6 * s, 1.1 * s, -0.5 * s), body_m, seg=10, r2=0.07 * s,
                       rot=(-120, 0, 0)))
    # wings: shoulder, 3 finger tips, trailing hip point; membrane as triangle fan
    wl = math.radians(wing_up)
    for sx in (-1, 1):
        sh = V((sx * 0.55, -0.9, 0.45))
        elbow = sh + V((sx * 2.0 * math.cos(wl), 0.5, 2.0 * math.sin(wl)))
        tips = [elbow + V((sx * 2.4 * math.cos(wl * 1.2), -1.1, 2.4 * math.sin(wl * 1.2))),
                elbow + V((sx * 3.4 * math.cos(wl * 0.8), 0.4, 3.4 * math.sin(wl * 0.8))),
                elbow + V((sx * 3.0 * math.cos(wl * 0.3), 1.9, 3.0 * math.sin(wl * 0.3))),
                elbow + V((sx * 1.8 * math.cos(-wl * 0.2), 2.9, 1.8 * math.sin(-wl * 0.2)))]
        hip = V((sx * 0.5, 1.2, 0.2))
        import _agent5 as a5
        P.append(a5.beam(k, f"{name}_arm{sx}", tuple(sh * s), tuple(elbow * s), 0.16 * s, 0.11 * s, bone_m, seg=10))
        P.append(k.sphere(f"{name}_elbow{sx}", 0.13 * s, tuple(elbow * s), bone_m, seg=10))
        for j, tp in enumerate(tips):
            P.append(a5.beam(k, f"{name}_finger{sx}{j}", tuple(elbow * s), tuple(tp * s), 0.08 * s, 0.02 * s, bone_m, seg=8))
        bm = bmesh.new()
        pts = [sh, elbow] + tips + [hip]
        vs = [bm.verts.new(tuple(p * s)) for p in pts]
        # fan around the elbow between consecutive tips, plus shoulder-elbow-first tip and last tip-hip-shoulder
        bm.faces.new((vs[0], vs[1], vs[2]))
        for j in range(2, 5):
            mid = (pts[j] + pts[j + 1]) / 2
            sag = pts[1].lerp(mid, 0.82)     # scalloped trailing edge between fingers
            vm = bm.verts.new(tuple(sag * s))
            bm.faces.new((vs[1], vs[j], vm))
            bm.faces.new((vs[1], vm, vs[j + 1]))
        bm.faces.new((vs[1], vs[5], vs[6]))
        bm.faces.new((vs[1], vs[6], vs[0]))
        P.append(k.mesh_obj(f"{name}_wing{sx}", bm, wing_m, smooth=True))   # (join drops modifiers: single-sided)
    o = k.join(P, name)
    o.data.transform(Euler(tuple(math.radians(a) for a in rot)).to_matrix().to_4x4())
    o.data.transform(Matrix.Translation(V(loc)))
    return o


def crag_peak(k, loc, r, h, m, seed=0, name="peak", jag=0.18, lean=(0.0, 0.0)):
    """jagged mountain peak: a dense sphere remapped into a cone (base radius r at loc.z, apex at loc.z + h) with ridged
    noise pushed along the radius, so it reads as a sharp crag rather than a dome or a faceted crystal"""
    import bmesh
    from mathutils import noise
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    off = Vector((seed * 7.31, seed * 3.17, seed * 1.93))
    for v in bm.verts:
        t = (v.co.z + 1.0) / 2.0                      # 0 base .. 1 apex
        d = Vector((v.co.x, v.co.y, 0.0))
        if d.length > 1e-6:
            d.normalize()
        rad = r * (1.0 - t) ** 1.15
        n = noise.noise(v.co * 2.2 + off) * 0.6 + noise.noise(v.co * 6.0 + off) * 0.25
        rad *= 1.0 + jag * n * 2.0
        v.co = Vector((d.x * rad + lean[0] * t * h, d.y * rad + lean[1] * t * h, t * h + jag * h * 0.15 * n))
    o = k.mesh_obj(name, bm, m, smooth=False)
    o.location = loc
    return o


def rim_mat(name, body=(0.03, 0.02, 0.035), rim=(1.0, 0.3, 0.06), strength=6.0, power=3.0, rough=0.7):
    """opaque dark body with an emissive Fresnel contour rim (silhouette lit from inside its edges, solid for the ID pass)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (*body[:3], 1)
    bs.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = power
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])     # Facing = 0 toward the camera, 1 at grazing edges
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rim[:3], 1); em.inputs["Strength"].default_value = strength
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(pw.outputs[0], mix.inputs[0]); nt.links.new(bs.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def cam_space_pt(cam_loc, look_at, sx, sy, d, lens=24.0, aspect=16 / 9):
    """world point at depth d in front of a camera whose screen spans sx, sy in -1..1 (sensor 36 mm wide)"""
    c, t = Vector(cam_loc), Vector(look_at)
    f = (t - c).normalized()
    r = f.cross(Vector((0, 0, 1))).normalized()
    u = r.cross(f).normalized()
    hw = 18.0 / lens
    return c + f * d + r * (sx * hw * d) + u * (sy * hw / aspect * d)
