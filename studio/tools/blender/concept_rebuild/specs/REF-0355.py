"""REF-0355 rebuilt as an original Sauptika Parva plate (9:16, 3D lookdev): Ashwatthama's night raid on the sleeping
Pandava camp. Low-angle firelit hero framing: the warrior stands with drawn sword beside a blazing iron brazier,
a hurled torch arcs overhead trailing embers toward the war tents, foot-impact dust at his feet, everything carved
by warm orange firelight against deep black-teal night. The karna rig stands in for Ashwatthama (re-tinted ash
and olive cloak tones; no separate rig exists), with a primitive olive cloak."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Ashwatthama's night raid: brazier fire and the hurled torch"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Low-angle firelit warrior (Ashwatthama) with drawn sword", src="end_beats / camera_angle", tags=["ashwatthama"],
         min=0.05),
    dict(item="Blazing iron fire brazier", src="end_beats / vfx_elements", tags=["brazier"], min=0.015),
    dict(item="Hurled torch arc trailing embers", src="end_beats / vfx_elements", tags=["torch"], min=0.004),
    dict(item="Dark firelit camp tents in silhouette", src="end_beats / mahabharata_application", tags=["camp"], min=0.06),
    dict(item="Foot-impact dust puffs", src="vfx_elements", tags=["dust"], min=0.004),
    dict(item="Low-angle hero framing", src="camera_angle", cam=dict(z_max=1.0, pitch_min=5)),
    dict(item="High-contrast warm orange firelight against deep black-teal night", src="lighting", visual=True),
    dict(item="Earthy ochre/olive cloth, warm skin, crimson/gold accents, blazing orange on pitch-black", src="palette", visual=True),
]
VISUAL = {6: "pass: blazing brazier and hurled torch carve the warrior and the red tents out of near-black night with hard orange light",
          7: "partial: blazing orange on pitch black, ochre/olive tones on the warrior, crimson banner and tents; the night reads black-brown more than black-teal (the teal moon rim barely shows), and the karna rig stands in for Ashwatthama"}


def _flame(k, name, base, h, w, m, seed):
    """stack of tapered emissive tongues (cheap fire, no sim)"""
    rnd = random.Random(seed)
    P = []
    for i in range(7):
        dx, dy = rnd.uniform(-w, w) * 0.5, rnd.uniform(-w, w) * 0.5
        hh = h * rnd.uniform(0.55, 1.0)
        c = k.cyl(f"{name}{i}", w * rnd.uniform(0.35, 0.6), hh, (base[0] + dx, base[1] + dy, base[2]), m, seg=12, r2=0.01)
        c.rotation_euler = (rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), 0)
        P.append(c)
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def build(k):
    import bpy
    import _agent5 as a5
    rnd = random.Random(355)
    k.render_setup(samples=16, style="3d", exposure=0.3)
    cam = (0.6, -5.2, 0.45)
    k.world_sky(zenith=(0.0, 0.012, 0.015), horizon=(0.01, 0.035, 0.04), ground=(0, 0, 0), strength=1.0, stars=0.3)
    k.ground(size=300, c1=(0.05, 0.04, 0.03), c2=(0.12, 0.09, 0.06), scale=0.5, bump=0.5)
    # camp: war tents behind, lit from the front by the fire
    camp = []
    tent_m = k.mat("tent_dark", (0.3, 0.24, 0.15), 0.9)
    tent_r = k.mat("tent_red", (0.4, 0.06, 0.03), 0.9)
    for i, (x, y, f, kind) in enumerate(((-4.5, 6, 20, "krk_war_tent"), (3.8, 8, -25, "krk_war_tent_red"),
                                         (-0.5, 14, 0, "krk_war_tent"), (7.5, 15, -30, "krk_war_tent"),
                                         (-8.5, 13, 30, "krk_war_tent_red"))):
        camp.append(k.kit(kind, (x, y, 0), face=f, m=tent_m if kind == "krk_war_tent" else tent_r))
    pole = k.mat("camp_pole", (0.06, 0.04, 0.02), 0.8)
    camp.append(k.cyl("banner_pole", 0.05, 6.5, (1.6, 5.0, 0), pole, seg=8))
    camp.append(k.box("banner", (1.0, 0.03, 1.4), (2.1, 5.0, 5.6), k.mat("banner_red", (0.5, 0.03, 0.02), 0.8)))
    for o in camp:
        k.tag(o, "camp")
    # the warrior: rig re-tinted ash/olive, sword drawn, plus an olive cloak
    h = k.hero("karna", (-0.3, -0.6, 0), face=-20, pose_name="sword_draw", tag_name="ashwatthama")
    a5.tint_hero(h, (0.42, 0.4, 0.22), fac=0.55)
    bpy.context.view_layer.update()
    cloak_m = k.mat("cloak_olive", (0.17, 0.16, 0.06), 0.85)
    ck = a5.drape(k, "cloak", 0.9, 1.4, (-0.3, -0.38, 0.25), -20, cloak_m, folds=7, depth=0.08)
    k.tag(ck, "ashwatthama")
    hp = a5.hand(h, "R")
    sw = k.sword(tuple(hp), length=1.0, m=k.mat("blade", (0.8, 0.78, 0.75), 0.15, metal=1.0), rot=(0, -25, -20),
                 name="sword")
    k.tag(sw, "ashwatthama")
    # iron brazier with blazing fire, right of the warrior
    iron = k.mat("iron", (0.05, 0.045, 0.04), 0.5, metal=0.8)
    br = [k.cyl("brazier_bowl", 0.45, 0.35, (1.35, -0.2, 0.85), iron, seg=20, r2=0.6)]
    for j in range(3):
        a = 2 * math.pi * j / 3
        br.append(k.cyl(f"brazier_leg{j}", 0.035, 0.9, (1.35 + 0.35 * math.cos(a), -0.2 + 0.35 * math.sin(a), 0), iron, seg=6))
    br.append(k.sphere("brazier_coals", 0.42, (1.35, -0.2, 1.15), k.emission("coals", (1.0, 0.25, 0.03), 4.0), seg=16,
                       scale=(1.2, 1.2, 0.25)))
    fire_hot = k.emission("fire_hot", (1.0, 0.7, 0.25), 6.0)
    fire_red = k.emission("fire_red", (1.0, 0.32, 0.05), 4.0)
    fire_core = k.emission("fire_core", (1.0, 0.92, 0.7), 8.0)
    br.append(a5.fire(k, "brazier_fire", (1.35, -0.45, 1.05), 1.5, 0.9, (fire_red, fire_hot, fire_core), seed=1))
    for o in br:
        k.tag(o, "brazier")
    k.light("POINT", (1.35, -0.5, 1.7), color=(1.0, 0.45, 0.12), energy=700, size=0.4)
    k.light("POINT", (0.7, -1.9, 1.0), color=(1.0, 0.5, 0.18), energy=120, size=0.3)   # fire bounce on his face side
    # hurled torch arcing overhead toward the tents, ember trail behind it
    tp = (-1.6, 3.0, 3.6)
    tr = [k.cyl("torch_shaft", 0.04, 0.7, tp, k.mat("torch_wood", (0.12, 0.06, 0.02), 0.8), seg=8, rot=(0, -60, 0)),
          a5.fire(k, "torch_flame", (tp[0] - 0.3, tp[1] - 0.1, tp[2] + 0.25), 0.6, 0.35, (fire_red, fire_hot, fire_core), seed=3, n=3)]
    pts = [(2.5 - 4.1 * t, -0.5 + 3.5 * t, 1.6 + 2.0 * math.sin(math.pi * t * 0.95)) for t in [i / 12 for i in range(13)]]
    tr.append(k.ribbon("torch_trail", pts, [0.01 + 0.12 * (i / 12) for i in range(13)],
                       k.glow_falloff("trail_m", (1.0, 0.45, 0.1), 1.4, 1.0), up=(0, 1, 0)))
    for o in tr:
        o.visible_shadow = False
        k.tag(o, "torch")
    k.light("POINT", (tp[0] - 0.5, tp[1], tp[2] + 0.4), color=(1.0, 0.5, 0.15), energy=250, size=0.3)
    k.tag(k.motes((0.6, 1.3, 2.4), (2.2, 1.6, 1.4), n=90, r=(0.008, 0.02), color=(1.0, 0.5, 0.12), strength=5.0, seed=4,
                  name="embers"), "torch")
    # foot-impact dust puffs at his feet
    dm = k.mat("dust_puff", (0.32, 0.24, 0.16), 1.0)
    k.tag(a5.blobs(k, "dust", (-0.3, -0.7, 0.06), (0.55, 0.3, 0.05), 16, (0.05, 0.12), dm, seed=6, squash=(1.6, 1.0, 0.6)),
          "dust")
    # cold teal moon rim from behind-left
    k.light("SPOT", (-5, 8, 6), color=(0.25, 0.6, 0.65), energy=1500, size=1.0, target=(-0.3, -0.6, 1.2), spot=30, blend=0.5)
    k.light("SPOT", (6, -2, 9), color=(0.2, 0.5, 0.55), energy=2500, size=1.0, target=(0, 10, 1.5), spot=50, blend=0.6)   # teal moonlight on the tents
    k.camera(cam, (0, 2, 1.9), lens=26)
    k.post(bloom=0.5, bloom_threshold=1.0, vignette=0.35, contrast=14, saturation=1.1)
