"""Agent 5 helpers for concept rebuild specs (poses, graphic materials, backdrop panels)."""
import math

import bpy
from mathutils import Vector


# ------------------------------------------------------------------------------------------------------------- poses
def register_poses(k):
    """add a few extra poses to k.POSES (runtime only; kit.py is untouched)"""

    def bowed(h):
        """grief / restraint: chin down, shoulders slightly rounded, arms hanging"""
        from moves import arm, DOWN
        arm(h, "L", *DOWN); arm(h, "R", *DOWN)
        h.turn("chest", "X", 6)
        h.turn("neck", "X", 14)
        h.turn("head", "X", 24)

    def bowed_bow(h):
        """head bowed, bow hand low before the chest (holding a bow upright)"""
        from moves import arm, DOWN
        arm(h, "L", (0.3, -0.5, -0.8), (0.25, -0.95, 0.15), (0.2, -0.95, 0.15))
        arm(h, "R", *DOWN)
        h.fingers("L", 75)
        h.turn("chest", "X", 6)
        h.turn("neck", "X", 14)
        h.turn("head", "X", 24)

    def side_glare(h):
        """tense dialogue: chin slightly raised, head turned toward his left, arms down"""
        from moves import arm, DOWN
        arm(h, "L", *DOWN); arm(h, "R", *DOWN)
        h.turn("head", "Z", 18)
        h.turn("head", "X", -6, keep=True)

    def embrace(h):
        """arms reaching forward and around (an embrace), head tilted"""
        from moves import arm
        arm(h, "L", (0.25, -0.75, -0.55), (-0.55, -0.8, 0.1), (-0.8, -0.5, 0.1))
        arm(h, "R", (0.25, -0.75, -0.55), (-0.55, -0.8, 0.1), (-0.8, -0.5, 0.1))
        h.fingers("L", 25); h.fingers("R", 25)
        h.turn("head", "X", 10)
        h.turn("head", "Y", 10, keep=True)

    def hold_staff(h):
        """right hand gripping an upright staff/trident at chest height, left hand low"""
        from moves import arm, DOWN
        arm(h, "R", (0.2, -0.45, -0.85), (0.1, -0.7, 0.7), (0.05, -0.5, 0.85))
        arm(h, "L", *DOWN)
        h.fingers("R", 80)

    def pointing(h):
        """accusing point: right arm thrust forward, finger out"""
        from moves import arm, DOWN
        arm(h, "R", (0.15, -0.9, -0.1), (0.05, -1, 0.05), (0.0, -1, 0.05))
        arm(h, "L", *DOWN)
        h.fingers("R", 85, point=True)
        h.turn("head", "X", -5)

    for fn in (bowed, bowed_bow, side_glare, embrace, hold_staff, pointing):
        k.POSES[fn.__name__] = fn


def bone_world(h, name="head", tail=False):
    bpy.context.view_layer.update()
    pb = h.rig.pose.bones[name]
    return h.rig.matrix_world @ (pb.tail if tail else pb.head)


