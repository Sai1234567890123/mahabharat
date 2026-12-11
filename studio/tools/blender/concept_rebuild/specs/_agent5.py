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
