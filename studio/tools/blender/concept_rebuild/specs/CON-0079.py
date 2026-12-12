"""CON-0079 Playblast-First Heavy Wrestling Blocking: Bhima-style hero holds an enemy overhead at the apex of a
shoulder-hoist (the 4-6 frame peak hold), flat grey clay viewport look, side silhouette 50 mm, hard directional cast
shadow, grey clay city blocks behind (the reel's clay playblast)."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Playblast-First Heavy Wrestling Blocking"
TARGET_CELL = (4, 4)
CHECKLIST = [
    dict(item="Heavy hero (Bhima stand-in) at the hoist apex, fists high", src="description / animation", tags=["hero"], min=0.03),
    dict(item="Enemy body lifted overhead", src="description / assets", tags=["enemy"], min=0.01),
    dict(item="Flat grey clay ground and blockout set", src="lighting / assets", tags=["clay_set"], min=0.2),
    dict(item="Hard directional cast shadow on the floor", src="lighting", visual=True),
    dict(item="Side silhouette 50 mm camera", src="camera", cam=dict(lens_min=45, lens_max=55)),
    dict(item="Flat grey clay viewport look, readable silhouettes", src="lighting / style", visual=True),
    dict(item="Crushing physical weight and combat clarity", src="story_purpose", visual=True),
]
VISUAL = {3: "pass: hard sun shadow of hero and lifted body falls across the floor", 5: "pass: flat grey clay hero, body and city blocks; enemy is a primitive clay mannequin (one rig per scene)", 6: "partial: overhead hoist reads in side silhouette, but the hero rig crouches/leans rather than a wide powerful stance; target cell is letterboxed in black so vs_target_cell is rough"}


def build(k):
    import _s4 as s
    s.register_poses(k)
    k.render_setup(samples=20, style="3d", exposure=0.0, look="None")
    k.world_sky(zenith=(0.42, 0.42, 0.43), horizon=(0.5, 0.5, 0.5), strength=0.9)
    clay = k.mat("clay", (0.42, 0.42, 0.42), rough=0.55)
    clay_dark = k.mat("clay_dark", (0.12, 0.12, 0.125), rough=0.4, spec=0.6)
    g = k.plane("floor", 120, 120, (0, 0, 0), k.mat("floor", (0.38, 0.38, 0.38), rough=0.9))
    k.tag(g, "clay_set")
    city = k.city_blocks((45, 0), (12, 40), n=90, h=(6, 30), m=clay, seed=3)
    k.tag(city, "clay_set")
    h = k.hero("karna", (0, 0, 0), 0, "s4_hoist", tag_name="hero", silhouette=clay_dark)
    # enemy lifted overhead: a primitive body lying across the raised fists
    hand_z = s.bone(h, "hand_fk.L").z
    e = s.figure(k, (0, 0, 0), k.mat("enemy", (0.3, 0.3, 0.31), rough=0.6), h=1.8, arms="out", name="enemy")
    e.rotation_euler = (1.5708, 0.2, 0)
    e.location = (0.05, 0.95, min(hand_z, 2.25) + 0.05)
    k.tag(e, "enemy")
    # floor slabs cracked by earlier slams
    import random
    rnd = random.Random(2)
    slabs = [k.box(f"slab{i}", (rnd.uniform(0.6, 1.4), rnd.uniform(0.6, 1.4), 0.12), (rnd.uniform(-3, 3), rnd.uniform(-1.5, 2.5), 0.03),
                   clay, rot=(rnd.uniform(-8, 8), rnd.uniform(-8, 8), rnd.uniform(0, 90))) for i in range(10)]
    for o in slabs:
        k.tag(o, "clay_set")
    k.sun(azimuth=-150, elevation=40, color=(1, 1, 1), strength=4.5, angle=0.3)
    k.camera((-7.0, -0.7, 1.3), (0, -0.4, 1.45), lens=50)
    k.post(ink=0.6, contrast=8, vignette=0.15)