# --------------------------------------------------------------------------------------------------------- materials
def vein_mat(name, base=(0.012, 0.01, 0.01), gold=(1.0, 0.62, 0.12), strength=8.0, scale=6.0, width=0.035, rough=0.35, spec=0.5):
    """obsidian surface laced with glowing molten-gold veins (voronoi edges -> emission)"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.0; nz.inputs["Detail"].default_value = 3
    mixv = nt.nodes.new("ShaderNodeMix"); mixv.data_type = "VECTOR"; mixv.inputs["Factor"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], mixv.inputs["A"]); nt.links.new(nz.outputs["Color"], mixv.inputs["B"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = scale
    nt.links.new(mixv.outputs["Result"], vo.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = width; mr.inputs["From Max"].default_value = 0.0
    nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = strength
    nt.links.new(mr.outputs["Result"], mul.inputs[0])
    b.inputs["Emission Color"].default_value = (*gold, 1)
    nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    return m


def hatch_mat(name, light=(0.55, 0.58, 0.62), dark=(0.08, 0.09, 0.11), scale=90.0, angle=35.0):
    """cool ash/graphite cross-hatch: diagonal wave stripes darken the diffuse colour"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    outs = []
    for i, a in enumerate((angle, -angle)):
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, math.radians(a), math.radians(a))
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = scale * (1 + 0.2 * i)
        wv.inputs["Distortion"].default_value = 1.5
        nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
        outs.append(wv.outputs["Fac"])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
    nt.links.new(outs[0], mm.inputs[0]); nt.links.new(outs[1], mm.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.05; ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].position = 0.35; ramp.color_ramp.elements[1].color = (*light, 1)
    nt.links.new(mm.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def gradient_emit(name, bottom, top, strength=1.0, axis="Z", lo=-1.0, hi=1.0, noise=0.0, noise_scale=3.0):
    """emissive gradient along an object axis (for flat graphic panels, painted skies)"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = lo; mr.inputs["From Max"].default_value = hi
    v = sep.outputs[axis]
    if noise:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = noise_scale
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mad = nt.nodes.new("ShaderNodeMath"); mad.operation = "MULTIPLY_ADD"
        mad.inputs[1].default_value = noise
        nt.links.new(nz.outputs["Fac"], mad.inputs[0]); nt.links.new(v, mad.inputs[2])
        v = mad.outputs[0]
    nt.links.new(v, mr.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def paper_mat(name, color=(0.92, 0.9, 0.85), strength=1.0, grain=0.06):
    """flat emissive paper with fine grain (so lighting does not shade the 'page')"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 180.0; nz.inputs["Detail"].default_value = 4
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    c0 = tuple(max(0, x - grain) for x in color)
    ramp.color_ramp.elements[0].color = (*c0, 1); ramp.color_ramp.elements[1].color = (*color, 1)
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.65
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def facing_plane(k, name, w, h, center, cam_loc, m):
    """a plane of w x h at center, turned to face cam_loc (local X = right, local Z... = up)"""
    o = k.plane(name, w, h, (0, 0, 0), m)
    c = Vector(center)
    o.location = c
    d = (Vector(cam_loc) - c)
    d.z = 0
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    # plane normal is +Z: track +Z to the camera with Y as up -> plane stands upright
    return o


def slim(h, levels=0):
    """lower a hero's render subdivision (the shared box runs out of memory with several heavy scenes at once)"""
    for o in [h.rig] + list(h.rig.children_recursive) + [h.body, h.head]:
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.render_levels = min(m.render_levels, levels)
    return h


# ----------------------------------------------------------------------------------------------- wave 2 helpers
def jali_mat(name, stone=(0.72, 0.5, 0.26), scale=9.0, hole=0.3, diamond=True, rough=0.75):
    """perforated sandstone lattice: a regular grid of round (or diamond) holes cut by alpha (plane UV/object XZ)"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*stone, 1)
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    if diamond:
        mp.inputs["Rotation"].default_value = (0, 0, math.radians(45))
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs[0])
    comps = []
    for ax in ("X", "Y"):
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
        nt.links.new(sep.outputs[ax], fr.inputs[0])
        sb = nt.nodes.new("ShaderNodeMath"); sb.operation = "SUBTRACT"; sb.inputs[1].default_value = 0.5
        nt.links.new(fr.outputs[0], sb.inputs[0])
        comps.append(sb.outputs[0])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(comps[0], cmb.inputs["X"]); nt.links.new(comps[1], cmb.inputs["Y"])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    nt.links.new(cmb.outputs[0], ln.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = hole
    nt.links.new(ln.outputs["Value"], gt.inputs[0])
    nt.links.new(gt.outputs[0], b.inputs["Alpha"])
    # darker grime in the stone between holes
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*(c * 0.75 for c in stone), 1)
    ramp.color_ramp.elements[1].color = (*stone, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def register_poses2(k):
    """wave-2 poses"""

    def seated_lean(h):
        """seated on a cushion, hunched forward, forearms on knees, fierce upward glance"""
        from moves import arm
        h.move("torso", (0, 0.05, -0.5))
        h.move("foot_ik.L", (0.05, -0.35, 0)); h.move("foot_ik.R", (-0.05, -0.35, 0))
        h.turn("chest", "X", 30, keep=True)
        h.turn("neck", "X", -8)
        arm(h, "L", (0.25, -0.55, -0.8), (-0.1, -0.95, -0.25), (-0.15, -0.95, -0.2))
        arm(h, "R", (0.25, -0.55, -0.8), (-0.1, -0.95, -0.25), (-0.15, -0.95, -0.2))
        h.fingers("L", 85); h.fingers("R", 85)
        h.turn("head", "X", -22)

    def counsel(h):
        """calm counsel: right hand raised in a teaching gesture at chest height, left arm down"""
        from moves import arm, DOWN
        arm(h, "R", (0.3, -0.35, -0.85), (0.15, -0.6, 0.75), (0.05, -0.4, 0.9))
        arm(h, "L", *DOWN)
        h.fingers("R", 15, spread=8)
        h.turn("head", "Z", -12)

    def tense_turn(h):
        """bare-headed tense listener: head turned toward his right, fists at sides"""
        from moves import arm, DOWN
        arm(h, "L", *DOWN); arm(h, "R", *DOWN)
        h.fingers("L", 80); h.fingers("R", 80)
        h.turn("head", "Z", 14)
        h.turn("head", "X", 6, keep=True)

    def wheel_guard(h):
        """crouched behind a raised chariot wheel held up as a shield in both hands"""
        from moves import arm
        h.move("torso", (0, 0.05, -0.25))
        h.move("foot_ik.L", (0.15, -0.25, 0)); h.move("foot_ik.R", (-0.15, 0.25, 0))
        for s in "LR":
            arm(h, s, (0.5, -0.5, 0.2), (0.2, -0.6, 0.75), (0.1, -0.4, 0.9))
        h.fingers("L", 80); h.fingers("R", 80)
        h.turn("head", "X", -8)

    def cupped_water(h):
        """offering water: both hands cupped together at chest height, head bowed"""
        from moves import arm
        for s in "LR":
            arm(h, s, (0.2, -0.45, -0.85), (-0.35, -0.9, 0.1), (-0.4, -0.85, 0.2))
        h.fingers("L", 40); h.fingers("R", 40)
        h.turn("head", "X", 20)

    for fn in (seated_lean, counsel, tense_turn, wheel_guard, cupped_water):
        k.POSES[fn.__name__] = fn


def drape(k, name, w, h, loc, face_deg, m, folds=6, depth=0.12, seg=48):
    """pleated hanging cloth panel (sine folds), standing upright, facing -Y rotated by face_deg about Z"""
    import bmesh
    bm = bmesh.new()
    rows = []
    for j in range(2):
        z = h * j
        row = []
        for i in range(seg + 1):
            u = i / seg
            x = (u - 0.5) * w
            y = math.sin(u * folds * 2 * math.pi) * depth * (1.0 if j == 0 else 0.55)
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for i in range(seg):
        bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    o = k.mesh_obj(name, bm, m, smooth=True)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face_deg))
    return o


def lion_statue(k, loc, face_deg, m, plinth_m=None, s=1.0, name="lion"):
    """seated guardian lion (simha) on a plinth: haunches, chest, maned head, forelegs"""
    P = [k.box(name + "_plinth", (1.4 * s, 2.0 * s, 1.0 * s), (0, 0, 0.5 * s), plinth_m or m)]
    P.append(k.sphere(name + "_haunch", 0.55 * s, (0, 0.45 * s, 1.45 * s), m, seg=16, scale=(1.1, 1.2, 0.9)))
    P.append(k.sphere(name + "_chest", 0.5 * s, (0, -0.15 * s, 1.95 * s), m, seg=16, scale=(1.0, 0.9, 1.3)))
    P.append(k.sphere(name + "_mane", 0.5 * s, (0, -0.35 * s, 2.55 * s), m, seg=16, scale=(1.15, 0.9, 1.1)))
    P.append(k.sphere(name + "_head", 0.33 * s, (0, -0.62 * s, 2.55 * s), m, seg=16, scale=(0.95, 1.1, 0.95)))
    P.append(k.box(name + "_muzzle", (0.3 * s, 0.25 * s, 0.22 * s), (0, -0.85 * s, 2.45 * s), m))
    for sx in (-1, 1):
        P.append(k.cyl(name + f"_leg{sx}", 0.13 * s, 1.0 * s, (sx * 0.25 * s, -0.55 * s, 1.0 * s), m, seg=10))
        P.append(k.box(name + f"_paw{sx}", (0.24 * s, 0.32 * s, 0.14 * s), (sx * 0.25 * s, -0.66 * s, 1.07 * s), m))
        P.append(k.sphere(name + f"_ear{sx}", 0.09 * s, (sx * 0.24 * s, -0.5 * s, 2.85 * s), m, seg=8))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face_deg))
    return o


def stripe_mat(name, c1, c2, n=3, axis="X", lo=-0.5, hi=0.5):
    """hard vertical stripes (banner cloth) along an object axis"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.8
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = lo; mr.inputs["From Max"].default_value = hi
    mr.inputs["To Max"].default_value = n
    nt.links.new(sep.outputs[axis], mr.inputs["Value"])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(mr.outputs[0], fr.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.5
    nt.links.new(fr.outputs[0], gt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (*c1, 1); mx.inputs["B"].default_value = (*c2, 1)
    nt.links.new(gt.outputs[0], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    return m


# ----------------------------------------------------------------------------------------------- wave 3 helpers
def bamboo_grove(k, center, extent, n=120, h=(7, 12), r=(0.05, 0.11), m=None, node_m=None, avoid=(), seed=0, name="bamboo",
                 leaves=None, leaf_scale=(1.4, 1.0, 0.45)):
    """instanced-looking bamboo grove: tall thin segmented culms with node rings (+ optional leaf tufts), joined"""
    import random as _r
    rnd = _r.Random(seed)
    P = []
    cx, cy = center
    ex, ey = extent
    i = 0
    tries = 0
    while i < n and tries < n * 10:
        tries += 1
        x = cx + rnd.uniform(-ex, ex); y = cy + rnd.uniform(-ey, ey)
        if any((x - ax) ** 2 + (y - ay) ** 2 < ar ** 2 for ax, ay, ar in avoid):
            continue
        hh = rnd.uniform(*h); rr = rnd.uniform(*r)
        lean = (rnd.uniform(-4, 4), rnd.uniform(-4, 4), 0)
        P.append(k.cyl(f"{name}{i}", rr, hh, (x, y, 0), m, seg=8, r2=rr * 0.8, rot=lean))
        seg = rnd.uniform(0.6, 0.9)
        z = seg
        while z < hh * 0.9:
            dx = math.tan(math.radians(lean[1])) * z; dy = -math.tan(math.radians(lean[0])) * z
            P.append(k.torus(f"{name}{i}_n{int(z*10)}", rr * 1.02, rr * 0.18, (x + dx, y + dy, z), node_m or m, seg=10, minor=4))
            z += seg
        if leaves is not None:
            for j in range(3):
                zz = hh * rnd.uniform(0.55, 0.95)
                dx = math.tan(math.radians(lean[1])) * zz; dy = -math.tan(math.radians(lean[0])) * zz
                P.append(k.sphere(f"{name}{i}_lf{j}", rnd.uniform(0.6, 1.1), (x + dx + rnd.uniform(-0.4, 0.4), y + dy, zz), leaves,
                                  seg=8, scale=leaf_scale))
        i += 1
    return k.join(P, name)


def flat_panel(k, name, w, h, center, cam_loc, m):
    """upright flat graphic panel facing cam_loc (alias of facing_plane with plane rotated upright)"""
    o = k.plane(name, w, h, (0, 0, 0), m)
    c = Vector(center)
    o.location = c
    d = Vector(cam_loc) - c
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


# ----------------------------------------------------------------------------------------------- wave 4 helpers
def bolt(k, p0, p1, n, jag, m, seed, name, w=0.12, up=(0, 1, 0)):
    """jagged lightning ribbon from p0 to p1"""
    import random
    rnd = random.Random(seed)
    pts, ws = [], []
    for i in range(n + 1):
        t = i / n
        p = [p0[j] + (p1[j] - p0[j]) * t for j in range(3)]
        if 0 < i < n:
            p = [p[0] + rnd.uniform(-jag, jag), p[1] + rnd.uniform(-jag, jag) * 0.3, p[2] + rnd.uniform(-jag, jag)]
        pts.append(tuple(p)); ws.append(w * (1 - 0.5 * t) + 0.02)
    o = k.ribbon(name, pts, ws, m, up=up)
    o.visible_shadow = False
    return o


def blobs(k, name, center, spread, n, r, m, seed=0, squash=(1.3, 1.0, 0.8)):
    """cheap opaque toon cloud: joined spheres (dust, smoke, foam)"""
    import random
    rnd = random.Random(seed)
    P = []
    for i in range(n):
        p = (center[0] + rnd.uniform(-spread[0], spread[0]), center[1] + rnd.uniform(-spread[1], spread[1]),
             center[2] + rnd.uniform(-spread[2], spread[2]))
        P.append(k.sphere(f"{name}{i}", rnd.uniform(*r), p, m, seg=12, scale=squash))
    return k.join(P, name)


def hand(h, side="R"):
    bpy.context.view_layer.update()
    pb = h.pb[f"hand_fk.{side}"]
    return (h.rig.matrix_world @ pb.matrix).translation.copy()


def beam(k, name, p0, p1, r0, r1, m, seg=16):
    """tapered cylinder running from p0 to p1"""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = k.cyl(name, r0, d.length, tuple(p0), m, seg=seg, r2=r1)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.visible_shadow = False
    return o


# ----------------------------------------------------------------------------------------------- wave 5 helpers
def clay_wipe(k, a=1.0, b=0.6, c=0.8, clay=(0.78, 0.78, 0.76), seam=(1.0, 1.0, 1.0), seam_w=0.004, skip=()):
    """diagonal before/after wipe in screen space: where a*x + b*y > c (window coords 0..1) every material turns into a
    matte clay diffuse (Detail-Lighting pass); a thin emissive seam marks the wipe line"""
    for m in list(bpy.data.materials):
        if not m.node_tree or m.name in skip:
            continue
        nt = m.node_tree
        outs = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]
        if not outs or not outs[0].inputs["Surface"].links:
            continue
        o = outs[0]
        src = o.inputs["Surface"].links[0].from_socket
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Window"], sep.inputs[0])
        f = nt.nodes.new("ShaderNodeMath"); f.operation = "MULTIPLY_ADD"
        nt.links.new(sep.outputs["X"], f.inputs[0]); f.inputs[1].default_value = a
        f2 = nt.nodes.new("ShaderNodeMath"); f2.operation = "MULTIPLY"
        nt.links.new(sep.outputs["Y"], f2.inputs[0]); f2.inputs[1].default_value = b
        nt.links.new(f2.outputs[0], f.inputs[2])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
        nt.links.new(f.outputs[0], gt.inputs[0]); gt.inputs[1].default_value = c
        cl = nt.nodes.new("ShaderNodeBsdfDiffuse"); cl.inputs["Color"].default_value = (*clay, 1)
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(gt.outputs[0], mix.inputs[0]); nt.links.new(src, mix.inputs[1]); nt.links.new(cl.outputs[0], mix.inputs[2])
        sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
        nt.links.new(f.outputs[0], sub.inputs[0]); sub.inputs[1].default_value = c
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sub.outputs[0], ab.inputs[0])
        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; nt.links.new(ab.outputs[0], lt.inputs[0])
        lt.inputs[1].default_value = seam_w
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*seam, 1); em.inputs["Strength"].default_value = 4
        mix2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lt.outputs[0], mix2.inputs[0]); nt.links.new(mix.outputs[0], mix2.inputs[1]); nt.links.new(em.outputs[0], mix2.inputs[2])
        nt.links.new(mix2.outputs[0], o.inputs["Surface"])


