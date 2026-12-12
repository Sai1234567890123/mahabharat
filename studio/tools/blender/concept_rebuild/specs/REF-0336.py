"""REF-0336 middle beat as a Mahabharata frame (9:16, anime cel look): Krishna Shanti Doot in the Hastinapur sabha.
The iron chains Duryodhana ordered have shattered off Krishna's wrists; blue lightning crackles over his body as he
rises above the ivory marble floor, translucent golden arms sprouting behind him with chakra, conch, mace and lotus,
blazing solar halo rings at his head. Duryodhana stands in black silhouette in the foreground. Low-angle godly
elevation. (The krishna rig is hue-tinted blue over its whole baked texture, so the costume shifts too.)"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Shanti Doot: Krishna Breaks the Chains"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Blue Krishna rising above the court floor, centre frame", src="middle_beats", tags=["krishna"], min=0.03, where="center"),
    dict(item="Translucent golden extra arms holding weapons and a lotus", src="middle_beats / end_beats", tags=["gold_arms"], min=0.01),
    dict(item="Shattered iron chains and blue lightning over his body", src="start_beats / middle_beats", tags=["chains", "lightning"], min=0.002),
    dict(item="Blazing white-gold solar halo rings", src="lighting / middle_beats", tags=["halo"], min=0.004),
    dict(item="Ivory marble pillared Hastinapur sabha", src="start_beats / palette", tags=["hall"], min=0.1),
    dict(item="Duryodhana reacting, black graphic silhouette in the foreground", src="start_beats / lighting", tags=["duryodhana"], min=0.02),
    dict(item="Low-angle godly elevation", src="camera_angle", cam=dict(z_max=1.5, pitch_min=10)),
    dict(item="Warm sunlit marble overtaken by electric-blue rim light; ivory, gold, cobalt blue, cyan, black silhouette", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: ivory marble pillars, gold arms and halo rings, cobalt-violet Krishna, cyan lightning and a hard black Duryodhana silhouette read; the vaulted ceiling posterizes into olive-green patches instead of warm sunlit marble, there are no visible sun shafts, and the blue tint turns the costume violet too"}


def build(k):
    import bpy
    import _agent1 as a1
    import _agent2 as A
    import _agent4 as a4
    rnd = random.Random(336)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.5, 0.45, 0.35), horizon=(0.9, 0.75, 0.5), strength=0.6)
    marble = k.mat_noise("marble", (0.78, 0.72, 0.6), (0.9, 0.86, 0.76), scale=2.0, rough=0.35, bump=0.05)
    wall = k.mat("sabha_wall", (0.6, 0.48, 0.32), 0.6)
    H = k.hall(length=30, width=7, h=9, spacing=5, m=marble, wall_m=wall, roof=True)
    for o in H:
        k.tag(o, "hall")
    k.tag(k.box("floor", (30, 50, 0.2), (0, 12, -0.1), k.mat_noise("floor_m", (0.42, 0.36, 0.28), (0.6, 0.54, 0.44), scale=1.0, rough=0.4, bump=0.05)), "hall")
    cam = Vector((0.0, 2.0, 0.7))
    kc = Vector((0, 8, 1.0))
    h = k.hero("krishna", tuple(kc), face=0, pose_name="levitate", scale=1.9, tag_name="krishna")
    a1.tint_hero(h, (0.05, 0.18, 0.75), fac=0.75)
    chest = kc + Vector((0, 0.3, 1.45 * 1.9))
    head = kc + Vector((0, 0.1, 1.68 * 1.9))
    # translucent golden arms fanned behind him, holding chakra / conch / mace / lotus
    gm = a4.spectral_mat("gold_arm_m", (1.0, 0.72, 0.2), 3.0, base=0.3)
    wm = k.emission("gold_wpn", (1.0, 0.8, 0.35), 3)
    lotus = k.emission("lotus_m", (1.0, 0.5, 0.7), 3)
    for side in (-1, 1):
        for i, ang in enumerate((20, 50, 80, 110)):
            a = math.radians(ang)
            sh = chest + Vector((side * 0.3, 0.3, 0))
            el = sh + Vector((side * math.sin(a) * 1.0, 0.2, math.cos(a) * 1.0))
            hd = el + Vector((side * math.sin(a + 0.35) * 1.0, 0.2, math.cos(a + 0.35) * 1.0))
            arm = a4.tube(k, [sh, el, hd], 0.12, 0.07, gm, name=f"garm{side}{i}", seg=10)
            arm.visible_shadow = False
            k.tag(arm, "gold_arms")
            if i == 0:
                w = k.torus(f"chakra{side}", 0.3, 0.04, tuple(hd), wm, rot=(90, 0, 0), seg=32, minor=6)
            elif i == 1:
                w = k.sphere(f"conch{side}", 0.16, tuple(hd), wm, seg=12, scale=(1, 1, 1.6))
            elif i == 2:
                w = k.box(f"mace{side}", (0.07, 0.07, 1.2), tuple(hd + Vector((0, 0, 0.5))), wm)
            else:
                w = k.sphere(f"lotus{side}", 0.18, tuple(hd), lotus, seg=12, scale=(1, 1, 0.6))
            w.visible_shadow = False
            k.tag(w, "gold_arms")
    # solar halo rings behind his head (thin rings, not a filled disc)
    hm = k.emission("halo_m", (1.0, 0.85, 0.45), 2.5)
    for j, R in enumerate((0.7, 1.0, 1.6)):
        r = k.torus(f"halo{j}", R, 0.03 if j < 2 else 0.05, tuple(head + Vector((0, 0.5, 0))), hm, rot=(90, 0, 0), seg=64, minor=6)
        r.visible_shadow = False
        k.tag(r, "halo")
    # blue lightning crawling over him
    for i in range(6):
        a = rnd.uniform(0, 2 * math.pi)
        p0 = kc + Vector((math.cos(a) * 0.4, -0.3, rnd.uniform(0.6, 2.4)))
        p1 = p0 + Vector((math.cos(a) * rnd.uniform(0.8, 1.6), -0.2, rnd.uniform(-0.6, 1.2)))
        k.tag(A.bolt(p0, p1, n=10, amp=0.18, width=0.05, color=(0.3, 0.75, 1.0), strength=3, seed=i, name=f"zap{i}", branches=2), "lightning")
    # shattered chains: links falling from the wrists, a few broken off on the floor
    iron = k.mat("iron", (0.12, 0.12, 0.14), 0.4, metal=1.0)
    for i in range(26):
        p = kc + Vector((rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.6), rnd.uniform(-0.6, 0.4), rnd.uniform(0.2, 2.0)))
        if i > 18:
            p = Vector((rnd.uniform(-1.8, 1.8), rnd.uniform(5.5, 7.5), 0.08))
        lk = k.torus(f"link{i}", 0.09, 0.025, tuple(p), iron, rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), 0), seg=16, minor=6,
                     scale=(1, 1.6, 1))
        k.tag(lk, "chains")
    # Duryodhana: black silhouette in the foreground, looking up at him
    sil = k.emission("dury_sil", (0.0, 0.0, 0.0), 0.0)
    d = k.kit("krk_kaurava_soldier", (-1.0, 5.0, 0), 170, 1.05, m=sil)
    k.tag(d, "duryodhana")
    # warm sunlit shafts from high windows + electric-blue rim behind him
    k.light("AREA", (0, -4, 8), color=(1.0, 0.85, 0.6), energy=1200, size=6, target=(0, 8, 2.5))
    k.light("SPOT", (4, 3, 9), color=(1.0, 0.8, 0.5), energy=4000, size=0.5, target=(0, 8, 2), spot=35)
    k.light("POINT", tuple(kc + Vector((0, 1.2, 2.2))), color=(0.25, 0.6, 1.0), energy=1500, size=0.5)
    k.light("SPOT", (1.0, 2.0, 2.5), color=(1.0, 0.85, 0.65), energy=900, size=0.3, target=(0, 8, 2.8), spot=20)
    k.camera(tuple(cam), (0, 8, 3.2), lens=24)
    k.post(bloom=0.4, posterize=10, ink=0.9, vignette=0.3, contrast=10, saturation=1.15)
