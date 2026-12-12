"""REF-0173 anime layout / genga reel as a Mahabharata frame (9:16): a production-layout style astra clash. Arjuna,
seen from behind in the foreground at full draw, looses the Varunastra (cyan water-ice) down a paper-white perspective
grid; Karna, a grey layout block figure far down the corridor, answers with the Agneyastra (orange fire). The two
meet mid-frame in an orange spiral vortex and explosion blobs, jagged cyan ice spikes burst from the floor and grey
rectangular debris slabs fly. Red/blue genga lines and a red camera-push arrow mark the layout grammar."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Varunastra meets Agneyastra: an anime layout of the astra clash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna at full draw in the foreground (tight character plane)", src="mahabharata_application / start_beats", tags=["arjuna"], min=0.03),
    dict(item="Orange fire astra and cyan ice astra clashing", src="start_beats / end_beats / palette", tags=["fire", "ice"], min=0.01),
    dict(item="Orange spiral vortex and erupting explosion blobs at the clash", src="middle_beats / vfx_elements", tags=["vortex"], min=0.01),
    dict(item="Grey layout-block rectangular debris flying", src="start_beats / vfx_elements", tags=["debris"], min=0.01),
    dict(item="Paper-white layout floor with perspective grid lines", src="art_style / start_beats", tags=["paper", "grid"], min=0.008),
    dict(item="Extreme wide low perspective floor layout", src="camera_angle / shot_scale", cam=dict(lens_max=24, z_max=2.0)),
    dict(item="Flat-lit production layout pass with orange/cyan/pink cel-FX colour coding for energy sources", src="lighting", visual=True),
    dict(item="Paper white, graphite and red/blue genga lines, grey blocks, saturated orange fire, cyan ice, pink beam; crisp line art", src="palette / art_style", visual=True),
]
VISUAL = {6: "partial: flat paper-white layout light with cel-flat cyan ice and orange vortex marking the clash; the Agneyastra beam from Karna reads as a dark inked smudge, not saturated orange, and the pink ring barely shows", 7: "partial: paper white, graphite plus red/blue genga grid lines, grey debris blocks and cyan spikes read with crisp ink; orange washes to pale peach under posterize, there is no pencil-sketch texture, and Arjuna is a fully coloured rig rather than a genga line drawing"}


def build(k):
    import math
    import random
    import bpy
    import _s2
    import _agent1
    import _agent4 as S
    from mathutils import Vector
    rnd = random.Random(173)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.78, 0.78, 0.76), horizon=(0.9, 0.89, 0.85), ground=(0.8, 0.79, 0.75), strength=1.0)
    k.sun(azimuth=200, elevation=55, color=(1.0, 1.0, 0.98), strength=2.0)
    # paper floor (slightly below z=0) and the perspective grid drawn on it
    paper = k.mat("paper", (0.86, 0.85, 0.8), 1.0)
    paper.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    k.tag(k.plane("paper", 120, 160, (0, 60, -0.02), paper), "paper")
    graph = k.emission("graphite", (0.16, 0.16, 0.18), 1.0)
    red = k.emission("genga_red", (0.85, 0.08, 0.06), 1.4)
    blue = k.emission("genga_blue", (0.08, 0.2, 0.85), 1.4)
    G = []
    for i, x in enumerate(range(-24, 25, 3)):
        G.append(k.box(f"gy{i}", (0.05, 140, 0.01), (x, 68, 0.0), red if x == 0 else graph))
    for j, y in enumerate([1.5 * (1.22 ** n) for n in range(20)]):
        if y > 45:
            break
        G.append(k.box(f"gx{j}", (60, 0.05, 0.01), (0, y, 0.0), blue if j % 5 == 4 else graph))
    # red camera-push arrow on the floor (layout annotation)
    G.append(k.box("push_shaft", (0.12, 4.0, 0.012), (1.6, 6.0, 0.01), red))
    for sx in (-1, 1):
        a = k.box(f"push_head{sx}", (0.12, 1.0, 0.012), (1.6 + sx * 0.28, 8.2, 0.01), red)
        a.rotation_euler = (0, 0, math.radians(sx * 35))
        G.append(a)
    _s2.tag_all(k, G, "grid")
    # Karna as a grey layout block figure far down the corridor, on a grey plinth
    grey = k.mat("layout_grey", (0.5, 0.5, 0.52), 0.9)
    J = dict(pelvis=(0, 0, 1.0), chest=(0, 0, 1.4), head=(0, 0, 1.72), sR=(-0.22, 0, 1.48), eR=(-0.2, -0.35, 1.45),
             hR=(-0.15, -0.6, 1.5), sL=(0.22, 0, 1.48), eL=(0.25, -0.4, 1.5), hL=(0.1, -0.75, 1.52), pL=(0.1, 0, 0.95),
             kL=(0.2, -0.3, 0.55), fL=(0.25, -0.35, 0.05), pR=(-0.1, 0, 0.95), kR=(-0.15, 0.2, 0.5), fR=(-0.2, 0.35, 0.05))
    karna = S.figure(k, J, grey, name="karna_block", s=1.3)
    karna.location = (-8.0, 30, 4.0)
    karna.rotation_euler = (0, 0, math.radians(30))
    plinth = k.box("plinth", (3.0, 2.5, 4.0), (-8.0, 30, 2.0), grey)
    _s2.tag_all(k, [karna, plinth], "layout")
    # Arjuna at full draw, firing down +Y
    h = k.hero("arjuna", (-1.2, 1.2, 0), face=90, pose_name="bow_full_draw", tag_name="arjuna")
    S.no_hero_subsurf()
    grip, sp = _agent1.drawn_bow(k, h, tag_name="arjuna")
    tip = grip + (grip - sp).normalized() * 0.5
    clash = Vector((0.4, 17.0, 2.6))
    cyan = k.emission("varuna_m", (0.15, 0.9, 1.0), 2.2)
    orange = k.emission("agni_m", (1.0, 0.42, 0.04), 2.4)
    yellow = k.emission("blast_core", (1.0, 0.85, 0.3), 2.6)
    pink = k.emission("pink_beam", (1.0, 0.3, 0.7), 2.2)
    ice = [S.tube(k, [tip, tip.lerp(clash, 0.5) + Vector((0, 0, 0.6)), clash], 0.05, 0.6, cyan, name="varuna_beam")]
    # jagged ice crystal spikes erupting from the floor along the water astra's path
    for i in range(16):
        t = rnd.uniform(0.25, 0.95)
        p = tip.lerp(clash, t)
        x = p.x + rnd.uniform(-2.5, 2.5)
        hgt = rnd.uniform(1.0, 3.2) * (0.5 + t)
        sp_ = k.cyl(f"ice{i}", rnd.uniform(0.18, 0.4), hgt, (x, p.y, 0), cyan, seg=5, r2=0.0,
                    rot=(rnd.uniform(-20, 20), rnd.uniform(-25, 25), 0), smooth=False)
        ice.append(sp_)
    _s2.tag_all(k, ice, "ice")
    kh = Vector((-7.7, 29.2, 6.0))
    fire = [S.tube(k, [kh, kh.lerp(clash, 0.5) + Vector((0, 0, 1.8)), clash], 0.7, 1.6, orange, name="agni_beam")]
    for i in range(7):     # fire-breath puffs along the Agneyastra
        t = 0.15 + 0.11 * i
        p = kh.lerp(clash, t) + Vector((0, 0, 1.8 * 4 * t * (1 - t)))
        fire.append(k.sphere(f"agni_puff{i}", 0.9 + 0.8 * t, tuple(p), orange, seg=12, scale=(1.3, 1, 0.8)))
    for o in fire:
        o.visible_shadow = False
    _s2.tag_all(k, fire, "fire")
    # orange spiral vortex, flat explosion blobs and a pink energy ring at the clash
    V = []
    pts, ws = [], []
    for i in range(60):
        t = i / 59
        a = t * 4.5 * math.pi
        r = 0.3 + 3.2 * t
        pts.append((clash.x + math.cos(a) * r, clash.y - 1.0 - 2.5 * t, clash.z + math.sin(a) * r))
        ws.append(0.15 + 0.5 * t)
    V.append(k.ribbon("vortex", pts, ws, orange, up=(0, 1, 0)))
    for i in range(9):
        off = Vector((rnd.uniform(-2.2, 2.2), rnd.uniform(-1.5, 1.0), rnd.uniform(-1.4, 1.8)))
        V.append(k.sphere(f"blast{i}", rnd.uniform(0.6, 1.5), tuple(clash + off), yellow if i % 3 == 0 else orange, seg=12,
                          scale=(1, 0.6, rnd.uniform(0.7, 1.2))))
    V.append(k.torus("pink_ring", 3.0, 0.12, tuple(clash + Vector((0, -0.5, 0))), pink, rot=(90, 0, 15), seg=48, minor=6))
    for o in V:
        o.visible_shadow = False
    _s2.tag_all(k, V, "vortex")
    # grey rectangular debris slabs flying out of the blast
    D = []
    for i in range(22):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 0.3), rnd.uniform(-0.2, 1))).normalized()
        p = clash + d * rnd.uniform(3.5, 9.0)
        p.z = max(p.z, 0.5)
        s = rnd.uniform(0.3, 1.1)
        b = k.box(f"debris{i}", (s * rnd.uniform(1, 2.2), s * rnd.uniform(0.6, 1.4), s * rnd.uniform(0.3, 0.8)), tuple(p), grey)
        b.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
        D.append(b)
    _s2.tag_all(k, D, "debris")
    k.camera((-2.2, -1.7, 1.5), (0.8, 17.0, 3.6), lens=20)
    k.post(posterize=10, ink=1.0, saturation=1.15, contrast=6, vignette=0.1)