def bracket(k, name, center, size, cam_loc, m, w=0.04):
    """green tracker gizmo: four corner brackets + a centre cross, facing cam_loc"""
    c = Vector(center)
    d = (Vector(cam_loc) - c).normalized()
    right = d.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(d).normalized()
    parts = []
    s = size / 2
    L = size * 0.3
    for sx in (-1, 1):
        for sz in (-1, 1):
            p = c + right * sx * s + up * sz * s
            parts.append(k.ribbon(f"{name}_h{sx}{sz}", [p, p - right * sx * L], [w, w], m, up=d))
            parts.append(k.ribbon(f"{name}_v{sx}{sz}", [p, p - up * sz * L], [w, w], m, up=d))
    parts.append(k.ribbon(f"{name}_c1", [c - right * L * 0.4, c + right * L * 0.4], [w, w], m, up=d))
    parts.append(k.ribbon(f"{name}_c2", [c - up * L * 0.4, c + up * L * 0.4], [w, w], m, up=d))
    o = k.join(parts, name)
    o.visible_shadow = False
    return o


# ----------------------------------------------------------------------------------------------- wave 6 helpers
def register_poses3(k):
    """wave-6 poses"""

    def namaste(h):
        """palms pressed together before the chest (anjali / namaste), head slightly bowed"""
        from moves import arm
        for s in "LR":
            arm(h, s, (0.3, -0.35, -0.88), (-0.62, -0.55, 0.55), (-0.25, -0.3, 0.92))
        h.fingers("L", 5); h.fingers("R", 5)
        h.turn("head", "X", 10)

    for fn in (namaste,):
        k.POSES[fn.__name__] = fn


# ----------------------------------------------------------------------------------------------- wave 8 helpers
def no_hero_subsurf():
    """drop the hero bodies' render subsurf (same as _agent3.no_hero_subsurf): keeps a hero scene ~1.4 GB"""
    for o in bpy.data.objects:
        for md in getattr(o, "modifiers", []):
            if md.type == "SUBSURF" and o.name.split("_")[0] in ("ARJUNA", "KARNA", "KRISHNA"):
                md.render_levels = 0


def rocks(k, center, spread, n, r=(0.6, 1.6), m=None, seed=0, name="rock", flat=0.6):
    """displaced boulders half-buried around center (same as _agent3.rocks)"""
    import random
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        rr = rnd.uniform(*r)
        p = (center[0] + rnd.uniform(-spread[0], spread[0]), center[1] + rnd.uniform(-spread[1], spread[1]), center[2])
        o = k.sphere(f"{name}{i}", rr, p, m, seg=12, scale=(1, rnd.uniform(0.7, 1.2), flat))
        k.displace(o, rr * 0.35, rr * 0.8, seed + i)
        out.append(o)
    return out


# ----------------------------------------------------------------------------------------------- wave 11 helpers
def register_poses4(k):
    """wave-11 poses"""

    def arms_spread(h):
        """surrender: both arms spread wide and a little low, palms open, chin lifted"""
        from moves import arm
        for s in "LR":
            arm(h, s, (0.9, -0.1, -0.35), (0.95, -0.1, -0.2), (0.95, -0.1, -0.15))
        h.fingers("L", 10, spread=10); h.fingers("R", 10, spread=10)
        h.turn("head", "X", -12)

    for fn in (arms_spread,):
        k.POSES[fn.__name__] = fn


def shadow_figure(k, name, loc, h, m, eye_m=None, horns=False, face_to=None, eye_r=0.045):
    """black shadow-crowd figure (tapered body, head, optional horns) with two emissive eyes facing face_to (xy)"""
    x, y, z = loc
    P = [k.cyl(name + "_body", 0.26 * h / 1.8, h * 0.78, (0, 0, 0), m, seg=10, r2=0.17 * h / 1.8),
         k.sphere(name + "_head", 0.15 * h / 1.8, (0, 0, h * 0.86), m, seg=10, scale=(1, 1, 1.15))]
    if horns:
        for sx in (-1, 1):
            P.append(k.cyl(name + f"_horn{sx}", 0.05, 0.3 * h / 1.8, (sx * 0.1, 0, h * 0.92), m, seg=6, r2=0.0, rot=(0, sx * 30, 0)))
    o = k.join(P, name)
    o.location = (x, y, z)
    ang = 0.0
    if face_to is not None:
        ang = math.atan2(face_to[0] - x, -(face_to[1] - y))   # rotate local -Y toward face_to
    o.rotation_euler = (0, 0, ang)
    eyes = []
    if eye_m is not None:
        for sx in (-1, 1):
            lx, ly = sx * 0.055 * h / 1.8, -0.14 * h / 1.8
            ca, sa = math.cos(ang), math.sin(ang)
            e = k.sphere(name + f"_eye{sx}", eye_r, (x + lx * ca - ly * sa, y + lx * sa + ly * ca, z + h * 0.87), eye_m, seg=8,
                         scale=(1.3, 0.5, 0.7))
            e.rotation_euler = (0, 0, ang)
            e.visible_shadow = False
            eyes.append(e)
    return o, eyes


# ------------------------------------------------------------------ wave 12 helpers (REF-0389)
def tint_hero(h, color, fac=0.6, blend="COLOR", skip=("FACE_",)):
    """re-tint a rigged hero whose skin and costume share one baked texture (Material_0_detail): insert a Mix node
    (blend COLOR keeps the texture's values, takes the hue/sat of `color`) before every Principled Base Color"""
    done = set()
    for o in h.rig.children_recursive:
        if o.type != "MESH":
            continue
        for sl in o.material_slots:
            m = sl.material
            if m is None or m.name in done or any(m.name.startswith(s) for s in skip) or not m.use_nodes:
                continue
            done.add(m.name)
            nt = m.node_tree
            for n in list(nt.nodes):
                if n.type != "BSDF_PRINCIPLED":
                    continue
                inp = n.inputs["Base Color"]
                mx = nt.nodes.new("ShaderNodeMix")
                mx.data_type = "RGBA"
                mx.blend_type = blend
                mx.inputs["Factor"].default_value = fac
                ca, cb = [i for i in mx.inputs if i.type == "RGBA"][:2]
                co = [o for o in mx.outputs if o.type == "RGBA"][0]
                cb.default_value = (*color[:3], 1)
                if inp.is_linked:
                    nt.links.new(inp.links[0].from_socket, ca)
                else:
                    ca.default_value = inp.default_value
                nt.links.new(co, inp)
    return sorted(done)


