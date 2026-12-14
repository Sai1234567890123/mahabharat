"""CON-0011 Spinning Uttariya Silk Slash Trail (Kurukshetra night camp): a maharathi spins out of a close-quarters spear
thrust, his silk uttariya whipping round him in curved trails with crisp metallic blade arcs, hard rim light on the
silk. Oblique 35 mm tight follow. 2D anime / cel look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Spinning Uttariya Silk Slash Trail"
CHECKLIST = [
    dict(item="Warrior silhouette mid-dodge at the centre", src="description / assets", tags=["warrior"], min=0.04, where="center"),
    dict(item="Curved silk uttariya trails spiralling round him", src="description / animation", tags=["silk"], min=0.03),
    dict(item="Crisp metallic motion arcs (smear blade trails)", src="description / animation", tags=["arcs"], min=0.01),
    dict(item="Attacker's spear thrust he is dodging", src="description", tags=["attacker"], min=0.01),
    dict(item="Night camp behind (tents, distant torches)", src="vfx (nocturnal ambush)", tags=["camp"], min=0.04),
    dict(item="Oblique 35 mm tight follow", src="camera", cam=dict(lens_min=30, lens_max=40)),
    dict(item="High-contrast rim light on the spinning silk", src="lighting", visual=True),
    dict(item="Tense, lethal nocturnal energy, cel-shaded anime look", src="vfx / style", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: cold rim catches the silk edges and the blade arcs read crisp white, but the saffron/crimson silk is half lost in the busy middle", 7: "partial: dark night camp with torches and ink/posterize cel look, tense; a pale washed patch on the ground behind him and the cluttered silhouette make the dodge pose hard to read at thumbnail"}
# a2 fix pass (13 Dec): removed the rig tilt, camera closer (2.5, -3.9), wider silk ribbons, tents pushed back,
# narrower torch spot, dimmer rim, darker ground. Preview 2: auto 6/6, gate pass.


def helix(k, name, c, r0, r1, z0, z1, turns, w0, w1, m, phase=0.0, n=60):
    from mathutils import Vector
    pts, ws = [], []
    for i in range(n + 1):
        t = i / n
        a = phase + 2 * math.pi * turns * t
        r = r0 + (r1 - r0) * t
        pts.append(Vector(c) + Vector((math.cos(a) * r, math.sin(a) * r, z0 + (z1 - z0) * t + 0.15 * math.sin(a * 2))))
        ws.append((w0 + (w1 - w0) * t) * (0.4 + 0.6 * math.sin(math.pi * min(1, t * 1.3)) ** 0.5) + 0.005)
    o = k.ribbon(name, pts, ws, m, up=(0, 0, 1))
    o.visible_shadow = False
    return o


def build(k):
    import _agent1 as a1
    import bpy
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.008, 0.025), horizon=(0.05, 0.05, 0.1), ground=(0.02, 0.015, 0.02), strength=0.5, stars=0.5)
    k.ground(c1=(0.03, 0.025, 0.02), c2=(0.06, 0.045, 0.035), scale=0.6)
    # hero mid-spin, leaning out of the thrust
    h = k.hero("arjuna", (0, 0, 0), face=-35, pose_name="sword_draw", tag_name="warrior")
    bpy.context.view_layer.update()
    blade = k.mat("blade", (0.85, 0.88, 0.95), 0.15, metal=1.0)
    k.tag(k.sword((0.45, -0.45, 1.75), length=1.0, m=blade, rot=(-50, 55, 0), name="hero_sword"), "warrior")
    # silk uttariya: two spiralling ribbons (saffron + crimson), sheen material
    silk = bpy.data.materials.new("silk")
    silk.use_nodes = True
    b = silk.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.35, 0.05, 1)
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Sheen Weight"].default_value = 0.3
    silk2 = k.mat("silk2", (0.7, 0.04, 0.06), 0.35)
    for o in (helix(k, "silk_a", (0, 0, 0), 0.55, 1.5, 1.5, 0.8, 1.3, 0.3, 0.55, silk, phase=0.3),
              helix(k, "silk_b", (0, 0, 0), 0.65, 1.3, 1.2, 2.0, 0.9, 0.22, 0.4, silk2, phase=2.6)):
        k.tag(o, "silk")
    # metallic motion arcs: crisp cyan-white smears around the body
    for i, (r, a0, a1_, rot, w) in enumerate(((1.15, -20, 160, (80, 10, 0), 0.07), (1.45, 150, 300, (60, -20, 30), 0.05))):
        k.tag(k.smear((0, 0, 1.3 + 0.1 * i), r, a0, a1_, width=w, color=(0.75, 0.92, 1.0), strength=5, plane_rot=rot,
                      name=f"arc{i}"), "arcs")
    # attacker: shadow soldier lunging from the left with a spear that just misses
    sil = k.silhouette_mat("attacker_sil", (0.02, 0.015, 0.02))
    at = k.kit("krk_kaurava_soldier", (-1.9, 0.9, 0), face=-110, m=sil)
    k.tag(at, "attacker")
    sp = k.cyl("spear", 0.025, 3.0, (0, 0, 0), k.mat("spear_m", (0.25, 0.2, 0.15), 0.6), seg=6)
    d = Vector((1.0, -0.55, 0.05)).normalized()
    sp.location = Vector((-1.6, 0.8, 1.35)) + d * 1.5
    sp.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    k.tag(sp, "attacker")
    tip = k.cyl("spear_tip", 0.05, 0.3, (0, 0, 0), blade, seg=6, r2=0.0)
    tip.location = Vector((-1.6, 0.8, 1.35)) + d * 3.0
    tip.rotation_euler = sp.rotation_euler
    k.tag(tip, "attacker")
    # night camp behind: tents, torches, embers
    tent = k.kit("krk_war_tent", (-12, 30, 0), face=20, m=k.silhouette_mat("tent_sil", (0.03, 0.025, 0.04)))
    tents = [tent, k.instance(tent, (3, 34, 0), -15), k.instance(tent, (15, 38, 0), -30), k.instance(tent, (-26, 36, 0), 30)]
    for t in tents:
        k.tag(t, "camp")
    pole_m = k.mat("pole_m", (0.12, 0.07, 0.03), 0.8)
    flame_m = k.emission("flame_m", (1.0, 0.55, 0.15), 22)
    for i, (x, y) in enumerate(((-5.5, 14), (-1.0, 17), (6, 19), (-12, 18))):
        pole, flame = a1.mashal(k, (x, y, 2.3), pole_m, flame_m, h=2.3, name=f"camp_torch{i}", energy=250)
        k.tag(pole, "camp"); k.tag(flame, "camp")
    k.tag(a1.embers(k, (-3, 17, 2.5), (9, 3, 2), n=60, seed=3, name="camp_embers", strength=12), "camp")
    # lights: hard cold rim from behind, warm torch key from the side, faint blue fill
    k.light("AREA", (-1.0, 3.5, 3.2), color=(0.6, 0.75, 1.0), energy=500, size=0.6, target=(0, 0, 1.4))   # a2: was 1800, washed ground + silk white
    k.light("SPOT", (3.5, -1.0, 2.6), color=(1.0, 0.55, 0.2), energy=700, size=0.3, target=(0, 0, 1.3), spot=22)
    k.light("AREA", (2, -5, 2), color=(0.3, 0.4, 0.9), energy=60, size=4, target=(0, 0, 1.2))
    k.camera((2.5, -3.9, 1.45), (-0.3, 0.3, 1.2), lens=35, roll=6)
    k.post(mist=(8, 30, (0.05, 0.06, 0.14), 0.4), bloom=0.9, bloom_threshold=0.8, posterize=9, ink=0.9, vignette=0.4,
           saturation=1.15)
