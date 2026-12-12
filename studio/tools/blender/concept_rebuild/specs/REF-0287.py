"""REF-0287 as a Mahabharata frame (9:16): the last day at Kurukshetra. Arjuna (rig) at full draw, waist-up, framed by
the big carved bronze chariot wheel behind him; beyond, Karna's chariot faces off across the pale dusty plain, and a
green Nagastra serpent trail arcs in under a pale blue sky toward a blue counter-flash. Diffused dusty afternoon light."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Arjuna before the chakra: Nagastra on the last day"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna drawing his bow, waist-up", src="start_beats / camera_angle", tags=["arjuna"], min=0.08),
    dict(item="Large carved chariot wheel framing him from behind", src="camera_angle / blender_tasks", tags=["wheel"],
         min=0.06),
    dict(item="Opposing chariot on the dusty plain", src="start_beats / middle_beats", tags=["chariots"], min=0.004),
    dict(item="Neon-green serpent arrow trail and blue counter-flash", src="vfx_elements", tags=["nagastra"], min=0.005),
    dict(item="Dusty beige sand plain", src="palette", tags=["ground"], min=0.04, where="bottom"),
    dict(item="Waist-up medium portrait", src="shot_scale", cam=dict(lens_min=30, lens_max=70)),
    dict(item="Diffused dusty afternoon light, pale blue sky, warm sand bounce", src="lighting / palette", visual=True),
]
VISUAL = {
    6: "partial: soft diffuse daylight, pale blue-grey sky, beige sand and bronze wheel read right; the green Nagastra trail is pale (mist) and the sky is greyer than pale blue; Arjuna is cut at the left edge and the wheel looks plain rather than carved",
}


def build(k):
    import _agent1 as A1
    rnd = random.Random(287)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.48, 0.82), horizon=(0.72, 0.78, 0.82), ground=(0.5, 0.42, 0.32), strength=1.3)
    k.sun(azimuth=35, elevation=38, color=(1.0, 0.9, 0.75), strength=2.6)
    k.ground(size=600, c1=(0.48, 0.38, 0.26), c2=(0.66, 0.55, 0.4), scale=0.4)
    # carved bronze chakra wheel behind Arjuna (chariot side), with a rut of churned sand
    bronze = k.mat("bronze", (0.5, 0.3, 0.12), rough=0.45, metal=0.8)
    wood = k.mat_noise("carved_wood", (0.18, 0.1, 0.05), (0.35, 0.2, 0.1), scale=12, rough=0.7, bump=0.8)
    w = k.wheel((0.15, 1.3, 1.4), r=1.32, spokes=16, m=wood, rim_m=bronze, face=90, name="chakra")
    for o in (w if isinstance(w, (list, tuple)) else [w]):
        k.tag(o, "wheel")
    for i in range(32):
        a = 2 * math.pi * i / 32
        k.tag(k.sphere(f"boss{i}", 0.05, (0.15 + math.cos(a) * 1.14, 1.22, 1.4 + math.sin(a) * 1.14), bronze, seg=8), "wheel")
    k.tag(k.torus("hub_ring", 0.28, 0.06, (0.15, 1.2, 1.4), bronze, rot=(90, 0, 0)), "wheel")
    k.tag(k.box("chassis", (3.0, 1.6, 0.25), (1.4, 2.1, 1.15), wood), "wheel")
    # Arjuna at full draw, three-quarter front, aiming into the plain at screen right across the plain
    h = k.hero("arjuna", (-0.25, 0, 0), face=30, pose_name="bow_full_draw", tag_name="arjuna")
    A1.drawn_bow(k, h, tag_name="arjuna")
    # opposing chariot (Karna's) far across the plain + a few riders
    for name, loc, face in (("krk_rank_chariot_red", (13, 55, 0), 200), ("krk_horse_team", (11, 51, 0), 200),
                            ("krk_rank_chariot", (-12, 70, 0), 160)):
        k.tag(k.kit(name, loc, face=face), "chariots")
    # Nagastra: green serpent trail arcing in from the far chariot, blue burst where it is intercepted
    gm = k.emission("naga_m", (0.25, 1.0, 0.35), 3.0)
    p0 = (12, 53, 3.0); p2 = (2.6, 24, 5.8)
    pts = [(p0[0] + (p2[0] - p0[0]) * t + 0.8 * math.sin(t * 12), p0[1] + (p2[1] - p0[1]) * t,
            p0[2] + (p2[2] - p0[2]) * t + 14.0 * math.sin(math.pi * t) ** 0.7 + 0.5 * math.cos(t * 12)) for t in [i / 30 for i in range(31)]]
    for up in ((0, 0, 1), (1, 0, 0)):
        o = k.ribbon(f"naga_trail_{up[0]}", pts, [0.15 + 0.45 * (i / 30) for i in range(31)], gm, up=up)
        o.visible_shadow = False; k.tag(o, "nagastra")
    k.tag(k.sphere("naga_head", 0.45, p2, k.emission("naga_head_m", (0.3, 1.0, 0.4), 4), seg=12, scale=(1.6, 0.8, 0.7)),
          "nagastra")
    bm = k.emission("blue_flash", (0.45, 0.75, 1.0), 4)
    c = (p2[0] + 0.8, p2[1] - 0.6, p2[2] + 0.2)
    for i in range(14):
        a = 2 * math.pi * i / 14 + rnd.uniform(-0.1, 0.1)
        L = rnd.uniform(1.5, 3.2)
        k.tag(k.ribbon(f"flash{i}", [c, (c[0] + math.cos(a) * L, c[1], c[2] + math.sin(a) * L)], [0.28, 0.0], bm,
                       up=(0, 1, 0)), "nagastra")
    k.tag(k.motes((0.5, 2, 0.4), (4, 3, 0.4), n=80, r=(0.01, 0.03), color=(0.75, 0.62, 0.45), strength=0.6, seed=2,
                  name="dust_motes"), "ground")
    k.light("AREA", (-2.5, -3, 2.5), color=(1.0, 0.88, 0.72), energy=180, size=3, target=(0, 0, 1.3))
    k.light("AREA", (0, -1.5, -0.2), color=(0.9, 0.75, 0.55), energy=40, size=3, target=(0, 0, 1.2))
    k.camera((-0.12, -2.5, 1.4), (0.15, 3, 1.95), lens=40)
    k.post(mist=(25, 160, (0.8, 0.76, 0.68), 0.25), bloom=0.3, contrast=6, saturation=0.95, vignette=0.2)
