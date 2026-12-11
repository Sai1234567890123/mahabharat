"""CON-0261 Krishna dancing/fluting atop Kaliya's hood on the Yamuna: heroic low angle, Krishna full-body on the serpent
head, an extreme-foreground amber serpent eye and jewelled obsidian scales across the lower third, golden god-rays
piercing overcast river clouds, emerald gems on the hoods. Stylized-realistic 3D."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Krishna on Kaliya's Hood: Flute above the Serpent Eye"
CHECKLIST = [
    dict(item="Full-body Krishna perched on the giant serpent head, playing his flute", src="description / camera", tags=["krishna"], min=0.02),
    dict(item="Kaliya's obsidian-scaled hoods (multi-headed serpent)", src="description / style", tags=["kaliya"], min=0.15),
    dict(item="Extreme-foreground glowing amber serpent eye framing the bottom edge", src="description", tags=["eye"], min=0.004, where="bottom"),
    dict(item="Emerald jewels on the serpent hood", src="lighting / palette", tags=["gems"], min=0.0008),
    dict(item="God-rays piercing overcast river clouds", src="lighting", tags=["rays"], min=0.02),
    dict(item="Yamuna water around the serpent", src="style atmosphere", tags=["water"], min=0.01),
    dict(item="Dramatic heroic low angle looking up", src="camera", cam=dict(z_max=1.5, pitch_min=10)),
    dict(item="Backlit saffron pitambara, god-rays, emerald gem sparkle", src="lighting", visual=True),
    dict(item="Cobalt skin, saffron-gold silk, obsidian-slate scales, amber eye, emerald accents", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {7: "partial: warm backlight and emerald gem sparkle read, Krishna's saffron silk is rim-lit; god-rays are only a faint fan behind the sun disc, overcast clouds barely read",
          8: "partial: cobalt Krishna, saffron-gold, obsidian scales and emerald gems are there; the foreground amber eye reads as a glowing dome, not an eye, and the primitive hoods look mushroom-like rather than cobra hoods"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent4 as a4
    rnd = random.Random(61)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.1, 0.13), horizon=(0.35, 0.36, 0.34), ground=(0.03, 0.06, 0.06), strength=1.0,
                sun_dir=Vector((0.1, 0.8, 0.6)).normalized(), sun_color=(1.0, 0.8, 0.45), sun_glow=4.0, glow_size=0.02)
    k.sun(azimuth=175, elevation=40, color=(1.0, 0.78, 0.45), strength=3.5, angle=2.0)
    water = k.plane("yamuna", 400, 400, (0, 0, 0.9), k.mat_noise("yamuna_m", (0.01, 0.04, 0.045), (0.03, 0.09, 0.08), scale=6,
                                                                  rough=0.12, bump=0.25))
    k.tag(water, "water")
    scale = k.mat_noise("kaliya_scales", (0.012, 0.014, 0.018), (0.07, 0.08, 0.09), scale=28, rough=0.22, bump=0.8)
    belly = k.mat_noise("kaliya_belly", (0.12, 0.1, 0.06), (0.25, 0.2, 0.12), scale=10, rough=0.35)
    gem = k.emission("emerald", (0.05, 1.0, 0.35), 25)
    S = []
    # main hood and head Krishna stands on
    neck = a4.tube(k, [(0, 7.5, -0.5), (0, 6.6, 1.0), (0, 5.4, 2.0), (0, 4.6, 2.4)], 1.1, 0.8, scale, name="kaliya_neck")
    hood = k.sphere("kaliya_hood", 1.0, (0, 5.0, 4.6), scale, seg=40, scale=(2.9, 0.35, 2.4))
    hood.rotation_euler = (math.radians(-15), 0, 0)
    head = k.sphere("kaliya_head", 1.0, (0, 3.4, 2.4), scale, seg=32, scale=(1.2, 2.0, 0.5))
    S += [neck, hood, head]
    G = []
    for i in range(9):
        a = math.radians(-70 + i * 17.5)
        G.append(k.sphere(f"gem{i}", 0.12, (math.sin(a) * 2.3, 4.6, 4.4 + math.cos(a) * 1.8), gem))
    # four more hoods rising from the river either side
    for i, (x, y, h, f) in enumerate(((-6, 9, 3.4, 15), (6.5, 10, 3.8, -15), (-10, 14, 2.6, 25), (10.5, 15, 3.0, -25))):
        nk = a4.tube(k, [(x, y + 1.5, 0), (x, y + 0.6, h * 0.6), (x, y, h)], 0.9, 0.7, scale, name=f"neck{i}")
        hd = k.sphere(f"hood{i}", 1.0, (x, y - 0.2, h + 0.6), scale, seg=32, scale=(1.6, 0.3, 1.7))
        hd.rotation_euler = (math.radians(-10), 0, math.radians(f))
        S += [nk, hd]
        for j in (-1, 1):
            G.append(k.sphere(f"gem{i}{j}", 0.1, (x + j * 0.9, y - 0.7, h + 0.9), gem))
            k.sphere(f"seye{i}{j}", 0.07, (x + j * 0.35, y - 0.95, h + 0.1), k.emission("amber_s", (1.0, 0.45, 0.05), 20))
    # extreme-foreground serpent head: scales fill the lower third, one huge amber eye
    fg = k.sphere("kaliya_fg_head", 1.0, (1.5, 0.8, 0.4), scale, seg=48, scale=(2.6, 3.2, 1.0))
    fg.rotation_euler = (0, math.radians(8), math.radians(-25))
    k.displace(fg, strength=0.08, size=0.3)
    S.append(fg)
    for o in S:
        k.tag(o, "kaliya")
    eye = k.sphere("kaliya_eye", 0.38, (0.45, -0.15, 1.2), k.emission("amber_eye", (1.0, 0.42, 0.03), 5), seg=32,
                   scale=(1.0, 0.7, 0.75))
    pupil = k.box("pupil", (0.06, 0.1, 0.5), (0.42, -0.43, 1.2), k.mat("pupil_m", (0.0, 0.0, 0.0), 0.3))
    k.tag(eye, "eye"); k.tag(pupil, "eye")
    k.light("POINT", (0.45, -0.7, 1.4), color=(1.0, 0.5, 0.1), energy=40, size=0.3)
    for o in G:
        k.tag(o, "gems")
    # Krishna on the head, fluting
    K = Vector((0, 3.4, 2.85))
    kr = k.hero("krishna", tuple(K), face=0, pose_name="mudra", tag_name="krishna", scale=1.55)
    hp = a4.head_point(kr, 0.25)
    fl = k.cyl("flute", 0.025, 0.7, (0, 0, 0), k.mat("flute_m", (0.6, 0.45, 0.15), 0.4), rot=(0, 90, 0))
    fl.location = hp + Vector((-0.6, -0.24, -0.1))
    fl.rotation_euler = (0, math.radians(100), math.radians(10))
    k.tag(fl, "krishna")
    k.light("AREA", tuple(K + Vector((0, 4, 3))), color=(1.0, 0.75, 0.35), energy=2500, size=3, target=tuple(K + Vector((0, 0, 1))))
    k.light("AREA", tuple(K + Vector((-3, -5, 1))), color=(0.5, 0.6, 0.8), energy=600, size=4, target=tuple(K + Vector((0, 0, 1))))
    # god-rays through the overcast, cloud masses behind
    for o in k.light_rays((4, 60, 45), (0, 4, 2), n=6, length=70, spread=5, width=(0.3, 1.4), color=(1.0, 0.82, 0.5),
                          strength=0.3, seed=4):
        k.tag(o, "rays")
    for i, (p, r) in enumerate((((-30, 90, 30), 30), ((25, 100, 38), 34), ((0, 110, 55), 40))):
        c = k.disc(f"cloud{i}", r, p, a4.soft_glow(f"cloud{i}_m", (0.45, 0.45, 0.42), 1.0, 1.2, noise=1.0), rot=(90, 0, 0))
        c.visible_shadow = False
        k.tag(c, "rays")
    k.motes((0, 4, 2), (6, 4, 3), n=150, r=(0.01, 0.03), color=(0.8, 0.95, 1.0), strength=4, seed=6, name="spray")
    k.camera((0.0, -1.8, 1.2), tuple(K + Vector((0, 0, 0.4))), lens=22)
    k.post(mist=(15, 90, (0.35, 0.37, 0.36), 0.35), bloom=0.7, bloom_threshold=0.9, vignette=0.3, contrast=10, saturation=1.1)
