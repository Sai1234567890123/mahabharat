"""REF-0341 (reel, start/middle beats): 2D shadow-puppet flashback cutscene. Flat frontal stage: a glowing
vermilion-to-magenta backlit screen, Bhima as a black articulated puppet (rods to his hands) swinging his gada at a
horned fiery demon puppet (Hidimba), cel flame tongues licking behind the demon, black flame silhouettes along the
foot of the screen, and a teal-and-gold carved border. Mahabharata backstory myth told the shadow-puppet way.
Bhima is our hero rig as a flat black silhouette; the demon is built from primitives (no demon rig). 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Shadow Puppet Flashback: Bhima and Hidimba"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bhima puppet silhouette swinging his gada", src="start_beats / mahabharata_application",
         tags=["bhima"], min=0.025),
    dict(item="Horned fiery demon puppet silhouette", src="start_beats", tags=["demon"], min=0.03),
    dict(item="Glowing backlit puppet screen (vermilion to magenta)", src="lighting", tags=["screen"], min=0.35),
    dict(item="2D silhouette flame layers", src="vfx_elements", tags=["flames"], min=0.03),
    dict(item="Teal-and-gold carved border (Indic ornament)", src="art_style / mahabharata_application",
         tags=["frame"], min=0.02),
    dict(item="Flat frontal 2D stage camera", src="camera_angle", cam=dict(pitch_min=-4, pitch_max=4, lens_min=40)),
    dict(item="Stark backlit silhouettes on orange/magenta light", src="lighting", visual=True),
    dict(item="Vermilion/amber, royal magenta, deep teal, antique gold", src="palette", visual=True),
]
VISUAL = {
    6: "pass: flat black Bhima and demon puppets with rods, hard-edged against a glowing amber-to-magenta backlit screen",
    7: "pass: vermilion/amber core, royal magenta edges, teal-and-gold border; posterize bands the screen gradient into rings",
}


def screen_mat(name):
    """radial backlight: amber hot centre -> vermilion -> royal magenta at the edges (emission)"""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-1.15, -0.65, 0)
    mp.inputs["Scale"].default_value = (2.3, 1.45, 0)
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    rp = nt.nodes.new("ShaderNodeValToRGB")
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.45, 0.02, 0.22, 1)
    el[1].position, el[1].color = 0.75, (1.0, 0.62, 0.12, 1)
    e = el.new(0.4)
    e.color = (0.9, 0.16, 0.05, 1)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
    nt.links.new(gr.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def build(k):
    import bpy
    import moves
    import _agent3 as A3
    rnd = random.Random(341)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    bpy.context.scene.view_settings.view_transform = "Standard"
    k.world_sky(zenith=(0.02, 0.01, 0.02), horizon=(0.02, 0.01, 0.02), strength=0.2)
    ink = k.emission("ink", (0.0, 0.0, 0.0), 1.0)
    # backlit screen
    scr = k.plane("screen", 4.0, 7.2, (0, 1.2, 3.5), screen_mat("screen_m"), rot=(90, 0, 0))
    k.tag(scr, "screen")
    # Bhima puppet: hero rig as flat black silhouette, in profile facing the demon (+X)
    h = k.hero("arjuna", (-0.85, 1.0, 1.15), face=90, pose_name="stand", scale=1.3, silhouette=ink, tag_name="bhima")
    h.reset()
    moves.arm(h, "R", (0.15, 0.35, 1.0), (0.0, 0.7, 0.7), (0.0, 0.8, 0.5))     # gada hand raised up and back
    moves.arm(h, "L", (0.1, -1.0, 0.15), (0.0, -1.0, 0.25), (0.0, -1.0, 0.0))   # fending arm toward the demon
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    hand = (h.rig.matrix_world @ h.pb["hand_fk.R"].matrix).translation
    lhand = (h.rig.matrix_world @ h.pb["hand_fk.L"].matrix).translation
    tip = (hand.x - 0.55, 1.0, hand.z + 0.45)
    G = [k.ribbon("gada_shaft", [(hand.x, 1.0, hand.z), tip], [0.05, 0.05], ink, up=(0, 1, 0)),
         k.sphere("gada_head", 0.22, tip, ink, seg=20, scale=(1, 0.3, 1.25))]
    for i in range(6):
        a = math.radians(i * 60)
        G.append(k.sphere(f"gada_knob{i}", 0.05, (tip[0] + math.cos(a) * 0.22, 1.0, tip[2] + math.sin(a) * 0.27), ink,
                          seg=8))
    for o in G:
        k.tag(o, "bhima")
    # demon puppet (primitive mannequin), facing -X, lunging with a spiked club
    s = 1.45
    bx, bz, y = 1.0, 1.1, 1.0
    J = dict(pelvis=(bx, y, bz + 1.0 * s), chest=(bx - 0.08, y, bz + 1.45 * s), head=(bx - 0.2, y, bz + 1.85 * s),
             Lsh=(bx - 0.2, y, bz + 1.6 * s), Lel=(bx - 0.6, y, bz + 1.75 * s), Lwr=(bx - 0.85, y, bz + 2.1 * s),
             Rsh=(bx + 0.1, y, bz + 1.6 * s), Rel=(bx + 0.45, y, bz + 1.35 * s), Rwr=(bx + 0.2, y, bz + 1.15 * s),
             Lhip=(bx - 0.08, y, bz + 0.95 * s), Lkn=(bx - 0.45, y, bz + 0.55 * s), Lft=(bx - 0.55, y, bz + 0.02),
             Rhip=(bx + 0.08, y, bz + 0.95 * s), Rkn=(bx + 0.35, y, bz + 0.5 * s), Rft=(bx + 0.6, y, bz + 0.02))
    D = [A3.mannequin(k, J, ink, name="demon", s=s)]
    hx, hz = J["head"][0], J["head"][2]
    for sd in (-1, 1):                           # horns
        D.append(k.ribbon(f"horn{sd}", [(hx + 0.08 * sd, y, hz + 0.12), (hx + 0.2 * sd - 0.05, y, hz + 0.32),
                                        (hx + 0.12 * sd - 0.12, y, hz + 0.5)], [0.07, 0.04, 0.0], ink, up=(0, 1, 0)))
    for i in range(7):                           # wild hair spikes
        a = math.radians(40 + i * 18)
        D.append(k.ribbon(f"hair{i}", [(hx, y, hz), (hx + math.cos(a) * 0.38, y, hz + math.sin(a) * 0.3)],
                          [0.07, 0.0], ink, up=(0, 1, 0)))
    w = J["Lwr"]
    club_tip = (w[0] - 0.25, y, w[2] + 0.75)
    D.append(k.ribbon("club", [w, club_tip], [0.07, 0.17], ink, up=(0, 1, 0)))
    for i in range(5):
        u = 0.5 + i * 0.1
        p = (w[0] + (club_tip[0] - w[0]) * u, y, w[2] + (club_tip[2] - w[2]) * u)
        D.append(k.ribbon(f"spike{i}", [p, (p[0] + 0.14 * (1 if i % 2 else -1), y, p[2] + 0.06)], [0.04, 0.0], ink,
                          up=(0, 1, 0)))
    for o in D:
        k.tag(o, "demon")
    # puppet rods from the hands to the bottom of the stage
    R = [k.ribbon("rod_b", [(lhand.x, 0.98, lhand.z), (lhand.x + 0.1, 0.98, 0.0)], [0.015, 0.015], ink, up=(0, 1, 0)),
         k.ribbon("rod_b2", [(hand.x, 0.98, hand.z), (hand.x - 0.2, 0.98, 0.0)], [0.015, 0.015], ink, up=(0, 1, 0)),
         k.ribbon("rod_d", [J["Rwr"], (J["Rwr"][0] + 0.2, 0.98, 0.0)], [0.015, 0.015], ink, up=(0, 1, 0))]
    for o in R:
        k.tag(o, "rods")
    # cel flames: bright tongues behind the demon, black flame silhouettes at the stage foot
    org = k.emission("flame_o", (1.0, 0.45, 0.04), 2.2)
    yel = k.emission("flame_y", (1.0, 0.85, 0.3), 2.4)
    F = []
    for i in range(9):
        x = 0.3 + i * 0.2
        F.append(A3.flame_shape(k, f"fo{i}", (x, 1.4), 1.6 + rnd.uniform(0, 1.3), 0.4, org, sway=0.35, phase=i * 1.3,
                                lean=-0.3, y=1.1))
        F.append(A3.flame_shape(k, f"fy{i}", (x, 1.4), 0.8 + rnd.uniform(0, 0.6), 0.22, yel, sway=0.4,
                                phase=i * 1.3 + 0.6, lean=-0.3, y=1.08))
    for o in F:
        k.tag(o, "flames")
    B = [k.box("stage_floor", (4.2, 0.02, 1.2), (0, 0.95, 0.6), ink)]
    for i in range(16):
        x = -1.95 + i * 0.26
        B.append(A3.flame_shape(k, f"fb{i}", (x, 1.15), 0.5 + rnd.uniform(0, 0.55), 0.3, ink, sway=0.4, phase=i,
                                y=0.94))
    for o in B:
        k.tag(o, "flames")
    # teal-and-gold carved border with gold bead studs
    teal = k.emission("teal", (0.0, 0.42, 0.45), 1.0)
    gold = k.emission("gold", (0.95, 0.68, 0.22), 1.3)
    Fr = []
    for z, hgt in ((0.0, 0.32), (7.0, 0.32)):
        Fr.append(k.box(f"rail_h{z}", (4.2, 0.08, hgt), (0, 0.9, z + (0.16 if z == 0 else -0.16) + 0.0), teal))
        Fr.append(k.box(f"gold_h{z}", (4.2, 0.1, 0.06), (0, 0.88, z + (0.34 if z == 0 else -0.34)), gold))
    for x in (-1.95, 1.95):
        Fr.append(k.box(f"rail_v{x}", (0.22, 0.08, 7.2), (x, 0.9, 3.5), teal))
        Fr.append(k.box(f"gold_v{x}", (0.05, 0.1, 6.4), (x - 0.13 * (1 if x > 0 else -1), 0.88, 3.5), gold))
        for i in range(18):
            Fr.append(k.sphere(f"bead{x}_{i}", 0.035, (x, 0.85, 0.5 + i * 0.36), gold, seg=8))
    for i in range(11):                          # scalloped arch fringe along the top
        x = -1.75 + i * 0.35
        Fr.append(k.torus(f"scallop{i}", 0.17, 0.025, (x, 0.88, 6.7), gold, rot=(90, 0, 0), seg=24, minor=6))
    for o in Fr:
        k.tag(o, "frame")
    k.light("AREA", (0, -4, 6), (1.0, 0.85, 0.6), 120, 3, target=(0, 1, 4))
    k.camera((0, -9.0, 3.5), (0, 1.2, 3.5), lens=50)
    k.post(posterize=10, ink=0.8, bloom=0.2, vignette=0.15, contrast=6)
