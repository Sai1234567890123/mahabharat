"""REF-0278 as a Mahabharata title-sequence craft frame (9:16): locked overhead macro of a birch-wood board where a
string-art Karna is being made: brass nails along the pencil contour, charcoal thread criss-crossed over the armour,
crimson / rust / saffron thread through the dhoti, a spiky golden Surya halo of nails and gold thread round the head,
and a hand driving a nail with a hammer (primitive hand; no other artist's design, no text)."""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "String-art Karna on birch: nails, crimson thread and the Surya halo"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Raw birch wood board with visible grain filling the frame", src="description / palette", tags=["board"], min=0.3),
    dict(item="Brass nails hammered along the warrior's pencil contour", src="start_beats", tags=["nails"], min=0.004),
    dict(item="Dense charcoal-black thread criss-crossing the chest armour", src="middle_beats", tags=["thread_dark"], min=0.02),
    dict(item="Crimson, rust-orange and saffron thread woven across the dhoti", src="middle_beats / palette", tags=["thread_red"], min=0.03),
    dict(item="Bright golden spiky sun-halo ring around Karna's head", src="end_beats / mahabharata_application", tags=["halo"], min=0.01),
    dict(item="Hand with a hammer driving a nail", src="start_beats / vfx_elements", tags=["hand"], min=0.02),
    dict(item="Locked orthographic overhead camera", src="camera_angle", cam=dict(pitch_max=-75)),
    dict(item="Soft warm studio daylight with directional hand shadows on cream wood; crimson, charcoal, saffron and brass", src="lighting / palette", visual=True),
]
VISUAL = {
    7: "pass: soft warm daylight from upper right throws the hand/hammer shadow across cream birch; charcoal torso, crimson-rust dhoti with saffron flecks, brass nails and gold halo read clearly; the wood grain is faint and the hand is a simple primitive fist",
}


