"""CON-0273 Abhimanyu's cavalry breakthrough in the forest edge of Kurukshetra: a warrior on a jet-black stallion vaults
a fallen tree trunk toward a low front-three-quarter lens, ahead of a dense Kaurava spear-wall half lost in smoky haze.
Golden-hour shafts slant diagonally through giant banyan canopies; dust kicks up in the foreground. Photoreal epic."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Cavalry Vault through the Banyan Forest"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior astride a black stallion vaulting, centre frame", src="description", tags=["horse", "rider"], min=0.004,
         where="center"),
    dict(item="Fallen tree trunk under the leaping horse", src="description", tags=["trunk"], min=0.01),
    dict(item="Dense spear-wall army behind", src="description / assets", tags=["army"], min=0.02),
    dict(item="Giant ancient banyan-like canopy trees", src="lighting / assets", tags=["forest"], min=0.12),
    dict(item="Diagonal golden sunbeams through the canopy", src="lighting", tags=["rays"], min=0.02),
    dict(item="Dust kicking up in the foreground", src="camera", tags=["dust"], min=0.01),
    dict(item="Dynamic low-angle front-three-quarter lens", src="camera", cam=dict(z_max=1.2, lens_max=35)),
    dict(item="Golden-hour god-rays in smoky haze: amber-gold rays, sepia bark, jet-black stallion, dusty bronze", src="lighting / palette",
         visual=True),
]
VISUAL = {7: "partial: warm amber-gold smoky haze, dark sepia banyan trunks and a jet-black horse and rider rearing over the log read as a backlit golden-hour silhouette; the god-rays blend into one bright haze instead of distinct diagonal shafts, the spear wall is mostly pikes lost in haze, and the horse reads more rearing than mid-vault"}


def build(k):
    import bpy
    import horse_gaits
    import horse_team
    import moves
    import _agent4 as a4
    rnd = random.Random(273)
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.25, 0.2, 0.14), horizon=(0.8, 0.48, 0.18), ground=(0.2, 0.14, 0.08), strength=0.6,
                sun_dir=Vector((-0.5, 1, 0.35)).normalized(), sun_color=(1.0, 0.7, 0.35), sun_glow=2.0, glow_size=0.012)
    k.sun(azimuth=130, elevation=22, color=(1.0, 0.7, 0.35), strength=5.0)
    k.ground(c1=(0.22, 0.15, 0.08), c2=(0.38, 0.27, 0.15), scale=0.8, rough=0.95, bump=0.5)
    # giant banyans framing the clearing
    bark = k.mat_noise("bark", (0.07, 0.045, 0.03), (0.16, 0.1, 0.06), scale=3, rough=0.85, bump=0.6)
    leaf = k.mat_noise("canopy", (0.03, 0.05, 0.015), (0.08, 0.1, 0.03), scale=2, rough=0.8)
    for i, (x, y, h) in enumerate(((-11, 8, 26), (12, 10, 28), (-22, 24, 30), (20, 26, 30), (2, 40, 32), (-8, -2, 22))):
        t, c = k.tree((x, y, 0), h=h, trunk_r=2.4, canopy_r=13, bark=bark, leaf=leaf, seed=i, roots=5, name=f"banyan{i}")
        k.tag(t, "forest"); k.tag(c, "forest")
    # fallen trunk across the horse's path
    log = k.cyl("log", 0.45, 8.0, (0, 0, 0), bark, seg=16, r2=0.38)
    log.rotation_euler = (0, math.radians(90), math.radians(8))
    log.location = (-4.0, 0.3, 0.4)
    k.tag(log, "trunk")
    # black stallion airborne over the trunk, nose up, with the rider
    horse = horse_team._rigged_horse("black", "stallion")
    horse.location = (0, 0, 0)
    horse_gaits.pose(horse, "gallop", 0.31)
    k.tag(horse, "horse")
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (0, -0.15, 0.6), face=0, pose_name="stand", tag_name="rider")
    h.reset()
    k.POSES["sword_draw"](h)
    h.move("foot_ik.L", (0.28, -0.1, 0.4)); h.move("foot_ik.R", (-0.28, -0.1, 0.4))
    h.key_all(f)
    mount = bpy.data.objects.new("mount", None)
    k.link(mount)
    bpy.context.view_layer.update()
    for o in (horse, h.rig):
        o.parent = mount
    mount.rotation_euler = (math.radians(-16), 0, math.radians(-12))
    mount.location = (0, 0, 1.1)
    bpy.context.view_layer.update()
    # spear raised in his right hand
    hand = h.rig.matrix_world @ h.pb["hand.R"].head if "hand.R" in h.pb else Vector((0, 0, 3.4))
    sp = k.mat("spear", (0.25, 0.18, 0.1), 0.5)
    k.tag(k.ribbon("spear", [hand + Vector((0.6, 0.9, -0.6)), hand + Vector((-0.6, -0.9, 0.6))], [0.035, 0.035], sp), "rider")
    # spear-wall army in haze behind
    sil = k.mat("army_dark", (0.08, 0.06, 0.045), 0.8)
    shaft = k.mat("spear_shaft", (0.12, 0.09, 0.06), 0.6)
    for r, y in enumerate((10, 12.5, 15)):
        k.soldier_line(-22, 22, y, 16, kind="krk_kaurava_soldier", m=sil, seed=r, face=180 + 0, tag_name="army")
        S = [k.cyl(f"pike{r}_{i}", 0.04, 4.6, (-22 + 44 * i / 35 + rnd.uniform(-0.3, 0.3), y - 0.3, 0.6), shaft, seg=6,
                   rot=(rnd.uniform(-8, 8), rnd.uniform(-8, 8), 0)) for i in range(36)]
        k.tag(k.join(S, f"pikes{r}"), "army")
    # diagonal god-rays from the upper left through the canopy
    for o in k.light_rays((-30, 30, 40), (6, 4, 0), n=9, length=60, spread=9, width=(0.8, 3.0), color=(1.0, 0.72, 0.35),
                          strength=0.55, seed=4, name="rays"):
        k.tag(o, "rays")
    # foreground dust kicked by the hooves + smoky battle haze
    for i in range(7):
        d = k.disc(f"dust{i}", rnd.uniform(1.6, 2.6), (rnd.uniform(-3.0, 3.0), rnd.uniform(-1.5, 1.5), rnd.uniform(0.2, 0.7)),
                   a4.soft_glow(f"dust{i}_m", (0.75, 0.55, 0.32), 0.45, 1.4, noise=0.5), rot=(80, 0, rnd.uniform(-30, 30)))
        d.visible_shadow = False
        k.tag(d, "dust")
    k.tag(k.motes((0, 2, 2.5), (8, 6, 3), n=160, r=(0.01, 0.03), color=(1.0, 0.75, 0.4), strength=4, seed=2, name="embers"), "dust")
    k.camera((2.6, -6.2, 0.5), (-0.2, 0, 2.3), lens=24)
    k.post(mist=(10, 60, (0.66, 0.4, 0.17), 0.38), bloom=0.5, bloom_threshold=1.0, vignette=0.35, contrast=10, saturation=1.05)
