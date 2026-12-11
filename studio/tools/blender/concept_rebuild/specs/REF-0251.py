"""REF-0251 Tiny warrior vs colossal serpent on the moonlit sea (reel rebuild, original Mahabharata scene): low-angle
9:16 frame. Bhima (Arjuna rig stand-in, black silhouette, gada in hand) stands on a sea cliff in front of a giant full
moon; to the right a colossal five-hooded naga rises out of the midnight ocean, foam churning at its base, its eyes
burning gold. A golden spark trail arcs from the warrior toward the hoods. Cool silver-blue moon backlight on the
mist and spray, warm golden divine rim around the hero. Painted mythic look (painterly post)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "The Tiny Warrior and the Five-Hooded Naga"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior's mace-in-hand silhouette on the cliff", src="start_beats / blender_tasks", tags=["hero"], min=0.003),  # min lowered: the warrior is meant to read tiny against moon and naga
    dict(item="Giant full moon behind him", src="start_beats / lighting", tags=["moon"], min=0.04),
    dict(item="Colossal multi-headed serpent rising from the ocean (scale contrast)", src="middle_beats / mahabharata_application",
         tags=["serpent"], min=0.06),
    dict(item="Moonlit midnight ocean and rock cliff", src="shot_scale / camera_angle", tags=["ocean", "cliff"], min=0.04),
    dict(item="Golden spark trail / divine rim glow", src="vfx_elements / lighting", tags=["gold"], min=0.003),
    dict(item="Low-angle heroic cliff framing", src="camera_angle", cam=dict(z_max=5.0, pitch_min=5, lens_min=35)),
    dict(item="Cool silver-blue moonlight vs warm golden rim; midnight indigo, teal spray, moon silver, solar gold",
         src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: giant silver-white full moon in a midnight-indigo sky, the tiny black warrior silhouetted on the cliff against it with a small gold rim glow, a golden spark trail and gold naga eyes; but the colossal naga reads more like a dark tree with five round heads than cobra hoods, the gada is lost in the silhouette, and the foam ring at its base reads as a pale ledge with icicles instead of teal spray; the ocean surface barely shows (cliff and naga cover it)"}


def build(k):
    import bpy
    from mathutils import Matrix, Vector
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(9)
    k.render_setup(samples=20, style="painterly", exposure=0.3)
    k.world_sky(zenith=(0.01, 0.015, 0.06), horizon=(0.08, 0.14, 0.25), ground=(0.01, 0.02, 0.04), strength=0.8,
                stars=0.6)
    k.sun(azimuth=185, elevation=18, color=(0.65, 0.78, 1.0), strength=2.5)
    cam = Vector((3.0, -25.0, 4.0))
    # giant full moon straight behind the warrior
    hero_c = Vector((0.3, 4, 7.6))
    mc = cam + (hero_c - cam).normalized() * 290
    k.tag(k.sphere("moon", 36, tuple(mc), k.emission("moon_m", (0.9, 0.93, 1.0), 4), seg=48), "moon")
    k.tag(k.sphere("moon_glow", 58, tuple(mc + Vector((0, 20, 0))), k.glow_falloff("moon_glow_m", (0.5, 0.65, 1.0), 1.2, 2),
                   seg=48), "moon_glow")
    # midnight ocean
    sea = k.mat_noise("sea", (0.01, 0.04, 0.07), (0.03, 0.1, 0.14), scale=0.3, rough=0.12, bump=0.5)
    k.tag(k.plane("ocean", 3000, 3000, (0, 0, 0), sea), "ocean")
    # sea cliff under the warrior: dense displaced rock
    rock = k.mat_noise("rock", (0.03, 0.035, 0.05), (0.1, 0.1, 0.13), scale=1.5, rough=0.9, bump=0.8)
    cl = k.sphere("cliff", 1.0, (0, 0, 0), rock, seg=48)
    cl.data.transform(Matrix.Diagonal((3.0, 4.0, 6.6, 1.0)))
    cl.location = (0.3, 4.0, 0)
    k.displace(cl, 0.7, 1.6, 3)
    k.tag(cl, "cliff")
    for i, o in enumerate(A3.rocks(k, (1.5, 2.5, 0.2), (2.5, 2), 4, r=(0.6, 1.6), m=rock, seed=2)):
        k.tag(o, "cliff")
    # the warrior: black silhouette, gada in his right hand resting on the shoulder
    blk = k.emission("sil_black", (0.0, 0.0, 0.0), 1.0)
    h = k.hero("arjuna", (0.3, 4.0, 6.45), face=-10, pose_name="stand", tag_name="hero", silhouette=blk)
    from moves import arm
    arm(h, "R", (0.35, -0.3, -0.85), (0.3, -0.75, 0.5), (0.1, -0.5, 0.85))
    arm(h, "L", (0.3, 0.1, -0.95), (0.3, 0.05, -0.95), (0.25, 0.05, -0.95))
    h.fingers("R", 90); h.fingers("L", 60)
    h.move("foot_ik.L", (0.2, -0.1, 0)); h.move("foot_ik.R", (-0.2, 0.1, 0))
    h.turn("head", "X", -10)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A3.no_hero_subsurf()
    hand = h.rig.matrix_world @ h.rig.pose.bones["hand_fk.R"].tail
    g0, g1 = hand + Vector((0.05, 0.1, -0.35)), hand + Vector((0.25, 0.45, 0.75))
    G = [A4.tube(k, [g0, g1], 0.04, 0.035, blk, name="gada_shaft"), k.sphere("gada_head", 0.24, tuple(g1), blk, seg=16,
                                                                             scale=(1, 1, 1.25))]
    for o in G:
        k.tag(o, "hero")
    # golden divine rim around him and a golden spark trail arcing toward the hoods
    k.tag(k.sphere("rim_glow", 0.9, (0.3, 5.3, 7.4), k.glow_falloff("rim_m", (1.0, 0.7, 0.2), 1.0, 2.5), seg=32), "gold")
    spark = k.emission("spark", (1.0, 0.78, 0.3), 25)
    pts = [(0.8, 4.2, 8.2), (4, 20, 14), (10, 60, 26), (14, 115, 42)]
    k.tag(A3.streak(k, "spark_trail", pts, [0.02, 0.15, 0.35, 0.05], spark, tuple(cam)), "gold")
    k.light("SPOT", (0.3, 7.5, 8.5), color=(1.0, 0.7, 0.25), energy=3000, size=0.5, target=(0.3, 4.0, 7.3), spot=30)
    # colossal five-hooded naga rising from the sea, right of frame
    scale_m = k.mat_noise("naga_scales", (0.02, 0.06, 0.06), (0.06, 0.16, 0.14), scale=1.0, rough=0.35, bump=0.7)
    eye = k.emission("naga_eye", (1.0, 0.75, 0.2), 30)
    bx, by = 18.0, 140.0
    N = [k.cyl("naga_trunk", 5, 40, (bx, by, -4), scale_m, seg=20, r2=3.6)]
    for i in range(5):
        u = (i - 2) / 2
        top = Vector((bx + u * 15, by + abs(u) * 6, 58 - abs(u) * 8))
        N.append(A4.tube(k, [(bx + u * 2, by, 34), (bx + u * 7, by - 2, 46 - abs(u) * 3), tuple(top)], 4.0, 3.0, scale_m,
                         name=f"naga_neck{i}"))
        N.append(k.sphere(f"naga_hood{i}", 6.5, tuple(top + Vector((0, 1.5, 1))), scale_m, seg=24, scale=(1.25, 0.3, 1.35)))
        N.append(k.sphere(f"naga_head{i}", 2.6, tuple(top + Vector((0, -3.0, -1))), scale_m, seg=16, scale=(0.9, 1.4, 0.7)))
        for sx in (-1, 1):
            N.append(k.sphere(f"naga_eye{i}{sx}", 0.5, tuple(top + Vector((sx * 1.1, -6.2, -0.6))), eye, seg=8))
    for o in N:
        k.tag(o, "serpent")
    # churning foam ring and silver spray at the serpent's base and the cliff foot
    foam = k.mat("foam", (0.6, 0.75, 0.85), 0.6, emit=(0.5, 0.7, 0.9), emit_strength=0.15)
    F = [k.torus("foam_ring", 8, 1.6, (bx, by, 0.0), foam, seg=64, minor=8, scale=(1, 1, 0.35)),
         k.torus("cliff_foam", 6.0, 0.6, (0.8, 4.0, 0.15), foam, seg=48, minor=6, scale=(1, 1, 0.3))]
    for o in F:
        k.displace(o, 0.8, 2.0, 5)
        k.tag(o, "foam")
    k.motes((bx, by - 5, 8), (20, 6, 10), n=250, r=(0.15, 0.4), color=(0.7, 0.85, 1.0), strength=3, seed=3, name="spray")
    k.camera(tuple(cam), (5.0, 40, 18), lens=50)
    k.post(mist=(60, 300, (0.12, 0.2, 0.35), 0.45), bloom=0.6, bloom_threshold=1.0, kuwahara=5, vignette=0.35,
           saturation=1.15, contrast=10)
