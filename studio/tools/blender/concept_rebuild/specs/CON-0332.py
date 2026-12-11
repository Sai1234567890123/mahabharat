"""CON-0332 Wall-slam impact beat (2D anime cel look): a locked-off side-profile medium-wide of Bhima's mace blow
hurling a Kaurava foot-soldier into an olive cliff face, the rock bursting in radial white/black cracks with a
shockwave ring, rock chips and dust, a bold white smear arc trailing the mace; clear daylight two-tone cel shading."""
import math
import random
TITLE = "Bhima's mace slams a Kaurava soldier into the cliff wall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bhima in side profile following through the blow", src="story / camera", tags=["hero"], min=0.03),
    dict(item="Foe slammed and recoiling against the wall", src="description", tags=["foe"], min=0.02),
    dict(item="Olive cliff wall with radial shatter cracks", src="vfx / background", tags=["wall"], min=0.15),
    dict(item="Impact shockwave ring, dust and rock-chip burst", src="vfx", tags=["impact"], min=0.015),
    dict(item="Bold white smear arc", src="vfx", tags=["smear"], min=0.005),
    dict(item="Locked-off side-profile camera perpendicular to the wall plane", src="camera", cam=dict(z_min=0.8, z_max=2.0, pitch_min=-8, pitch_max=8)),
    dict(item="Clear daylight with crisp two-tone cel shadows", src="lighting", visual=True),
    dict(item="Palette: warm brown/ochre, slate-blue shadows, bone grey, muted olive rock, white/black impact dust", src="palette", visual=True),
]
VISUAL = {6: "partial: clear daylight with flat two-tone cel shading on the wall and foe; the hero stands in his own shadow and reads mostly dark",
          7: "partial: olive rock, bone-grey foe, warm ochre ground, white impact rings and dust with black chips read; Bhima is the Arjuna rig seen from a back three-quarter (not a clean side profile), the mace is hidden and the radial cracks are faint under the rings"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="anime", exposure=-0.3)
    k.world_sky(zenith=(0.45, 0.6, 0.78), horizon=(0.8, 0.84, 0.85), ground=(0.4, 0.38, 0.3), strength=1.0)
    k.sun(azimuth=-130, elevation=50, color=(1.0, 0.95, 0.85), strength=3.5, angle=1.0)
    k.ground(200, c1=(0.42, 0.34, 0.2), c2=(0.55, 0.45, 0.28), scale=0.8)
    rock = k.mat_noise("olive_rock", (0.3, 0.3, 0.18), (0.45, 0.44, 0.28), scale=1.5, rough=0.9, bump=0.5)
    # cliff wall on the right, its face in the YZ plane at x = 2.0
    W = [k.box("cliff", (4.0, 12.0, 7.0), (4.0, 3.0, 3.5), rock),
         k.box("cliff_top", (3.0, 10.0, 3.0), (5.0, 5.0, 8.0), rock, rot=(0, 8, 0))]
    for o in W:
        k.tag(o, "wall")
    imp = (2.0, 0.6, 1.5)
    # radial cracks: dark ribbons on the wall face fanning out from the impact, white fresh-break core
    crack = k.emission("crack_m", (0.0, 0.0, 0.0), 0.0)
    rnd = random.Random(5)
    for i in range(12):
        a = 2 * math.pi * i / 12 + rnd.uniform(-0.15, 0.15)
        L = rnd.uniform(0.9, 1.8)
        pts = [(1.98, imp[1], imp[2])]
        for j in range(1, 4):
            t = L * j / 3
            pts.append((1.98, imp[1] + math.cos(a) * t + rnd.uniform(-0.08, 0.08), imp[2] + math.sin(a) * t + rnd.uniform(-0.08, 0.08)))
        k.tag(k.ribbon(f"crack{i}", pts, [0.07, 0.05, 0.03, 0.01], crack, up=(1, 0, 0)), "wall")
    k.tag(k.cyl("crater", 0.45, 0.1, (1.95, imp[1], imp[2]), k.mat("crater_m", (0.85, 0.85, 0.8), 0.9), seg=10, rot=(0, 90, 0), smooth=False), "wall")
    # Bhima (Arjuna rig stand-in) following through, kit gada in hand
    hero = k.hero("arjuna", (-0.4, 0.8, 0), -70, "sword_draw")
    A.slim(hero, 1)
    k.tag(hero.rig, "hero")
    hp = A.hand(hero, "R")
    g = k.kit("krk_gada", tuple(hp), 0, scale=1.3)
    g.rotation_euler = (0, math.radians(75), 0)
    k.tag(g, "hero")
    # foe slammed into the wall, body folded against it
    foe = k.kit("krk_kaurava_soldier", (1.55, 0.6, 0.35), 0, scale=1.0, m=k.mat("bone_grey", (0.55, 0.56, 0.6), 0.6))
    foe.rotation_euler = (math.radians(10), math.radians(-25), math.radians(-90))
    k.tag(foe, "foe")
    # impact: shock ring on the wall plane, dust puffs, rock chips
    for o in k.shock_rings(imp, [0.8, 1.2], color=(1.0, 1.0, 1.0), strength=6, thick=0.035):
        o.rotation_euler = (0, math.radians(90), 0)
        k.tag(o, "impact")
    wd = k.mat("dust_white", (0.92, 0.9, 0.85), 0.9)
    k.tag(A.blobs(k, "dust", (1.75, 0.0, 1.9), (0.2, 0.7, 0.9), 7, (0.1, 0.2), wd, seed=3), "impact")
    chip = k.mat("chip_m", (0.08, 0.08, 0.06), 0.9)
    for i in range(18):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.5, 1.6)
        p = (1.9 - rnd.uniform(0.1, 1.0), imp[1] + math.cos(a) * r, imp[2] + math.sin(a) * r * 0.8)
        k.tag(k.box(f"chip{i}", (0.08, 0.06, 0.05), p, chip, rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), 0)), "impact")
    # bold white smear arc of the mace swing (in the XZ plane, seen side-on)
    k.tag(k.smear((0.5, 0.7, 1.3), 0.75, 120, 330, width=0.14, color=(1.0, 1.0, 1.0), strength=5, plane_rot=(90, 0, 0)), "smear")
    k.camera((-1.4, -5.6, 1.3), (0.8, 1.0, 1.3), lens=36)
    k.post(posterize=8, ink=0.9, contrast=10, saturation=1.0, vignette=0.15)
