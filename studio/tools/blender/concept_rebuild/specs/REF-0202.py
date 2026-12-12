"""REF-0202 (reel: beat-synced black-and-white strobe montage of a pencil-drawn Karna portrait, its inverted
glowing-armour negative and monochrome battle panels, with serif typography) as a Mahabharata promo frame for EP01:
one 'held' frame of the strobe. Upper two thirds: a chest-up, front-facing pencil/ink-hatched portrait of Karna (the
one rig, re-skinned with an emission hatch shader) on grainy paper, right of centre, with kundala earrings, crown band
and a solar kavacha sun-disc engraved on his chest. Lower third: the inverted negative flash, a black panel holding a
baked copy of the same pose in white-hot outline with sun rays. Our own serif title 'KARNA' (not the reel's text). 9:16."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Karna pencil portrait and its inverted kavacha flash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Chest-up front-facing pencil portrait of Karna, right of centre", src="start_beats / shot_scale",
         tags=["karna"], min=0.12),
    dict(item="Kundala earrings and crown / headband", src="blender_tasks", tags=["kundala"], min=0.0006),
    dict(item="Solar kavacha armour lines on the chest", src="blender_tasks / lighting", tags=["kavacha"], min=0.004),
    dict(item="Inverted negative flash: black frame with white-glowing Karna", src="middle_beats / vfx_elements",
         tags=["negative"], min=0.04, where="bottom"),
    dict(item="Bold serif typography overlay", src="vfx_elements / start_beats", tags=["title"], min=0.004),
    dict(item="Stark white paper ground behind the portrait", src="palette / middle_beats", tags=["paper"], min=0.2),
    dict(item="Front-facing portrait lock with a long lens", src="camera_angle", cam=dict(lens_min=60)),
    dict(item="Graphic black-and-white ink contrast, inverted glow for the kavacha; pure black, paper white, charcoal "
              "greys only", src="lighting / palette / art_style", visual=True),
]
VISUAL = {
    7: "partial: strictly black, paper white and charcoal greys with hard graphic contrast between the paper portrait and the black negative panel, a crisp ink sun-disc kavacha and kundala; but the hatch shader prints light, so Karna reads more as a pale grey statue than a dense pencil drawing, and the negative figure is a thin white rim outline rather than glowing armour",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent2 as a2
    import _agent4 as a4
    import _agent5 as a5
    rnd = random.Random(202)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.9, 0.9, 0.9), horizon=(0.9, 0.9, 0.9), ground=(0.9, 0.9, 0.9), strength=1.0)
    cam = (-0.13, -3.4, 1.27)

    # ---------------------------------------------------------------- paper
    paper = a5.paper_mat("paper_m", color=(0.93, 0.92, 0.89), strength=1.0, grain=0.08)
    pp = k.plane("paper", 6, 6, (0, 1.2, 1.4), paper, rot=(90, 0, 0))
    k.tag(pp, "paper")

    # ---------------------------------------------------------------- Karna, pencil-hatched
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="stand", tag_name="karna")
    bpy.context.view_layer.update()
    neg_meshes = a5.bake_hero(h)          # posed copy for the negative panel, before the re-skin
    ink = a4.ink_hatch_mat("pencil", light_dir=(-0.5, -0.6, 0.6), tone=0.05, scale=70.0, ao=0.6,
                           paper=(0.93, 0.92, 0.89), ink=(0.05, 0.05, 0.055))
    a2.reskin_hero(h, ink)
    head = a5.bone_world(h, "head")
    head_t = a5.bone_world(h, "head", tail=True)
    chest = a5.bone_world(h, "chest", tail=True)
    hc = (head + head_t) / 2
    line = k.emission("pencil_line", (0.04, 0.04, 0.045), 1.0)
    J = []
    for sx in (-1, 1):
        J.append(k.torus(f"kundala{sx}", 0.028, 0.006, (hc.x + sx * 0.085, hc.y - 0.0, hc.z - 0.07), line, rot=(90, 0, 0),
                         seg=32, minor=6))
        J.append(k.sphere(f"kundala_drop{sx}", 0.012, (hc.x + sx * 0.085, hc.y - 0.0, hc.z - 0.105), line, seg=8))
    J.append(k.torus("crown_band", 0.105, 0.008, (hc.x, hc.y, hc.z + 0.02), line, seg=48, minor=6, scale=(1, 1.1, 1)))
    for o in J:
        k.tag(o, "kundala")
    # solar kavacha: engraved sun disc with rays on the breastplate
    K = []
    c = Vector((hc.x, hc.y - 0.22, hc.z - 0.42))     # breastbone, in front of the shirt (bone-based spot sat inside the torso)
    for r in (0.05, 0.075):
        K.append(k.torus(f"kav_ring{r}", r, 0.006, tuple(c), line, rot=(90, 0, 0), seg=48, minor=4))
    for i in range(12):
        a = 2 * math.pi * i / 12
        p0 = c + Vector((math.cos(a) * 0.085, 0, math.sin(a) * 0.085))
        p1 = c + Vector((math.cos(a) * 0.14, -0.005, math.sin(a) * 0.14))
        K.append(k.ribbon(f"kav_ray{i}", [p0, p1], [0.012, 0.004], line, up=(0, 1, 0)))
    for o in K:
        k.tag(o, "kavacha")

    # ---------------------------------------------------------------- inverted negative panel (lower third)
    black = k.emission("neg_black", (0.0, 0.0, 0.0), 1.0)
    py = -1.55                                     # panel plane, 1.85 m in front of the camera
    panel = k.plane("neg_panel", 1.2, 0.29, (cam[0], py, cam[2] - 0.255), black, rot=(90, 0, 0))
    rim = a1.rim_outline_mat("neg_rim", core=(0.0, 0.0, 0.0), rim=(0.55, 0.55, 0.55), edge=(1.0, 1.0, 1.0), strength=3.0)
    neg = a5.place_baked(neg_meshes, (cam[0] + 0.12, py - 0.02, cam[2] - 0.395), face=0, name="neg_karna", scale=0.15, m=rim)
    N = [panel] + list(neg.children)
    ray_m = k.emission("neg_ray", (0.85, 0.85, 0.85), 1.5)
    sc = Vector((cam[0] + 0.12, py - 0.015, cam[2] - 0.255))
    for i in range(18):
        a = 2 * math.pi * i / 18
        L = min(0.5, 0.135 / max(abs(math.sin(a)), 1e-3))      # keep every ray inside the black panel
        N.append(k.ribbon(f"neg_ray{i}", [sc + Vector((math.cos(a) * 0.06, 0, math.sin(a) * 0.06)),
                                          sc + Vector((math.cos(a) * L, 0, math.sin(a) * L))], [0.004, 0.0], ray_m,
                          up=(0, 1, 0)))
    for o in N:
        k.tag(o, "negative")
    # thin white frame line between the panels
    edge = k.plane("panel_edge", 1.2, 0.006, (cam[0], py - 0.001, cam[2] - 0.11), k.emission("edge_m", (1, 1, 1), 1.0),
                   rot=(90, 0, 0))
    k.tag(edge, "negative")

    # ---------------------------------------------------------------- serif title, top left on the paper
    t = a4.text_mesh(k, "KARNA", (cam[0] - 0.085, py, cam[2] + 0.31), 0.055, k.emission("title_m", (0.02, 0.02, 0.02), 1.0),
                     "title")
    k.tag(t, "title")

    k.camera(cam, (cam[0], 0, cam[2]), lens=85)
    k.post(bloom=0.15, vignette=0.1, saturation=0.0, contrast=12, grain=0.04)
