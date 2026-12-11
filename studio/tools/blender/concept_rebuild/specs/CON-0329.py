"""CON-0329 Vana Parva campfire under a colossal moon (stylised 3D feature look): a wide, eye-level night shot of the
exiled companions round a crackling campfire on a hilltop, Arjuna standing and pointing up at the dark mark on the
giant silver-white full moon, the others silhouetted; warm amber firelight from below, slate-blue moon rim, hazy
hills with tiny glowing settlements in the valley."""
import math
TITLE = "Arjuna points at the moon's mark over the exiles' campfire"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna standing by the fire, pointing up at the moon", src="description / story", tags=["arjuna"], min=0.02),
    dict(item="Companions gathered round the fire (silhouetted group)", src="description", tags=["group"], min=0.02),
    dict(item="Crackling campfire with ember glow", src="vfx / lighting", tags=["fire"], min=0.004),
    dict(item="Colossal full moon backdrop with a dark mark", src="description / art style", tags=["moon"], min=0.08),
    dict(item="Hazy hills and valley settlements under the night sky", src="atmosphere / vfx", tags=["hills"], min=0.08),
    dict(item="Eye-level wide campfire establishing shot", src="camera", cam=dict(z_min=0.8, z_max=2.2, pitch_min=-6, pitch_max=12)),
    dict(item="Warm flickering campfire key from below against cool slate-blue moon rim", src="lighting", visual=True),
    dict(item="Palette: deep midnight blue, campfire amber, silver-white moon, ochre fur, royal blue sash, bronze skin", src="palette", visual=True),
]
VISUAL = {6: "pass: warm amber campfire key lighting the figures from below against the cool slate-blue night and the silver moon rim",
          7: "partial: midnight blue, campfire amber, silver-white moon and bronze skin read; the 'Hanuman' fur figure is a crude ochre primitive blob in the left foreground (no Hanuman rig) and the companions read as pink-lit kit soldiers"}
# GATE FAIL after 3 previews: hills 7.9 % < 8 % (the near ridge is low so the colossal moon is not cut). Next fix: raise the
# far ridge (height 34 -> 45) or add a hilltop rock outcrop tagged hills behind the group.
# Wave 5: far ridge raised to 45.


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    def point_up(h):
        from moves import arm, DOWN
        arm(h, "R", (0.25, -0.25, 0.93), (0.15, -0.2, 0.97), (0.1, -0.15, 0.98))
        arm(h, "L", *DOWN)
        h.fingers("R", 85, point=True)
        h.turn("head", "X", -20)
    k.POSES["point_up"] = point_up

    k.render_setup(samples=20, style="3d", exposure=-0.2)
    k.world_sky(zenith=(0.005, 0.01, 0.04), horizon=(0.04, 0.07, 0.16), ground=(0.01, 0.015, 0.03), strength=1.0, stars=0.6)
    k.sun(azimuth=180, elevation=20, color=(0.55, 0.65, 1.0), strength=1.2, angle=1.0)
    # hilltop clearing
    k.ground(200, c1=(0.03, 0.04, 0.03), c2=(0.07, 0.07, 0.05), scale=1.0)
    # the colossal moon sitting on the far horizon, with a dark mark (the 'scar')
    moon = k.sphere("moon", 105, (-30, 420, 78), k.mat_noise("moon_m", (0.55, 0.58, 0.62), (0.95, 0.96, 1.0), scale=3,
                                                              rough=1.0, bump=0.2), seg=48)
    moon.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.85, 0.88, 1.0, 1)
    moon.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.5
    k.tag(moon, "moon")
    mark = k.sphere("moon_mark", 26, (-10, 318, 88), k.emission("mark_m", (0.35, 0.38, 0.48), 1.6), seg=24, scale=(1.2, 0.3, 0.8))
    k.tag(mark, "moon")
    # hazy hills and the valley with tiny glowing settlements
    k.tag(k.mountains((0, 300, -4), 900, 45, depth=30, m=k.mat("hills_far", (0.03, 0.05, 0.1), 0.9), seed=3), "hills")
    k.tag(k.mountains((0, 120, -8), 500, 14, depth=20, m=k.mat("hills_near", (0.015, 0.025, 0.05), 0.9), seed=7, name="hills2"), "hills")
    k.tag(k.motes((0, 140, 1), (120, 50, 4.0), 140, (0.08, 0.2), (1.0, 0.6, 0.25), 12.0, seed=5, name="settlements"), "hills")
    # campfire: log ring, flame cones, embers, flickering key
    wood = k.mat("logs", (0.12, 0.07, 0.04), 0.9)
    fire = []
    for i in range(5):
        a = 2 * math.pi * i / 5
        fire.append(k.cyl(f"log{i}", 0.06, 0.7, (math.cos(a) * 0.45, math.sin(a) * 0.45 + 2.0, 0.05), wood, seg=8,
                          rot=(80, 0, math.degrees(a) - 90)))
    fm = k.emission("flame_m", (1.0, 0.5, 0.12), 14)
    for i, (x, y, h) in enumerate(((0, 2.0, 0.9), (0.15, 2.05, 0.6), (-0.15, 1.95, 0.65))):
        fire.append(k.cyl(f"flame{i}", 0.2 - i * 0.04, h, (x, y, 0.05), fm, seg=12, r2=0.01))
    for o in fire:
        k.tag(o, "fire")
    k.tag(k.motes((0, 2.0, 1.4), (0.5, 0.5, 0.9), 50, (0.008, 0.02), (1.0, 0.55, 0.15), 14, seed=2, name="embers"), "fire")
    k.light("POINT", (0, 2.0, 0.6), (1.0, 0.5, 0.15), 900, 0.4)
    # Arjuna standing right of the fire, pointing at the moon
    ar = k.hero("arjuna", (1.1, 2.2, 0), 25, "point_up")
    A.slim(ar, 1)
    # companions: seated / standing kit figures, a big fur-cloaked shape (Hanuman stand-in from primitives)
    grp = [k.kit("krk_pandava_archer", (-1.2, 2.6, -0.45), -70, scale=0.95),
           k.kit("krk_pandava_archer_b", (-0.3, 3.1, -0.5), 180, scale=0.95)]
    fur = k.mat_noise("ochre_fur", (0.35, 0.22, 0.08), (0.55, 0.38, 0.15), scale=20, rough=0.9, bump=0.6)
    hn = [k.sphere("hn_body", 0.55, (0, 0, 0.6), fur, seg=16, scale=(1.1, 0.9, 1.1)),
          k.sphere("hn_head", 0.25, (0, -0.1, 1.35), fur, seg=16),
          k.sphere("hn_cloak", 0.65, (0, 0.1, 0.9), fur, seg=16, scale=(1.3, 0.9, 0.7)),
          k.cyl("hn_crown", 0.16, 0.22, (0, -0.1, 1.55), k.mat("crown_gold", (0.9, 0.62, 0.2), 0.3, metal=1.0), seg=12, r2=0.08)]
    h = k.join(hn, "hanuman_figure")
    h.location = (-1.6, 1.4, 0)
    grp.append(h)
    for o in grp:
        k.tag(o, "group")
    k.light("AREA", (-3, 12, 4), (0.5, 0.6, 1.0), 900, 6.0, target=(0, 2, 1))
    cam = (0.5, -3.3, 1.25)
    k.camera(cam, (-0.3, 6.0, 2.4), lens=28)
    k.post(mist=(20, 250, (0.04, 0.07, 0.16), 0.45), bloom=0.6, bloom_threshold=0.9, contrast=10, saturation=1.1, vignette=0.3)
