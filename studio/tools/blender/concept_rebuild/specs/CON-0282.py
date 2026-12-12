"""CON-0282 Dwaraka harbour, painterly isometric diorama: elevated ~40 degree 3/4 bird's-eye over a cut-stone quay
(left) and cerulean-teal harbour water (right). A honey-oak merchant ship with a cream sail is moored along the quay,
a timber cargo crane swings a bale, dockworkers carry terracotta amphorae over a gangplank, rope coils, pot stacks and
bales litter the slabs. Terracotta-roofed warehouses, thatched sheds, palms and a sandstone gopuram behind.
Warm golden low sun across the stone vs cool water."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Dwaraka harbour quay diorama"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Cut-stone harbour quay paved with sandstone-grey slabs", src="description / palette", tags=["quay"], min=0.12),
    dict(item="Wooden merchant ship moored at the quay", src="description", tags=["ship"], min=0.05),
    dict(item="Dockworkers on the quay and gangplank", src="description", tags=["workers"], min=0.004),
    dict(item="Everyday props: coiled ropes, clay pots, cargo crane, gangplank", src="camera", tags=["props"], min=0.01),
    dict(item="Cool cerulean-teal harbour water", src="lighting / palette", tags=["water"], min=0.08),
    dict(item="Elevated high-angle ~40 degree isometric overview", src="camera / style", cam=dict(pitch_max=-30, z_min=15)),
    dict(item="Warm golden sun across the stone vs cool cerulean water; terracotta, honey-oak, thatch gold",
         src="lighting / palette", visual=True),
    dict(item="Painterly 2.5D storybook diorama look, prop-dense and lived-in", src="style", visual=True),
]
VISUAL = {6: "pass: warm golden low sun and long shadows on sandstone paving against cool cerulean-teal water; terracotta roofs and amphorae, honey-oak hull, thatch-gold cargo; sail is near white",
          7: "partial: kuwahara painterly diorama, prop-dense quay with crane, gangplank and pot stacks; dockworkers are tiny primitives, the gopuram falls outside the frame and there is no sky or horizon"}


def hull(k, loc, L, B, D, wood, rim, name="ship"):
    """open merchant hull along +Y: half ellipsoid shell, deck, gunwale, raised prow/stern, mast, yard and sail"""
    import bmesh
    import bpy
    x, y, z = loc
    h = k.sphere(name + "_hull", 1.0, (0, 0, 0), wood, seg=40, scale=(B / 2, L / 2, D))
    bpy.context.view_layer.objects.active = h
    h.data.transform(h.matrix_basis); h.matrix_basis.identity()
    bm = bmesh.new(); bm.from_mesh(h.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.001], context="VERTS")
    for v in bm.verts:                       # sheer: ends rise
        t = abs(v.co.y) / (L / 2)
        v.co.z += 0.9 * t ** 3 * D
    bm.to_mesh(h.data); bm.free()
    sd = h.modifiers.new("solid", "SOLIDIFY"); sd.thickness = 0.12
    P = [h]
    dk = k.box(name + "_deck", (B * 0.86, L * 0.8, 0.12), (0, 0, -0.35), k.mat("deck", (0.42, 0.26, 0.12), rough=0.8))
    P.append(dk)
    P.append(k.torus(name + "_rim", 1.0, 0.08, (0, 0, 0.0), rim, seg=48, minor=6, scale=(B / 2, L / 2 * 0.98, 1)))
    for sy in (-1, 1):
        P.append(k.cyl(f"{name}_post{sy}", 0.22, 3.2, (0, sy * L * 0.47, 0.2), rim, seg=8, r2=0.08, rot=(sy * 35, 0, 0)))
    mast_m = k.mat("mast", (0.3, 0.18, 0.08), rough=0.7)
    P.append(k.cyl(name + "_mast", 0.2, 13.0, (0, 0, -0.4), mast_m, seg=10, r2=0.12))
    P.append(k.cyl(name + "_yard", 0.12, 10.0, (-5.0, 0, 10.5), mast_m, seg=8, rot=(0, 90, 0)))
    sail_m = k.mat("sail", (0.86, 0.76, 0.56), rough=0.9)
    sail = k.plane(name + "_sail", 9.4, 7.5, (0, 0.5, 6.8), sail_m, rot=(90, 0, 0))
    sub = sail.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.subdivision_type = "SIMPLE"
    P.append(sail)
    P.append(k.box(name + "_stripe", (9.4, 0.05, 0.9), (0, 0.44, 8.2), k.mat("sail_stripe", (0.7, 0.2, 0.06), rough=0.9)))
    P.append(k.box(name + "_cabin", (B * 0.6, 3.0, 1.6), (0, -L * 0.3, 0.4), k.mat("thatch", (0.62, 0.45, 0.16), rough=0.95)))
    g = k.join(P, name)
    g.location = (x, y, z)
    return g


def amphora(k, loc, s, m, name):
    x, y, z = loc
    return k.join([k.sphere(name + "_b", 0.28 * s, (x, y, z + 0.32 * s), m, seg=12, scale=(1, 1, 1.2)),
                   k.cyl(name + "_n", 0.1 * s, 0.25 * s, (x, y, z + 0.6 * s), m, seg=8, r2=0.14 * s),
                   k.cyl(name + "_f", 0.08 * s, 0.1 * s, (x, y, z), m, seg=8)], name)


def worker(k, a4, loc, face, pose, skin, cloth, name):
    J = dict(pelvis=(0, 0, 0.95), chest=(0, 0, 1.33), head=(0, 0, 1.62), pL=(-0.1, 0, 0.9), kL=(-0.11, -0.05, 0.5),
             fL=(-0.11, -0.02, 0.06), pR=(0.1, 0, 0.9), kR=(0.11, 0.08, 0.5), fR=(0.11, 0.18, 0.06),
             sL=(-0.21, 0, 1.42), sR=(0.21, 0, 1.42))
    if pose == "carry":                      # pot on the head, both hands up
        J.update(eL=(-0.3, 0, 1.68), hL=(-0.1, 0, 1.86), eR=(0.3, 0, 1.68), hR=(0.1, 0, 1.86))
    elif pose == "haul":                     # leaning on a rope, arms forward
        J.update(chest=(0, -0.18, 1.3), head=(0, -0.3, 1.55), eL=(-0.2, -0.4, 1.25), hL=(-0.12, -0.65, 1.2),
                 eR=(0.2, -0.4, 1.25), hR=(0.12, -0.65, 1.2))
    else:
        J.update(eL=(-0.27, 0, 1.15), hL=(-0.27, 0, 0.9), eR=(0.27, -0.1, 1.15), hR=(0.27, -0.2, 0.95))
    o = a4.figure(k, J, skin, cloth=cloth, name=name)
    parts = [o]
    if pose == "carry":
        parts.append(amphora(k, (0, 0, 1.86), 0.8, k.mat("terracotta", (0.55, 0.2, 0.08), rough=0.8), name + "_pot"))
    o = k.join(parts, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(282)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.42, 0.7), horizon=(0.85, 0.72, 0.5), ground=(0.3, 0.3, 0.3), strength=0.55)
    k.sun(azimuth=-55, elevation=28, color=(1.0, 0.76, 0.45), strength=3.3)

    # water: cerulean-teal with ripple bump, under everything
    water = k.mat_noise("harbour", (0.02, 0.16, 0.26), (0.05, 0.3, 0.38), scale=1.2, rough=0.12, bump=0.25)
    k.tag(k.plane("water", 400, 400, (0, 0, -0.05), water), "water")
    # quay: cut-stone slab block, top at z=1.6, edge at x=0; brick texture for the paving joints
    sm = bpy.data.materials.new("paving")
    nt = sm.node_tree
    bs = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick"); tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.4
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["Factor"].default_value = 0.35
    for n_, v in (("Scale", 0.35), ("Mortar Size", 0.015), ("Brick Width", 1.0), ("Row Height", 0.5)):
        br.inputs[n_].default_value = v
    br.inputs["Color1"].default_value = (0.3, 0.25, 0.19, 1); br.inputs["Color2"].default_value = (0.4, 0.32, 0.22, 1)
    br.inputs["Mortar"].default_value = (0.16, 0.14, 0.12, 1)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(br.outputs["Color"], mx.inputs["A"]); nt.links.new(nz.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.85
    k.tag(k.box("quay", (60, 120, 3.0), (-30, 10, 0.1), sm), "quay")
    k.tag(k.box("quay_step", (1.6, 120, 1.5), (0.8, 10, -0.2), sm), "quay")
    for i in range(10):                       # mooring bollards on the quay edge
        k.tag(k.cyl(f"bollard{i}", 0.28, 0.7, (-0.6, -20 + i * 6, 1.6), sm, seg=10, r2=0.22), "props")

    # merchant ship moored along the quay
    wood = k.mat_noise("honey_oak", (0.42, 0.22, 0.08), (0.6, 0.36, 0.14), scale=3.0, rough=0.6, bump=0.2)
    rim = k.mat("rim", (0.3, 0.14, 0.05), rough=0.6)
    k.tag(hull(k, (5.2, 6, 1.4), 22, 6.5, 2.4, wood, rim), "ship")
    # second, smaller boat further out
    k.tag(hull(k, (17, 22, 1.0), 14, 4.2, 1.6, wood, rim, name="ship2"), "ship")

    terra = k.mat("terracotta", (0.55, 0.2, 0.08), rough=0.8)
    terra2 = k.mat("terracotta_b", (0.62, 0.32, 0.14), rough=0.8)
    rope = k.mat("rope", (0.55, 0.42, 0.22), rough=0.95)
    timber = k.mat("timber", (0.36, 0.22, 0.1), rough=0.8)
    # gangplank from quay to deck
    gp = k.box("gangplank", (3.4, 1.3, 0.12), (1.0, 2.0, 1.75), timber, rot=(0, 8, 0))
    k.tag(gp, "props")
    # cargo crane: A-frame + boom + hanging bale
    for sx in (-1, 1):
        k.tag(k.cyl(f"crane_leg{sx}", 0.18, 9.0, (-2.5, 12 + sx * 1.2, 1.6), timber, seg=8, rot=(sx * 8, 0, 0)), "props")
    boom = k.cyl("crane_boom", 0.16, 10.0, (-2.5, 12, 9.8), timber, seg=8, rot=(0, 62, 0))
    k.tag(boom, "props")
    k.tag(k.cyl("crane_rope", 0.04, 8.4, (6.3, 12, 6.1), rope, seg=6), "props")
    k.tag(k.box("crane_bale", (1.3, 1.3, 1.1), (6.3, 12, 5.6), k.mat("bale", (0.7, 0.55, 0.3), rough=0.95)), "props")
    # props on the quay: pot stacks, rope coils, bales, baskets
    for i in range(70):
        x = rnd.uniform(-16, -1.5); y = rnd.uniform(-12, 26)
        if -4 < x < -1 and 10 < y < 14:
            continue
        r = rnd.random()
        if r < 0.5:
            k.tag(amphora(k, (x, y, 1.6), rnd.uniform(0.8, 1.2), terra if rnd.random() < 0.6 else terra2, f"pot{i}"), "props")
        elif r < 0.7:
            k.tag(k.torus(f"coil{i}", 0.45, 0.12, (x, y, 1.72), rope, seg=24, minor=6), "props")
            k.tag(k.torus(f"coilb{i}", 0.32, 0.11, (x, y, 1.9), rope, seg=24, minor=6), "props")
        elif r < 0.9:
            k.tag(k.box(f"bale{i}", (1.1, 0.8, 0.7), (x, y, 1.95), k.mat("bale", (0.7, 0.55, 0.3), rough=0.95),
                        rot=(0, 0, rnd.uniform(0, 90))), "props")
        else:
            k.tag(k.cyl(f"basket{i}", 0.4, 0.5, (x, y, 1.6), k.mat("wicker", (0.6, 0.45, 0.2), rough=0.9), seg=12, r2=0.5), "props")
    # amphora rows on deck
    for i in range(8):
        k.tag(amphora(k, (4.2 + (i % 2) * 1.0, 1 + (i // 2) * 1.0, 1.1), 1.0, terra, f"deckpot{i}"), "props")

    # dockworkers
    skins = [(0.36, 0.2, 0.11), (0.3, 0.17, 0.09), (0.42, 0.25, 0.14)]
    cloths = [(0.85, 0.8, 0.68), (0.75, 0.45, 0.12), (0.6, 0.2, 0.1), (0.85, 0.65, 0.3)]
    spots = [((1.0, 2.0, 1.85), 90, "carry"), ((-1.6, 2.2, 1.6), 90, "carry"), ((-4.0, 3.0, 1.6), 70, "carry"),
             ((-3.4, 11.0, 1.6), -90, "haul"), ((-4.2, 10.6, 1.6), -90, "haul"), ((-7, 6, 1.6), 20, "stand"),
             ((-9, -2, 1.6), 140, "carry"), ((-6, -6, 1.6), 200, "stand"), ((-11, 14, 1.6), 30, "carry"),
             ((-2.2, -4, 1.6), 0, "stand"), ((-13, 3, 1.6), 260, "carry"), ((4.6, 8, 1.1), 180, "stand")]
    for i, (p, f, pose) in enumerate(spots):
        s = k.mat(f"skin{i}", rnd.choice(skins), rough=0.6)
        c = k.mat(f"cloth{i}", rnd.choice(cloths), rough=0.85)
        k.tag(worker(k, a4, p, f, pose, s, c, f"worker{i}"), "workers")

    # warehouses with terracotta roofs, thatched sheds, palms, a gopuram on the far quay
    wall = k.mat_noise("plaster", (0.62, 0.5, 0.36), (0.72, 0.6, 0.44), scale=2.0, rough=0.9, bump=0.1)
    thatch = k.mat("thatch", (0.62, 0.45, 0.16), rough=0.95)
    for i in range(7):
        x = -22 - (i % 2) * 9; y = -14 + i * 7.5
        w, d, h = rnd.uniform(6, 8), rnd.uniform(5, 6.5), rnd.uniform(3.5, 5)
        k.tag(k.box(f"ware{i}", (w, d, h), (x, y, 1.6 + h / 2), wall), "town")
        k.tag(a4.pyramid_roof(k, (x, y, 1.6 + h), base=max(w, d) * 1.05, h=2.4, tiers=4,
                              m=terra if i % 3 else thatch, name=f"roof{i}"), "town")
    k.tag(a4.gopuram(k, (-30, 44, 1.6), 0.55, k.mat_noise("sandstone", (0.62, 0.45, 0.28), (0.75, 0.56, 0.36), scale=1.5),
                     storeys=7, face=90), "town")
    palm_m = k.mat("palm_leaf", (0.12, 0.3, 0.08), rough=0.8)
    for i in range(6):
        a4.palm(k, (-27 + rnd.uniform(-1, 1), -8 + i * 8, 1.6), h=rnd.uniform(9, 12), m=palm_m, seed=i, name=f"palm{i}")
    # smoke wisp from a cooking fire
    k.motes((-15, 20, 4), (2, 2, 3), n=40, r=(0.2, 0.5), color=(0.9, 0.85, 0.8), strength=0.4, seed=2)

    k.camera((16, -22, 27), (-6, 9, 0), lens=32)
    k.post(kuwahara=5, bloom=0.2, vignette=0.2, saturation=1.15, contrast=8,
           mist=(30, 90, (0.85, 0.75, 0.6), 0.25))