# ----------------------------------------------------------------------------------------------- wave 12 helpers
def rim_emit(name, base=(0.05, 0.12, 0.9), rim=(0.2, 1.0, 1.0), strength=1.6, rim_strength=3.0, blend=0.35):
    """self-lit neon figure: royal-blue emission core with a cyan Fresnel rim (layer-weight facing)"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = blend
    e1 = nt.nodes.new("ShaderNodeEmission"); e1.inputs["Color"].default_value = (*base, 1); e1.inputs["Strength"].default_value = strength
    e2 = nt.nodes.new("ShaderNodeEmission"); e2.inputs["Color"].default_value = (*rim, 1); e2.inputs["Strength"].default_value = rim_strength
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mx.inputs[0])
    nt.links.new(e1.outputs[0], mx.inputs[1]); nt.links.new(e2.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def vishvarupa(k, loc, scale, m, arms=4, ring_m=None, chakra_m=None, cam=None):
    """colossal multi-armed cosmic Krishna: the krishna rig re-skinned with `m` (arms_spread pose) plus `arms` extra
    arm pairs fanned out from the shoulders, two side heads, thin halo rings behind the head and a gold chakra.
    Returns (hero, dict of tagged object lists: body, arms, halo)"""
    register_poses4(k)
    h = k.hero("krishna", loc, face=0, pose_name="arms_spread", scale=scale, silhouette=m, tag_name="vishvarupa")
    no_hero_subsurf()
    bpy.context.view_layer.update()
    sh = {s: bone_world(h, f"upper_arm_fk.{s}") for s in "LR"}
    head = bone_world(h, "head"); top = bone_world(h, "head", tail=True)
    out = dict(arms=[], halo=[])
    L = 0.3 * 1.8 * scale              # upper arm / forearm length
    r = 0.05 * scale
    for i in range(arms):
        ang = math.radians(-30 + i * (95 / max(1, arms - 1)))
        for s, sx in (("L", 1), ("R", -1)):
            p0 = sh[s]
            d = Vector((sx * math.cos(ang), -0.3, math.sin(ang))).normalized()
            pe = p0 + d * L
            d2 = Vector((sx * math.cos(ang + math.radians(55)), -0.45, math.sin(ang + math.radians(55)))).normalized()
            p1 = pe + d2 * L * 0.9
            out["arms"] += [beam(k, f"vr_upper{s}{i}", tuple(p0), tuple(pe), r, r * 0.8, m, seg=10),
                            k.sphere(f"vr_elbow{s}{i}", r * 0.8, tuple(pe), m, seg=10),
                            beam(k, f"vr_fore{s}{i}", tuple(pe), tuple(p1), r * 0.8, r * 0.55, m, seg=10),
                            k.sphere(f"vr_hand{s}{i}", r * 0.9, tuple(p1 + d2 * r * 0.6), m, seg=10, scale=(0.6, 1, 1.4))]
    # two side heads
    hr = (top - head).length * 0.55
    for sx in (-1, 1):
        out["arms"].append(k.sphere(f"vr_head{sx}", hr, (head.x + sx * hr * 1.7, head.y + hr * 0.5, head.z + hr * 0.6),
                                    m, seg=16, scale=(0.85, 0.9, 1.0)))
    # halo rings (thin tori, upright, facing -Y)
    ring_m = ring_m or k.emission("vr_ring", (1.0, 0.75, 0.25), 2.5)
    hc = (head.x, head.y + 0.25 * scale, (head.z + top.z) / 2)
    for j, rr in enumerate((0.45, 0.75, 1.15)):
        t = k.torus(f"vr_halo{j}", rr * scale, 0.012 * scale * (1.6 - j * 0.3), hc, ring_m, rot=(90, 0, 0))
        out["halo"].append(t)
    chakra_m = chakra_m or k.emission("vr_chakra", (1.0, 0.7, 0.2), 2.5)
    rh = [o for o in out["arms"] if o.name.startswith("vr_handR")]
    if rh:
        p = rh[-1].location
        c = k.torus("vr_chakra", 0.22 * scale, 0.025 * scale, (p.x, p.y - 0.1 * scale, p.z + 0.25 * scale), chakra_m,
                    rot=(90, 0, 0))
        out["halo"].append(c)
    return h, out


def prim_figure(k, name, loc, m, h=1.8, kneel=True, face_deg=0):
    """tiny primitive figure kneeling with joined palms (bowing), for far shots: returns one joined object"""
    s = h / 1.8
    x, y, z = loc
    P = []
    if kneel:
        P.append(k.box(name + "_shin", (0.32 * s, 0.5 * s, 0.14 * s), (x, y + 0.1 * s, z + 0.07 * s)))
        P.append(k.cyl(name + "_thigh", 0.13 * s, 0.45 * s, (x, y - 0.1 * s, z + 0.1 * s), r2=0.12 * s))
        tz = z + 0.55 * s
    else:
        for sx in (-1, 1):
            P.append(k.cyl(name + f"_leg{sx}", 0.07 * s, 0.9 * s, (x + sx * 0.1 * s, y, z)))
        tz = z + 0.9 * s
    P.append(k.cyl(name + "_torso", 0.17 * s, 0.6 * s, (x, y, tz), r2=0.2 * s, rot=(18, 0, 0)))
    P.append(k.sphere(name + "_head", 0.11 * s, (x, y - 0.12 * s, tz + 0.7 * s), seg=12))
    P.append(k.cyl(name + "_crown", 0.08 * s, 0.14 * s, (x, y - 0.12 * s, tz + 0.78 * s), r2=0.03 * s))
    P.append(k.sphere(name + "_palms", 0.07 * s, (x, y - 0.32 * s, tz + 0.45 * s), seg=8, scale=(0.6, 1, 1.5)))
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_arm{sx}", 0.06 * s, (x + sx * 0.12 * s, y - 0.2 * s, tz + 0.42 * s), seg=8,
                          scale=(1, 2.4, 1)))
    o = k.join(P, name)
    k.set_mat(o, m)
    if face_deg:
        o.rotation_euler[2] = math.radians(face_deg)
    return o


def vishvarupa_reveal(k, portrait=False):
    """CON-0356 / REF-0393 shared scene: low-angle scale reveal; tiny golden chariot with Arjuna kneeling in joined palms
    before it, colossal neon-cyan/royal-blue multi-armed Vishvarupa rising behind in a violet-magenta nebula sky.
    Tags: chariot, arjuna, vishvarupa, vr_arms, halo, nebula, sky, ground"""
    import random
    rnd = random.Random(356)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    cam = (0.0, -16.0, 0.9) if not portrait else (0.0, -15.0, 0.9)
    # violet -> royal-blue sky with magenta/cyan nebula noise
    cz = 90 if not portrait else 200
    # panel's local Y is world up (flat_panel tracks Z to the camera, Y up): gradient from the horizon to 80 m up
    sky = gradient_emit("cosmic_sky", (0.6, 0.18, 0.5), (0.04, 0.04, 0.3), strength=1.0, axis="Y", lo=-cz, hi=80 - cz,
                        noise=8.0, noise_scale=0.02)
    sp = flat_panel(k, "sky_panel", 500, 300 if not portrait else 520, (0, 220, cz), cam, sky)
    k.tag(sp, "sky")
    k.world_sky(zenith=(0.05, 0.03, 0.2), horizon=(0.3, 0.08, 0.3), ground=(0.02, 0.01, 0.03), strength=0.4)
    neb = []
    for i, (c, p, s) in enumerate((((1.0, 0.15, 0.7), (-38, 150, 55), (40, 1, 22)), ((0.2, 0.9, 1.0), (40, 150, 75), (34, 1, 18)),
                                   ((0.9, 0.1, 0.8), (25, 150, 25), (30, 1, 14)), ((0.3, 0.6, 1.0), (-30, 150, 95), (36, 1, 16)))):
        g = k.glow_falloff(f"neb_m{i}", c, 1.2, 3.0)
        o = k.sphere(f"nebula{i}", 1.0, p, g, seg=20, scale=s)
        o.visible_shadow = False
        neb.append(o)
    for o in neb:
        k.tag(o, "nebula")
    k.tag(k.motes((0, 150, 70), (120, 2, 70), n=160, r=(0.15, 0.4), color=(1, 1, 1), strength=2.5, seed=4, name="stars"), "nebula")
    # dark violet battlefield plain
    gm = k.mat_noise("plain", (0.03, 0.015, 0.04), (0.08, 0.04, 0.08), scale=0.2, rough=0.9, bump=0.0, metal=0.0)
    k.tag(k.plane("plain", 600, 600, (0, 100, -0.01), gm), "ground")
    # colossal Vishvarupa (about 55 m tall), self-lit neon blue with cyan rim
    vm = rim_emit("vishva_m", base=(0.04, 0.1, 0.85), rim=(0.25, 1.0, 1.0), strength=1.4, rim_strength=2.8)
    h, parts = vishvarupa(k, (0, 75, -20 if not portrait else -32), 40.0 if not portrait else 56.0, vm, arms=3)
    for o in parts["arms"]:
        k.tag(o, "vr_arms")
    for o in parts["halo"]:
        k.tag(o, "halo")
    k.light("POINT", (-8, 20, 6), color=(0.3, 0.8, 1.0), energy=2e4, size=4)
    k.light("POINT", (0, 100, 40), color=(1.0, 0.2, 0.8), energy=8e5, size=10)
    # tiny golden chariot in the foreground, sunlit yellow, Arjuna kneeling with joined palms before it
    ch = k.kit("krk_arjuna_chariot", (2.2, 2.0, 0), 35, 1.0)
    k.tag(ch, "chariot")
    k.light("SPOT", (-4, -6, 9), color=(1.0, 0.85, 0.4), energy=6000, size=0.5, target=(2, 2, 1.2), spot=35, blend=0.3)
    armor = k.mat("cyan_armor", (0.1, 0.85, 0.95), 0.35, metal=0.3, emit=(0.15, 0.85, 1.0), emit_strength=1.2)
    ar = prim_figure(k, "arjuna", (-0.4, 3.0, 0), armor, h=1.8, kneel=False, face_deg=200)
    k.tag(ar, "arjuna")
    k.light("POINT", (-0.4, 1.2, 2.4), color=(1.0, 0.9, 0.6), energy=500, size=0.5)
    look = (0, 40, 15) if not portrait else (0, 40, 30)
    k.camera(cam, look, lens=22 if not portrait else 20)
    k.post(bloom=0.45, bloom_threshold=1.2, posterize=10, ink=0.8, vignette=0.3, saturation=1.2, contrast=10)
    return h


# ----------------------------------------------------------------------------------------------- wave 13 helpers
def rain_streaks(k, name, center, spread, n, m, length=(0.4, 0.9), width=0.012, tilt=8.0, seed=0, skip=None):
    """one mesh of thin upright quads (rain streaks) in the XZ plane (for a camera looking along +Y);
    skip=(x, y, z, r): leave a rain-free sphere (shockwave parting)"""
    import random
    import bmesh
    rnd = random.Random(seed)
    bm = bmesh.new()
    t = math.tan(math.radians(tilt))
    for i in range(n):
        x = center[0] + rnd.uniform(-spread[0], spread[0])
        y = center[1] + rnd.uniform(-spread[1], spread[1])
        z = center[2] + rnd.uniform(-spread[2], spread[2])
        if skip and (x - skip[0]) ** 2 + (y - skip[1]) ** 2 + (z - skip[2]) ** 2 < skip[3] ** 2:
            continue
        L = rnd.uniform(*length)
        w = width * (1 + 0.04 * max(0.0, y - center[1] + spread[1]))      # widen with distance so far drops still read
        dx = t * L
        vs = [bm.verts.new((x - w, y, z)), bm.verts.new((x + w, y, z)),
              bm.verts.new((x + w + dx, y, z + L)), bm.verts.new((x - w + dx, y, z + L))]
        bm.faces.new(vs)
    o = k.mesh_obj(name, bm, m)
    o.visible_shadow = False
    return o


def wet_mat(name, color=(0.02, 0.025, 0.025), rough=0.12, puddle=True, scale=0.15):
    """dark wet surface: glossy, with noise-driven puddle patches (rougher mud between)"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if puddle:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 4
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.45; mr.inputs["From Max"].default_value = 0.55
        mr.inputs["To Min"].default_value = 0.03; mr.inputs["To Max"].default_value = 0.5
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m


