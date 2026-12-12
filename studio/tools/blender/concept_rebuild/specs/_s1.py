"""S1 helpers for concept rebuild specs: lightning, beams, star flares, rune rings, embers, poses."""
import math
import random

import bpy
from mathutils import Vector

import kit as k


# ------------------------------------------------------------------------------------------------------------ poses
def _p_crouch_power(h):
    """low hero crouch: knees bent wide, one fist low near the ground, other arm raised charging"""
    from moves import arm
    h.move("torso", (0, -0.1, -0.45))
    h.move("foot_ik.L", (0.3, -0.15, 0)); h.move("foot_ik.R", (-0.3, 0.2, 0))
    h.turn("chest", "X", 18, keep=True)
    arm(h, "L", (0.5, -0.5, -0.7), (0.3, -0.6, -0.75), (0.2, -0.6, -0.8))
    arm(h, "R", (-0.2, -0.5, 0.8), (-0.3, -0.6, 0.75), (-0.2, -0.6, 0.8))
    h.fingers("L", 85); h.fingers("R", 20, spread=15)
    h.turn("head", "X", -12)


def _p_power_up(h):
    """standing power-up: feet wide, fists clenched low at the sides, chest out, chin up"""
    from moves import arm
    h.move("torso", (0, 0, -0.15))
    h.move("foot_ik.L", (0.25, 0, 0)); h.move("foot_ik.R", (-0.25, 0, 0))
    for s in "LR":
        arm(h, s, (0.6, 0.1, -0.8), (0.45, 0.0, -0.9), (0.4, 0.0, -0.9))
    h.fingers("L", 85); h.fingers("R", 85)
    h.turn("head", "X", -10)


def _p_point_strike(h):
    """one arm thrust forward, palm open (casting / astra release), other fist at the hip"""
    from moves import arm
    h.move("torso", (0, -0.05, -0.12))
    h.move("foot_ik.L", (0.2, -0.3, 0)); h.move("foot_ik.R", (-0.2, 0.25, 0))
    arm(h, "R", (0.1, -0.95, 0.15), (0.0, -1.0, 0.1), (0.0, -1.0, 0.1))
    arm(h, "L", (0.5, 0.2, -0.8), (0.2, -0.4, -0.8), (0.1, -0.6, -0.6))
    h.fingers("R", 5, spread=15); h.fingers("L", 85)


def _p_guard(h):
    """wary guard: knees soft, both fists raised before the chest"""
    from moves import arm
    h.move("torso", (0, 0, -0.12))
    h.move("foot_ik.L", (0.2, -0.2, 0)); h.move("foot_ik.R", (-0.2, 0.2, 0))
    for s in "LR":
        arm(h, s, (0.3, -0.6, -0.6), (-0.2, -0.8, 0.5), (-0.1, -0.6, 0.7))
    h.fingers("L", 85); h.fingers("R", 85)


for _f in (_p_crouch_power, _p_power_up, _p_point_strike, _p_guard):
    k.POSES[_f.__name__[3:]] = _f


def bone_pos(h, bone):
    bpy.context.view_layer.update()
    return (h.rig.matrix_world @ h.pb[bone].matrix).translation.copy()


def hand_pos(h, side="R"):
    return bone_pos(h, f"hand_fk.{side}")


# ------------------------------------------------------------------------------------------------------------ VFX
def bolt(p0, p1, seg=14, amp=0.4, width=0.08, color=(0.4, 1.0, 0.3), strength=30.0, seed=0, branches=3, name="bolt",
         up=(0, 1, 0)):
    """jagged 2D lightning bolt ribbon from p0 to p1 with a few side branches; returns list of objects"""
    rnd = random.Random(seed)
    m = k.emission(name + "_m", color, strength)
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    side = d.cross(Vector(up)).normalized()
    if side.length < 0.1:
        side = d.cross(Vector((1, 0, 0))).normalized()
    up2 = side.cross(d).normalized()
    pts = []
    for i in range(seg + 1):
        t = i / seg
        off = 0 if i in (0, seg) else rnd.uniform(-amp, amp)
        off2 = 0 if i in (0, seg) else rnd.uniform(-amp, amp) * 0.4
        pts.append(p0 + d * t + side * off + up2 * off2)
    out = [k.ribbon(name, pts, [width * (1 - 0.6 * i / seg) for i in range(seg + 1)], m, up=up)]
    for b in range(branches):
        j = rnd.randint(2, seg - 3)
        q0 = pts[j]
        L = d.length * rnd.uniform(0.15, 0.3)
        dd = (d.normalized() + side * rnd.uniform(-1.2, 1.2)).normalized() * L
        bp = [q0 + dd * (t / 5) + side * (rnd.uniform(-amp, amp) * 0.4 if 0 < t < 5 else 0) for t in range(6)]
        out.append(k.ribbon(f"{name}_br{b}", bp, [width * 0.5 * (1 - t / 6) for t in range(6)], m, up=up))
    for o in out:
        o.visible_shadow = False
    return out


