"""REF-0023 rebuild (Bhima vs Hidimba forest chase): Dutch-tilted low-angle shot in a misty emerald jungle. Bhima
(the Arjuna rig as stand-in: no Bhima rig) sprints up a huge mossy fallen log that cuts the frame diagonally; below
and behind it the colossal teal-green rakshasa Hidimba (primitives: tusked open jaw, magenta hair clumps) rears up and
lunges a clawed hand at his heels. Warm dappled god-rays through the canopy, green mist. Matches the reel's framing
(diagonal log splitting hero above / monster below), light and palette only; no character design is copied."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hidimba Lunges at the Fallen Log"
TARGET_CELL = None
# hero min lowered to 0.006: a 1.8 m runner on the far log in a wide 9:16 frame next to a 5 m rakshasa
CHECKLIST = [
    dict(item="Hero sprinting along the fallen log", src="mahabharata_application / middle_beats", tags=["bhima"], min=0.006),
    dict(item="Colossal teal rakshasa lunging below, tusked jaw and magenta hair", src="middle_beats / blender_tasks / palette", tags=["rakshasa"], min=0.08),
    dict(item="Massive mossy fallen log splitting the frame diagonally", src="middle_beats / blender_tasks", tags=["log"], min=0.04),
    dict(item="Dappled volumetric jungle god-rays", src="lighting", tags=["rays"], min=0.01),
    dict(item="Dense misty jungle trees and ferns", src="atmosphere / palette", tags=["jungle"], min=0.1),
    dict(item="Low-angle Dutch-tilted chase framing", src="camera_angle", cam=dict(pitch_min=3, lens_max=35)),
    dict(item="Dappled warm god-rays through green mist, warm rim on hero and bark", src="lighting / atmosphere", visual=True),
    dict(item="Emerald jungle, teal monster skin, magenta hair, ochre and amber accents; big scale contrast", src="palette / mahabharata_application", visual=True),
]
VISUAL = {6: "pass: warm dappled god-ray shafts cut down through green jungle mist, warm rim on the hero and bark, cool green fill on the monster", 7: "partial: emerald jungle, teal monster, magenta hair, amber rays and a huge scale gap read, but the primitive rakshasa looks soft and toy-like rather than menacing, his lunging hand is lost against the log, and the hero is small at the frame edge"}


def build(k):
    import bpy
    import random
    from mathutils import Vector
    import _agent1 as A
    from moves import run
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.55, 0.45), horizon=(0.6, 0.7, 0.45), ground=(0.05, 0.08, 0.04), strength=0.8)
    k.ground(c1=(0.03, 0.06, 0.025), c2=(0.08, 0.12, 0.05), scale=0.5)
    k.sun(azimuth=200, elevation=55, color=(1.0, 0.82, 0.5), strength=3.5)

    bark = k.mat_noise("jungle_bark", (0.1, 0.07, 0.04), (0.25, 0.18, 0.1), scale=5, rough=0.9, bump=0.7)
    moss = k.mat_noise("log_moss", (0.06, 0.16, 0.04), (0.2, 0.32, 0.08), scale=4, rough=0.9, bump=0.8)
    leaf = k.mat_noise("jungle_leaf", (0.03, 0.12, 0.04), (0.1, 0.3, 0.08), scale=5, rough=0.7, bump=0.4)

    # fallen log: long mossy trunk rising left to right
    p0, p1 = Vector((-8, 3.6, 0.4)), Vector((8, 1.4, 3.6))
    d = p1 - p0
    lg = k.cyl("fallen_log", 0.75, d.length, (0, 0, 0), moss, seg=20, r2=0.6)
    lg.location = p0
    lg.rotation_euler = d.normalized().to_track_quat("Z", "Y").to_euler()
    k.tag(lg, "log")
    for i in range(5):   # broken branch stubs
        q = p0 + d * (0.15 + 0.17 * i)
        k.tag(k.cyl(f"stub{i}", 0.18, 1.2, tuple(q), bark, seg=8, r2=0.05, rot=(random.Random(i).uniform(-40, 40), 30, 0)), "log")

    t = 0.55
    hp = p0 + d * t + Vector((0, 0, 0.7))
    h = k.hero("arjuna", tuple(hp), face=95, pose_name="stand", tag_name="bhima")
    h.reset()
    run(h, 0.3)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()

    s = 1.7
    rl = Vector((-2.6, 5.2, 0.5))
    target = p0 + d * 0.42 + Vector((0, -0.4, 0.9))
    reach = (target - rl) / s
    rk = A.rakshasa(k, tuple(rl), s=s, face=8, reach=tuple(reach))
    k.tag(rk, "rakshasa")
    k.light("POINT", (-2.0, 1.0, 4.5), color=(0.6, 1.0, 0.8), energy=600, size=1.0)

    # jungle: big buttressed trees, hanging vines, ferns
    rnd = random.Random(7)
    for i, (x, y, hh) in enumerate(((-6, 9, 18), (5, 10, 20), (-1, 15, 22), (9, 6, 16), (-10, 5, 17), (2, 22, 24), (-7, 18, 20))):
        w, c = k.tree((x, y, 0), h=hh, trunk_r=0.9, canopy_r=7, bark=bark, leaf=leaf, seed=30 + i, canopy_blobs=10, roots=6)
        k.tag(w, "jungle"); k.tag(c, "jungle")
    fm = k.mat("fern_m", (0.04, 0.14, 0.04), 0.7)
    for i in range(9):
        x = rnd.uniform(-5, 5)
        f = k.fern_card((x, rnd.uniform(-4, 0.5), 0), size=rnd.uniform(1.2, 2.2), m=fm, rot=(0, 0, rnd.uniform(-30, 30)), seed=i)
        k.tag(f, "jungle")
    vm = k.mat("vine_m", (0.05, 0.12, 0.04), 0.8)
    for i in range(10):
        x = rnd.uniform(-6, 6)
        y = rnd.uniform(3, 8)
        k.tag(k.cyl(f"vine{i}", 0.03, 8, (x, y, 5), vm, seg=6), "jungle")

    # dappled god-rays from upper right, green mist banks
    rays = A.open_rays(k, (7, 14, 22), (-1, 2, 0), n=8, length=26, spread=10, width=(0.25, 0.9), color=(1.0, 0.85, 0.5),
                       strength=0.9, seed=3, name="god_rays")
    for o in rays:
        k.tag(o, "rays")
    A.cloud_cards(k, (0, 9, 2), (10, 4, 1.5), 10, r=(3, 6), c1=(0.35, 0.5, 0.35), c2=(0.55, 0.65, 0.45), strength=0.3, seed=2,
                  name="mist", squash=0.4, power=2.5)
    k.light("SPOT", (6, 8, 9), color=(1.0, 0.7, 0.35), energy=3000, size=0.4, target=tuple(hp), spot=25)   # warm rim on hero

    k.camera((1.2, -6.2, 0.9), (-0.6, 2.8, 3.4), lens=24, roll=-14)
    k.post(bloom=0.4, bloom_threshold=1.0, vignette=0.3, mist=(8, 30, (0.3, 0.42, 0.32), 0.35), saturation=1.15, contrast=6)
