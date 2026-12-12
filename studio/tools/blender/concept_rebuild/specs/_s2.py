"""S2 builder helpers for concept rebuild specs (call with the kit module k)."""
import math
import random

import bpy
from mathutils import Vector


def tag_all(k, objs, name):
    """k.tag one object or every element of a list (light_rays / dust_kick return lists)"""
    if objs is None:
        return objs
    if isinstance(objs, (list, tuple)):
        for o in objs:
            tag_all(k, o, name)
    else:
        k.tag(objs, name)
    return objs


def bolt(k, p0, p1, n, jag, m, seed, name, w=0.12, up=(0, 1, 0), branches=0, branch_len=0.35):
    """jagged lightning ribbon p0 -> p1 (+ optional side forks); returns list of objects"""
    rnd = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    pts, ws = [], []
    for i in range(n + 1):
        t = i / n
        p = p0.lerp(p1, t)
        if 0 < i < n:
            p = p + Vector((rnd.uniform(-jag, jag), rnd.uniform(-jag, jag) * 0.3, rnd.uniform(-jag, jag)))
        pts.append(p)
        ws.append(w * (1 - 0.6 * t) + 0.01)
    out = [k.ribbon(name, pts, ws, m, up=up)]
    for b in range(branches):
        i = rnd.randint(1, n - 2)
        q0 = pts[i]
        d = (p1 - p0)
        side = Vector((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1))) * d.length * 0.4
        q1 = q0 + d * branch_len * rnd.uniform(0.5, 1.0) + side
        out += bolt(k, q0, q1, max(3, n // 2), jag * 0.6, m, seed + 100 + b, f"{name}_br{b}", w=w * 0.5, up=up)
    for o in out:
        o.visible_shadow = False
    return out


def blobs(k, name, center, spread, n, r, m, seed=0, squash=(1.3, 1.0, 0.8)):
    """cheap opaque toon cloud / dust / foam: joined spheres"""
    rnd = random.Random(seed)
    P = []
    for i in range(n):
        p = (center[0] + rnd.uniform(-spread[0], spread[0]), center[1] + rnd.uniform(-spread[1], spread[1]),
             center[2] + rnd.uniform(-spread[2], spread[2]))
        P.append(k.sphere(f"{name}{i}", rnd.uniform(*r), p, m, seg=12, scale=squash))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def cloud_mat(k, name, c1, c2, emit=0.5, scale=0.08):
    m = k.mat_noise(name, c1, c2, scale=scale, rough=1.0, bump=0.2)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*c2, 1)
    b.inputs["Emission Strength"].default_value = emit
    return m


def solid_clouds(k, center, spread, n=14, r=(4, 9), c1=(0.25, 0.27, 0.32), c2=(0.4, 0.42, 0.47), seed=0, name="clouds",
                 emit=0.6, squash=(1.6, 0.6, 0.55)):
    """opaque storm-cloud masses (displaced flattened spheres, slightly self-lit)"""
    rnd = random.Random(seed)
    m = cloud_mat(k, name + "_m", c1, c2, emit)
    P = []
    for i in range(n):
        rr = rnd.uniform(*r)
        c = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        P.append(k.sphere(f"{name}{i}", 1.0, c, m, seg=16, scale=(rr * squash[0], rr * squash[1], rr * squash[2])))
    o = k.join(P, name)
    tex = bpy.data.textures.new(name + "_disp", "CLOUDS"); tex.noise_scale = r[1] * 0.35
    d = o.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = r[1] * 0.3
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 1
    o.modifiers.move(1, 0)
    o.visible_shadow = False
    return o


def card(k, name, loc, size, color, strength=1.0, alpha=1.0, face_to=None, rot=(90, 0, 0)):
    """flat emissive card (backdrop / haze / sky panel), optionally turned to face a point"""
    m = k.emission(name + "_m", color, strength, alpha=alpha)
    o = k.plane(name, size[0], size[1], loc, m, rot=rot)
    if face_to is not None:
        o.rotation_euler = (Vector(face_to) - Vector(loc)).to_track_quat("Z", "Y").to_euler()
    o.visible_shadow = False
    return o


def grad_card(k, name, loc, size, bottom, top, strength=1.0, face_to=None, rot=(90, 0, 0)):
    """emissive card with a vertical colour gradient (painted backdrop / sky)"""
    m = bpy.data.materials.new(name + "_m")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    o = k.plane(name, size[0], size[1], loc, m, rot=rot)
    if face_to is not None:
        o.rotation_euler = (Vector(face_to) - Vector(loc)).to_track_quat("Z", "Y").to_euler()
    o.visible_shadow = False
    return o


def flame_ribbon(k, points, width, layers=((1.0, 0.98, 0.7, 40, 0.35), (1.0, 0.75, 0.15, 18, 0.7), (1.0, 0.35, 0.05, 8, 1.0)),
                 name="flame", up=(0, 1, 0)):
    """3-tier fire tongue: lemon core, yellow, orange outer (each layer: r,g,b, strength, width scale)"""
    out = []
    n = len(points)
    for i, (r, g, b, s, ws) in enumerate(layers):
        ws_ = [width * ws * math.sin(math.pi * (j + 0.5) / n) ** 0.6 + 0.002 for j in range(n)]
        pts = [Vector(p) + Vector(up) * (0.003 * i) for p in points]
        o = k.ribbon(f"{name}{i}", pts, ws_, k.emission(f"{name}_m{i}", (r, g, b), s), up=up)
        o.visible_shadow = False
        out.append(o)
    return out


def s_curve(base, height, amp, turns=1.2, n=24, phase=0.0, lean=(0, 0)):
    """points of an upward S-curve flame/smoke tongue"""
    b = Vector(base)
    P = []
    for i in range(n + 1):
        t = i / n
        P.append(b + Vector((math.sin(phase + t * turns * 2 * math.pi) * amp * t + lean[0] * t,
                             lean[1] * t, height * t)))
    return P


def streaks(k, center, spread, n, dirn, length, color, strength, seed=0, name="streaks", width=(0.01, 0.03), up=(0, 1, 0)):
    """glowing specks stretched along dirn (embers, snow, sparks, speed lines)"""
    rnd = random.Random(seed)
    m = k.emission(name + "_m", color, strength)
    d = Vector(dirn).normalized()
    P = []
    for i in range(n):
        p = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        L = length * rnd.uniform(0.4, 1.0)
        P.append(k.ribbon(f"{name}{i}", [p, p + d * L], [rnd.uniform(*width), 0.0], m, up=up))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def figure(k, loc, m, face=0.0, h=1.75, pose="stand", name="fig", skirt=False, crown=False, cape=None):
    """low-poly human from primitives (for women, sages, deities or extras where no rig exists).
    pose: stand | arms_up | arm_fwd | kneel | lunge | dance"""
    s = h / 1.75
    P = []
    kneel = pose == "kneel"
    leg_h = 0.45 if kneel else 0.85
    hip_z = leg_h * s
    if skirt:
        P.append(k.cyl(name + "_skirt", 0.16 * s, hip_z, (0, 0, 0), m, seg=12, r2=0.3 * s))
        P[-1].scale = (1, 1, 1)
        P[-1].location = (0, 0, 0)
    else:
        for sx in (-1, 1):
            spread = 0.18 if pose in ("lunge", "dance") else 0.08
            lg = k.cyl(name + f"_leg{sx}", 0.075 * s, hip_z / math.cos(spread * 2), (0, 0, 0), m, seg=8, r2=0.06 * s)
            lg.location = (sx * 0.1 * s + sx * spread * hip_z, 0, 0)
            lg.rotation_euler = (0, -sx * spread * 2, 0)
            P.append(lg)
    P.append(k.cyl(name + "_torso", 0.17 * s, 0.58 * s, (0, 0, hip_z), m, seg=10, r2=0.22 * s))
    P.append(k.sphere(name + "_head", 0.115 * s, (0, 0, hip_z + 0.73 * s), m, seg=12))
    if crown:
        P.append(k.cyl(name + "_crown", 0.1 * s, 0.22 * s, (0, 0, hip_z + 0.8 * s), m, seg=10, r2=0.03 * s))
    sh_z = hip_z + 0.53 * s
    arm_dirs = dict(stand=((0.2, 0, -1), (-0.2, 0, -1)), arms_up=((0.45, -0.1, 1), (-0.45, -0.1, 1)),
                    arm_fwd=((0.3, -1, 0.15), (-0.2, 0, -1)), kneel=((0.4, -0.6, 0.5), (-0.4, -0.6, 0.5)),
                    lunge=((0.9, -0.3, 0.4), (-0.9, 0.2, 0.2)), dance=((1, -0.2, 0.5), (-0.6, -0.3, 0.9)))
    for sx, d in zip((1, -1), arm_dirs.get(pose, arm_dirs["stand"])):
        a = Vector(d).normalized()
        sh = Vector((sx * 0.22 * s, 0, sh_z))
        arm = k.cyl(name + f"_arm{sx}", 0.05 * s, 0.68 * s, (0, 0, 0), m, seg=6, r2=0.04 * s)
        arm.location = sh
        arm.rotation_euler = a.to_track_quat("Z", "Y").to_euler()
        P.append(arm)
        P.append(k.sphere(name + f"_hand{sx}", 0.05 * s, tuple(sh + a * 0.7 * s), m, seg=8))
    if cape is not None:
        P.append(k.plane(name + "_cape", 0.5 * s, 1.1 * s, (0, 0.14 * s, sh_z - 0.5 * s), cape, rot=(95, 0, 0)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def rune_disc(k, center, r, color, strength=20.0, rings=3, ticks=24, name="rune", rot=(0, 0, 0)):
    """flat glowing arcane circle on the ground: rings + tick marks + inner star"""
    em = k.emission(name + "_m", color, strength)
    P = []
    for i in range(rings):
        P.append(k.torus(f"{name}_r{i}", r * (1 - 0.18 * i), r * 0.012, (0, 0, 0), em, seg=96, minor=4))
    for i in range(ticks):
        a = 2 * math.pi * i / ticks
        p0 = (math.cos(a) * r * 0.82, math.sin(a) * r * 0.82, 0)
        p1 = (math.cos(a) * r * 0.97, math.sin(a) * r * 0.97, 0)
        P.append(k.ribbon(f"{name}_t{i}", [p0, p1], [r * 0.012, r * 0.012], em, up=(0, 0, 1)))
    for i in range(6):
        a0, a1 = 2 * math.pi * i / 6, 2 * math.pi * (i + 2) / 6
        P.append(k.ribbon(f"{name}_s{i}", [(math.cos(a0) * r * 0.62, math.sin(a0) * r * 0.62, 0),
                                           (math.cos(a1) * r * 0.62, math.sin(a1) * r * 0.62, 0)], [r * 0.01] * 2, em,
                          up=(0, 0, 1)))
    o = k.join(P, name)
    o.location = center
    o.rotation_euler = [math.radians(v) for v in rot]
    o.visible_shadow = False
    return o


def beam(k, name, p0, p1, r0, r1, m, seg=16):
    """tapered cylinder running from p0 to p1"""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = k.cyl(name, r0, d.length, tuple(p0), m, seg=seg, r2=r1)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.visible_shadow = False
    return o


def rocks(k, center, spread, n, r=(0.6, 1.6), m=None, seed=0, name="rock", flat=0.6):
    rnd = random.Random(seed)
    P = []
    for i in range(n):
        p = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        rr = rnd.uniform(*r)
        P.append(k.sphere(f"{name}{i}", rr, p, m, seg=8, scale=(rnd.uniform(0.8, 1.4), rnd.uniform(0.8, 1.4), flat)))
    o = k.join(P, name)
    for poly in o.data.polygons:
        poly.use_smooth = False
    return o


def crag(k, loc, size, m, seed=0, name="crag", strength=None):
    """displaced box: cliff, monolith or rock spire"""
    o = k.box(name, size, loc, m)
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 3
    tex = bpy.data.textures.new(name + "_t", "CLOUDS"); tex.noise_scale = max(size) * 0.25
    d = o.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = strength or max(size) * 0.25
    d.texture_coords = "GLOBAL"
    return o


def hand(h, side="R"):
    """world position of a rigged hero's hand"""
    bpy.context.view_layer.update()
    pb = h.pb[f"hand_fk.{side}"]
    return (h.rig.matrix_world @ pb.matrix).translation.copy()


def bone(h, name):
    bpy.context.view_layer.update()
    return (h.rig.matrix_world @ h.pb[name].matrix).translation.copy()


def spiral(k, center, r, face_to, color=(0.7, 0.5, 1.0), core=(1.0, 0.9, 0.8), arms=4, strength=4.0, turns=1.3,
           width=0.18, name="vortex", core_r=0.25):
    """swirling vortex / galaxy disc: glowing spiral arms + bright core, turned to face face_to"""
    P = []
    am = k.emission(name + "_arm_m", color, strength, alpha=0.7)
    for a in range(arms):
        pts, ws = [], []
        for i in range(41):
            t = i / 40
            ang = 2 * math.pi * (a / arms + turns * t)
            rr = r * (0.08 + 0.92 * t)
            pts.append((math.cos(ang) * rr, 0, math.sin(ang) * rr))
            ws.append(r * width * (0.3 + t) * (1 - t * 0.6))
        P.append(k.ribbon(f"{name}_a{a}", pts, ws, am, up=(0, 1, 0)))
    P.append(k.disc(name + "_haze", r * 1.05, (0, 0.05, 0), k.emission(name + "_haze_m", color, strength * 0.25, alpha=0.35),
                    rot=(90, 0, 0)))
    P.append(k.sphere(name + "_core", r * core_r, (0, -0.1, 0), k.glow_falloff(name + "_core_m", core, strength * 6, 1.0)))
    o = k.join(P, name)
    o.location = center
    o.rotation_euler = (Vector(face_to) - Vector(center)).to_track_quat("-Y", "Z").to_euler()
    o.visible_shadow = False
    return o


def lion(k, loc, face, m, s=1.0, plinth_m=None, name="lion"):
    """seated guardian lion (simha) from primitives, on a plinth; front faces -Y before rotation"""
    P = []
    if plinth_m is not None:
        P.append(k.box(name + "_plinth", (1.4 * s, 2.2 * s, 1.0 * s), (0, 0, 0.5 * s), plinth_m))
    z = 1.0 * s if plinth_m is not None else 0
    P.append(k.sphere(name + "_haunch", 0.55 * s, (0, 0.45 * s, z + 0.5 * s), m, seg=16, scale=(1.0, 1.2, 0.9)))
    P.append(k.sphere(name + "_chest", 0.45 * s, (0, -0.2 * s, z + 1.0 * s), m, seg=16, scale=(0.9, 0.8, 1.3)))
    P.append(k.sphere(name + "_mane", 0.5 * s, (0, -0.35 * s, z + 1.6 * s), m, seg=16, scale=(1.1, 0.8, 1.1)))
    P.append(k.sphere(name + "_head", 0.32 * s, (0, -0.6 * s, z + 1.65 * s), m, seg=14))
    P.append(k.sphere(name + "_snout", 0.18 * s, (0, -0.88 * s, z + 1.55 * s), m, seg=10))
    for sx in (-1, 1):
        P.append(k.cyl(name + f"_leg{sx}", 0.12 * s, 0.9 * s, (sx * 0.22 * s, -0.45 * s, z), m, seg=8))
        P.append(k.sphere(name + f"_ear{sx}", 0.08 * s, (sx * 0.22 * s, -0.5 * s, z + 1.95 * s), m, seg=8))
    P.append(k.cyl(name + "_tail", 0.05 * s, 0.8 * s, (0, 1.0 * s, z + 0.2 * s), m, seg=6, rot=(-60, 0, 0)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def stripe_mat(name, c1, c2, n=3, axis=0, emit=0.0):
    """two-colour stripes along local X (axis 0) or Y (axis 1) of the object's generated coords"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = n
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.5
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*c1, 1); mix.inputs["B"].default_value = (*c2, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[axis], mul.inputs[0])
    nt.links.new(mul.outputs[0], fr.inputs[0]); nt.links.new(fr.outputs[0], gt.inputs[0])
    nt.links.new(gt.outputs[0], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    if emit:
        nt.links.new(mix.outputs["Result"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


def banner(k, loc, w, h, m, face=0.0, sway=0.15, name="banner"):
    """hanging cloth banner (wavy ribbon) with its top at loc"""
    pts, ws = [], []
    for i in range(13):
        t = i / 12
        pts.append((0, math.sin(t * 5) * sway * t, -h * t))
        ws.append(w)
    o = k.ribbon(name, pts, ws, m, up=(0, 1, 0))
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o
