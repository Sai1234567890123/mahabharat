"""REF-0077 (reel: shadow-puppet element explainer, black silhouettes over colour-coded radial backdrops with 2D
elemental overlays and bold captions) as a Mahabharata lore card: Agneyastra. Arjuna as a pitch-black silhouette
(the Arjuna rig with a black emission skin) stands centred on a dark stage, arms spread, a crackling electric-cyan
energy line strung between his palms as he summons the fire weapon; flat cel flame arcs sweep around him and a fire
blast licks up behind, floating embers drift, all over a saturated radial crimson-to-orange backdrop glow. A bold white
caption AGNEYASTRA with a red sub-caption sits above. Flat straight-on orthographic 2D staging. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Agneyastra: the shadow-puppet fire card"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Pitch-black full-figure warrior silhouette, centred", src="art_style / lighting", tags=["arjuna"],
         min=0.04, where="center"),
    dict(item="Glowing electric-cyan energy line between the hands", src="start_beats / vfx_elements",
         tags=["beam"], min=0.003),
    dict(item="Flat 2D flame arcs and fire blast around the figure", src="vfx_elements / end_beats", tags=["flames"],
         min=0.05),
    dict(item="Saturated radial crimson backdrop glow", src="lighting / palette", tags=["backdrop"], min=0.3),
    dict(item="Bold white/red caption typography", src="art_style / palette", tags=["caption"], min=0.01),
    dict(item="Floating embers (smoky 2D overlay)", src="atmosphere", tags=["embers"], min=0.001),
    dict(item="Flat straight-on 2D theatre staging", src="camera_angle", cam=dict(pitch_min=-3, pitch_max=3)),
    dict(item="Stark backlit look: pure black silhouette vs crimson glow, fiery orange-yellow, cyan accent",
         src="lighting / palette", visual=True),
]
VISUAL = {
    7: "pass: pure black silhouette against a posterized radial crimson-orange glow, orange-yellow cel flame arcs and a crisp cyan energy line between the palms; the cyan line reads as a twin zigzag more than a beam, and the posterize steps show as rings",
}

FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def _text(k, body, loc, size, m, name):
    import bpy
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = 0.01
    t = bpy.data.objects.new(name, cu)
    k.link(t)
    t.location = loc
    t.rotation_euler = (math.radians(90), 0, 0)
    t.data.materials.append(m)
    return t


def _radial(name, inner, mid, outer, center, strength=1.0):
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-center[0], -center[1], 0)
    mp.inputs["Scale"].default_value = (0.32, 0.32, 1)
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*outer, 1)
    e[1].position, e[1].color = 0.75, (*mid, 1)
    x = e.new(0.97)
    x.color = (*inner, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
    nt.links.new(gr.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent1 as A
    rnd = random.Random(77)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.0, 0.0), horizon=(0.02, 0.0, 0.0), ground=(0.0, 0.0, 0.0), strength=0.1)

    # radial crimson backdrop (plane in XZ, object coords: x across, y = local up after the 90 deg turn)
    bd_m = _radial("crimson_radial", (1.0, 0.42, 0.12), (0.55, 0.03, 0.02), (0.12, 0.0, 0.01), (0.0, -0.38), 1.2)
    bd = k.plane("backdrop", 12, 14, (0, 3.0, 2.8), bd_m, rot=(90, 0, 0))
    k.tag(bd, "backdrop")
    # dark stage floor (lower third)
    stage = k.box("stage", (12, 6, 0.6), (0, 0, -0.3), k.emission("stage_m", (0.01, 0.0, 0.0), 1.0))
    k.tag(stage, "stage")

    # Arjuna as a pure black silhouette, arms spread, palms out
    blk = k.emission("black_sil", (0.0, 0.0, 0.0), 1.0)
    h = k.hero("arjuna", (0, 0.3, 0), face=0, pose_name="stand", silhouette=blk, tag_name="arjuna")
    h.move("foot_ik.L", (0.22, 0, 0))
    h.move("foot_ik.R", (-0.22, 0, 0))
    h.move("torso", (0, 0, -0.08))
    for s in "LR":
        arm(h, s, (0.85, -0.1, -0.2), (0.75, -0.2, 0.45), (0.5, -0.1, 0.85))
        h.fingers(s, 5, spread=14)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    hl = A.bone_pt(h, ["hand_fk.L", "hand.L"], "tail") or Vector((0.75, 0.3, 1.7))
    hr = A.bone_pt(h, ["hand_fk.R", "hand.R"], "tail") or Vector((-0.75, 0.3, 1.7))

    # cyan energy line between the palms (jagged bolt, arcing up over the head)
    cyan = k.emission("cyan_line", (0.2, 0.9, 1.0), 2.5)
    top = (Vector(hl) + Vector(hr)) / 2 + Vector((0, -0.1, 0.55))
    B = [A.jag_stroke(k, [Vector(hl), top, Vector(hr)], 0.09, cyan, amp=0.06, seed=3, name="beam_a"),
         A.jag_stroke(k, [Vector(hl), (Vector(hl) + Vector(hr)) / 2 + Vector((0, -0.1, 0.15)), Vector(hr)], 0.06,
                      cyan, amp=0.08, seed=7, name="beam_b")]
    for o in B:
        o.location.y -= 0.15
        k.tag(o, "beam")

    # flat cel flames: two sweeping arcs + a fire blast tongue behind
    orange = k.emission("flame_o", (1.0, 0.32, 0.02), 1.3)
    yellow = k.emission("flame_y", (1.0, 0.72, 0.1), 1.5)
    F = []
    for side in (-1, 1):
        for j, (rad, w, m) in enumerate([(1.3, 0.28, orange), (1.18, 0.12, yellow)]):
            pts, ws = [], []
            for i in range(21):
                t = i / 20
                a = math.radians(-70 + 200 * t)
                pts.append(Vector((side * math.cos(a) * rad, 0.05 - 0.02 * j, 1.0 + math.sin(a) * rad * 1.2)))
                ws.append(0.02 + w * math.sin(math.pi * t) ** 0.8)
            F.append(k.ribbon(f"arc{side}_{j}", pts, ws, m, up=(0, -1, 0)))
    for i in range(9):
        x = rnd.uniform(-1.3, 1.3)
        hh = rnd.uniform(0.4, 0.9)
        pts = [Vector((x, 0.8, -0.05)), Vector((x + rnd.uniform(-0.2, 0.2), 0.8, hh * 0.5)),
               Vector((x + rnd.uniform(-0.3, 0.3), 0.8, hh))]
        F.append(k.ribbon(f"tongue{i}", pts, [0.22, 0.15, 0.0], orange if i % 2 else yellow, up=(0, -1, 0)))
    fl = k.join(F, "flames")
    fl.visible_shadow = False
    k.tag(fl, "flames")

    em = A.embers(k, (0, 0.0, 2.0), (1.4, 0.2, 1.8), n=70, color=(1.0, 0.6, 0.15), strength=3.0, seed=5,
                  length=(0.04, 0.1), width=(0.02, 0.035), up=(0, -1, 0))
    k.tag(em, "embers")

    # captions
    white = k.emission("cap_white", (1.0, 1.0, 1.0), 2.0)
    red = k.emission("cap_red", (1.0, 0.08, 0.05), 2.5)
    k.tag(_text(k, "AGNEYASTRA", (0, -0.3, 3.85), 0.5, white, "caption_main"), "caption")
    k.tag(k.box("cap_bar", (2.6, 0.02, 0.36), (0, -0.2, 3.42), k.emission("bar_m", (0.0, 0.0, 0.0), 1.0)), "caption")
    k.tag(_text(k, "THE WEAPON OF FIRE", (0, -0.3, 3.42), 0.24, red, "caption_sub"), "caption")

    cam = k.camera((0, -20, 1.95), (0, 0, 1.95), lens=50)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 4.7
    k.post(bloom=0.4, bloom_threshold=0.9, posterize=10, ink=0.6, vignette=0.15, saturation=1.1, contrast=6)