def rain_duel(k, portrait=False):
    """CON-0359 / REF-0396 shared scene: Kurukshetra in a storm; Karna (rig) and Arjuna (kit archer) square off in a
    corridor of wet mud between two silent motionless army rows; a radial white-cyan shockwave bursts between them and
    parts the rain. Cold teal-green overcast key, white backlight rims on wet armour.
    Tags: karna, arjuna, crowd, rain, shock, ground, sky"""
    import random
    rnd = random.Random(359)
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    k.world_sky(zenith=(0.05, 0.09, 0.085), horizon=(0.16, 0.24, 0.22), ground=(0.02, 0.03, 0.03), strength=1.0)
    k.sun(180, 14, color=(0.85, 1.0, 0.95), strength=3.0)
    gm = wet_mat("wet_mud", (0.025, 0.032, 0.03))
    k.tag(k.plane("mud", 300, 300, (0, 80, 0), gm), "ground")
    # silent army rows (2 ranks each side), facing the corridor, wet dark armour
    rx = 4.2 if portrait else 5.0
    arm_m = k.mat("wet_armor", (0.025, 0.03, 0.03), 0.15, metal=0.6)
    src = k.kit("krk_kaurava_soldier", (-rx, 3.0, 0), 90, 1.0, arm_m)
    roots = [src]
    for side in (-1, 1):
        for rank in range(2):
            x = side * (rx + rank * 1.4)
            y = 3.0 + rank * 0.7
            while y < 70:
                if not (side == -1 and rank == 0 and y == 3.0):
                    roots.append(k.instance(src, (x + rnd.uniform(-0.1, 0.1), y, 0), side * -90 + rnd.uniform(-4, 4),
                                            rnd.uniform(0.96, 1.04)))
                y += 1.4
    for r in roots:
        k.tag(r, "crowd")
    # duelists squaring off at y=9
    dy = 9.0
    h = k.hero("karna", (1.0, dy, 0), face=-90 + 25, pose_name="sword_draw", tag_name="karna")
    ar = k.kit("krk_pandava_archer", (-1.0, dy, 0), 90 - 25, 1.05)
    k.tag(ar, "arjuna")
    # rims: white backlight spots behind the pair
    k.light("SPOT", (0, dy + 9, 5), color=(0.9, 1.0, 1.0), energy=9000, size=0.4, target=(0, dy, 1.2), spot=30, blend=0.4)
    k.light("AREA", (0, dy - 6, 7), color=(0.6, 0.85, 0.8), energy=1500, size=6, target=(0, dy, 1.0))
    # radial shockwave between them: thin rings on the mud and one upright ring at chest height, rain parted around it
    sm = k.emission("shock_m", (0.75, 1.0, 0.95), 2.2)
    rings = [k.torus(f"shock_g{i}", r, 0.035, (0, dy, 0.06), sm, seg=96, minor=6) for i, r in enumerate((1.6, 2.6, 3.7))]
    rings.append(k.torus("shock_v", 0.9, 0.03, (0, dy, 1.3), sm, rot=(90, 0, 90), seg=64, minor=6))
    rings.append(k.torus("shock_v2", 1.5, 0.022, (0, dy, 1.3), sm, rot=(90, 0, 90), seg=64, minor=6))
    for o in rings:
        o.visible_shadow = False
        k.tag(o, "shock")
    sp = k.motes((0, dy, 0.6), (3.5, 3.5, 0.6), n=220, r=(0.015, 0.04), color=(0.85, 1.0, 1.0), strength=2.0, seed=5,
                 name="spray")
    k.tag(sp, "shock")
    # multi-tier rain: near heavy streaks, far finer sheets
    rm = k.emission("rain_m", (0.75, 0.9, 0.88), 1.1)
    k.tag(rain_streaks(k, "rain_near", (0, 7, 5), (6, 5, 5), 2600, rm, width=0.006, seed=1, skip=(0, dy, 1.3, 2.4)), "rain")
    k.tag(rain_streaks(k, "rain_far", (0, 30, 8), (14, 18, 8), 3000, rm, length=(0.8, 1.6), width=0.01, seed=2), "rain")
    # camera: eye-level street wide down the corridor
    if portrait:
        k.camera((0.0, -1.0, 1.45), (0, 20, 2.6), lens=34)
    else:
        k.camera((0.0, -2.0, 1.5), (0, 20, 1.8), lens=32)
    k.post(mist=(8, 70, (0.17, 0.25, 0.23), 0.75), bloom=0.25, bloom_threshold=1.2, vignette=0.35,
           tint=(0.6, 0.85, 0.78, 0.25), saturation=0.75, contrast=14, grain=0.03)
    return h


# ----------------------------------------------------------------------------------------------- wave 13 helpers
def flame_shape(k, name, base, h, w, m, sway=0.25, freq=2.2, phase=0.0, seg=40, lean=0.0, y=0.0):
    """flat cel flame tongue in the XZ plane (faces -Y), copy of _agent3.flame_shape: teardrop outline with a wavy
    licking sway toward the tip. base = (x, z) of the bottom centre; returns the mesh object"""
    import bmesh
    bm = bmesh.new()
    L, R = [], []
    for i in range(seg + 1):
        u = i / seg
        wid = w * math.sin(math.pi * min(1.0, u * 1.15 + 0.02)) ** 0.6 * (1 - u) ** 0.35 * 0.5
        cx = base[0] + (sway * math.sin(freq * math.pi * u + phase) + lean) * u ** 1.3 * h * 0.3
        z = base[1] + u * h
        L.append(bm.verts.new((cx - wid, y, z)))
        R.append(bm.verts.new((cx + wid, y, z)))
    for i in range(seg):
        bm.faces.new((L[i], R[i], R[i + 1], L[i + 1]))
    o = k.mesh_obj(name, bm, m)
    o.visible_shadow = False
    return o


def fire(k, name, base, h, w, mats, seed=0, n=5):
    """layered flat flame tongues (outer red, inner hot) around base (x, y, z), each layer a little nearer the camera
    (-Y); mats = (outer, mid, core); returns one joined object"""
    import random
    rnd = random.Random(seed)
    P = []
    for li, (m, sh, sw) in enumerate(zip(mats, (1.0, 0.75, 0.45), (1.0, 0.7, 0.4))):
        for i in range(n):
            dx = (i - (n - 1) / 2) / max(1, n - 1) * w * 0.7 + rnd.uniform(-0.05, 0.05) * w
            P.append(flame_shape(k, f"{name}_{li}_{i}", (base[0] + dx, base[2]), h * sh * rnd.uniform(0.6, 1.0),
                                 w * sw * rnd.uniform(0.35, 0.55), m, sway=rnd.uniform(0.15, 0.4), phase=rnd.uniform(0, 6.28),
                                 lean=rnd.uniform(-0.1, 0.1), y=base[1] - 0.02 * li - 0.002 * i))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


# ----------------------------------------------------------------------------------------------- wave 15 helpers
def bake_hero(h):
    """copy of _agent2.bake_hero: freeze a posed hero into static meshes (origin at the rig's feet)"""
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


def place_baked(meshes, loc, face=0.0, name="baked", scale=(1, 1, 1), m=None):
    """copy of _agent2.place_baked (scale may be a 3-tuple, e.g. (-1, 1, 1) mirrors); m = per-object material override"""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    for i, me in enumerate(meshes):
        o = bpy.data.objects.new(f"{name}_{i}", me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = root
        if m is not None:
            for sl in o.material_slots:
                sl.link = "OBJECT"
                sl.material = m
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(face))
    root.scale = scale if isinstance(scale, tuple) else (scale, scale, scale)
    return root


def gada(k, p0, p1, m, head_m=None, r=0.22, name="gada"):
    """simple gada: shaft from p0 (grip) to p1 with a fluted ball head at p1 (after _agent2.mace)"""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    hm = head_m or m
    P = [k.cyl(name + "_shaft", 0.035 * r / 0.22, L, (0, 0, 0), m, seg=10),
         k.sphere(name + "_head", r, (0, 0, L), hm, seg=20, scale=(1, 1, 1.25))]
    P += [k.torus(name + f"_rib{i}", r * 0.92, r * 0.11, (0, 0, L + (i - 1) * r * 0.45), hm, seg=24, minor=6) for i in range(3)]
    P.append(k.cyl(name + "_spike", r * 0.22, r * 0.8, (0, 0, L + r * 1.1), hm, seg=8, r2=0.0))
    o = k.join(P, name)
    o.location = p0
    o.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
    return o


