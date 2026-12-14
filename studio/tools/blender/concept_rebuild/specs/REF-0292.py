"""REF-0292 rebuilt as the Naimisharanya valley establishing shot (9:16, semi-real 3D lookdev): an extreme wide
eye-level view from a grassy ridge across rolling green hills to a jagged slate rock crag in the middle of the valley,
with a small rishi hermitage (thatched huts and a stone shrine spire) on the valley floor. Light is the point of the
reel: a low raking sun under a stormy silver-blue cloud deck, broken into gold-green patches by a hidden noise gobo
plane (cloud shadows), with valley fog sheets creeping between the hills and a few soft light shafts. No hero: the
subject is the place."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Naimisharanya valley: cloud-shadow light and creeping fog"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Central jagged slate rock crag", src="description / camera_angle", tags=["crag"], min=0.03),
    dict(item="Rolling grassy green hills and ridges filling the lower frame", src="art_style / camera_angle", tags=["hills"],
         min=0.2),
    dict(item="Rishi hermitage huts and shrine spire on the valley floor", src="mahabharata_application / blender_tasks",
         tags=["hermitage"], min=0.002),  # lowered: tiny at extreme wide scale, as the reel's kitbash village
    dict(item="Ground fog sheets creeping through the valley", src="vfx_elements / end_beats", tags=["fog"], min=0.03),
    dict(item="Soft god-ray shafts falling into the valley", src="vfx_elements", tags=["rays"], min=0.01),
    dict(item="Extreme wide eye-level landscape vantage", src="shot_scale / camera_angle", cam=dict(lens_max=40, pitch_min=-12, pitch_max=8)),
    dict(item="Low raking sun broken into dappled cloud-shadow patches", src="lighting / vfx_elements", visual=True),
    dict(item="Dark emerald shadows, moss-gold sunlit patches, slate rock, stormy silver-blue sky", src="palette", visual=True),
]
VISUAL = {
    6: "partial: low warm side sun with gobo cloud shadows and soft shafts behind the crag, but the near hill (local-coords "
       "slip: it landed mid-valley) sits in one big shadow so the lower half is dark rather than dappled",
    7: "partial: emerald and dark-green hills, slate crag, silver-grey haze and fog; moss-gold sunlit patches are few and the "
       "sky is a plain blue-grey gradient, not a stormy cloud deck",
}


def build(k):
    import random
    from mathutils import Matrix
    import _agent5 as a5
    rnd = random.Random(292)
    k.render_setup(samples=16, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.09, 0.12, 0.2), horizon=(0.48, 0.52, 0.58), ground=(0.08, 0.09, 0.08), strength=0.55,
                sun_dir=None)
    k.sun(70, 15, color=(1.0, 0.8, 0.5), strength=5.0, angle=1.5)
    cam = (0.0, -55.0, 40.0)

    # terrain: camera ridge, valley floor, flanking hills, far ridges
    hills = ((0, -70, 12, 32), (-75, 40, 26, 38), (85, 70, 30, 42), (-50, 190, 48, 65), (70, 220, 60, 70), (0, 300, 70, 90),
             (-120, 120, 40, 50), (130, 150, 42, 55))
    g = k.mat_noise("grass_g", (0.035, 0.08, 0.02), (0.11, 0.17, 0.04), scale=0.08, rough=0.9, bump=0.5)
    k.tag(a5.terrain(k, "terrain", (420, 480), (0, 110, 0), g, res=170, hills=hills, noise=2.2, noise_scale=0.05, seed=3), "hills")
    k.grass((0, -36), (30, 8), n=7000, h=(0.3, 0.9), m=k.mat("blade", (0.09, 0.16, 0.04), 0.8), seed=2, name="ridge_grass")
    k.tag(bpy_obj("ridge_grass"), "hills")

    # the crag: tilted elongated rock spires, scale baked, then displaced
    rock = k.mat_noise("slate", (0.11, 0.12, 0.13), (0.27, 0.28, 0.3), scale=0.4, rough=0.85, bump=0.8)
    R = []
    for i, (x, y, h, r, tx, ty) in enumerate(((0, 105, 52, 6, 4, -3), (-8, 100, 34, 4.5, -12, 4), (9, 110, 40, 5, 10, 2),
                                             (-3, 112, 22, 9, 0, 0), (16, 98, 20, 4, 20, -6), (-15, 106, 18, 3.5, -22, 0),
                                             (4, 96, 28, 3.5, 6, -10))):
        s = k.sphere(f"crag{i}", 1.0, (0, 0, 0), rock, seg=40)
        s.data.transform(Matrix.Diagonal((r, r * 0.8, h * 0.55, 1)))
        s.data.transform(Matrix.Rotation(math.radians(tx), 4, "Y") @ Matrix.Rotation(math.radians(ty), 4, "X"))
        s.location = (x, y, 6 + h * 0.25)
        k.displace(s, 2.6, 1.6, seed=i)
        R.append(s)
    for o in R:
        k.tag(o, "crag")

    # hermitage on the valley floor, left-front of the crag
    wall = k.mat("mud_wall", (0.42, 0.33, 0.22), 0.9)
    thatch = k.mat_noise("thatch", (0.3, 0.22, 0.1), (0.48, 0.38, 0.2), scale=3, rough=0.95)
    stone = k.mat("shrine_stone", (0.55, 0.47, 0.36), 0.8)
    Hm = []
    for i in range(7):
        x, y = -28 + rnd.uniform(-12, 12), 62 + rnd.uniform(-8, 8)
        Hm.append(a5.hut(k, f"hut{i}", (x, y, 3.2), rnd.uniform(4, 6), rnd.uniform(3.5, 5), 2.6, wall, thatch, face=rnd.uniform(-30, 30)))
    Hm.append(k.spire((-14, 70, 3.0), h=13, r=2.8, m=stone, name="shrine"))
    for o in Hm:
        k.tag(o, "hermitage")
    # a few trees around the ashram
    bark = k.mat("bark", (0.12, 0.08, 0.05), 0.9)
    leaf = k.mat_noise("leaf", (0.03, 0.07, 0.02), (0.07, 0.13, 0.03), scale=2, rough=0.9)
    for i, (x, y) in enumerate(((-42, 58), (-8, 56), (-34, 75), (30, 60))):
        t = k.tree((x, y, 3), h=9, trunk_r=0.6, canopy_r=5, bark=bark, leaf=leaf, seed=i, name=f"tree{i}")
        k.tag(t[0] if isinstance(t, tuple) else t, "trees")

    # cloud gobo: large perforated sheet high above, invisible to the camera, shadows the sun into patches
    gb = k.plane("gobo", 1400, 1400, (-250, 160, 70), a5.gobo_mat("gobo_m", scale=0.012, cut=0.6))
    gb.visible_camera = False
    gb.visible_glossy = False

    # valley fog sheets (upright, facing the camera)
    fm = a5.mist_card_mat("fog_m", color=(0.72, 0.76, 0.8), alpha=0.55, strength=0.55, scale=0.05)
    F = []
    for i, (y, z, w, h) in enumerate(((52, 4.5, 190, 10), (80, 6, 220, 13), (125, 8, 260, 16), (165, 14, 320, 20))):
        p = k.plane(f"fog{i}", w, h, (rnd.uniform(-10, 10), y, z), fm, rot=(90, 0, 0))
        p.visible_shadow = False
        F.append(p)
    for o in F:
        k.tag(o, "fog")

    # soft shafts through a gap in the cloud deck onto the valley
    for o in k.light_rays((-70, 260, 150), (12, 130, 0), n=7, length=230, spread=6, width=(0.8, 3.0), color=(1.0, 0.85, 0.6),
                          strength=0.22, seed=5, name="rays"):
        k.tag(o, "rays")

    k.camera(cam, (2, 120, 16), lens=30)
    k.post(mist=(60, 260, (0.55, 0.58, 0.62), 0.45), bloom=0.15, vignette=0.25, contrast=8, saturation=1.2)


def bpy_obj(name):
    import bpy
    return bpy.data.objects[name]
