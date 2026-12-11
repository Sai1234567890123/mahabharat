"""REF-0368 Quiet forest-path two-shot (vertical reel, naturalistic cinema look): under soft overcast light filtered
through a dense green canopy, Guru Drona in a slate-grey wool shawl stands on a narrow forest path holding a pale green
wood-apple, half-smiling, while the young Arjuna listens opposite him; eye-level balanced wide two-shot, shallow
depth of field, muted pine greens. (Original Mahabharata staging of the reel's tense woodland dialogue beat.)"""
import math
TITLE = "Drona and young Arjuna talk on the overcast forest path"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bearded elder in a slate-grey shawl holding the pale green fruit", src="start_beats / middle_beats", tags=["elder"], min=0.02),
    dict(item="Young listener opposite him (attentive boy)", src="middle_beats / end_beats", tags=["arjuna"], min=0.02),
    dict(item="Narrow forest path between them", src="end_beats", tags=["path"], min=0.05),
    dict(item="Dense forest of trunks and canopy all around", src="lighting / blender_tasks", tags=["forest"], min=0.25),
    dict(item="Eye-level balanced two-shot with shallow depth of field", src="camera_angle / vfx", cam=dict(z_min=1.0, z_max=1.9, pitch_min=-10, pitch_max=6, dof=True)),
    dict(item="Soft cool diffused overcast daylight through the canopy", src="lighting", visual=True),
    dict(item="Palette: muted pine green, slate grey shawl, charcoal brown, pale apple green, desaturated skin", src="palette", visual=True),
]
VISUAL = {5: "partial: soft cool overcast light in the misty gap down the path, but the dense canopy renders nearly black and the frame is darker than a diffused-daylight grade",
          6: "partial: slate-grey shawl, charcoal-brown dhoti, pale apple green fruit and desaturated skin read; pine greens are too dark, and Drona is a crude primitive figure (no elder rig) whose arm points off to the side"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.55, 0.6, 0.62), horizon=(0.7, 0.74, 0.72), ground=(0.2, 0.22, 0.18), strength=0.9)
    k.sun(azimuth=-40, elevation=60, color=(0.85, 0.9, 0.95), strength=0.6, angle=10.0)
    k.ground(200, c1=(0.07, 0.09, 0.05), c2=(0.12, 0.13, 0.08), scale=1.2)
    # the narrow earthen path running away from camera
    path = k.plane("path", 2.2, 40, (0.0, 14.0, 0.01), k.mat_noise("path_m", (0.09, 0.075, 0.055), (0.16, 0.13, 0.09), scale=4, rough=0.95))
    path.rotation_euler = (0, 0, math.radians(4))
    k.tag(path, "path")
    # dense forest: trunks either side, canopy above, ferns at the path edge
    bark = k.mat_noise("bark", (0.06, 0.05, 0.04), (0.14, 0.12, 0.09), scale=6, rough=0.9, bump=0.6)
    leaf = k.mat("canopy", (0.08, 0.15, 0.08), 0.85)
    import random
    rnd = random.Random(4)
    spots = [(-3.2, 3.5), (3.0, 4.5), (-4.5, 9), (4.2, 10), (-2.6, 14), (2.8, 16), (-5.5, 19), (5.0, 22), (-1.9, 26), (2.2, 30),
             (-6.5, 5), (6.5, 7), (-3.5, 34), (3.5, 38), (-2.2, 9.5), (2.4, 11.5), (-1.5, 18), (1.7, 20), (-3.9, 6.8),
             (3.8, 7.6), (-1.3, 23), (1.2, 25), (-2.0, 12.5), (2.0, 14.5)]
    for i, (x, y) in enumerate(spots):
        t = k.tree((x, y, 0), h=rnd.uniform(7, 10), trunk_r=rnd.uniform(0.2, 0.4), canopy_r=rnd.uniform(3.0, 4.5), bark=bark,
                   leaf=leaf, seed=i, name=f"tree{i}", canopy_blobs=8)
        for o in (t if isinstance(t, (tuple, list)) else [t]):
            if o is not None:
                k.tag(o, "forest")
    fern = k.mat("fern_m", (0.07, 0.14, 0.06), 0.8)
    for i, x in enumerate((-1.9, 1.8, -2.3, 2.1, -1.7, 1.6)):
        k.tag(k.fern_card((x, 1.0 + i * 1.6, 0), size=1.0, m=fern, rot=(90, 0, rnd.uniform(-40, 40)), seed=i, name=f"fern{i}"), "forest")
    # Drona: draped elder built from primitives (no elder rig) - grey wool shawl, white beard, fruit in hand
    shawl = k.mat_noise("wool", (0.24, 0.26, 0.28), (0.36, 0.37, 0.38), scale=60, rough=0.95, bump=0.3)
    dhoti = k.mat("dhoti", (0.2, 0.16, 0.12), 0.8)
    skin = k.mat("skin_d", (0.36, 0.24, 0.17), 0.6)
    beard = k.mat("beard", (0.75, 0.74, 0.72), 0.9)
    E = [k.cyl("d_legs", 0.16, 0.95, (0, 0, 0), dhoti, seg=16, r2=0.15),
         k.cyl("d_torso", 0.26, 0.65, (0, 0, 0.92), shawl, seg=16, r2=0.22),
         k.sphere("d_shoulders", 0.3, (0, 0, 1.5), shawl, seg=16, scale=(1.25, 0.8, 0.45)),
         k.sphere("d_head", 0.12, (0, -0.02, 1.7), skin, seg=16, scale=(0.9, 1.0, 1.15)),
         k.sphere("d_beard", 0.1, (0, -0.08, 1.6), beard, seg=12, scale=(0.9, 0.8, 1.2)),
         k.sphere("d_hair", 0.12, (0, 0.03, 1.78), beard, seg=12, scale=(0.95, 1.0, 0.7)),
         k.cyl("d_arm", 0.06, 0.42, (0.18, -0.05, 1.05), shawl, seg=8, rot=(70, 0, 0)),
         k.sphere("d_fruit", 0.06, (0.18, -0.48, 1.21), k.mat("apple", (0.45, 0.6, 0.25), 0.4), seg=12)]
    d = k.join(E, "drona")
    d.location = (-0.55, 6.0, 0)
    d.rotation_euler = (0, 0, math.radians(-60))
    k.tag(d, "elder")
    # young Arjuna listening opposite
    ar = k.hero("arjuna", (0.6, 6.4, 0), 70, "stand", scale=0.88)
    A.slim(ar, 1)
    k.light("AREA", (0, 4, 8), (0.8, 0.88, 0.95), 500, 8.0, target=(0, 6, 1))
    cam = (0.1, -0.5, 1.45)
    k.camera(cam, (0.0, 6.2, 1.15), lens=50, dof_target=(0.0, 6.2, 1.2), fstop=2.0)
    k.post(mist=(10, 50, (0.5, 0.56, 0.52), 0.35), contrast=6, saturation=0.8, vignette=0.25, tint=(0.85, 0.95, 0.9, 0.15))
