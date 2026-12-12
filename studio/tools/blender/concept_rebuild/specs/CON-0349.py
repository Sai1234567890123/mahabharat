"""CON-0349 Mace-duel pre-vis blueprint (2D anime rough / pre-vis): low side-profile wide of Bhima (black silhouette)
and a grey blockout mannequin standing in for Duryodhana clashing gadas on a white 3D perspective grid floor among rough
cube blockouts; jagged red impact spikes burst from the clash point, red pivot circles mark both fighters' footing, broad
grey motion-smear arcs trace the swings and ink dust lines and silhouette plumes kick up at their feet. Unlit white
page, black/grey ink, stark crimson accents only."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Bhima vs Duryodhana mace-clash pre-vis on a perspective grid"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two melee fighters clashing in profile", src="story_purpose / description", tags=["fighters"], min=0.02),
    dict(item="Maces meeting at the clash point", src="story_purpose", tags=["gada"], min=0.002),
    dict(item="3D perspective ground grid plane", src="required_assets / art_style", tags=["grid"], min=0.25, where="bottom"),
    dict(item="Red impact spikes and red pivot circles", src="vfx", tags=["impact"], min=0.003),
    dict(item="Curved motion-smear arcs, crater dust lines and shockwave plumes", src="vfx / animation", tags=["smear"], min=0.004),
    dict(item="Rough cube blockouts on the grid", src="description", tags=["blockout"], min=0.01),
    dict(item="Low side-profile silhouette framing", src="camera_plan", cam=dict(z_max=1.3, pitch_min=-4, pitch_max=12)),
    dict(item="Unlit white page with black/grey ink lines and stark crimson impact accents only", src="lighting / palette",
         visual=True),
]
VISUAL = {7: "pass: white page with a grey perspective grid, black/grey ink fighters and blockouts and only crimson accents (impact spikes, pivot circles); the silhouette dust plumes read as heavy black boulders and Bhima's silhouette partly merges with them"}


def grid_mat(name, paper=(0.95, 0.95, 0.94), line=(0.25, 0.25, 0.27), cell=1.0, w=0.035, strength=1.0):
    """emissive white page with a dark square grid in object XY (perspective reference floor)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ls = []
    for ax in ("X", "Y"):
        dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = cell
        nt.links.new(sep.outputs[ax], dv.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(dv.outputs[0], fr.inputs[0])
        sb = nt.nodes.new("ShaderNodeMath"); sb.operation = "SUBTRACT"; sb.inputs[1].default_value = 0.5
        nt.links.new(fr.outputs[0], sb.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sb.outputs[0], ab.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.5 - w
        nt.links.new(ab.outputs[0], gt.inputs[0])
        ls.append(gt.outputs[0])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    nt.links.new(ls[0], mx.inputs[0]); nt.links.new(ls[1], mx.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*paper, 1); mix.inputs["B"].default_value = (*line, 1)
    nt.links.new(mx.outputs[0], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(6)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.92, 0.92, 0.91), horizon=(0.97, 0.97, 0.96), strength=1.0)
    k.sun(azimuth=120, elevation=50, color=(1, 1, 1), strength=2.0)
    k.tag(k.plane("grid_floor", 160, 160, (0, 30, 0), grid_mat("grid_m")), "grid")
    ink = k.emission("ink_black", (0.0, 0.0, 0.0), 1.0)
    grey = k.mat("blockout_grey", (0.55, 0.55, 0.56), 0.9)
    red = k.emission("impact_red", (0.85, 0.02, 0.03), 2.0)
    # rough cube blockouts around the arena
    for i, (x, y, s) in enumerate(((-7.5, 6, 2.2), (6.5, 9, 3.0), (-3.5, 16, 4.0), (11, 20, 5.0), (-13, 22, 6.0), (2.5, 4.5, 0.9))):
        k.tag(k.box(f"cube{i}", (s, s * rnd.uniform(0.8, 1.2), s * rnd.uniform(0.6, 1.1)), (x, y, s * 0.4), grey,
                    rot=(0, 0, rnd.uniform(-25, 25))), "blockout")

    def mace_overhead(h):
        from moves import arm
        h.move("foot_ik.L", (0.15, -0.35, 0)); h.move("foot_ik.R", (-0.15, 0.4, 0))
        h.move("torso", (0, -0.05, -0.15))
        h.turn("chest", "X", 12, keep=True)
        for s in "LR":
            arm(h, s, (0.2, -0.55, 0.8), (-0.1, -0.75, 0.65), (-0.15, -0.75, 0.6))
        h.fingers("L", 85); h.fingers("R", 85)
    k.POSES["mace_overhead"] = mace_overhead
    # Bhima: one rigged hero as a pure ink silhouette, swinging overhead toward +X
    h = k.hero("karna", (-1.25, 0, 0), face=90, pose_name="mace_overhead", tag_name="fighters", silhouette=ink)
    A.no_hero_subsurf()
    bpy.context.view_layer.update()
    grip = (A.hand(h, "L") + A.hand(h, "R")) / 2
    clash = Vector((0.0, 0.0, 2.35))
    head1 = grip + (clash - grip).normalized() * 1.15
    G = [A.beam(k, "gada1_shaft", tuple(grip), tuple(head1), 0.04, 0.04, ink, seg=8),
         k.sphere("gada1_head", 0.26, tuple(head1), ink, seg=16, scale=(1, 1, 1.25))]
    # Duryodhana stand-in: grey pre-vis mannequin lunging toward -X, mace thrust up into the clash
    M = [k.sphere("mq_pelvis", 0.2, (1.35, 0, 1.0), grey, seg=12, scale=(1.1, 0.8, 0.8)),
         A.beam(k, "mq_spine", (1.35, 0, 1.0), (1.15, 0, 1.55), 0.17, 0.2, grey),
         k.sphere("mq_chest", 0.26, (1.1, 0, 1.55), grey, seg=12, scale=(0.8, 1.0, 1.1)),
         k.sphere("mq_head", 0.14, (1.0, 0, 1.92), grey, seg=12, scale=(1, 1, 1.2)),
         A.beam(k, "mq_thighF", (1.25, 0.1, 0.98), (0.8, 0.12, 0.55), 0.1, 0.08, grey),
         A.beam(k, "mq_shinF", (0.8, 0.12, 0.55), (0.75, 0.12, 0.05), 0.08, 0.06, grey),
         A.beam(k, "mq_thighB", (1.42, -0.1, 0.98), (1.8, -0.12, 0.5), 0.1, 0.08, grey),
         A.beam(k, "mq_shinB", (1.8, -0.12, 0.5), (2.25, -0.12, 0.1), 0.08, 0.06, grey)]
    hand2 = Vector((0.62, 0.0, 1.75))
    for s, y in (("L", -0.2), ("R", 0.2)):
        el = Vector((0.95, y * 1.2, 1.38))
        M.append(A.beam(k, f"mq_up{s}", (1.1, y, 1.62), tuple(el), 0.07, 0.06, grey))
        M.append(A.beam(k, f"mq_fo{s}", tuple(el), tuple(hand2 + Vector((0, y * 0.3, 0))), 0.06, 0.05, grey))
    mq = k.join(M, "mannequin")
    k.tag(mq, "fighters")
    head2 = clash + Vector((0.25, 0, -0.1))
    G += [A.beam(k, "gada2_shaft", tuple(hand2), tuple(head2), 0.04, 0.04, grey, seg=8),
          k.sphere("gada2_head", 0.24, tuple(head2), grey, seg=16, scale=(1, 1, 1.25))]
    for o in G:
        k.tag(o, "gada")
    # jagged red impact spikes radiating from the clash point (facing the side camera)
    for i in range(11):
        a = 2 * math.pi * i / 11 + rnd.uniform(-0.15, 0.15)
        L = rnd.uniform(0.9, 1.9)
        d = Vector((math.cos(a), 0, math.sin(a)))
        k.tag(k.ribbon(f"spike{i}", [clash + d * 0.25, clash + d * L], [0.16, 0.0], red, up=(0, 1, 0)), "impact")
    # red pivot / targeting circles on the grid under each fighter
    for i, x in enumerate((-1.25, 1.35)):
        k.tag(k.torus(f"pivot{i}", 0.9, 0.03, (x, 0, 0.02), red, seg=64, minor=4), "impact")
        k.tag(k.torus(f"pivot_in{i}", 0.35, 0.02, (x, 0, 0.02), red, seg=48, minor=4), "impact")
    # broad grey motion-smear arcs for both swings + ink dust lines + silhouette plumes
    sm = k.mat("smear_grey", (0.45, 0.45, 0.47), 1.0, emit=(0.35, 0.35, 0.37), emit_strength=1.0)
    S = [k.ribbon("smear1", [(-1.25 + 1.25 * math.cos(a), -0.05, 1.3 + 1.25 * math.sin(a)) for a in
                             [math.radians(v) for v in range(160, 35, -12)]],
                  [0.02 + 0.32 * math.sin(math.pi * i / 10) for i in range(11)], sm, up=(0, 1, 0)),
         k.ribbon("smear2", [(1.35 + 1.0 * math.cos(a), 0.05, 1.2 + 1.0 * math.sin(a)) for a in
                             [math.radians(v) for v in range(-60, 120, 18)]],
                  [0.02 + 0.22 * math.sin(math.pi * i / 9) for i in range(10)], sm, up=(0, 1, 0))]
    for i in range(14):
        x0 = rnd.uniform(-2.2, 2.4)
        S.append(k.ribbon(f"dust{i}", [(x0, -0.6, 0.03 + 0.02 * i % 3), (x0 + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.4), -0.9, 0.25)],
                          [0.03, 0.0], ink, up=(0, 1, 0)))
    S.append(A.blobs(k, "plume_l", (-2.2, 0.3, 0.3), (0.6, 0.3, 0.25), 7, (0.15, 0.4), ink, seed=4, squash=(1.4, 1.0, 1.0)))
    S.append(A.blobs(k, "plume_r", (2.6, 0.3, 0.3), (0.6, 0.3, 0.25), 7, (0.15, 0.4), ink, seed=5, squash=(1.4, 1.0, 1.0)))
    for o in S:
        k.tag(o, "smear")
    k.camera((0.2, -8.5, 0.9), (0.2, 0, 1.45), lens=32)
    k.post(posterize=6, ink=1.0, saturation=1.0, contrast=15)
