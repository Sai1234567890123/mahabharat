"""CON-0274 Tholu Bommalata (Andhra leather shadow puppetry) proscenium stage: wide flat orthographic/telephoto
theatrical stage shot of articulated stark shadow-black puppets with visible bamboo control sticks, backlit by a
glowing crimson-orange to golden-saffron shadow screen inside an ornate gilded gold filigree proscenium."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Tholu Bommalata Stage: Articulated Shadow Puppets in Gold Proscenium"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Articulated stark black shadow puppets centered on the stage", src="original_shot_description / lighting_plan", tags=["puppets"], min=0.08, where="center"),
    dict(item="Ornate gilded gold filigree proscenium arch framing the stage edges", src="original_shot_description / lighting_plan", tags=["proscenium"], min=0.14, where="edges"),
    dict(item="Intense warm backlit crimson-orange to golden-saffron shadow screen", src="lighting_plan", tags=["screen"], min=0.40),
    dict(item="Visible bamboo puppet control sticks descending to the stage sill", src="camera_plan", tags=["sticks"], min=0.003),
    dict(item="Flat telephoto/orthographic theatrical stage camera", src="camera_plan", cam=dict(lens_min=65)),
    dict(item="Stark shadow black, gilded gold filigree borders, fiery vermilion, and warm saffron-amber backlight", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def _shadow_screen_mat():
    import bpy
    m = bpy.data.materials.new("tholu_screen")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "QUADRATIC_SPHERE"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    mp.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], grad.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.75, 0.06, 0.02, 1.0)
    el[1].position, el[1].color = 0.9, (1.0, 0.65, 0.08, 1.0)
    mid = el.new(0.45)
    mid.color = (0.95, 0.25, 0.03, 1.0)
    nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 2.6
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def _puppet_archer(k, loc, black_m, rivet_m, name="puppet_hero"):
    x, y, z = loc
    P = [
        k.box(name + "_skirt", (1.1, 0.04, 1.5), (0, 0, 1.25), black_m),
        k.box(name + "_torso", (0.75, 0.04, 1.0), (0, 0, 2.45), black_m),
        k.sphere(name + "_head", 0.32, (0.12, 0, 3.25), black_m, seg=14, scale=(1.0, 0.15, 1.15)),
        k.cyl(name + "_mukut", 0.24, 0.85, (0.08, 0, 3.5), black_m, seg=10, r2=0.04),
        k.cyl(name + "_leg_l", 0.14, 0.75, (-0.35, 0, 0.1), black_m, seg=8, rot=(0, -18, 0)),
        k.cyl(name + "_leg_r", 0.14, 0.75, (0.35, 0, 0.1), black_m, seg=8, rot=(0, 20, 0)),
        # articulated bow & draw arms
        k.ribbon(name + "_arm_f", [(0.3, 0, 2.75), (1.05, 0, 2.85), (1.65, 0, 2.95)], [0.22, 0.18, 0.14], black_m, up=(0, 1, 0)),
        k.ribbon(name + "_arm_b", [(-0.25, 0, 2.75), (-0.75, 0, 2.9), (-0.15, 0, 3.05)], [0.22, 0.18, 0.14], black_m, up=(0, 1, 0)),
        k.bow((1.65, -0.02, 2.95), h=2.4, m=black_m, rot=(0, 0, 180), string_m=black_m, name=name + "_bow", draw=0.45),
        k.arrow((-0.1, -0.03, 2.95), (2.35, -0.03, 2.98), r=0.03, m=black_m, head_m=black_m, name=name + "_arrow"),
    ]
    # bright gold/gem joint rivets typical of Tholu Bommalata leather cutouts
    for jx, jz in ((0.3, 2.75), (-0.25, 2.75), (1.05, 2.85), (0.08, 3.65), (0.0, 2.35)):
        P.append(k.disc(name + f"_riv_{jx}_{jz}", 0.06, (jx, -0.03, jz), rivet_m, rot=(90, 0, 0), seg=12))
    o = k.join(P, name)
    o.location = (x, y, z)
    return o


def _puppet_demon(k, loc, black_m, rivet_m, name="puppet_foe"):
    x, y, z = loc
    P = [
        k.box(name + "_skirt", (1.35, 0.04, 1.65), (0, 0, 1.3), black_m),
        k.box(name + "_torso", (1.1, 0.04, 1.25), (0, 0, 2.65), black_m),
        k.sphere(name + "_head", 0.44, (-0.1, 0, 3.62), black_m, seg=14, scale=(1.1, 0.15, 1.1)),
        k.cyl(name + "_crown", 0.34, 0.95, (-0.08, 0, 3.95), black_m, seg=10, r2=0.06),
        k.cyl(name + "_leg_l", 0.18, 0.8, (-0.42, 0, 0.05), black_m, seg=8, rot=(0, -22, 0)),
        k.cyl(name + "_leg_r", 0.18, 0.8, (0.42, 0, 0.05), black_m, seg=8, rot=(0, 16, 0)),
    ]
    for sx in (-1, 1):
        P.append(k.ribbon(name + f"_arm{sx}", [(sx * 0.45, 0, 2.95), (sx * 1.15, 0, 3.45), (sx * 1.35, 0, 4.1)],
                          [0.24, 0.2, 0.15], black_m, up=(0, 1, 0)))
        P.append(k.cyl(name + f"_horn{sx}", 0.08, 0.55, (-0.1 + sx * 0.35, 0, 3.85), black_m, seg=8, r2=0.01, rot=(0, sx * -35, 0)))
    P.append(k.cyl(name + "_gada", 0.06, 1.6, (-1.35, -0.02, 3.3), black_m, seg=10, rot=(0, 20, 0)))
    P.append(k.sphere(name + "_gada_h", 0.35, (-1.85, -0.02, 4.75), black_m, seg=12, scale=(1.0, 0.18, 1.2)))
    for jx, jz in ((-0.45, 2.95), (0.45, 2.95), (-1.15, 3.45), (1.15, 3.45), (-0.1, 3.65)):
        P.append(k.disc(name + f"_riv_{jx}_{jz}", 0.065, (jx, -0.03, jz), rivet_m, rot=(90, 0, 0), seg=12))
    o = k.join(P, name)
    o.location = (x, y, z)
    return o


def build(k):
    import _agent4 as a4
    k.render_setup(samples=16, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.01, 0.01), horizon=(0.15, 0.04, 0.01), ground=(0.02, 0.01, 0.01), strength=0.8)
    # intense warm crimson-orange to saffron backlit shadow screen
    scr_m = _shadow_screen_mat()
    scr = k.plane("shadow_screen", 17.0, 10.5, (0, 2.5, 2.8), scr_m, rot=(90, 0, 0))
    k.tag(scr, "screen")
    # ornate gilded gold filigree proscenium framing all 4 edges of the stage
    gold_m = k.mat_noise("proscenium_gold", (0.58, 0.38, 0.08), (0.95, 0.72, 0.18), scale=5.0, rough=0.25, metal=0.92, bump=0.35)
    pro = [
        k.box("pro_left", (2.2, 0.6, 10.5), (-6.8, 0.2, 2.8), gold_m),
        k.box("pro_right", (2.2, 0.6, 10.5), (6.8, 0.2, 2.8), gold_m),
        k.box("pro_top", (16.0, 0.7, 1.5), (0, 0.2, 6.75), gold_m),
        k.box("pro_bot", (16.0, 0.7, 1.2), (0, 0.2, -1.0), gold_m),
        k.pillar((-5.6, 0.1, -0.4), h=6.4, r=0.38, m=gold_m, bands=6, name="pro_col_l"),
        k.pillar((5.6, 0.1, -0.4), h=6.4, r=0.38, m=gold_m, bands=6, name="pro_col_r"),
        k.arch((-5.4, 0.1, 4.9), (5.4, 0.1, 4.9), 1.35, 0.45, gold_m, name="pro_torana", seg=20, pointed=1.0),
        a4.scroll_band(k, -5.6, 5.6, -0.1, 5.85, 0.8, gold_m, name="top_filigree"),
        a4.scroll_band(k, -5.6, 5.6, -0.1, -0.45, 0.8, gold_m, name="bot_filigree"),
    ]
    for o in pro:
        k.tag(o, "proscenium")
    # articulated stark shadow-black puppets
    black_m = k.silhouette_mat("puppet_black", (0.008, 0.006, 0.006))
    rivet_m = k.emission("leather_filigree", (1.0, 0.55, 0.08), 3.0)
    p1 = _puppet_archer(k, (-2.15, 1.1, 0.1), black_m, rivet_m, name="rama_puppet")
    p2 = _puppet_demon(k, (2.25, 1.1, 0.0), black_m, rivet_m, name="ravana_puppet")
    for o in (p1, p2):
        k.tag(o, "puppets")
    # visible bamboo control sticks extending from puppet limbs down behind the bottom stage sill
    stick_m = k.silhouette_mat("bamboo_stick", (0.015, 0.012, 0.01))
    stks = []
    for i, (sx, sz) in enumerate([(-2.15, 2.4), (-1.1, 2.85), (-0.5, 2.95), (2.25, 2.6), (0.95, 3.9), (3.55, 3.9)]):
        stks.append(k.cyl(f"stick{i}", 0.028, sz + 1.2, (sx, 1.05, -1.1), stick_m, seg=8))
    for o in stks:
        k.tag(o, "sticks")
    k.light("AREA", (0.0, -4.5, 2.8), color=(1.0, 0.78, 0.42), energy=900, size=8.0, target=(0, 0.2, 2.8))
    k.camera((0.0, -14.5, 2.65), (0.0, 1.2, 2.65), lens=80)
    k.post(posterize=12, ink=0.5, ink_color=(0.02, 0.01, 0.01), bloom=0.35, bloom_threshold=1.3,
           vignette=0.25, contrast=12, saturation=1.15)