def glow_bolt(p0, p1, color=(0.4, 1.0, 0.3), strength=30.0, width=0.08, seed=0, name="bolt", **kw):
    """bolt + wider soft halo ribbon copy (bloom card)"""
    core = bolt(p0, p1, width=width, color=(1, 1, 1) if False else color, strength=strength, seed=seed, name=name, **kw)
    halo = bolt(p0, p1, width=width * 6, color=color, strength=strength * 0.12, seed=seed, name=name + "_halo", **kw)
    for o in halo:
        o.data.materials.clear(); o.data.materials.append(k.emission(name + "_hm", color, strength * 0.12, alpha=0.35))
    return core + halo


def pillar_beam(base, h, r, color=(1.0, 0.85, 0.5), strength=12.0, name="beam"):
    """vertical light pillar: emissive core cylinder + soft falloff sheath"""
    core = k.cyl(name + "_core", r * 0.35, h, base, k.emission(name + "_cm", (1, 0.97, 0.9), strength * 2), seg=16)
    sh = k.cyl(name + "_sheath", r, h, base, k.glow_falloff(name + "_sm", color, strength, 1.6), seg=24)
    for o in (core, sh):
        o.visible_shadow = False
    return [core, sh]


def star_flare(center, size, face_to, color=(1.0, 0.95, 0.85), strength=25.0, spikes=4, rot=45.0, name="flare"):
    """X / star lens flare card: thin tapered spikes + a bright core, facing the camera"""
    c = Vector(center)
    m = k.emission(name + "_m", color, strength)
    P = [k.sphere(name + "_core", size * 0.06, (0, 0, 0), m, seg=12)]
    for i in range(spikes):
        a = math.radians(rot + 360 * i / spikes)
        L = size * (1.0 if i % 2 == 0 else 0.7)
        P.append(k.ribbon(name + f"_sp{i}", [(0, 0, 0), (math.cos(a) * L, 0, math.sin(a) * L)], [size * 0.05, 0.0], m, up=(0, 1, 0)))
    o = k.join(P, name)
    o.location = c
    o.rotation_euler = (Vector(face_to) - c).to_track_quat("-Y", "Z").to_euler()
    o.visible_shadow = False
    return o


def rune_ring(center, r, face_to=None, color=(1.0, 0.5, 0.15), strength=15.0, glyphs=24, name="rune", rot=(0, 0, 0)):
    """flat magic circle: two rings + glyph ticks + inner star, horizontal unless face_to given"""
    m = k.emission(name + "_m", color, strength)
    P = [k.torus(name + "_r0", r, r * 0.015, (0, 0, 0), m, seg=96, minor=4),
         k.torus(name + "_r1", r * 0.82, r * 0.01, (0, 0, 0), m, seg=96, minor=4),
         k.torus(name + "_r2", r * 0.4, r * 0.01, (0, 0, 0), m, seg=64, minor=4)]
    for i in range(glyphs):
        a = 2 * math.pi * i / glyphs
        P.append(k.box(name + f"_g{i}", (r * 0.03, r * 0.1, 0.01), (math.cos(a) * r * 0.91, math.sin(a) * r * 0.91, 0), m,
                       rot=(0, 0, math.degrees(a) + 90)))
    for i in range(6):            # hexagram
        a0 = 2 * math.pi * i / 6; a1 = 2 * math.pi * (i + 2) / 6
        P.append(k.ribbon(name + f"_s{i}", [(math.cos(a0) * r * 0.8, math.sin(a0) * r * 0.8, 0),
                                              (math.cos(a1) * r * 0.8, math.sin(a1) * r * 0.8, 0)], [r * 0.012] * 2, m))
    o = k.join(P, name)
    o.location = center
    if face_to is not None:
        o.rotation_euler = (Vector(face_to) - Vector(center)).to_track_quat("Z", "Y").to_euler()
    else:
        o.rotation_euler = [math.radians(v) for v in rot]
    o.visible_shadow = False
    return o