def starburst(k, name, center, cam_loc, n, r0, r1, w, m, seed=0, jitter=0.35):
    """radial impact-frame burst: n tapered spikes radiating from center in the plane facing cam_loc (one joined mesh)"""
    import random
    rnd = random.Random(seed)
    c = Vector(center)
    d = (Vector(cam_loc) - c).normalized()
    right = d.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(d).normalized()
    P = []
    for i in range(n):
        a = 2 * math.pi * (i + rnd.uniform(-jitter, jitter)) / n
        L = r1 * rnd.uniform(0.45, 1.0)
        v = right * math.cos(a) + up * math.sin(a)
        P.append(k.ribbon(f"{name}_{i}", [c + v * r0, c + v * L], [w * rnd.uniform(0.6, 1.4), 0.002], m, up=d))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def toon_mat(name, color, size=0.65, smooth=0.03, flat=0.3, outline=(0.01, 0.0, 0.02), outline_w=0.18):
    """crisp cel look in Cycles: Toon BSDF (hard light/shadow step) + a little flat emission, black Fresnel outline rim"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    t = nt.nodes.new("ShaderNodeBsdfToon")
    t.inputs["Color"].default_value = (*color, 1); t.inputs["Size"].default_value = size; t.inputs["Smooth"].default_value = smooth
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*color, 1); e.inputs["Strength"].default_value = flat
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(t.outputs[0], add.inputs[0]); nt.links.new(e.outputs[0], add.inputs[1])
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 1.0 - outline_w
    nt.links.new(lw.outputs["Facing"], gt.inputs[0])
    ol = nt.nodes.new("ShaderNodeEmission"); ol.inputs["Color"].default_value = (*outline, 1); ol.inputs["Strength"].default_value = 1.0
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(gt.outputs[0], mx.inputs[0]); nt.links.new(add.outputs[0], mx.inputs[1]); nt.links.new(ol.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def wire_overlay(obj, m, thick=0.01, name=None):
    """copy obj with a Wireframe modifier (viewport wireframe overlay look)"""
    o = obj.copy(); o.data = obj.data.copy()
    o.name = name or obj.name + "_wire"
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.clear(); o.data.materials.append(m)
    md = o.modifiers.new("wire", "WIREFRAME"); md.thickness = thick; md.use_replace = True
    o.visible_shadow = False
    return o


def arc_sheet(k, name, center, r, a0, a1, h0, h1, m, n=24, z0=0.0, rise=0.0):
    """vertical curved sheet along a horizontal arc (motion-blur fan of a horizontal swing): height tapers h0 -> h1"""
    import bmesh
    c = Vector(center)
    bm = bmesh.new()
    lo, hi = [], []
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0 + (a1 - a0) * t)
        p = c + Vector((math.cos(a) * r, math.sin(a) * r, z0 + rise * t))
        hh = (h0 + (h1 - h0) * t) * 0.5
        lo.append(bm.verts.new(p - Vector((0, 0, hh)))); hi.append(bm.verts.new(p + Vector((0, 0, hh))))
    for i in range(n):
        bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i]))
    o = k.mesh_obj(name, bm, m)
    o.visible_shadow = False
    return o


# ------------------------------------------------------------------------------------------------- wave 16 helpers

def terrain(k, name, size, loc, m, res=120, hills=((0, 0, 0, 1),), noise=0.0, noise_scale=0.05, seed=0, floor=None):
    """dense grid terrain: z = sum of gaussian hills (x, y, height, radius) in LOCAL grid coords (before loc is added) + value noise; size = (sx, sy)
    floor = optional callable(x, y, z) -> z to carve valleys/terraces"""
    import bmesh
    import random as _r
    rnd = _r.Random(seed)
    ph = [(rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0.6, 1.4)) for _ in range(6)]
    sx, sy = size
    bm = bmesh.new()
    V = []
    for j in range(res + 1):
        row = []
        for i in range(res + 1):
            x = (i / res - 0.5) * sx
            y = (j / res - 0.5) * sy
            z = 0.0
            for hx, hy, hh, hr in hills:
                z += hh * math.exp(-((x - hx) ** 2 + (y - hy) ** 2) / (hr * hr))
            if noise:
                for n, (a, b, f) in enumerate(ph):
                    fr = noise_scale * f * (1.9 ** n)
                    z += noise / (1.8 ** n) * math.sin(x * fr + a) * math.cos(y * fr * 1.13 + b)
            if floor:
                z = floor(x, y, z)
            row.append(bm.verts.new((x + loc[0], y + loc[1], z + loc[2])))
        V.append(row)
    for j in range(res):
        for i in range(res):
            bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    return k.mesh_obj(name, bm, m, smooth=True)


def gobo_mat(name, scale=0.02, cut=0.5):
    """cloud-shadow gobo: opaque black where noise > cut, fully transparent elsewhere (hide it from the camera)"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = cut - 0.03; ramp.color_ramp.elements[1].position = cut + 0.03
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0, 0, 0, 1)
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ramp.outputs["Color"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(df.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def mist_card_mat(name, color=(0.8, 0.85, 0.9), alpha=0.35, strength=0.6, scale=0.08, axis_fade="Z"):
    """soft see-through mist sheet: emission * noise alpha, fading out toward the plane edges (object coords +-1)"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale * 40; nz.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    # edge fade: 4*u*(1-u) * 4*v*(1-v)
    def bell(sock):
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "SUBTRACT"; a.inputs[0].default_value = 1.0
        nt.links.new(sock, a.inputs[1])
        b = nt.nodes.new("ShaderNodeMath"); b.operation = "MULTIPLY"
        nt.links.new(sock, b.inputs[0]); nt.links.new(a.outputs[0], b.inputs[1])
        return b
    bx, by = bell(sep.outputs["X"]), bell(sep.outputs["Y"])
    f = nt.nodes.new("ShaderNodeMath"); f.operation = "MULTIPLY"; nt.links.new(bx.outputs[0], f.inputs[0]); nt.links.new(by.outputs[0], f.inputs[1])
    f2 = nt.nodes.new("ShaderNodeMath"); f2.operation = "MULTIPLY"; f2.inputs[1].default_value = 16 * alpha
    nt.links.new(f.outputs[0], f2.inputs[0])
    f3 = nt.nodes.new("ShaderNodeMath"); f3.operation = "MULTIPLY"; nt.links.new(f2.outputs[0], f3.inputs[0]); nt.links.new(nz.outputs["Fac"], f3.inputs[1])
    f4 = nt.nodes.new("ShaderNodeMath"); f4.operation = "MINIMUM"; f4.inputs[1].default_value = 1.0; nt.links.new(f3.outputs[0], f4.inputs[0])
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*color, 1); e.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(f4.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    pass
    return m


def hut(k, name, loc, w, d, h, wall_m, roof_m, face=0.0):
    """small hermitage hut: box walls + pitched (prism) thatch/tile roof; returns one joined object"""
    import bmesh
    P = [k.box(name + "_w", (w, d, h), (0, 0, h / 2), wall_m)]
    bm = bmesh.new()
    o = 0.15 * w
    v = [bm.verts.new(p) for p in ((-w / 2 - o, -d / 2 - o, h), (w / 2 + o, -d / 2 - o, h), (w / 2 + o, d / 2 + o, h), (-w / 2 - o, d / 2 + o, h),
                                     (-w / 2 - o, 0, h + 0.55 * w), (w / 2 + o, 0, h + 0.55 * w))]
    for f in ((0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)):
        bm.faces.new([v[i] for i in f])
    P.append(k.mesh_obj(name + "_r", bm, roof_m))
    g = k.join(P, name)
    g.location = loc
    g.rotation_euler = (0, 0, math.radians(face))
    return g


# ------------------------------------------------------------------------------------- wave 18 helpers (REF-0272..0278)
def flat_lines(k, name, segs, z, w, m, jitter=0.0, seed=0):
    """one mesh of flat thin quads lying at height z (string-art threads seen from above); segs = [((x0, y0), (x1, y1))]"""
    import bmesh
    import random
    rnd = random.Random(seed)
    bm = bmesh.new()
    for (x0, y0), (x1, y1) in segs:
        a, b = Vector((x0, y0, 0)), Vector((x1, y1, 0))
        d = b - a
        if d.length < 1e-6:
            continue
        s = Vector((-d.y, d.x, 0)).normalized() * w * 0.5
        zz = z + rnd.uniform(0, jitter)
        vs = [bm.verts.new((p.x, p.y, zz)) for p in (a - s, a + s, b + s, b - s)]
        bm.faces.new(vs)
    return k.mesh_obj(name, bm, m)


def pins(k, name, pts, h, r, head_r, m, z=0.0):
    """one mesh of upright nails (shaft + flat head) at 2D points pts on a surface at height z"""
    import bmesh
    from mathutils import Matrix
    bm = bmesh.new()
    for (x, y) in pts:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r, depth=h,
                              matrix=Matrix.Translation((x, y, z + h / 2)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=head_r, radius2=head_r, depth=h * 0.08,
                              matrix=Matrix.Translation((x, y, z + h)))
    return k.mesh_obj(name, bm, m)


def poly_points(poly, step):
    """evenly spaced points along a closed 2D polygon (list of (x, y)), about `step` apart"""
    out = []
    n = len(poly)
    for i in range(n):
        a, b = Vector((*poly[i], 0)), Vector((*poly[(i + 1) % n], 0))
        m = max(1, int((b - a).length / step))
        for j in range(m):
            p = a.lerp(b, j / m)
            out.append((p.x, p.y))
    return out


def chords(pts, n, seed=0, min_skip=3):
    """n string-art chords between random pairs of boundary points (skipping near neighbours)"""
    import random
    rnd = random.Random(seed)
    L = len(pts)
    out = []
    for _ in range(n):
        i = rnd.randrange(L)
        j = (i + rnd.randint(min_skip, max(min_skip, L - min_skip))) % L
        out.append((pts[i], pts[j]))
    return out


def city_blocks_z(k, center, extent, **kw):
    """k.city_blocks takes a 2-tuple centre and builds at z=0; this accepts (x, y, z) and drops the joined mesh to z
    (k.join leaves the origin at world 0, so a pure translation is safe)"""
    o = k.city_blocks(tuple(center[:2]), extent, **kw)
    if len(center) > 2:
        o.location.z += center[2]
    return o


# ---------------------------------------------------------------- redo wave (agent 5, 14 Dec)
def aged_bronze_mat(name, bronze=(0.32, 0.17, 0.065), verd=(0.10, 0.36, 0.29), ao_dist=0.06, hammer=40.0,
                    rough=0.36, verd_amount=0.55, noise_scale=7.0):
    """Dark hammered bronze (metal) with teal verdigris settled in crevices: AO mask x noise mixes a matte patina BSDF."""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    L = nt.links.new
    out = N("ShaderNodeOutputMaterial")
    tc = N("ShaderNodeTexCoord")
    # hammer dents
    vor = N("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = hammer
    L(tc.outputs["Object"], vor.inputs["Vector"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.02
    L(vor.outputs["Distance"], bp.inputs["Height"])
    # scratches: stretched noise
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (60.0, 2.0, 2.0)
    L(tc.outputs["Object"], mp.inputs["Vector"])
    sn = N("ShaderNodeTexNoise"); sn.inputs["Scale"].default_value = 3.0; sn.inputs["Detail"].default_value = 4.0
    L(mp.outputs["Vector"], sn.inputs["Vector"])
    sr = N("ShaderNodeMapRange"); sr.inputs["From Min"].default_value = 0.55; sr.inputs["From Max"].default_value = 0.7
    sr.inputs["To Min"].default_value = rough; sr.inputs["To Max"].default_value = rough * 0.4
    L(sn.outputs["Fac"], sr.inputs["Value"])
    # base bronze with tonal variation
    vn = N("ShaderNodeTexNoise"); vn.inputs["Scale"].default_value = noise_scale; vn.inputs["Detail"].default_value = 8.0
    L(tc.outputs["Object"], vn.inputs["Vector"])
    cr = N("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (bronze[0] * 0.55, bronze[1] * 0.5, bronze[2] * 0.5, 1)
    cr.color_ramp.elements[1].color = (min(1, bronze[0] * 1.5), min(1, bronze[1] * 1.45), min(1, bronze[2] * 1.3), 1)
    L(vn.outputs["Fac"], cr.inputs["Fac"])
    b1 = N("ShaderNodeBsdfPrincipled")
    b1.inputs["Metallic"].default_value = 1.0
    L(cr.outputs["Color"], b1.inputs["Base Color"])
    L(sr.outputs["Result"], b1.inputs["Roughness"])
    L(bp.outputs["Normal"], b1.inputs["Normal"])
    # verdigris crust
    b2 = N("ShaderNodeBsdfPrincipled")
    vr = N("ShaderNodeValToRGB")
    vr.color_ramp.elements[0].color = (verd[0] * 0.6, verd[1] * 0.6, verd[2] * 0.6, 1)
    vr.color_ramp.elements[1].color = (min(1, verd[0] * 1.6), min(1, verd[1] * 1.35), min(1, verd[2] * 1.35), 1)
    L(vor.outputs["Distance"], vr.inputs["Fac"])
    L(vr.outputs["Color"], b2.inputs["Base Color"])
    b2.inputs["Roughness"].default_value = 0.9
    b2.inputs["Specular IOR Level"].default_value = 0.2
    # mask = (1 - AO) boosted, plus noise patches
    ao = N("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = ao_dist; ao.samples = 8
    am = N("ShaderNodeMapRange"); am.inputs["From Min"].default_value = 0.92; am.inputs["From Max"].default_value = 0.55
    L(ao.outputs["AO"], am.inputs["Value"])
    pn = N("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = noise_scale * 1.7; pn.inputs["Detail"].default_value = 10.0
    L(tc.outputs["Object"], pn.inputs["Vector"])
    pm = N("ShaderNodeMapRange")
    pm.inputs["From Min"].default_value = 1.0 - verd_amount * 0.55; pm.inputs["From Max"].default_value = 1.0 - verd_amount * 0.3
    L(pn.outputs["Fac"], pm.inputs["Value"])
    mx = N("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.use_clamp = True
    L(am.outputs["Result"], mx.inputs[0]); L(pm.outputs["Result"], mx.inputs[1])
    ms = N("ShaderNodeMixShader")
    L(mx.outputs[0], ms.inputs[0]); L(b1.outputs[0], ms.inputs[1]); L(b2.outputs[0], ms.inputs[2])
    L(ms.outputs[0], out.inputs["Surface"])
    return m


def cyc_backdrop(k, name, width, depth, height, radius, m, y0=0.0, z0=0.0, seg=16):
    """Studio cyclorama: floor from y0-depth to y0, curving up (radius) into a back wall of height. Faces -Y."""
    import bmesh
    bm = bmesh.new()
    prof = [(y0 - depth, z0), (y0 - radius, z0)]
    for i in range(1, seg + 1):
        a = math.pi / 2 * i / seg
        prof.append((y0 - radius + radius * math.sin(a), z0 + radius - radius * math.cos(a)))
    prof.append((y0, z0 + height))
    rows = []
    for x in (-width / 2, width / 2):
        rows.append([bm.verts.new((x, y, z)) for y, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k.mesh_obj(name, bm, m, smooth=True)


def spiral_horn(k, name, base, side, m, length=0.5, r0=0.07, turns=0.9, n=18, lift=0.35):
    """Curled ram/buffalo horn: tube that sweeps outward (side=+-1), curls back and down, tapering."""
    import _agent1 as a1
    from mathutils import Vector
    pts, rad = [], []
    for i in range(n):
        t = i / (n - 1)
        a = t * turns * 2 * math.pi
        rr = length * (0.25 + 0.55 * t)
        pts.append(Vector((base[0] + side * (length * 0.9 * t + 0.1 * math.sin(a) * t),
                           base[1] + rr * 0.6 * (1 - math.cos(a)) * 0.6,
                           base[2] + lift * math.sin(a) * (1 - 0.4 * t) + 0.08 * t)))
        rad.append(r0 * (1 - 0.88 * t) + 0.004)
    return a1._tube(k, pts, rad, m, Vector((0, 1, 0)), name, seg=14)


def elephant_skin_mat(name, base=(0.15, 0.135, 0.125), crack=(0.035, 0.03, 0.03), dust=(0.42, 0.37, 0.31),
                      scale=6.0, wrinkle=14.0, bump=0.9, dust_amount=0.45):
    """Elephant hide: voronoi crack network (distance to edge) + horizontal fold wrinkles, dusty ridges, dark creases."""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    L = nt.links.new
    out = N("ShaderNodeOutputMaterial")
    b = N("ShaderNodeBsdfPrincipled")
    b.inputs["Specular IOR Level"].default_value = 0.15
    tc = N("ShaderNodeTexCoord")
    vor = N("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = scale
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 6.0
    L(tc.outputs["Object"], nz.inputs["Vector"])
    # warp voronoi with noise
    warp = N("ShaderNodeVectorMath"); warp.operation = "ADD"
    sc = N("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs["Scale"].default_value = 0.12
    L(nz.outputs["Color"], sc.inputs[0])
    L(tc.outputs["Object"], warp.inputs[0]); L(sc.outputs[0], warp.inputs[1])
    L(warp.outputs[0], vor.inputs["Vector"])
    cr = N("ShaderNodeMapRange"); cr.inputs["From Min"].default_value = 0.0; cr.inputs["From Max"].default_value = 0.08
    L(vor.outputs["Distance"], cr.inputs["Value"])  # 0 in cracks, 1 on plates
    # fold wrinkles: wave bands along Z
    wv = N("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = wrinkle; wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 3.0
    L(warp.outputs[0], wv.inputs["Vector"])
    wr = N("ShaderNodeMapRange"); wr.inputs["From Min"].default_value = 0.0; wr.inputs["From Max"].default_value = 0.35
    wr.inputs["To Min"].default_value = 0.78
    L(wv.outputs["Fac"], wr.inputs["Value"])
    h = N("ShaderNodeMath"); h.operation = "MULTIPLY"
    L(cr.outputs["Result"], h.inputs[0]); L(wr.outputs["Result"], h.inputs[1])
    # fine pores
    pv = N("ShaderNodeTexNoise"); pv.inputs["Scale"].default_value = 160.0; pv.inputs["Detail"].default_value = 2.0
    L(tc.outputs["Object"], pv.inputs["Vector"])
    h2 = N("ShaderNodeMath"); h2.operation = "MULTIPLY_ADD"; h2.inputs[1].default_value = 0.15
    L(pv.outputs["Fac"], h2.inputs[0]); L(h.outputs[0], h2.inputs[2])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.03
    L(h2.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    # colour: crack dark -> base, dusty ridge tops
    def rgba_mix():
        n = N("ShaderNodeMix"); n.data_type = "RGBA"
        ins = [i for i in n.inputs if i.type == "RGBA"]
        out_ = [o for o in n.outputs if o.type == "RGBA"][0]
        return n, ins[0], ins[1], out_
    c1, c1a, c1b, c1o = rgba_mix()
    c1a.default_value = (*crack, 1); c1b.default_value = (*base, 1)
    L(h.outputs[0], c1.inputs["Factor"])
    dm = N("ShaderNodeMapRange"); dm.inputs["From Min"].default_value = 0.55; dm.inputs["From Max"].default_value = 1.0
    dm.inputs["To Max"].default_value = dust_amount
    dn = N("ShaderNodeTexNoise"); dn.inputs["Scale"].default_value = 1.5; dn.inputs["Detail"].default_value = 4.0
    L(tc.outputs["Object"], dn.inputs["Vector"])
    dmul = N("ShaderNodeMath"); dmul.operation = "MULTIPLY"
    L(h.outputs[0], dm.inputs["Value"]); L(dm.outputs["Result"], dmul.inputs[0]); L(dn.outputs["Fac"], dmul.inputs[1])
    dmul2 = N("ShaderNodeMath"); dmul2.operation = "MULTIPLY"; dmul2.inputs[1].default_value = 2.0; dmul2.use_clamp = True
    L(dmul.outputs[0], dmul2.inputs[0])
    c2, c2a, c2b, c2o = rgba_mix()
    c2b.default_value = (*dust, 1)
    L(c1o, c2a); L(dmul2.outputs[0], c2.inputs["Factor"])
    L(c2o, b.inputs["Base Color"])
    rr = N("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.95; rr.inputs["To Max"].default_value = 0.7
    L(h.outputs[0], rr.inputs["Value"]); L(rr.outputs["Result"], b.inputs["Roughness"])
    L(b.outputs[0], out.inputs["Surface"])
    return m


def twisted_rope(k, name, pts, r, m, strands=3, twist=0.05, seg_per_m=60):
    """Hemp rope: `strands` helical tubes around a polyline (pts list of Vectors), pitch `twist` m per strand turn."""
    import _agent1 as a1
    from mathutils import Vector
    # resample polyline
    dense = []
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        n = max(2, int((b - a).length * seg_per_m))
        for j in range(n):
            dense.append(a.lerp(b, j / n))
    dense.append(Vector(pts[-1]))
    objs = []
    s_acc = [0.0]
    for i in range(1, len(dense)):
        s_acc.append(s_acc[-1] + (dense[i] - dense[i - 1]).length)
    up = Vector((0.0, 0.0, 1.0))
    for st in range(strands):
        path = []
        for i, p in enumerate(dense):
            t = (dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]).normalized()
            u0 = up if abs(t.dot(up)) < 0.9 else Vector((1, 0, 0))
            side = t.cross(u0).normalized()
            u = side.cross(t).normalized()
            a = 2 * math.pi * (s_acc[i] / twist + st / strands)
            path.append(p + (u * math.cos(a) + side * math.sin(a)) * r * 0.55)
        objs.append(a1._tube(k, path, [r * 0.55] * len(path), m, Vector((0.3, 0.2, 1)).normalized(), f"{name}_s{st}", seg=8))
    return k.join(objs, name)


def ashlar_mat(name, c1=(0.48, 0.32, 0.18), c2=(0.62, 0.45, 0.28), mortar=(0.22, 0.15, 0.09), u="Y", v="Z",
               brick=(0.9, 0.45), scale=1.0, rough=0.88, bump=0.6, grime=0.5):
    """Sandstone ashlar coursing via Brick texture on world axes u (along course) and v (up); noise grime streaks."""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N = nt.nodes.new
    L = nt.links.new
    tc = N("ShaderNodeTexCoord")
    sep = N("ShaderNodeSeparateXYZ")
    L(tc.outputs["Object"], sep.inputs[0])
    comb = N("ShaderNodeCombineXYZ")
    L(sep.outputs[u], comb.inputs["X"]); L(sep.outputs[v], comb.inputs["Y"])
    br = N("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale
    br.inputs["Brick Width"].default_value = brick[0]
    br.inputs["Row Height"].default_value = brick[1]
    br.inputs["Mortar Size"].default_value = 0.025
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*mortar, 1)
    L(comb.outputs[0], br.inputs["Vector"])
    # vertical grime streaks
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 0.08, 1.0)
    L(comb.outputs[0], mp.inputs["Vector"])
    gn = N("ShaderNodeTexNoise"); gn.inputs["Scale"].default_value = 1.2; gn.inputs["Detail"].default_value = 8.0
    L(mp.outputs["Vector"], gn.inputs["Vector"])
    gm = N("ShaderNodeMapRange"); gm.inputs["From Min"].default_value = 0.45; gm.inputs["From Max"].default_value = 0.75
    gm.inputs["To Min"].default_value = 1.0; gm.inputs["To Max"].default_value = 1.0 - grime
    L(gn.outputs["Fac"], gm.inputs["Value"])
    mul = N("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
    mul_in = [i for i in mul.inputs if i.type == "RGBA"]
    mul_out = [o for o in mul.outputs if o.type == "RGBA"][0]
    L(br.outputs["Color"], mul_in[0])
    cmb = N("ShaderNodeCombineColor")
    L(gm.outputs["Result"], cmb.inputs[0]); L(gm.outputs["Result"], cmb.inputs[1]); L(gm.outputs["Result"], cmb.inputs[2])
    L(cmb.outputs[0], mul_in[1])
    L(mul_out, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.3
    fn = N("ShaderNodeTexNoise"); fn.inputs["Scale"].default_value = 14.0; fn.inputs["Detail"].default_value = 6.0
    L(tc.outputs["Object"], fn.inputs["Vector"])
    hm = N("ShaderNodeMath"); hm.operation = "MULTIPLY_ADD"; hm.inputs[1].default_value = 0.3
    L(fn.outputs["Fac"], hm.inputs[0]); L(br.outputs["Fac"], hm.inputs[2])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.05
    L(hm.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def surface_hit(origin, direction, skip_prefix=("WGT",), max_hops=6):
    """scene ray cast on evaluated geometry (deformed rigs too), skipping widget meshes; returns (loc, normal) or None"""
    import bpy
    from mathutils import Vector
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    o = Vector(origin); d = Vector(direction).normalized()
    for _ in range(max_hops):
        hit, loc, nor, _i, obj, _m = bpy.context.scene.ray_cast(dg, o, d)
        if not hit:
            return None
        if obj is not None and (obj.name.startswith(skip_prefix) or obj.hide_render):
            o = loc + d * 1e-4
            continue
        return loc, nor
    return None


# ----------------------------------------------------------------------------------------------- redo helpers (14 Dec)
def monolith(k, name, loc, h, w, m, seed=0, sides=7, taper=0.55, lean=(0.0, 0.0), rings=5, jitter=0.22, disp=0.08):
    """faceted, tapered rock pillar (eroded monolith / blockout outcrop), base at loc, scale baked into the mesh"""
    import random
    import bmesh
    rnd = random.Random(seed)
    bm = bmesh.new()
    loops = []
    for r in range(rings):
        t = r / (rings - 1)
        rad = w * (1.0 - (1.0 - taper) * t)
        z = h * t
        ring = []
        for s in range(sides):
            a = 2 * math.pi * s / sides + rnd.uniform(-0.15, 0.15)
            rr = rad * rnd.uniform(1.0 - jitter, 1.0 + jitter)
            ring.append(bm.verts.new((rr * math.cos(a) + lean[0] * t * h, rr * math.sin(a) * 0.8 + lean[1] * t * h,
                                      z + rnd.uniform(-0.04, 0.04) * h * (0 < r < rings - 1))))
        loops.append(ring)
    for r in range(rings - 1):
        for s in range(sides):
            bm.faces.new((loops[r][s], loops[r][(s + 1) % sides], loops[r + 1][(s + 1) % sides], loops[r + 1][s]))
    bm.faces.new(loops[-1])
    bm.faces.new(list(reversed(loops[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = k.mesh_obj(name, bm, m, smooth=False)
    o.location = loc
    if disp:
        k.displace(o, w * disp, w * 0.5, seed)
    return o


def whirlpool(k, name, center, R, depth, m, rings=40, segs=96, twist=2.5, ripple=0.06, seed=0):
    """ocean funnel mesh: polar grid sinking toward the centre (z = -depth * (1 - r/R)^2.2), with spiral ripples"""
    import random
    import bmesh
    rnd = random.Random(seed)
    bm = bmesh.new()
    grid = []
    for i in range(rings + 1):
        t = i / rings                       # 0 = rim, 1 = centre
        r = R * (1 - t) + 0.25 * t
        row = []
        for j in range(segs):
            a = 2 * math.pi * j / segs + twist * t * t
            z = -depth * t ** 2.2 + ripple * R * 0.1 * math.sin(7 * a - 18 * t) * (1 - t)
            row.append(bm.verts.new((center[0] + r * math.cos(a), center[1] + r * math.sin(a), center[2] + z)))
        grid.append(row)
    for i in range(rings):
        for j in range(segs):
            bm.faces.new((grid[i][j], grid[i][(j + 1) % segs], grid[i + 1][(j + 1) % segs], grid[i + 1][j]))
    bm.faces.new(list(reversed(grid[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.normal_update()
    o = k.mesh_obj(name, bm, m, smooth=True)
    return o


def spiral_pts(center, R, depth, turns=1.6, n=40, phase=0.0, r_in=0.6, lift=0.05, twist=2.5):
    """points on the whirlpool surface following an inward spiral (for foam ribbons)"""
    pts = []
    for i in range(n):
        t = (i / (n - 1)) * (1 - r_in / R)
        r = R * (1 - t) + 0.25 * t
        a = phase + 2 * math.pi * turns * (i / (n - 1)) + twist * t * t
        z = -depth * t ** 2.2 + lift
        pts.append((center[0] + r * math.cos(a), center[1] + r * math.sin(a), center[2] + z))
    return pts
