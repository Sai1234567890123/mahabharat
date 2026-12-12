"""REF-0343 (reel, start beats): forest duel at moonlit twilight. Low hero angle under giant banyan roots: Arjuna
(the Kirata-forest fight) blocks with an open palm and hurls a gold-armoured rakshasa, who spins away inside a ring of
electric-cyan radial blur streaks and sparks. Cool teal moon shafts cut the canopy; a warm bronze rim catches the hero.
Arjuna is our rig; the rakshasa is a primitive mannequin in gold armour (no second rig). 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Forest Duel: The Hurl Under the Roots"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero blocking with an open palm, braced (low hero shot)", src="start_beats / mahabharata_application",
         tags=["arjuna"], min=0.05),
    dict(item="Gold-armoured opponent hurled through the air", src="start_beats / palette", tags=["opponent"],
         min=0.015),
    dict(item="Electric-cyan radial spin-blur streaks and sparks", src="vfx_elements", tags=["spin"], min=0.015),
    dict(item="Giant tree roots and deep canopy framing the fight", src="camera_angle / palette", tags=["roots"],
         min=0.08),
    dict(item="Cool teal moon shafts through the canopy", src="lighting", tags=["rays"], min=0.008),
    dict(item="Low hero angle looking up", src="camera_angle", cam=dict(pitch_min=5, z_max=1.2, lens_max=30)),
    dict(item="Moonlit teal shafts, warm bronze rim on skin, cyan spark light", src="lighting", visual=True),
    dict(item="Charcoal forest green, twilight teal, bronze skin, saffron, burnished gold, electric cyan",
         src="palette", visual=True),
]
VISUAL = {
    6: "partial: teal moonlit forest and cyan spark light on the hurled foe read well; the bronze rim on the hero is faint and the moon shafts are thin",
    7: "partial: charcoal-teal forest, burnished gold foe, electric cyan rings; hero wears the rig's blue/green costume, not saffron (no recolour)",
}


def build(k):
    import bpy
    from mathutils import Vector, Matrix
    import moves
    import _agent3 as A3
    import _agent4 as D4
    rnd = random.Random(343)
    k.render_setup(samples=20, style="3d", exposure=0.8)
    k.world_sky(zenith=(0.03, 0.08, 0.1), horizon=(0.08, 0.2, 0.22), ground=(0.02, 0.03, 0.03), strength=0.8)
    k.sun(azimuth=205, elevation=55, color=(0.55, 0.85, 0.95), strength=3.0)
    k.ground(size=200, c1=(0.04, 0.05, 0.04), c2=(0.09, 0.1, 0.07), scale=1.5)
    bark = k.mat_noise("bark", (0.06, 0.07, 0.06), (0.16, 0.16, 0.13), scale=3.0, bump=0.8)
    leaf = k.mat_noise("canopy", (0.02, 0.06, 0.05), (0.05, 0.12, 0.09), scale=1.0)
    # giant banyan behind, smaller trunks deeper in
    t = k.tree((0.5, 9, 0), h=22, trunk_r=2.6, canopy_r=13, bark=bark, leaf=leaf, seed=3, roots=30)
    k.tag(t[0], "roots")
    for i, (x, y) in enumerate([(-9, 16), (9, 18), (-4, 26), (6, 30)]):
        tt = k.tree((x, y, 0), h=18, trunk_r=1.2, canopy_r=8, bark=bark, leaf=leaf, seed=10 + i)
        k.tag(tt[0], "trees")
    # buttress roots arching over the camera side
    R = []
    for i, (x0, x1, top) in enumerate([(-3.8, -0.6, 3.4), (2.4, 4.8, 4.2), (-5.5, -2.5, 2.2), (3.6, 6.5, 2.6)]):
        y = 3.2 + i * 0.7
        pts = [(x0, y + 1.5, -0.2), ((x0 * 0.6 + x1 * 0.4), y, top), ((x0 * 0.3 + x1 * 0.7), y - 0.6, top * 0.8),
               (x1, y - 1.2, -0.2)]
        R.append(D4.tube(k, pts, 0.45, 0.25, bark, name=f"root{i}"))
    for o in R:
        k.tag(o, "roots")
    for i in range(6):
        f = k.fern_card((rnd.choice((-1, 1)) * rnd.uniform(1.8, 3.5), rnd.uniform(2.5, 5), 0), size=1.2, m=leaf, rot=(0, 0, rnd.uniform(0, 360)),
                        seed=i)
    # hero: braced, open palm thrust toward the airborne foe at his front-left
    h = k.hero("arjuna", (-0.4, 1.0, 0), face=35, pose_name="braced", tag_name="arjuna")
    moves.arm(h, "L", (0.35, -0.85, 0.35), (0.25, -0.8, 0.55), (0.1, -0.4, 0.9), palm=(0, -1, 0.2))
    moves.arm(h, "R", (0.25, 0.25, -0.9), (0.2, -0.7, -0.4), (0.1, -1, 0.0))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    # gold-armoured rakshasa: standing mannequin rotated mostly horizontal, flung up and to the right
    gold = k.mat("gold_armor", (0.9, 0.62, 0.22), 0.35, metal=1.0)
    c = Vector((1.5, 1.6, 3.0))
    rot = Matrix.Rotation(math.radians(-70), 3, "Y") @ Matrix.Rotation(math.radians(20), 3, "X")
    base = dict(pelvis=(0, 0, 0), chest=(0, 0, 0.45), head=(0, 0, 0.85), Lsh=(0.22, 0, 0.6), Lel=(0.5, 0, 0.75),
                Lwr=(0.7, 0, 1.0), Rsh=(-0.22, 0, 0.6), Rel=(-0.5, 0, 0.45), Rwr=(-0.7, 0, 0.6),
                Lhip=(0.1, 0, -0.05), Lkn=(0.25, 0.1, -0.45), Lft=(0.2, 0.0, -0.9), Rhip=(-0.1, 0, -0.05),
                Rkn=(-0.2, -0.2, -0.4), Rft=(-0.45, -0.1, -0.75))
    J = {kk: tuple(c + rot @ Vector(v)) for kk, v in base.items()}
    opp = A3.mannequin(k, J, gold, name="rakshasa", s=1.35)
    k.tag(opp, "opponent")
    # cyan radial spin blur: concentric smear arcs facing the camera + a spark burst
    cam_loc = (0.0, -2.9, 0.7)
    S = []
    for i, (r, a0) in enumerate([(0.9, 20), (1.15, 140), (1.35, 260), (1.6, 60), (1.85, 190)]):
        S.append(k.smear(tuple(c), r, a0, a0 + 150, width=0.12, color=(0.2, 0.9, 1.0), strength=1.4,
                         plane_rot=(90, 0, 0), name=f"spin{i}"))
    S.append(A3.starburst(k, tuple(c), 14, r=(1.2, 2.4), w=0.04, m=k.emission("spark_c", (0.4, 0.95, 1.0), 3.0),
                          cam=cam_loc, seed=1, name="sparks"))
    S.append(k.motes(tuple(c), (1.6, 0.6, 1.6), n=60, r=(0.015, 0.04), color=(0.4, 0.95, 1.0), strength=4, name="cyan_motes"))
    for o in S:
        k.tag(o, "spin")
    k.light("POINT", tuple(c), (0.3, 0.9, 1.0), 300, 0.3)
    # teal moon shafts slanting from the upper left, warm bronze rim behind the hero
    for r in k.light_rays((-12, 30, 28), (1, 7, 0), n=6, length=34, spread=6, width=(0.08, 0.25),
                          color=(0.4, 0.85, 0.9), strength=0.35, seed=2):
        k.tag(r, "rays")
    k.light("SPOT", (-2.5, 4.5, 3.0), (1.0, 0.62, 0.3), 1500, 0.4, target=(-0.4, 1.0, 1.4), spot=20)
    k.light("AREA", (1.0, -4.0, 2.0), (0.5, 0.78, 0.88), 700, 1.5, target=(-0.4, 1.0, 1.2))
    k.camera(cam_loc, (0.4, 1.5, 2.0), lens=24)
    k.post(mist=(8, 40, (0.08, 0.2, 0.22), 0.5), bloom=0.3, vignette=0.3, contrast=10)
