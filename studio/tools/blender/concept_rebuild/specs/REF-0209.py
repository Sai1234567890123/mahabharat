"""REF-0209 Seven sal trees: Arjuna at full Gandiva draw sights straight down a corridor of seven aligned dark sal
trunks across a warm sandy clearing, teal-green forest shade beyond (crisp 2D-look cel-shaded 3D, flat graphic
shadows; the reel's Rama beat restaged as an Arjuna piercing shot). The reel is 16:9 footage on a 10-column sheet, so
TARGET_CELL is None."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Seven Sal Trees: Arjuna Sights the Corridor"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Archer at full draw, bow and arrow readable", src="middle_beats", tags=["archer"], min=0.06),
    dict(item="Bow with nocked arrow", src="middle_beats", tags=["bow"], min=0.002),
    dict(item="Seven aligned dark sal trunks receding down the corridor", src="middle_beats / end_beats", tags=["sal"], min=0.08),
    dict(item="Warm sandy ochre clearing floor", src="palette", tags=["ground"], min=0.12, where="lower_third"),
    dict(item="Teal-green forest wall behind", src="lighting / palette", tags=["forest"], min=0.1, where="upper_half"),
    dict(item="Straight-on perspective down the 7-tree corridor", src="camera_angle", cam=dict(z_max=2.0)),
    dict(item="Cool teal canopy shade vs bright warm sunlit clearing, sharp rim highlights", src="lighting", visual=True),
    dict(item="Flat cel fills, clean graphic shapes", src="art_style", visual=True),
]
VISUAL = {6: "partial: warm sunlit sandy clearing against a cool teal sky and teal-green trunks behind, but the sal crowns ink to near-black stacked discs, so the canopy reads dark rather than teal shade; rims are faint",
          7: "partial: flat posterized cel fills and clean silhouettes; the aligned trunks stack into one dominant dark column (the corridor reads from the lone trunk line, not seven distinct trees) and a red smear sits on the near trunk"}


def build(k):
    import bpy
    import moves
    from bows import Bow
    rnd = random.Random(209)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.55, 0.7, 0.72), horizon=(0.75, 0.85, 0.82), strength=1.0)
    g = k.ground(size=300, c1=(0.55, 0.4, 0.22), c2=(0.62, 0.47, 0.28), scale=0.3, bump=0.05)
    k.tag(g, "ground")
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="bow_full_draw", tag_name="archer")
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, "bow")
    bpy.context.view_layer.update()
    grip = bow.grip_world()
    sp = moves.bow_string_point(h)
    d = (grip - sp).normalized()
    k.tag(k.arrow(tuple(sp), tuple(grip + d * 0.35), r=0.007, m=k.mat("shaft", (0.45, 0.3, 0.15)),
                  head_m=k.mat("head", (0.3, 0.5, 0.45), metal=0.6)), "bow")
    gz = grip.z
    bark = k.mat("sal_bark", (0.12, 0.1, 0.08), rough=0.9, spec=0.0)
    leaf = k.mat("sal_leaf", (0.12, 0.28, 0.24), rough=0.9, spec=0.0)
    S = []
    for i in range(7):
        x = 9 + i * 4.5
        S.append(k.cyl(f"sal{i}", 0.55, 11, (x, grip.y + rnd.uniform(-0.15, 0.15), 0), bark, seg=14, r2=0.4))
        S.append(k.sphere(f"sal_crown{i}", 3.2, (x, grip.y, 11.5), leaf, seg=14, scale=(1.3, 1.3, 0.7)))
    for o in S:
        k.tag(o, "sal")
    F = []
    for i in range(40):
        x, y = rnd.uniform(5, 70), rnd.choice([-1, 1]) * rnd.uniform(7, 30)
        F.append(k.cyl(f"bg_trunk{i}", rnd.uniform(0.3, 0.6), 14, (x, y, 0), k.mat("bg_bark", (0.18, 0.3, 0.3), rough=1.0), seg=8, r2=0.25))
    F.append(k.box("forest_wall", (4, 200, 18), (75, 0, 9), k.mat("forest_far", (0.28, 0.45, 0.43), rough=1.0)))
    for i in range(12):
        F.append(k.sphere(f"canopy{i}", rnd.uniform(4, 7), (rnd.uniform(20, 70), rnd.choice([-1, 1]) * rnd.uniform(8, 25), rnd.uniform(12, 16)),
                          k.mat("canopy", (0.16, 0.34, 0.3), rough=1.0), seg=12, scale=(1.4, 1.4, 0.6)))
    for o in F:
        k.tag(o, "forest")
    k.sun(azimuth=300, elevation=50, color=(1.0, 0.9, 0.75), strength=4.0, angle=0.5)
    k.light("AREA", (2, 3, 3), (0.5, 0.85, 0.8), 150, size=2, target=(0, 0, 1.4))      # teal rim
    k.camera((-3.0, -0.7, 1.7), (18, grip.y + 0.3, gz + 1.0), lens=30)
    k.post(posterize=8, ink=0.8, contrast=6, saturation=1.05)
