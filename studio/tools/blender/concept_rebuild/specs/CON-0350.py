"""CON-0350 Colour-script split: Hastinapura warmth vs Lakshagriha menace (2D anime / cel-shaded): a low heroic up-shot
of Arjuna on the sunlit palace stairs raising a glowing cyan divine bow-arrow; screen-left the sunlit gold Hastinapura
palace with spires, screen-right the burning lac house of Lakshagriha over crimson lava fissures; cyan magic ripples
spread across the floor at his feet and a magenta lightning bolt cracks the crimson sky. One frame that holds the three
colour zones of the colour script: warm palace gold, blood-crimson threat, electric cyan/violet magic."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Colour-script split: Hastinapura gold vs Lakshagriha crimson"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sunlit golden Hastinapura palace with spires", src="description / palette", tags=["palace"], min=0.08),
    dict(item="Burning lac house of Lakshagriha over crimson lava fissures", src="story_purpose / lighting", tags=["lakshagriha", "lava"],
         min=0.006),
    dict(item="Arjuna raising a glowing divine weapon", src="story_purpose / vfx", tags=["arjuna", "weapon"], min=0.003),
    dict(item="Cyan magic floor ripples at his feet", src="vfx", tags=["ripples"], min=0.004),
    dict(item="Magenta lightning bolt in the threat sky", src="vfx", tags=["bolt"], min=0.002),
    dict(item="Dramatic low up-shot", src="camera_plan", cam=dict(z_max=2.0, pitch_min=0)),
    dict(item="Sharp cel-lit contrast: sunny daylight gold, volcanic crimson/orange, cyan/magenta magic rim light",
         src="lighting", visual=True),
    dict(item="Warm gold/amber, blood-crimson and electric cyan/violet; swashbuckling turning to dread", src="palette / atmosphere",
         visual=True),
]
VISUAL = {6: "partial: hard cel split reads (sun-gold palace left, crimson sky and burning lac house right, cyan floor ripples and a magenta bolt), but the cyan weapon is a thin pale staff rather than a blazing astra and the magenta rim on Arjuna is faint",
          7: "partial: gold/amber, blood-crimson and electric cyan/violet zones are all present as a colour script, but the split sky is a hard flat seam and the lac-house flames read as stiff orange spikes, so it feels more diagrammatic than swashbuckling"}


def build(k):
    import math
    import random
    import bpy
    import _agent5 as A
    rnd = random.Random(3)
    k.render_setup(samples=20, style="anime", exposure=0.2)
    # sky: warm gold on the palace side, crimson on the threat side (gradient along X)
    sky = A.gradient_emit("split_sky", (1.0, 0.72, 0.3), (0.45, 0.02, 0.06), strength=1.2, axis="X", lo=-0.12, hi=0.12)
    A.flat_panel(k, "sky_panel", 260, 120, (0, 90, 30), (0, -12, 1.2), sky)
    k.world_sky(zenith=(0.3, 0.2, 0.25), horizon=(0.6, 0.35, 0.2), strength=0.4)
    k.sun(azimuth=-60, elevation=35, color=(1.0, 0.85, 0.55), strength=4.0)
    k.ground(c1=(0.25, 0.14, 0.07), c2=(0.35, 0.2, 0.1), scale=0.5, loc=(0, 0, -0.02))
    # palace stairs under the hero
    gold_stone = k.mat_noise("palace_stone", (0.75, 0.52, 0.22), (0.9, 0.7, 0.35), scale=3.0, rough=0.6, bump=0.1)
    P = []
    for i in range(5):
        P.append(k.box(f"stair{i}", (9 - i * 0.6, 1.0, 0.3 * (i + 1)), (-2, 2 + i * 1.0, 0.15 * (i + 1)), gold_stone))
    P.append(k.box("landing", (9, 6, 1.5), (-2, 9.5, 0.75), gold_stone))
    # Hastinapura palace block, left
    P.append(k.box("palace_body", (16, 8, 9), (-14, 22, 4.5), gold_stone))
    for j in range(6):
        P.append(k.pillar((-21 + j * 2.8, 17.6, 0), h=8.0, r=0.4, m=gold_stone, name=f"pp{j}"))
    for x, h in ((-20, 13), (-14, 18), (-8, 13)):
        P.append(k.spire((x, 22, 9), h=h, r=2.6, m=gold_stone, tiers=8, name=f"spire{x}"))
    for o in P:
        for q in (o if isinstance(o, (list, tuple)) else [o]):
            k.tag(q, "palace")
    # Lakshagriha: dark lac house on the right, burning
    lac = k.mat_noise("lac_wood", (0.06, 0.02, 0.015), (0.14, 0.04, 0.02), scale=4.0, rough=0.8, bump=0.3)
    L = [k.box("lac_body", (11, 7, 6), (13, 24, 3), lac), k.box("lac_roof", (12, 7.6, 1.0), (13, 24, 6.8), lac, rot=(0, 0, 0))]
    L.append(k.spire((13, 24, 7), h=7, r=3.0, m=lac, tiers=5, name="lac_spire"))
    for o in L:
        k.tag(o, "lakshagriha")
    fire = k.emission("fire_m", (1.0, 0.3, 0.04), 2.5)
    for i in range(9):
        x = 8 + i * 1.3 + rnd.uniform(-0.3, 0.3)
        hh = rnd.uniform(2.5, 6.0)
        o = k.cyl(f"flame{i}", rnd.uniform(0.5, 0.9), hh, (x, 20.3, rnd.uniform(4, 7)), fire, seg=8, r2=0.02)
        o.visible_shadow = False
        k.tag(o, "lakshagriha")
    lava = k.emission("lava_m", (1.0, 0.18, 0.02), 6.0)
    for i in range(6):
        a0 = (rnd.uniform(1.5, 4), rnd.uniform(-3, 1), 0.02)
        pts = [a0]
        for j in range(5):
            pts.append((pts[-1][0] + rnd.uniform(1.0, 2.2), pts[-1][1] + rnd.uniform(0.8, 2.6), 0.02))
        o = k.ribbon(f"fissure{i}", pts, [0.7, 0.6, 0.5, 0.4, 0.3, 0.08], lava, up=(0, 0, 1))
        k.tag(o, "lava")
    k.light("POINT", (11, 18, 4), color=(1.0, 0.2, 0.05), energy=40000, size=3)
    k.light("POINT", (7, 6, 1), color=(1.0, 0.25, 0.05), energy=4000, size=1)
    # Arjuna raising a glowing cyan weapon
    A.register_poses(k)
    h = k.hero("arjuna", (0, 0.6, 0), face=-15, pose_name="arms_raised", tag_name="arjuna")
    A.no_hero_subsurf()
    bpy.context.view_layer.update()
    hp = A.hand(h, "R")
    wm = k.emission("weapon_cyan", (0.3, 0.95, 1.0), 4.0)
    w = k.cyl("divine_arrow", 0.09, 3.4, (hp.x, hp.y, hp.z - 0.8), wm, seg=8, r2=0.015)
    k.tag(w, "weapon")
    k.light("POINT", (hp.x - 1.5, hp.y - 1.0, hp.z), color=(0.3, 0.9, 1.0), energy=1500, size=0.5)
    k.light("POINT", (1.5, 3.5, 2.0), color=(0.9, 0.2, 1.0), energy=800, size=0.5)   # magenta rim
    # cyan floor ripples
    for o in k.shock_rings((0, 0.6, 0.03), (1.2, 2.2, 3.4), color=(0.2, 0.95, 1.0), strength=6.0, thick=0.05, squash=0.8,
                           name="ripple"):
        k.tag(o, "ripples")
    # magenta bolt in the crimson sky
    bm = k.emission("bolt_m", (1.0, 0.25, 0.9), 8.0)
    k.tag(A.bolt(k, (16, 40, 34), (12, 30, 9), 10, 1.4, bm, 5, "bolt", w=0.45), "bolt")
    k.camera((0.5, -5.2, 0.8), (-0.4, 8, 3.6), lens=24)
    k.post(bloom=0.4, bloom_threshold=1.2, posterize=10, ink=0.8, vignette=0.25, saturation=1.15, contrast=10)
