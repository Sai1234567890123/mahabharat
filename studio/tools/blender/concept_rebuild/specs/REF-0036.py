"""REF-0036 Bamboo-clearing mastery beat: Arjuna (Ekalavya-style forest practice) lands a calm blade spin; a violet
shockwave ring slices the surrounding bamboo while a rustic wooden table holds the foreground (end beats).
The reel is landscape; build.py splits its sheet as 9:16 cells, so TARGET_CELL (2, 4) is a stack of four true frames
(ring in clearing, hut, table) and its score is rough."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Violet Ring Slices the Bamboo Clearing"
TARGET_CELL = (2, 4)
CHECKLIST = [
    dict(item="Hero calm at the centre of the clearing after the strike", src="end_beats", tags=["arjuna"], min=0.02),
    dict(item="Expanding violet shockwave ring around him", src="vfx_elements / end_beats", tags=["ring"], min=0.03),
    dict(item="Dense sunlit bamboo grove, some trunks sliced and falling", src="blender_tasks / atmosphere", tags=["bamboo"], min=0.2),
    dict(item="Rustic wooden table / hut set dressing", src="art_style / start_beats", tags=["table"], min=0.06, where="lower_third"),
    dict(item="Crescent blade smear", src="vfx_elements", tags=["smear"], min=0.003),
    dict(item="Eye-level table staging", src="camera_angle", cam=dict(z_min=0.8, z_max=2.0)),
    dict(item="Airy sage-green daylight, ochre wood, violet slash accent; clean 2D-stylised look", src="lighting / palette / style", visual=True),
]
VISUAL = {6: "partial: sage-green bamboo and ochre wood, violet ring + white smear read; posterized 3D not flat 2D. vs_target_cell is rough (cell = 4 stacked landscape frames)"}


def build(k):
    import random
    import _s5
    import _agent5
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=-0.7)
    cam = Vector((0.0, -4.6, 1.3))
    k.world_sky(zenith=(0.3, 0.5, 0.3), horizon=(0.6, 0.75, 0.55), ground=(0.4, 0.35, 0.25), strength=1.2)
    k.sun(azimuth=-30, elevation=55, color=(1.0, 0.95, 0.8), strength=4.0)
    k.ground(c1=(0.4, 0.32, 0.2), c2=(0.5, 0.42, 0.28), scale=0.6)
    culm = k.mat_noise("culm", (0.35, 0.5, 0.22), (0.55, 0.65, 0.3), scale=6, rough=0.5)
    node = k.mat("node", (0.6, 0.62, 0.35), 0.6)
    leaf = k.mat("bleaf", (0.18, 0.36, 0.12), 0.7)
    B = [_agent5.bamboo_grove(k, (0, 8), (12, 6), n=150, h=(9, 15), r=(0.07, 0.13), m=culm, node_m=node, avoid=((0, 2, 4.5),),
                              seed=4, leaves=leaf, leaf_scale=(0.9, 0.6, 0.35), name="bamboo")]
    # sliced trunks toppling inward
    rnd = random.Random(7)
    for i in range(7):
        a = math.radians(200 + i * 22)
        x, y = math.cos(a) * 5.0, 7 + math.sin(a) * 3.0
        B.append(k.cyl(f"cut{i}", 0.1, rnd.uniform(5, 8), (x, y, 1.0), culm, seg=8,
                       rot=(rnd.uniform(-35, 35), rnd.uniform(-45, 45), 0)))
        B.append(k.cyl(f"stump{i}", 0.1, 1.0, (x, y, 0), culm, seg=8))
    _s5.tag_all(k, B, "bamboo")
    # wooden hut + table in the foreground
    wood = k.mat_noise("wood", (0.45, 0.28, 0.14), (0.62, 0.42, 0.22), scale=8, rough=0.7)
    T = [k.box("table_top", (3.2, 1.3, 0.12), (0.2, -2.8, 0.78), wood),
         k.box("leg0", (0.12, 0.12, 0.78), (-1.2, -3.3, 0.39), wood), k.box("leg1", (0.12, 0.12, 0.78), (1.6, -3.3, 0.39), wood),
         k.box("leg2", (0.12, 0.12, 0.78), (-1.2, -2.3, 0.39), wood), k.box("leg3", (0.12, 0.12, 0.78), (1.6, -2.3, 0.39), wood)]
    bowl = k.mat("bowl", (0.85, 0.82, 0.75), 0.4)
    T.append(k.cyl("bowl", 0.12, 0.08, (-0.5, -2.9, 0.84), bowl, seg=20, r2=0.16))
    T.append(k.cyl("plate", 0.18, 0.02, (0.8, -2.7, 0.84), bowl, seg=20))
    straw = k.mat("straw", (0.75, 0.6, 0.32), 0.9)
    T.append(k.box("hut_body", (3.5, 3, 2.4), (5.2, 3, 1.2), wood))
    T.append(k.cyl("hut_roof", 3.2, 1.6, (5.2, 3, 2.4), straw, seg=4, r2=0.1, rot=(0, 0, 45)))
    _s5.tag_all(k, T, "table")
    h = k.hero("arjuna", (0, 2, 0), face=0, pose_name="sword_draw")
    k.tag(h.rig, "arjuna")
    vio = k.emission("ring_v", (0.75, 0.4, 1.0), 14)
    R = [k.torus("ring", 3.6, 0.05, (0, 2, 0.45), vio, rot=(4, 0, 0), seg=128, minor=6),
         k.torus("ring_glow", 3.6, 0.3, (0, 2, 0.45), k.glow_falloff("ring_soft", (0.7, 0.35, 1.0), 4.0, 1.5), rot=(4, 0, 0),
                 seg=128, minor=10, scale=(1, 1, 0.3))]
    R.append(k.motes((0, 2, 0.45), (3.6, 3.6, 0.4), n=160, r=(0.015, 0.035), color=(0.9, 0.75, 1.0), strength=10, seed=3,
                     name="ring_sparks"))
    for o in R:
        o.visible_shadow = False
    _s5.tag_all(k, R, "ring")
    k.tag(k.smear((0, 2, 1.3), 1.2, 200, 340, width=0.22, color=(1.0, 0.95, 1.0), strength=8, plane_rot=(80, 0, 0)), "smear")
    k.camera(tuple(cam), (0, 3, 1.25), lens=32)
    k.post(mist=(8, 40, (0.55, 0.68, 0.5), 0.4), bloom=0.5, bloom_threshold=1.0, posterize=10, ink=0.7, saturation=1.05,
           vignette=0.15)
