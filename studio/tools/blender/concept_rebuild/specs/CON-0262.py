"""CON-0262 Gurukul archery trial rack-focus: extreme close-up shallow-DOF shot on bow grip and dual brass arrowheads
sharp in the foreground, young Arjuna's focused profile softly blurred in the midground against sunlit misty cliffs."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Gurukul Archery Trial: Rack-Focus on Bow Grip and Dual Arrowheads"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Ornate wood-and-brass bow grip in sharp left foreground", src="original_shot_description / camera_plan", tags=["bow"], min=0.04, where="left"),
    dict(item="Dual metallic arrowheads poised at the bow grip", src="original_shot_description", tags=["arrows"], min=0.012),
    dict(item="Young archer drawing the bow, face softly blurred in background", src="original_shot_description", tags=["archer"], min=0.06),
    dict(item="Misty sunlit mountain cliffs in the background", src="lighting_plan", tags=["cliffs"], min=0.08),
    dict(item="Tight telephoto over-the-bow profile with shallow depth-of-field", src="camera_plan", cam=dict(lens_min=65, dof=True)),
    dict(item="Warm golden-hour sunlit haze rim-lighting hair and brass tips against sage-cream misty cliffs", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    rnd = random.Random(262)
    k.render_setup(samples=24, style="photoreal", exposure=0.1)
    k.world_sky(zenith=(0.34, 0.43, 0.44), horizon=(0.86, 0.8, 0.65), ground=(0.18, 0.2, 0.14), strength=1.35,
                sun_dir=(0.65, 0.75, 0.22), sun_color=(1.0, 0.82, 0.48), sun_glow=1.5, glow_size=0.35)
    k.sun(azimuth=135, elevation=15, color=(1.0, 0.82, 0.48), strength=4.5, angle=3)
    k.ground(size=300, c1=(0.14, 0.16, 0.1), c2=(0.24, 0.22, 0.15), scale=0.4, bump=0.5)
    # misty sage-green Himalayan cliffs and forest trees in distance
    cliff_m = k.mat_noise("mist_cliff", (0.14, 0.19, 0.15), (0.3, 0.34, 0.26), scale=0.08, rough=0.85, bump=0.6)
    cliffs = [k.mountains((0, 42, 0), width=75, height=28, depth=14, m=cliff_m, seed=262, peaks=8)]
    bark = k.mat("pine_bark", (0.14, 0.09, 0.06), rough=0.9)
    leaf = k.mat_noise("sage_leaf", (0.12, 0.22, 0.12), (0.22, 0.3, 0.18), scale=1.5, rough=0.75)
    for x in (-12, -5, 4, 11, 18):
        tr, ca = k.tree((x, 22 + rnd.uniform(-3, 4), 0), h=11, trunk_r=0.45, canopy_r=4.2, bark=bark, leaf=leaf, seed=int(abs(x) + 5))
        cliffs += [tr, ca]
    for o in cliffs:
        k.tag(o, "cliffs")
    # young Arjuna drawing bow in midground-right, face softly blurred behind foreground bow
    # With face=-145, his +X bow arm points along (-0.82, -0.57) toward foreground-left camera
    k.hero("arjuna", (0.35, 0.55, 0.0), -145, "bow_full_draw", scale=1.0, tag_name="archer")
    # foreground hero prop: weathered wood + antique brass bow grip & recurved limbs
    wood_m = k.mat_noise("bow_wood", (0.16, 0.09, 0.045), (0.28, 0.16, 0.08), scale=8.0, rough=0.45, bump=0.35)
    brass_m = k.mat("antique_brass", (0.85, 0.62, 0.22), rough=0.22, metal=0.95)
    str_m = k.mat("bow_string", (0.85, 0.78, 0.65), rough=0.5)
    bw = k.bow((-0.24, -0.25, 1.48), h=1.85, m=wood_m, rot=(6, 0, 145), string_m=str_m, name="fg_bow", draw=0.28)
    grip = k.cyl("bow_grip_brass", 0.036, 0.24, (-0.24, -0.25, 1.36), brass_m, seg=20, r2=0.034, rot=(6, 0, 145))
    ring1 = k.torus("grip_ring1", 0.04, 0.008, (-0.24, -0.25, 1.40), brass_m, rot=(6, 0, 0), seg=24, minor=8)
    ring2 = k.torus("grip_ring2", 0.04, 0.008, (-0.24, -0.25, 1.56), brass_m, rot=(6, 0, 0), seg=24, minor=8)
    for o in (bw, grip, ring1, ring2):
        k.tag(o, "bow")
    # dual sharp metallic arrowheads nocked across the bow grip pointing toward left-foreground
    a1 = k.arrow((0.28, 0.08, 1.52), (-0.52, -0.45, 1.49), r=0.014, m=wood_m, head_m=brass_m, name="fg_arrow_a")
    a2 = k.arrow((0.28, 0.14, 1.46), (-0.50, -0.39, 1.43), r=0.014, m=wood_m, head_m=brass_m, name="fg_arrow_b")
    for o in (a1, a2):
        k.tag(o, "arrows")
    # warm rim key on arrow tips and Arjuna's hair + soft sage fill
    k.light("SPOT", (1.6, 1.2, 2.3), color=(1.0, 0.78, 0.42), energy=260, size=0.4, target=(-0.2, -0.2, 1.5), spot=40)
    k.light("AREA", (-2.2, -1.6, 1.8), color=(0.82, 0.88, 0.8), energy=140, size=2.5, target=(0.1, 0.3, 1.55))
    # focus locked squarely on the foreground bow grip & dual arrowheads; f/1.4 blurs Arjuna's face and distant cliffs
    k.camera((-0.82, -1.05, 1.48), (-0.02, -0.02, 1.52), lens=85, dof_target=(-0.24, -0.25, 1.48), fstop=1.4)
    k.post(mist=(12, 60, (0.78, 0.78, 0.68), 0.45), bloom=0.35, bloom_threshold=1.2, vignette=0.28, contrast=8, saturation=1.08)