def streaks(center, spread, n=60, dirn=(0, 0, 1), length=(0.2, 0.8), width=(0.01, 0.04), color=(1, 1, 1), strength=6.0, seed=0,
            name="streaks", up=(0, 1, 0), alpha=1.0):
    """short emissive streak cards (snow, embers, speed lines, rain) joined to one object"""
    rnd = random.Random(seed)
    m = k.emission(name + "_m", color, strength, alpha=alpha)
    d0 = Vector(dirn).normalized()
    P = []
    for i in range(n):
        p = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        d = (d0 + Vector([rnd.uniform(-0.15, 0.15) for _ in range(3)])).normalized() * rnd.uniform(*length)
        P.append(k.ribbon(f"{name}{i}", [p, p + d], [rnd.uniform(*width), 0.0], m, up=up))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def flat_clouds(center, spread, n=14, r=(4, 9), c1=(0.25, 0.27, 0.32), c2=(0.4, 0.42, 0.47), seed=0, name="clouds", emit=0.6,
                squash=0.55):
    """cheap opaque cloud masses (displaced flattened spheres, self-lit a little)"""
    rnd = random.Random(seed)
    m = k.mat_noise(name + "_m", c1, c2, scale=0.08, rough=1.0, bump=0.2)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*c2, 1)
    b.inputs["Emission Strength"].default_value = emit
    P = []
    for i in range(n):
        rr = rnd.uniform(*r)
        c = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        P.append(k.sphere(f"{name}{i}", 1.0, c, m, seg=16, scale=(rr * 1.6, rr * 0.6, rr * squash)))
    o = k.join(P, name)
    tex = bpy.data.textures.new(name + "_disp", "CLOUDS"); tex.noise_scale = r[1] * 0.35
    d = o.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = r[1] * 0.3
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 1
    o.modifiers.move(1, 0)
    o.visible_shadow = False
    return o


def backdrop(name, size, loc, m, rot=(90, 0, 0)):
    """big vertical card behind the scene (painted sky / wall)"""
    return k.plane(name, size[0], size[1], loc, m, rot=rot)


def tag_all(objs, name):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        k.tag(o, name)
    return objs


def letterbox(cam, band=0.36, dist=0.12):
    """black bars parented to the camera so only a centred horizontal band of a 9:16 frame shows (reels that were
    posted as a letterboxed 16:9 clip inside a vertical frame)"""
    sc = bpy.context.scene
    W, H = sc.render.resolution_x, sc.render.resolution_y
    d = cam.data
    big = d.sensor_width * dist / d.lens            # sensor_fit AUTO: sensor spans the larger side
    h = big if H >= W else big * H / W
    w = h * W / H if H >= W else big
    bh = h * (1 - band) / 2
    m = k.emission("letterbox_m", (0, 0, 0), 0.0)
    out = []
    for s in (1, -1):
        p = k.plane(f"letterbox{s}", w * 1.2, bh * 1.02, (0, s * (h / 2 - bh / 2 + 0.0001), -dist), m)
        p.parent = cam
        p.visible_shadow = False
        out.append(p)
    return out


def hero_meshes(h):
    """every mesh of a hero: children of the rig plus skinned meshes that are not parented to it"""
    rig = h.rig
    out = [o for o in rig.children_recursive if o.type == "MESH"]
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in out and any(m.type == "ARMATURE" and m.object == rig for m in o.modifiers):
            out.append(o)
            out += [c for c in o.children_recursive if c.type == "MESH"]
    return out


def silhouette(h, m):
    """replace all of a hero's materials (kit.hero(silhouette=) misses skinned meshes not parented to the rig)"""
    for o in hero_meshes(h):
        if o.name.startswith("WGT"):
            continue
        o.data.materials.clear()
        o.data.materials.append(m)
        for s in o.material_slots:
            s.link = "OBJECT" if False else s.link


# ------------------------------------------------------------------------------------------------ wave 4 helpers
def _p_point_up(h):
    """seated-ish low stance, right arm raised pointing at the sky, left hand on the knee"""
    from moves import arm
    h.move("torso", (0, 0, -0.35))
    h.move("foot_ik.L", (0.3, -0.35, 0)); h.move("foot_ik.R", (-0.3, -0.2, 0))
    arm(h, "R", (-0.1, -0.35, 0.93), (-0.05, -0.3, 0.95), (0.0, -0.25, 0.97))
    arm(h, "L", (0.35, -0.5, -0.75), (0.1, -0.9, -0.3), (0.0, -0.9, -0.4))
    h.fingers("R", 80, point=True); h.fingers("L", 30)
    h.turn("head", "X", -22)


def _p_bow_aim_up(h):
    """standing archer aiming high (bow arm up-forward, draw hand at the cheek)"""
    from moves import arm
    h.move("foot_ik.L", (0.25, -0.2, 0)); h.move("foot_ik.R", (-0.25, 0.25, 0))
    arm(h, "L", (0.15, -0.8, 0.55), (0.1, -0.8, 0.6), (0.1, -0.8, 0.6))
    arm(h, "R", (-0.55, -0.3, 0.45), (0.5, -0.7, 0.3), (0.3, -0.8, 0.3))
    h.fingers("L", 80); h.fingers("R", 50)
    h.turn("head", "X", -10)


for _f in (_p_point_up, _p_bow_aim_up):
    k.POSES[_f.__name__[3:]] = _f


