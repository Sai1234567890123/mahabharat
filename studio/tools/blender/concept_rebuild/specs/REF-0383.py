"""REF-0383 Ardhanarishvara lore card (reel rebuild, original scene, 9:16 painterly folk-modernist): a front-on, symmetrical,
lotus-seated Ardhanarishvara centred on warm parchment, the right half teal Shiva (matted locks, crescent, trishul), the
left half vermilion Parvati (gold crown, lotus in hand), seated on a vermilion and bone-white lotus, backed by a glowing
negative-space halo inside an arch of hand-painted flame tongues; warm ochre light out of charcoal shadow, canvas grain.
(The figure is built from primitives: no deity rig exists.)"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Ardhanarishvara on parchment, haloed in painted flame"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Centred lotus-seated Ardhanarishvara, teal and crimson halves", src="end_beats / blender_tasks", tags=["deity"],
         min=0.05, where="center"),
    dict(item="Shiva's trishul held on the teal side", src="start_beats / blender_tasks", tags=["trishul"], min=0.002),
    dict(item="Lotus seat in vermilion and bone white", src="end_beats / palette", tags=["lotus"], min=0.02),
    dict(item="Glowing negative-space halo behind the deity", src="vfx_elements", tags=["halo"], min=0.03),
    dict(item="Hand-painted flame silhouettes framing the halo", src="vfx_elements", tags=["flames"], min=0.01),
    dict(item="Warm parchment ground with canvas grain", src="end_beats / lighting", tags=["parchment"], min=0.2),
    dict(item="Chiaroscuro: warm ochre/flame glow emerging from charcoal darkness onto muted parchment", src="lighting", visual=True),
    dict(item="Charcoal, vermilion, burnt ochre, muted teal, bone white, parchment; painterly brushwork, timeless devotion",
         src="palette / art_style / atmosphere", visual=True),
]
VISUAL = {6: "partial: warm ochre halo and flame arch glow on parchment with soft shadow under the lotus seat, but there is little charcoal darkness: the frame stays an even mid-tone parchment rather than light emerging from black",
          7: "partial: muted teal and vermilion halves, bone-white and vermilion petals, ochre flames and parchment match the palette and the kuwahara gives soft paint, but the primitive figure reads toy-like (faceless head, tube arms) and the flame tongues read more like sun rays than painted flames"}


def split_mat(name, left=(0.12, 0.38, 0.36), right=(0.68, 0.07, 0.05), split_x=0.0):
    """painted body: teal for object x < split_x (Shiva half), vermilion for x > split_x (Parvati half), brushy noise"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = split_x
    nt.links.new(sep.outputs["X"], gt.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*left, 1); mix.inputs["B"].default_value = (*right, 1)
    nt.links.new(gt.outputs[0], mix.inputs["Factor"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ov = nt.nodes.new("ShaderNodeMix"); ov.data_type = "RGBA"; ov.blend_type = "OVERLAY"
    ov.inputs["Factor"].default_value = 0.35
    nt.links.new(mix.outputs["Result"], ov.inputs["A"]); nt.links.new(nz.outputs["Color"], ov.inputs["B"])
    nt.links.new(ov.outputs["Result"], b.inputs["Base Color"])
    return m


def build(k):
    import math
    import _agent5 as A
    k.render_setup(samples=20, style="painterly", exposure=-0.2)
    k.world_sky(zenith=(0.02, 0.018, 0.015), horizon=(0.04, 0.03, 0.025), strength=0.3)
    k.tag(k.plane("parchment", 6, 10, (0, 1.2, 1.1), A.paper_mat("parchment_m", (0.62, 0.5, 0.33), 1.0, grain=0.08),
                  rot=(90, 0, 0)), "parchment")
    body = split_mat("ardha_body")
    gold = k.mat("crown_gold", (0.85, 0.6, 0.2), 0.35, metal=0.9)
    hair = k.mat("jata", (0.04, 0.06, 0.06), 0.9)
    P = [k.sphere("hips", 0.36, (0, 0, 0.34), body, seg=20, scale=(1.15, 0.8, 0.7)),
         A.beam(k, "legs", (-0.62, -0.12, 0.2), (0.62, -0.12, 0.2), 0.19, 0.19, body),
         k.sphere("kneeL", 0.2, (-0.62, -0.12, 0.2), body, seg=16), k.sphere("kneeR", 0.2, (0.62, -0.12, 0.2), body, seg=16),
         k.sphere("torso", 0.3, (0, 0, 0.88), body, seg=20, scale=(1.05, 0.7, 1.55)),
         k.sphere("breast", 0.12, (0.15, -0.18, 1.0), body, seg=12),
         k.cyl("neck", 0.08, 0.2, (0, 0, 1.28), body, seg=10),
         k.sphere("head", 0.17, (0, 0, 1.5), body, seg=20, scale=(0.9, 0.95, 1.15))]
    # Shiva arm (x<0): raised, gripping the trishul; Parvati arm (x>0): resting on the knee holding a lotus
    for a, b_ in (((-0.33, 0, 1.15), (-0.55, -0.1, 0.88)), ((-0.55, -0.1, 0.88), (-0.52, -0.2, 1.2)),
                  ((0.33, 0, 1.15), (0.5, -0.05, 0.82)), ((0.5, -0.05, 0.82), (0.5, -0.28, 0.45))):
        P.append(A.beam(k, "arm", a, b_, 0.075, 0.06, body))
    deity = k.join(P, "ardhanarishvara")
    k.tag(deity, "deity")
    k.tag(k.sphere("jata_bun", 0.15, (-0.09, 0.02, 1.75), hair, seg=12, scale=(0.9, 0.9, 1.4)), "deity")
    k.tag(k.torus("crescent", 0.07, 0.012, (-0.2, -0.05, 1.75), k.emission("moon", (0.95, 0.93, 0.85), 2.0), rot=(90, 0, 30),
                  seg=24, minor=4), "deity")
    k.tag(k.cyl("crown", 0.1, 0.26, (0.08, 0.0, 1.63), gold, seg=8, r2=0.02), "deity")
    k.tag(k.sphere("third_eye", 0.018, (0, -0.16, 1.56), k.emission("eye_ochre", (1.0, 0.6, 0.2), 6.0), seg=8), "deity")
    # trishul
    iron = k.mat("trishul_iron", (0.12, 0.12, 0.13), 0.4, metal=0.8)
    T = [k.cyl("tri_shaft", 0.02, 2.3, (-0.52, -0.2, -0.05), iron, seg=8)]
    for dx in (-0.12, 0, 0.12):
        T.append(k.cyl(f"tri_prong{dx}", 0.018, 0.3 if dx else 0.38, (-0.52 + dx, -0.2, 2.2), iron, seg=6, r2=0.0))
    T.append(k.box("tri_bar", (0.26, 0.03, 0.04), (-0.52, -0.2, 2.22), iron))
    for o in T:
        k.tag(o, "trishul")
    k.tag(k.sphere("hand_lotus", 0.08, (0.5, -0.33, 0.45), k.mat("lotus_pink", (0.9, 0.35, 0.3), 0.7), seg=10,
                   scale=(1, 1, 0.6)), "deity")
    # lotus seat: two rings of petals, vermilion outer, bone-white inner
    ver = k.mat("petal_vermilion", (0.75, 0.12, 0.06), 0.7)
    bone = k.mat("petal_bone", (0.88, 0.84, 0.74), 0.7)
    for ring, (R, n, m, z, tilt) in enumerate(((0.95, 14, ver, -0.08, 55), (0.75, 12, bone, 0.02, 40))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n
            p = k.sphere(f"petal{ring}_{i}", 0.22, (R * math.cos(a), R * math.sin(a) * 0.55, z), m, seg=12, scale=(0.55, 1.0, 0.25))
            p.rotation_euler = (math.radians(tilt), 0, a + math.pi / 2)
            k.tag(p, "lotus")
    k.tag(k.cyl("seat_base", 0.85, 0.25, (0, 0, -0.35), k.mat("base_charcoal", (0.06, 0.05, 0.045), 0.9), seg=32), "lotus")
    # glowing negative-space halo + flame arch (prabhavali) on the parchment
    k.tag(k.disc("halo_disc", 1.05, (0, 1.1, 1.45), k.emission("halo_bone", (1.0, 0.86, 0.62), 1.6), rot=(90, 0, 0)), "halo")
    k.tag(k.torus("halo_ring", 1.1, 0.03, (0, 1.08, 1.45), k.emission("halo_ochre", (0.9, 0.45, 0.12), 2.5), rot=(90, 0, 0),
                  seg=96, minor=6), "halo")
    fl = k.emission("flame_paint", (0.95, 0.3, 0.05), 2.2)
    fl2 = k.emission("flame_ochre", (1.0, 0.62, 0.15), 2.0)
    for i in range(17):
        a = math.radians(-20 + i * 220 / 16)
        base = (1.25 * math.cos(a), 1.05, 1.45 + 1.25 * math.sin(a))
        d = (math.cos(a), 0, math.sin(a))
        L = 0.42 if i % 2 else 0.3
        tip = (base[0] + d[0] * L + 0.06 * d[2], 1.05, base[2] + d[2] * L - 0.06 * d[0])
        mid = (base[0] + d[0] * L * 0.5, 1.05, base[2] + d[2] * L * 0.5)
        k.tag(k.ribbon(f"flame{i}", [base, mid, tip], [0.2, 0.15, 0.0], fl if i % 2 else fl2, up=(0, 1, 0)), "flames")
    k.light("AREA", (-2.5, -4.5, 3.0), color=(1.0, 0.72, 0.42), energy=900, size=3, target=(0, 0, 1.0))
    k.light("POINT", (0, 0.6, 1.5), color=(1.0, 0.55, 0.2), energy=150, size=0.5)
    k.camera((0, -6.0, 1.15), (0, 0, 1.15), lens=50)
    k.post(kuwahara=6, grain=0.04, vignette=0.55, saturation=1.05, contrast=8)
