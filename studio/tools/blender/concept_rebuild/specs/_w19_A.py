"""wave 19 reviewer A helpers (CON-0049..0076 quality pass)."""
import math

import bpy
from mathutils import Vector


def cyclorama(k, m, y_back=3.0, width=24.0, r=2.0, h=8.0, front=-8.0, z=0.0, name="cyc"):
    """seamless studio cove: floor from y=front to the cove, a quarter-circle bend of radius r, then a wall up to h.
    Runs along X (camera looks along +Y). Returns the object."""
    prof = [(front, z), (y_back - r, z)]
    for i in range(1, 9):
        a = math.radians(90 * i / 8)
        prof.append((y_back - r + r * math.sin(a), z + r - r * math.cos(a)))
    prof.append((y_back, z + h))
    verts, faces = [], []
    for x in (-width / 2, width / 2):
        for (y, zz) in prof:
            verts.append((x, y, zz))
    n = len(prof)
    for i in range(n - 1):
        faces.append((i, i + 1, n + i + 1, n + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def rakshasa_kit2(k, bronze_m, sash_m, horn_m, eye_m, iron_m, face=0.0, name="kit"):
    """armour kit fitted to k.hero('karna', pose 'stand', scale 1.1) at the origin (probed surfaces: face y~-0.13 at
    eye height z~1.89, chest y~-0.17, shoulder tops z~1.62 at x 0.25, crown top z~2.05). Cross-chest straps with a
    carved central medallion, an asymmetric layered pauldron on his left (+X) shoulder, an open-face boar helm with
    curled horns, red eye glows and a crimson waist sash. Returns (armor_obj, eyes_obj)."""
    import _agent1 as a1
    P = []
    for sx in (-1, 1):
        P.append(k.ribbon(f"{name}_strap{sx}", [(sx * 0.19, -0.13, 1.60), (sx * 0.09, -0.19, 1.44), (0.0, -0.205, 1.31),
                                               (-sx * 0.10, -0.205, 1.17), (-sx * 0.19, -0.17, 1.05)],
                          [0.07, 0.075, 0.08, 0.075, 0.07], bronze_m, up=(0, -1, 0)))
        for t in (0.25, 0.75):      # rivets along each strap
            p = Vector((sx * 0.19, -0.14, 1.60)).lerp(Vector((-sx * 0.19, -0.18, 1.05)), t)
            P.append(k.sphere(f"{name}_rivet{sx}{t}", 0.014, (p.x, -0.215, p.z), iron_m, seg=8))
    # carved medallion: disc, raised rim, inner boss, eight studs (boar face motif suggested by tusk studs)
    c = Vector((0.0, -0.225, 1.31))
    P.append(k.cyl(f"{name}_med", 0.105, 0.03, (c.x, c.y + 0.015, c.z), bronze_m, seg=32, rot=(90, 0, 0)))
    P.append(k.torus(f"{name}_med_rim", 0.1, 0.016, c, bronze_m, rot=(90, 0, 0), seg=32, minor=8))
    P.append(k.torus(f"{name}_med_ring", 0.058, 0.01, (c.x, c.y - 0.005, c.z), bronze_m, rot=(90, 0, 0), seg=28, minor=6))
    P.append(k.sphere(f"{name}_med_boss", 0.035, (c.x, c.y - 0.012, c.z), bronze_m, seg=14, scale=(1, 0.6, 1)))
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        P.append(k.sphere(f"{name}_med_stud{i}", 0.011, (c.x + 0.079 * math.cos(a), c.y - 0.01, c.z + 0.079 * math.sin(a)),
                          iron_m, seg=8))
    for sx in (-1, 1):      # tusks hanging off the medallion
        P.append(k.cyl(f"{name}_tusk{sx}", 0.012, 0.09, (sx * 0.03, c.y - 0.01, c.z - 0.09), horn_m, seg=8, r2=0.002,
                       rot=(0, sx * 160, 0)))
    # asymmetric pauldron: three overlapping lames + spike, on his left shoulder only
    for i, (dz, r) in enumerate(((0.07, 0.15), (0.0, 0.17), (-0.07, 0.165))):
        P.append(k.sphere(f"{name}_lame{i}", r, (0.27 + i * 0.025, 0.0, 1.60 + dz), bronze_m, seg=20,
                          scale=(1.0, 1.0, 0.42)))
    P.append(k.cyl(f"{name}_paul_spike", 0.035, 0.2, (0.30, 0.0, 1.66), iron_m, seg=10, r2=0.003, rot=(0, 35, 0)))
    P.append(k.sphere(f"{name}_paul_r", 0.09, (-0.25, 0.0, 1.59), iron_m, seg=14, scale=(1.0, 1.0, 0.5)))
    # open-face boar helm: skull cap, brow band, forward snout crest, curled horns
    P.append(k.sphere(f"{name}_helm", 0.14, (0.0, 0.0, 2.0), bronze_m, seg=24, scale=(1.06, 1.06, 0.78)))
    P.append(k.torus(f"{name}_brow", 0.142, 0.018, (0.0, -0.005, 1.955), bronze_m, seg=32, minor=8, scale=(1.0, 1.02, 1.0)))
    P.append(k.cyl(f"{name}_crest", 0.035, 0.12, (0.0, -0.12, 2.02), iron_m, seg=10, r2=0.006, rot=(-70, 0, 0)))
    P.append(k.box(f"{name}_ridge", (0.03, 0.26, 0.05), (0.0, 0.0, 2.1), bronze_m))
    for sx in (-1, 1):
        P.append(a1.curled_horn(k, (sx * 0.12, 0.0, 2.02), (sx * 1.0, 0.15, 0.55), horn_m, r0=0.045, L=0.42, curl=2.2,
                                name=f"{name}_horn{sx}"))
    # crimson waist sash + hanging tail
    P.append(k.torus(f"{name}_sash", 0.2, 0.05, (0.0, 0.0, 1.0), sash_m, seg=32, minor=10, scale=(1.0, 0.85, 1.0)))
    P.append(k.ribbon(f"{name}_sash_drop", [(0.06, -0.19, 0.98), (0.09, -0.21, 0.72), (0.1, -0.22, 0.48)],
                      [0.11, 0.12, 0.13], sash_m, up=(0, -1, 0)))
    armor = k.join(P, name)
    eyes = k.join([k.sphere(f"{name}_eye{sx}", 0.015, (sx * 0.033, -0.127, 1.892), eye_m, seg=10) for sx in (-1, 1)],
                  name + "_eyes")
    for o in (armor, eyes):
        o.rotation_euler = (0, 0, math.radians(face))
    return armor, eyes


def elephant_hide_mat(name="elephant_hide", c_dark=(0.06, 0.055, 0.052), c_light=(0.2, 0.185, 0.17), dust=(0.34, 0.31, 0.27),
                      crease_scale=10.0, fold_scale=1.4, bump=1.0):
    """thick wrinkled elephant hide: long sinuous wrinkle bands (distorted wave) crossed by a stretched Voronoi crease
    net (elongated diamonds), big soft folds and fine pores; creases darken softly, ridge tops catch a pale dust film."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # elongated crease diamonds: Voronoi edges on coords squashed along Z
    mpv = nt.nodes.new("ShaderNodeMapping"); mpv.inputs["Scale"].default_value = (1.0, 1.0, 1.8)
    wn = nt.nodes.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = 3.0; wn.inputs["Detail"].default_value = 2
    L(tc.outputs["Object"], wn.inputs["Vector"])
    mixv = nt.nodes.new("ShaderNodeMix"); mixv.data_type = "VECTOR"; mixv.inputs["Factor"].default_value = 0.3
    L(tc.outputs["Object"], mixv.inputs["A"]); L(wn.outputs["Color"], mixv.inputs["B"])
    L(mixv.outputs["Result"], mpv.inputs["Vector"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = crease_scale
    vo.inputs["Randomness"].default_value = 0.85
    L(mpv.outputs["Vector"], vo.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value = 0.0; cr.inputs["From Max"].default_value = 0.035
    L(vo.outputs["Distance"], cr.inputs["Value"])
    # long wrinkle bands running roughly horizontally, heavily distorted
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = crease_scale * 0.22; wv.inputs["Distortion"].default_value = 9.0
    wv.inputs["Detail"].default_value = 3.0; wv.inputs["Detail Scale"].default_value = 1.5
    L(tc.outputs["Object"], wv.inputs["Vector"])
    # big soft folds
    fn = nt.nodes.new("ShaderNodeTexNoise"); fn.inputs["Scale"].default_value = fold_scale; fn.inputs["Detail"].default_value = 4
    L(tc.outputs["Object"], fn.inputs["Vector"])
    pn = nt.nodes.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = 120.0; pn.inputs["Detail"].default_value = 3
    L(tc.outputs["Object"], pn.inputs["Vector"])
    # height = 0.3*crease + 0.3*wave + 0.3*fold + 0.1*pore   (~0.1 deep in a crease, ~0.9 on a ridge top)
    def madd(a, fa, c):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = "MULTIPLY_ADD"; n.inputs[1].default_value = fa
        L(a, n.inputs[0])
        if isinstance(c, float):
            n.inputs[2].default_value = c
        else:
            L(c, n.inputs[2])
        return n.outputs[0]
    h = madd(cr.outputs["Result"], 0.22, 0.0)
    h = madd(wv.outputs["Fac"], 0.38, h)
    h = madd(fn.outputs["Fac"], 0.3, h)
    h = madd(pn.outputs["Fac"], 0.1, h)
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.04
    L(h, bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.25; e[0].color = (*c_dark, 1)
    e[1].position = 0.6; e[1].color = (*c_light, 1)
    e3 = e.new(0.82); e3.color = (*dust, 1)
    L(h, ramp.inputs["Fac"])
    L(ramp.outputs["Color"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.9; rr.inputs["To Max"].default_value = 0.6
    L(h, rr.inputs["Value"]); L(rr.outputs["Result"], b.inputs["Roughness"])
    return m


def rope_mat(name="hemp_rope", c1=(0.09, 0.06, 0.03), c2=(0.26, 0.18, 0.09), twist=40.0):
    """twisted hemp: diagonal wave bands for the lay of the strands, fibre noise on top"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "DIAGONAL"
    wv.inputs["Scale"].default_value = twist; wv.inputs["Distortion"].default_value = 2.0
    L(tc.outputs["Object"], wv.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 160.0
    L(tc.outputs["Object"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.3
    L(nz.outputs["Fac"], mx.inputs[0]); L(wv.outputs["Fac"], mx.inputs[2])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1, 1); ramp.color_ramp.elements[1].color = (*c2, 1)
    L(mx.outputs[0], ramp.inputs["Fac"]); L(ramp.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.01
    L(mx.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.92
    return m


def camera_shake(cam, frame, amount=(0.6, 0.4, 1.2), shift=0.01, shutter=0.8):
    """key the camera a little off on frame-1 and frame+1 and turn on motion blur, so the still shows handheld shake"""
    sc = bpy.context.scene
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = shutter
    base_r = cam.rotation_euler.copy()
    base_l = cam.location.copy()
    for f, sgn in ((frame - 1, -1), (frame, 0), (frame + 1, 1)):
        cam.rotation_euler = (base_r[0] + math.radians(amount[0]) * sgn, base_r[1] + math.radians(amount[1]) * sgn * -1,
                              base_r[2] + math.radians(amount[2]) * sgn)
        cam.location = base_l + Vector((shift * sgn, 0, -shift * sgn))
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.keyframe_insert("location", frame=f)
    cam.rotation_euler = base_r
    cam.location = base_l
    return cam


def lotus_bloom(k, loc, r, m_pink, m_pale, m_gold, name="lotus_bloom", seed=0):
    """open pink lotus blossom: three rings of pointed petals cupping upward around a gold seed pod"""
    import random
    rnd = random.Random(seed)
    P = [k.cyl(name + "_pod", r * 0.18, r * 0.16, (0, 0, r * 0.08), m_gold, seg=14, r2=r * 0.22)]
    for ring, (n, t, m, ln) in enumerate(((9, 68, m_pink, 1.0), (8, 42, m_pink, 0.9), (6, 18, m_pale, 0.75))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n + rnd.uniform(-0.08, 0.08)
            tt = math.radians(t + rnd.uniform(-5, 5))
            d = Vector((math.sin(tt) * math.cos(a), math.sin(tt) * math.sin(a), math.cos(tt)))
            c = d * (r * 0.42 * ln)
            p = k.sphere(f"{name}_p{ring}{i}", r * 0.45 * ln, (0, 0, 0), m, seg=14, scale=(0.42, 1.0, 0.14))
            p.rotation_mode = "QUATERNION"
            # local Y along the petal direction, local Z (thin axis) facing the flower centre
            p.rotation_quaternion = d.to_track_quat("Y", "Z")
            p.location = (c.x, c.y, c.z + r * 0.06)
            P.append(p)
    o = k.join(P, name)
    o.location = loc
    return o


def band_mat(name, base=(0.32, 0.03, 0.05), band=(0.9, 0.65, 0.2), scale=7.0, width=0.18, rough=0.55, axis="Z"):
    """embroidered silk: thin metallic zari bands across a plain silk ground, plus fine weave noise"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = axis
    wv.wave_profile = "TRI"; wv.inputs["Scale"].default_value = scale
    L(tc.outputs["Object"], wv.inputs["Vector"])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "GREATER_THAN"; st.inputs[1].default_value = 1.0 - width
    L(wv.outputs["Fac"], st.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*base, 1); mix.inputs["B"].default_value = (*band, 1)
    L(st.outputs[0], mix.inputs["Factor"]); L(mix.outputs["Result"], b.inputs["Base Color"])
    L(st.outputs[0], b.inputs["Metallic"])
    b.inputs["Roughness"].default_value = rough
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 220.0
    L(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25
    L(nz.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def hero_sss(h, weight=0.25, radius=(1.0, 0.45, 0.28), scale=0.02, tint=None, tint_fac=0.0, skip=("FACE_",)):
    """give a rigged hero's baked skin+costume materials a little subsurface (warm peach radiance on skin); optional
    MULTIPLY-free warm tint via a COLOR mix (tint=(r,g,b), tint_fac)"""
    done = set()
    for o in h.rig.children_recursive:
        if o.type != "MESH":
            continue
        for sl in o.material_slots:
            m = sl.material
            if m is None or m.name in done or not m.use_nodes or any(m.name.startswith(s) for s in skip):
                continue
            done.add(m.name)
            for n in m.node_tree.nodes:
                if n.type != "BSDF_PRINCIPLED":
                    continue
                n.inputs["Subsurface Weight"].default_value = weight
                n.inputs["Subsurface Radius"].default_value = radius
                n.inputs["Subsurface Scale"].default_value = scale
    if tint is not None and tint_fac > 0:
        import _agent1 as a1
        a1.tint_hero(h, tint, fac=tint_fac, blend="COLOR", skip=skip)
    return sorted(done)


def caustic_mat(name, base=(0.1, 0.45, 0.5), line=(0.75, 1.0, 0.95), scale=3.0, width=0.06, strength=2.5, base_emit=0.4,
                rough=0.3, warp=0.35):
    """water caustic net: bright emissive Voronoi cell edges (noise-warped) over a teal base"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wn = nt.nodes.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = scale * 0.6
    L(tc.outputs["Object"], wn.inputs["Vector"])
    mixv = nt.nodes.new("ShaderNodeMix"); mixv.data_type = "VECTOR"; mixv.inputs["Factor"].default_value = warp
    L(tc.outputs["Object"], mixv.inputs["A"]); L(wn.outputs["Color"], mixv.inputs["B"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = scale
    L(mixv.outputs["Result"], vo.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = width
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
    L(vo.outputs["Distance"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*base, 1); mix.inputs["B"].default_value = (*line, 1)
    L(mr.outputs["Result"], mix.inputs["Factor"])
    L(mix.outputs["Result"], b.inputs["Base Color"])
    L(mix.outputs["Result"], b.inputs["Emission Color"])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY_ADD"; st.inputs[1].default_value = strength
    st.inputs[2].default_value = base_emit
    L(mr.outputs["Result"], st.inputs[0]); L(st.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Roughness"].default_value = rough
    return m


def maw_up(k, loc, s, skin, gum, throat, tooth, hair, eye, name="maw_up", seed=0):
    """giant rakshasa head seen from above with its jaws gaping straight up: skull mass, gum lip ring around a dark red
    throat pit, a ring of fangs, two curling tusks, glowing eyes, magenta hair and two clawed hands lunging up at the
    sides. Front of the face is -Y. Returns the joined object."""
    import random
    import _agent1 as a1
    rnd = random.Random(seed)
    P = [k.sphere(name + "_skull", 1.6 * s, (0, 0.35 * s, -0.1 * s), skin, seg=28, scale=(1.1, 1.25, 0.55)),
         k.sphere(name + "_snout", 1.0 * s, (0, -0.85 * s, 0.1 * s), skin, seg=24, scale=(1.05, 0.8, 0.55)),
         k.torus(name + "_lip", 0.85 * s, 0.2 * s, (0, -0.2 * s, 0.8 * s), gum, seg=40, minor=12, scale=(1.0, 1.2, 1.0)),
         k.sphere(name + "_throat", 0.8 * s, (0, -0.2 * s, 0.3 * s), throat, seg=24, scale=(1.0, 1.2, 0.62))]
    for i in range(20):
        a = 2 * math.pi * i / 20
        x, y = 0.86 * s * math.cos(a), -0.2 * s + 1.03 * s * math.sin(a)
        L = rnd.uniform(0.22, 0.42) * s
        f = k.cyl(f"{name}_fang{i}", 0.075 * s, L, (0, 0, 0), tooth, seg=8, r2=0.004 * s)
        f.location = (x, y, 0.92 * s)
        f.rotation_euler = Vector((-math.cos(a) * 0.35, -math.sin(a) * 0.35, 1.0)).to_track_quat("Z", "Y").to_euler()
        P.append(f)
    for sx in (-1, 1):
        P.append(a1.curled_horn(k, (sx * 0.62 * s, -1.25 * s, 0.75 * s), (sx * 0.25, -0.45, 1.0), tooth, r0=0.16 * s,
                                L=1.3 * s, curl=1.1, name=f"{name}_tusk{sx}"))
        P.append(k.sphere(f"{name}_eye{sx}", 0.13 * s, (sx * 0.62 * s, -1.45 * s, 0.42 * s), eye, seg=12))
        P.append(k.sphere(f"{name}_brow{sx}", 0.3 * s, (sx * 0.62 * s, -1.25 * s, 0.6 * s), skin, seg=14, scale=(1.3, 0.7, 0.5)))
        # lunging arm rising at the side, open hand with claws pointing up/in
        sh = Vector((sx * 2.0 * s, 0.6 * s, -0.3 * s))
        hand = Vector((sx * 1.9 * s, -0.6 * s, 2.3 * s))
        el = sh.lerp(hand, 0.5) + Vector((sx * 0.6 * s, 0.2 * s, -0.2 * s))
        P.append(a1.limb(k, sh, el, hand, skin, r=0.32 * s, name=f"{name}_arm{sx}"))
        P.append(k.sphere(f"{name}_palm{sx}", 0.38 * s, tuple(hand), skin, seg=14, scale=(1.0, 1.0, 0.8)))
        for c in range(4):
            off = Vector((sx * (-0.35 + 0.22 * c) * s * 0.0 - sx * 0.1 * s, (-0.35 + 0.23 * c) * s, 0.25 * s))
            base = hand + off
            cl = k.cyl(f"{name}_claw{sx}{c}", 0.07 * s, 0.6 * s, (0, 0, 0), tooth, seg=8, r2=0.0)
            cl.location = base
            cl.rotation_euler = Vector((-sx * 0.45, -0.15, 1.0)).to_track_quat("Z", "Y").to_euler()
            P.append(cl)
    for j in range(16):
        a = rnd.uniform(-2.4, 2.4)
        p = Vector((math.sin(a) * 1.3 * s, 0.6 * s + math.cos(a) * 0.8 * s, 0.4 * s))
        q = p + Vector((math.sin(a) * 0.9, 0.9, rnd.uniform(-0.2, 0.3))) * s
        P.append(k.ribbon(f"{name}_hair{j}", [tuple(p), tuple(p.lerp(q, 0.5) + Vector((0, 0, 0.25 * s))), tuple(q)],
                          [0.4 * s, 0.3 * s, 0.03], hair, up=(0, 0, 1)))
    o = k.join(P, name)
    o.location = loc
    return o
