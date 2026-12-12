"""CON-0274 Sanjaya's narration interlude as a Tholu Bommalata shadow-puppet stage: a wide flat frontal view of a gilded,
vermilion-draped puppet-theatre proscenium whose screen glows crimson-orange at the edges to saffron at the centre. Opaque
black puppets of Arjuna drawing Gandiva on a chariot with Krishna at the reins, a horse before them, all held up on thin
visible control sticks, with cut-out silhouette flames along the foot of the screen. Anime cel look."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Shadow-Puppet Gita on the Bommalata Stage"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Opaque black shadow puppets (Arjuna, Krishna, chariot, horse) on the screen", src="description / lighting",
         tags=["puppets"], min=0.04, where="center"),
    dict(item="Visible puppet control sticks", src="camera", tags=["sticks"], min=0.003),
    dict(item="Intense backlit shadow screen", src="lighting", tags=["screen"], min=0.25),
    dict(item="Gilded gold filigree proscenium frame", src="description / palette", tags=["frame"], min=0.06),
    dict(item="Fiery vermilion stage drapes", src="palette", tags=["curtains"], min=0.03),
    dict(item="2D silhouette flame layers at the screen foot", src="vfx", tags=["flames"], min=0.01),
    dict(item="Flat near-orthographic frontal staging", src="camera", cam=dict(lens_min=70)),
    dict(item="Crimson-orange to golden saffron backlight behind stark black puppets; gilded gold, vermilion, saffron-amber",
         src="lighting / palette", visual=True),
]
VISUAL = {7: "pass: screen glows saffron at the centre to crimson-orange at the edges behind stark black puppets, gilded filigree proscenium, vermilion drapes and pelmet; weaker points: Arjuna reads as a standing figure (the bow draw is lost edge-on), the puppets lack the punched filigree of real Tholu Bommalata leather, and sticks are thin"}


def screen_mat(name, centre=(1.0, 0.62, 0.12), edge=(0.75, 0.08, 0.02), strength=2.2):
    """emissive screen: saffron centre fading radially to crimson-orange edges (Generated coords)"""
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
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.05
    ramp.color_ramp.elements[0].color = (*centre, 1)
    ramp.color_ramp.elements[1].position = 1.1
    ramp.color_ramp.elements[1].color = (*edge, 1)
    nt.links.new(ln.outputs["Value"], ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(274)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.005, 0.004), horizon=(0.02, 0.01, 0.006), ground=(0.01, 0.005, 0.004), strength=0.3)
    black = k.emission("puppet_black", (0.0, 0.0, 0.0), 0.0)
    W, H, Z0 = 12.0, 6.0, 1.6          # screen size, bottom edge height
    # the glowing shadow screen (plane facing -Y at y=0)
    k.tag(k.plane("screen", W, H, (0, 0.05, Z0 + H / 2), screen_mat("screen_m"), rot=(90, 0, 0)), "screen")
    # puppets just in front of the screen
    h = k.hero("arjuna", (1.2, -0.15, Z0 + 1.15), face=-90, pose_name="bow_full_draw", scale=1.4, silhouette=black,
               tag_name="puppets")
    car = [k.box("car", (2.6, 0.1, 0.9), (1.2, -0.12, Z0 + 0.85), black),
           k.box("car_rail", (2.8, 0.1, 0.12), (1.2, -0.12, Z0 + 1.35), black),
           k.box("pole", (3.6, 0.08, 0.1), (-1.6, -0.12, Z0 + 0.7), black),
           k.cyl("flagpole", 0.04, 3.6, (2.4, -0.12, Z0 + 1.3), black, seg=6),
           k.box("flag", (0.9, 0.06, 0.55), (2.85, -0.12, Z0 + 4.55), black)]
    car.append(k.wheel((1.2, -0.13, Z0 + 0.6), r=0.62, spokes=12, m=black, rim_m=black, face=90, name="cwheel"))
    for o in car:
        k.tag(o, "puppets")
    # Krishna the charioteer: primitive puppet with crown and peacock feather, at the front of the car
    kr = a4.sage(k, (-0.3, -0.12, Z0 + 1.25), face=90, seated=False, skin=black, cloth=black, beard=False, look_up=0,
                 palms=True, scale=1.3, name="krishna")
    kr.rotation_euler = (0, 0, math.radians(-90))
    k.tag(kr, "puppets")
    k.tag(k.cyl("crown", 0.12, 0.35, (-0.3, -0.12, Z0 + 3.35), black, seg=8, r2=0.03), "puppets")
    k.tag(k.ribbon("feather", [(-0.25, -0.12, Z0 + 3.5), (-0.1, -0.12, Z0 + 3.85), (0.05, -0.12, Z0 + 3.9)], [0.04, 0.1, 0.02], black,
                   up=(0, 1, 0)), "puppets")
    k.tag(k.ribbon("reins", [(-0.6, -0.12, Z0 + 2.0), (-2.2, -0.12, Z0 + 1.9), (-3.4, -0.12, Z0 + 2.1)], [0.03, 0.03, 0.03], black,
                   up=(0, 1, 0)), "puppets")
    # horse puppet leaping ahead (kit horse in profile, re-skinned black)
    k.tag(k.kit("krk_horse_white", (-3.6, -0.3, Z0 + 0.05), face=-90, scale=1.25, m=black), "puppets")
    # control sticks running from the puppets down past the screen foot
    stick = k.mat("stick", (0.03, 0.02, 0.01), 0.8)
    for i, (x, z, dx) in enumerate(((1.0, Z0 + 2.4, -0.4), (2.0, Z0 + 2.2, 0.6), (-0.3, Z0 + 2.2, -0.2), (-0.5, Z0 + 1.8, 0.3),
                                    (-3.9, Z0 + 1.6, -0.5), (-2.6, Z0 + 1.2, 0.4))):
        k.tag(k.ribbon(f"stick{i}", [(x, -0.2, z), (x + dx, -0.2, 0.0)], [0.07, 0.07], stick, up=(0, 1, 0)), "sticks")
    # silhouette flame cut-outs along the screen foot
    F = []
    for i in range(22):
        x = -W / 2 + 0.3 + i * (W - 0.6) / 21
        hh = rnd.uniform(0.4, 1.1)
        F.append(k.ribbon(f"flame{i}", [(x, -0.1, Z0), (x + rnd.uniform(-0.15, 0.15), -0.1, Z0 + hh * 0.6),
                                        (x + rnd.uniform(-0.25, 0.25), -0.1, Z0 + hh)], [0.32, 0.18, 0.01], black, up=(0, 1, 0)))
    k.tag(k.join(F, "flames"), "flames")
    # gilded proscenium with filigree bands
    gold = k.mat("gilt", (0.85, 0.55, 0.15), rough=0.3, metal=1.0)
    fr = [k.box("fr_top", (W + 2.4, 0.4, 1.0), (0, -0.4, Z0 + H + 0.5), gold),
          k.box("fr_bot", (W + 2.4, 0.4, 0.6), (0, -0.4, Z0 - 0.3), gold),
          k.box("fr_l", (1.0, 0.4, H + 1.6), (-W / 2 - 0.7, -0.4, Z0 + H / 2), gold),
          k.box("fr_r", (1.0, 0.4, H + 1.6), (W / 2 + 0.7, -0.4, Z0 + H / 2), gold)]
    fr.append(a4.scroll_band(k, -W / 2 - 1.2, W / 2 + 1.2, -0.65, Z0 + H + 0.25, 1.4, gold, name="fil_top"))
    fr.append(a4.hamsa_frieze(k, -W / 2 - 1.2, W / 2 + 1.2, -0.65, Z0 - 0.55, 1.0, gold, name="fil_bot"))
    fr.append(k.arch((-W / 2, -0.55, Z0 + H), (W / 2, -0.55, Z0 + H), 0.9, 0.25, gold, name="fr_arch", pointed=0.3))
    for s in (-1, 1):
        for j in range(5):
            fr.append(k.torus(f"rosette{s}{j}", 0.3, 0.06, (s * (W / 2 + 0.7), -0.65, Z0 + 0.6 + j * 1.3), gold, rot=(90, 0, 0),
                              seg=24, minor=6))
    for o in fr:
        k.tag(o, "frame")
    # vermilion drapes swagged at the sides and a pelmet across the top
    red = k.mat("vermilion", (0.75, 0.06, 0.02), rough=0.7)
    for s in (-1, 1):
        x0 = s * (W / 2 + 1.25)
        k.tag(a4.drape(k, min(x0, x0 + s * 1.6), max(x0, x0 + s * 1.6), Z0 + H + 1.0, H + 2.4, -0.7, red, folds=5, depth=0.15,
                       name=f"drape{s}"), "curtains")
    k.tag(a4.drape(k, -W / 2 - 1.2, W / 2 + 1.2, Z0 + H + 2.1, 0.9, -0.75, red, folds=14, depth=0.1, name="pelmet", sag=0.25),
          "curtains")
    # stage floor and a warm front glow from the footlights
    k.box("stage", (W + 8, 4, 0.4), (0, -2.0, Z0 - 0.8), k.mat("stage_wood", (0.08, 0.035, 0.02), 0.7))
    k.light("POINT", (0, -6, Z0 + 1.5), color=(1.0, 0.55, 0.25), energy=1500, size=2.0)
    k.light("POINT", (0, -6, Z0 + H + 3), color=(1.0, 0.7, 0.35), energy=1200, size=2.0)
    k.camera((0, -46, Z0 + H / 2 + 0.3), (0, 0, Z0 + H / 2 + 0.3), lens=85)
    k.post(bloom=0.3, bloom_threshold=1.2, posterize=10, ink=0.8, vignette=0.3, contrast=8, saturation=1.1)
