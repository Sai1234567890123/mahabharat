"""CON-0261 Krishna dancing/playing flute atop Kalia Naag: dramatic low-angle looking up at cobalt-skinned Krishna
perched atop the giant obsidian-scaled serpent hood, emerald gems gleaming, an extreme foreground glowing amber serpent
eye filling the lower third, volumetric golden god-rays piercing overcast river clouds over dark Yamuna waters."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Krishna Atop Kalia Naag: Grace Over Monstrous Terror"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Full-body Krishna perched atop the giant serpent hood playing his flute", src="original_shot_description / camera_plan", tags=["krishna"], min=0.03, where="upper_half"),
    dict(item="Giant obsidian-scaled serpent hood with emerald jewels", src="lighting_plan / style", tags=["serpent"], min=0.14),
    dict(item="Extreme foreground glowing amber serpent eye filling the lower third", src="original_shot_description / camera_plan", tags=["serpent_eye"], min=0.02, where="lower_third"),
    dict(item="Dark Yamuna river waters below", src="style", tags=["water"], min=0.03),
    dict(item="Heavenly golden god-rays backlighting Krishna's saffron pitambara", src="lighting_plan", tags=["rays"], min=0.01),
    dict(item="Dramatic heroic low-angle looking up", src="camera_plan", cam=dict(z_max=1.0, pitch_min=15)),
    dict(item="Deep cosmic blue skin, saffron-gold silk, obsidian serpent scales, glowing amber eye and emerald gem accents", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(261)
    k.render_setup(samples=20, style="3d", exposure=0.1)
    k.world_sky(zenith=(0.12, 0.18, 0.26), horizon=(0.56, 0.58, 0.52), ground=(0.03, 0.08, 0.1), strength=1.2,
                sun_dir=(0.1, 0.88, 0.48), sun_color=(1.0, 0.84, 0.5), sun_glow=1.5, glow_size=0.35)
    k.sun(azimuth=170, elevation=32, color=(1.0, 0.86, 0.55), strength=3.8, angle=6)
    # dark Yamuna river surface + foam ripples
    water_m = k.mat_noise("yamuna", (0.015, 0.06, 0.08), (0.04, 0.14, 0.16), scale=1.8, rough=0.1, bump=0.25)
    k.tag(k.plane("yamuna_water", 220, 220, (0, 30, -1.6), water_m), "water")
    # Kalia Naag: sculpted obsidian-scaled main hood + flanking heads + coiled body
    scale_m = k.mat_noise("kalia_scales", (0.012, 0.014, 0.018), (0.055, 0.06, 0.075), scale=10.0, rough=0.24, metal=0.35, bump=0.65)
    gem_m = k.mat("emerald_gem", (0.04, 0.78, 0.32), rough=0.1, metal=0.2, emit=(0.08, 0.95, 0.4), emit_strength=3.0)
    srp = []
    # main neck & broad flared cobra hood supporting Krishna at z=1.55
    srp.append(a4.tube(k, [(0, 4.8, -1.8), (0, 4.0, 0.0), (0, 3.4, 1.35)], 0.95, 0.75, scale_m, name="main_neck"))
    srp.append(k.sphere("main_hood", 1.35, (0, 3.6, 1.05), scale_m, seg=28, scale=(1.45, 0.55, 1.15)))
    srp.append(k.sphere("main_head", 0.95, (0, 2.95, 1.35), scale_m, seg=24, scale=(1.15, 1.45, 0.45)))
    k.displace(srp[-2], strength=0.12, size=0.4, seed=1)
    # jewel-studded emerald gems on the hood crest
    for i, gx in enumerate((-0.7, -0.35, 0.0, 0.35, 0.7)):
        srp.append(k.sphere(f"gem{i}", 0.09, (gx, 2.35 + abs(gx) * 0.4, 1.45 - abs(gx) * 0.15), gem_m, seg=12, scale=(0.8, 0.6, 1.3)))
    # flanking serpent heads rising out of the river behind
    for sx in (-1, 1):
        srp.append(a4.tube(k, [(sx * 2.8, 5.5, -1.7), (sx * 2.4, 4.8, 0.1), (sx * 2.1, 4.2, 1.3)], 0.65, 0.5, scale_m, name=f"side_neck{sx}"))
        srp.append(k.sphere(f"side_hood{sx}", 0.95, (sx * 2.1, 4.4, 1.1), scale_m, seg=20, scale=(1.3, 0.5, 1.05)))
        srp.append(k.sphere(f"side_head{sx}", 0.65, (sx * 2.0, 3.85, 1.35), scale_m, seg=18, scale=(1.0, 1.3, 0.45)))
        srp.append(k.sphere(f"side_gem{sx}", 0.07, (sx * 2.0, 3.45, 1.45), gem_m, seg=10))
    # coiled body ridges breaching the water
    for i, (cx, cy, cr) in enumerate([(-3.2, 2.0, 1.1), (3.4, 1.8, 1.0), (-1.8, 6.2, 1.3), (2.5, 6.5, 1.2)]):
        srp.append(k.torus(f"coil{i}", cr, 0.42, (cx, cy, -1.45), scale_m, rot=(10, 15 * i, 0), seg=32, minor=10))
    for o in srp:
        k.tag(o, "serpent")
    # extreme foreground serpent snout/brow & glowing amber eye in the lower third
    fg_snout = k.sphere("fg_snout", 1.35, (-0.15, -1.1, -0.55), scale_m, seg=28, scale=(1.6, 0.85, 0.55))
    k.displace(fg_snout, strength=0.08, size=0.25, seed=9)
    brow = k.torus("fg_brow", 0.34, 0.08, (0.28, -1.75, -0.1), scale_m, rot=(80, 0, -15), seg=24, minor=8)
    amber_m = k.emission("serpent_amber_eye", (1.0, 0.48, 0.04), 9.0)
    slit_m = k.mat("slit_pupil", (0.005, 0.005, 0.005), rough=0.2)
    eye_orb = k.sphere("fg_eye", 0.24, (0.28, -1.78, -0.14), amber_m, seg=24, scale=(1.15, 0.75, 0.85))
    pupil = k.box("fg_pupil", (0.045, 0.22, 0.36), (0.28, -1.94, -0.14), slit_m)
    fg_gem = k.sphere("fg_emerald", 0.08, (-0.55, -1.65, -0.16), gem_m, seg=12)
    for o in (fg_snout, brow, eye_orb, pupil, fg_gem):
        k.tag(o, "serpent_eye")
    # Krishna atop the main serpent head, playing flute, flowing saffron pitambara
    kr = k.hero("krishna", (0.0, 3.1, 1.72), -8, "mudra", scale=1.02, tag_name="krishna")
    gold_m = k.mat("flute_gold", (1.0, 0.76, 0.24), rough=0.2, metal=0.95)
    flute = k.cyl("bansuri", 0.016, 0.62, (0.02, 2.86, 3.06), gold_m, seg=12, rot=(0, 82, -10))
    silk_m = k.mat("saffron_silk", (1.0, 0.55, 0.05), rough=0.35, emit=(1.0, 0.45, 0.04), emit_strength=0.4)
    pita1 = k.ribbon("pitambara_l", [(-0.22, 3.05, 2.65), (-0.75, 3.35, 2.35), (-1.25, 3.8, 1.95)], [0.22, 0.34, 0.12], silk_m, up=(0, 0, 1))
    pita2 = k.ribbon("pitambara_r", [(0.22, 3.05, 2.55), (0.72, 3.4, 2.15), (1.15, 3.9, 1.7)], [0.2, 0.3, 0.1], silk_m, up=(0, 0, 1))
    for o in (flute, pita1, pita2):
        k.tag(o, "krishna")
    # volumetric-look heavenly golden god-rays
    rays = k.light_rays((0.6, 11.0, 14.0), (0.0, 3.0, 1.5), n=12, length=20, spread=22, width=(0.6, 2.2),
                        color=(1.0, 0.82, 0.45), strength=1.5, seed=7)
    for o in rays:
        k.tag(o, "rays")
    k.light("AREA", (0.0, 6.5, 6.5), color=(1.0, 0.78, 0.4), energy=1200, size=4.0, target=(0, 3.1, 2.6))
    k.light("POINT", (0.3, -2.4, 0.15), color=(1.0, 0.55, 0.12), energy=65, size=0.3)
    k.light("AREA", (-1.5, -2.5, 2.5), color=(0.55, 0.72, 0.95), energy=220, size=3.0, target=(0, 3.1, 2.5))
    k.camera((-0.15, -3.3, 0.38), (0.0, 3.1, 2.25), lens=26, dof_target=(0.0, 3.1, 2.4), fstop=5.6)
    k.post(mist=(8, 65, (0.45, 0.48, 0.46), 0.48), bloom=0.6, bloom_threshold=1.1, vignette=0.35, contrast=10, saturation=1.15)