def wood_mat(name, c1=(0.78, 0.62, 0.42), c2=(0.6, 0.44, 0.26)):
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.7
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.0, 0.6, 1.0)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 6.0
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 18.0
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c2, 1)
    ramp.color_ramp.elements[1].color = (*c1, 1)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[1].position = 0.7
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def build(k):
    import bpy
    from mathutils import Vector
    import _agent5 as a5
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.55, 0.5, 0.45), horizon=(0.7, 0.62, 0.52), ground=(0.3, 0.26, 0.2), strength=0.6)
    k.sun(azimuth=125, elevation=48, color=(1.0, 0.86, 0.68), strength=3.2)
    # table under the board, then the birch board (top at z=0.02)
    k.box("table", (3, 3, 0.04), (0, 0, -0.03), k.mat("table_m", (0.12, 0.08, 0.05), rough=0.8))
    board = k.box("board", (0.62, 1.02, 0.02), (0, 0, 0.01), wood_mat("birch", c1=(0.82, 0.68, 0.5), c2=(0.58, 0.42, 0.26)))
    k.tag(board, "board")
    Z = 0.02
    # warrior contour (board coords, metres): frontal Karna, feet at -0.44, head at 0.22
    torso = [(-0.12, 0.15), (-0.05, 0.17), (0.05, 0.17), (0.12, 0.15), (0.1, 0.06), (0.075, -0.03), (-0.075, -0.03), (-0.1, 0.06)]
    dhoti = [(-0.08, -0.03), (0.08, -0.03), (0.11, -0.16), (0.15, -0.34), (0.05, -0.32), (0.0, -0.36), (-0.05, -0.32), (-0.15, -0.34), (-0.11, -0.16)]
    legs = [((-0.05, -0.32), (-0.055, -0.43)), ((0.05, -0.32), (0.055, -0.43)), ((-0.055, -0.43), (-0.1, -0.445)), ((0.055, -0.43), (0.1, -0.445))]
    armL = [(-0.12, 0.15), (-0.17, 0.05), (-0.19, -0.06), (-0.17, -0.07), (-0.15, 0.03), (-0.1, 0.1)]
    armR = [(0.12, 0.15), (0.2, 0.2), (0.24, 0.29), (0.22, 0.31), (0.17, 0.22), (0.1, 0.1)]
    head_c, head_r = (0.0, 0.23), 0.045
    head = [(head_c[0] + head_r * math.cos(a), head_c[1] + head_r * math.sin(a)) for a in [i * math.pi / 8 for i in range(16)]]
    # pencil contour (faint graphite)
    pencil = k.mat("pencil_m", (0.25, 0.24, 0.24), rough=0.5)
    segs = []
    for poly in (torso, dhoti, armL, armR, head):
        segs += [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]
    pen = a5.flat_lines(k, "pencil", segs + legs, Z + 0.0002, 0.0012, pencil)
    # nails along every contour
    brass = k.mat("brass_m", (0.85, 0.62, 0.25), rough=0.3, metal=1.0)
    steel = k.mat("steel_m", (0.6, 0.6, 0.62), rough=0.35, metal=1.0)
    P = {nm: a5.poly_points(p, 0.014) for nm, p in (("torso", torso), ("dhoti", dhoti), ("armL", armL), ("armR", armR), ("head", head))}
    all_pts = sum(P.values(), [])
    for (a, b) in legs:
        all_pts += a5.poly_points([a, b], 0.014)
    nails = a5.pins(k, "nails", all_pts, 0.018, 0.0011, 0.0028, brass, z=Z)
    k.tag(nails, "nails")
    # threads: charcoal torso + arms, crimson/rust/saffron dhoti, ink head
    char = k.mat("char_m", (0.025, 0.022, 0.022), rough=0.8)
    td = [a5.flat_lines(k, "thr_torso", a5.chords(P["torso"], 260, seed=1), Z + 0.008, 0.0016, char, jitter=0.006, seed=1),
          a5.flat_lines(k, "thr_arms", a5.chords(P["armL"], 70, seed=2) + a5.chords(P["armR"], 70, seed=3), Z + 0.008, 0.0016, char,
                        jitter=0.006, seed=2),
          a5.flat_lines(k, "thr_legs", [(a, b) for (a, b) in legs] * 1, Z + 0.01, 0.004, char),
          a5.flat_lines(k, "thr_head", a5.chords(P["head"], 90, seed=4), Z + 0.008, 0.0016, char, jitter=0.004, seed=4)]
    k.tag(td, "thread_dark")
    reds = [((0.95, 0.45, 0.05), 45), ((0.75, 0.14, 0.03), 80), ((0.5, 0.015, 0.02), 190)]
    tr = []
    for i, (c, n) in enumerate(reds):
        tr.append(a5.flat_lines(k, f"thr_dhoti{i}", a5.chords(P["dhoti"], n, seed=10 + i), Z + 0.008 + i * 0.001, 0.0017,
                                k.mat(f"red_m{i}", c, rough=0.75), jitter=0.004, seed=10 + i))
    k.tag(tr, "thread_red")
    # golden Surya halo: inner ring + spike ring of nails, zigzag gold thread between them
    gold = k.mat("gold_thread", (1.0, 0.68, 0.18), rough=0.35, metal=0.6)
    hc = Vector((*head_c, 0))
    n_sp = 24
    inner = [(hc.x + 0.075 * math.cos(2 * math.pi * i / n_sp), hc.y + 0.075 * math.sin(2 * math.pi * i / n_sp)) for i in range(n_sp)]
    outer = [(hc.x + 0.13 * math.cos(2 * math.pi * (i + 0.5) / n_sp), hc.y + 0.13 * math.sin(2 * math.pi * (i + 0.5) / n_sp)) for i in range(n_sp)]
    zz = []
    for i in range(n_sp):
        for rep in range(3):
            zz += [(inner[i], outer[i]), (outer[i], inner[(i + 1) % n_sp])]
        zz.append((inner[i], inner[(i + 1) % n_sp]))
    halo_t = a5.flat_lines(k, "halo_thread", zz, Z + 0.01, 0.0022, gold, jitter=0.004, seed=20)
    halo_n = a5.pins(k, "halo_nails", inner + outer, 0.018, 0.0011, 0.0032, brass, z=Z)
    k.tag([halo_t, halo_n], "halo")
    # hand with hammer at lower right, driving a nail into the dhoti hem
    skin = k.mat("skin_m", (0.55, 0.34, 0.22), rough=0.55)
    H = [k.sphere("fist", 0.04, (0.165, -0.243, 0.15), skin, seg=16, scale=(1.25, 0.9, 0.8)),
         k.cyl("forearm", 0.034, 0.32, (0.19, -0.25, 0.15), skin, seg=14, rot=(0, 90, -18), r2=0.042)]
    for j in range(4):   # curled knuckles wrapping over the handle
        H.append(k.sphere(f"knuckle{j}", 0.0135, (0.138 + j * 0.017, -0.262 + j * 0.0045, 0.168), skin, seg=10,
                          scale=(1.0, 1.3, 0.9)))
    H.append(k.sphere("thumb", 0.013, (0.14, -0.222, 0.165), skin, seg=10, scale=(1.8, 0.9, 0.9)))
    hand = k.join(H, "hand")
    wood = k.mat("handle_m", (0.42, 0.26, 0.12), rough=0.6)
    handle = k.cyl("handle", 0.011, 0.26, (0.14, -0.25, 0.15), wood, seg=10, rot=(0, -90, 15))
    hh = k.box("hammer_head", (0.03, 0.09, 0.03), (-0.115, -0.317, 0.15), steel)
    hh.rotation_euler = (0, 0, math.radians(15))
    k.tag([hand, handle, hh], "hand")
    # loose crimson spool at lower left
    spool = k.cyl("spool", 0.03, 0.03, (-0.25, -0.43, Z), k.mat("spool_m", (0.55, 0.03, 0.03), rough=0.8), seg=24)
    k.tag(spool, "thread_red")
    cam = k.camera((0, 0, 3.0), (0, 0, 0), lens=50)
    cam.rotation_euler = (0, 0, 0)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 1.0
    k.post(vignette=0.2, contrast=6, saturation=1.05)