def moon(center, r, face_to=None, strength=3.0, c1=(0.55, 0.56, 0.6), c2=(0.95, 0.95, 0.97), name="moon", scale=1.2):
    """full moon: self-lit sphere with dark maria from a noise texture"""
    m = bpy.data.materials.new(name + "_m")
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.45, (*c1, 1)
    el[1].position, el[1].color = 0.56, (*c2, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    o = k.sphere(name, r, center, m, seg=48)
    o.visible_shadow = False
    return o


def campfire(loc, size=1.0, name="campfire", strength=25.0, light=800.0, seed=0):
    """log pile + layered emissive flame cones + ember motes + a warm point light; returns list of objects"""
    rnd = random.Random(seed)
    x, y, z = loc
    s = size
    out = []
    log = k.mat("log_m", (0.06, 0.035, 0.02), rough=0.9)
    for i in range(6):
        a = 360 * i / 6 + rnd.uniform(-15, 15)
        out.append(k.cyl(f"{name}_log{i}", 0.07 * s, 0.9 * s, (x, y, z + 0.05 * s), log, seg=8,
                         rot=(70, 0, a)))
    out.append(k.sphere(f"{name}_coals", 0.35 * s, (x, y, z), k.emission(name + "_coal_m", (1.0, 0.25, 0.03), 6), seg=16,
                        scale=(1, 1, 0.25)))
    cols = [((1.0, 0.25, 0.02), 0.45, 1.1), ((1.0, 0.5, 0.08), 0.32, 0.95), ((1.0, 0.8, 0.35), 0.18, 0.7)]
    for j, (c, r, h) in enumerate(cols):
        m = k.emission(f"{name}_fl{j}", c, strength * (0.6 + 0.3 * j))
        for i in range(4):
            dx, dy = rnd.uniform(-0.15, 0.15) * s, rnd.uniform(-0.15, 0.15) * s
            o = k.cyl(f"{name}_flame{j}_{i}", r * s * rnd.uniform(0.7, 1.0), h * s * rnd.uniform(0.7, 1.2), (x + dx, y + dy, z),
                      m, seg=12, r2=0.0, rot=(rnd.uniform(-10, 10), rnd.uniform(-10, 10), 0))
            o.visible_shadow = False
            out.append(o)
    out.append(k.motes((x, y, z + 1.4 * s), (0.6 * s, 0.6 * s, 1.0 * s), n=40, r=(0.008, 0.02), color=(1, 0.5, 0.1),
                       strength=15, seed=seed, name=name + "_embers"))
    out.append(k.light("POINT", (x, y, z + 0.6 * s), (1.0, 0.45, 0.12), light, 0.5))
    return out


def figure(loc, face=0.0, h=1.8, seated=False, skin=None, cloth=None, name="fig", head_r=None):
    """cheap primitive person (torso, head, arms, legs or folded legs); faces -Y before rotation by face deg"""
    skin = skin or k.mat(name + "_skin", (0.35, 0.18, 0.09), rough=0.6)
    cloth = cloth or k.mat(name + "_cloth", (0.6, 0.45, 0.25), rough=0.8)
    s = h / 1.8
    P = []
    hip = 0.45 * s if seated else 0.95 * s
    P.append(k.cyl(name + "_torso", 0.19 * s, 0.6 * s, (0, 0, hip), skin, seg=12, r2=0.23 * s))
    P.append(k.sphere(name + "_head", head_r or 0.12 * s, (0, -0.02 * s, hip + 0.78 * s), skin, seg=16, scale=(0.9, 1, 1.1)))
    P.append(k.cyl(name + "_neck", 0.06 * s, 0.12 * s, (0, 0, hip + 0.6 * s), skin, seg=8))
    if seated:
        P.append(k.sphere(name + "_lap", 0.3 * s, (0, -0.25 * s, hip - 0.15 * s), cloth, seg=16, scale=(1.4, 1.2, 0.45)))
    else:
        for sx in (-1, 1):
            P.append(k.cyl(name + f"_leg{sx}", 0.08 * s, 0.95 * s, (sx * 0.1 * s, 0, 0), skin, seg=8, r2=0.1 * s))
        P.append(k.cyl(name + "_dhoti", 0.24 * s, 0.45 * s, (0, 0, 0.55 * s), cloth, seg=12, r2=0.2 * s))
    for sx in (-1, 1):
        P.append(k.cyl(name + f"_arm{sx}", 0.055 * s, 0.6 * s, (sx * 0.24 * s, 0, hip + 0.58 * s), skin, seg=8,
                       rot=(180 - 15 if seated else 180, sx * 12, 0)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def lights_field(center, spread, n=300, color=(1.0, 0.6, 0.2), strength=20.0, r=(0.03, 0.08), seed=0, name="lights"):
    """distant settlement / city lights scattered on a plane"""
    return k.motes(center, spread, n=n, r=r, color=color, strength=strength, seed=seed, name=name)
