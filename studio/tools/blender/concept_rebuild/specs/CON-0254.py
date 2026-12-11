"""CON-0254 dusk war-camp grief two-shot: Krishna kneels beside the fallen Abhimanyu laid on a low cot outside the
Pandava tents, the Gandiva bow propped by the cot, a campfire as warm key, sunset rim, torch-lit warriors behind
against a cool slate twilight sky. Eye-level / slightly low filmic framing."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Dusk Camp after Abhimanyu's Fall: Krishna Keeps Vigil"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Grieving hero kneeling in the foreground (medium two-shot)", src="description / story_purpose", tags=["krishna"], min=0.04),
    dict(item="The fallen / wounded warrior he tends", src="description / story_purpose", tags=["wounded"], min=0.02),
    dict(item="Gandiva bow beside them", src="required_assets", tags=["bow"], min=0.002),
    dict(item="Torch-lit warriors backing the two-shot", src="description", tags=["warriors"], min=0.03),
    dict(item="Burning torches / campfire as warm key", src="lighting", tags=["fire"], min=0.003),
    dict(item="War-camp tents", src="story_purpose (wartime tent scenes)", tags=["tents"], min=0.03),
    dict(item="Eye-level / slightly low filmic camera", src="camera_plan", cam=dict(z_max=1.7)),
    dict(item="Warm saffron-amber fire key and sunset rim against cool dusk slate-blue sky; bronze, forest green, terracotta skin", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: warm saffron campfire key on Krishna kneeling by the shrouded Abhimanyu, Gandiva propped by the cot, torch-lit warriors and tents behind; but the sky/haze reads pale beige-mauve instead of cool slate-blue twilight, the mist washes the background, the lying figure under the shroud reads only as red cloth"}


def build(k):
    rnd = random.Random(254)
    k.render_setup(samples=20, style="3d", exposure=0.4)
    k.world_sky(zenith=(0.05, 0.08, 0.16), horizon=(0.55, 0.32, 0.2), ground=(0.06, 0.05, 0.04), strength=1.2,
                sun_dir=(0.3, 1, 0.03), sun_color=(1.0, 0.5, 0.2), sun_glow=1.5, glow_size=0.2)
    k.sun(azimuth=165, elevation=5, color=(1.0, 0.55, 0.25), strength=2.5)
    k.ground(size=200, c1=(0.09, 0.07, 0.05), c2=(0.2, 0.15, 0.1), scale=0.5, bump=0.4)
    # Krishna kneeling, turned toward the cot
    k.hero("krishna", (-0.55, 0.1, 0), 55, "kneel", tag_name="krishna")
    # Abhimanyu on a low cot, a pale cloth over him
    wood = k.mat_noise("cot_wood", (0.12, 0.06, 0.03), (0.26, 0.14, 0.07), scale=6, rough=0.6, bump=0.2)
    cot = [k.box("cot_frame", (2.1, 0.9, 0.1), (0.75, 0.45, 0.42), wood)]
    for x in (-0.25, 1.75):
        for y in (0.05, 0.85):
            cot.append(k.cyl(f"cot_leg{x}_{y}", 0.05, 0.38, (x, y, 0), wood, seg=8))
    body = k.kit("krk_pandava_archer", (0.75, 0.45, 0.62), 0, scale=1.0)
    body.rotation_euler = (math.radians(-90), 0, math.radians(90))
    k.tag(body, "wounded")
    cloth = k.mat_noise("shroud", (0.7, 0.62, 0.48), (0.85, 0.78, 0.62), scale=3, rough=0.9, bump=0.3)
    sh = k.box("shroud", (1.3, 0.75, 0.22), (1.15, 0.45, 0.62), cloth)
    k.displace(sh, strength=0.05, size=0.2, seed=2)
    k.tag(sh, "wounded")
    for o in cot:
        k.tag(o, "wounded")
    # the Gandiva bow propped against the cot
    bw = k.kit("krk_great_bow", (1.95, 0.0, 0.0), face=0, scale=1.0)
    bw.rotation_euler = (0, math.radians(-75), math.radians(10))
    k.tag(bw, "bow")
    # campfire in front-left: warm key
    fire_m = k.emission("campfire", (1.0, 0.45, 0.1), 30)
    fi = []
    for i in range(6):
        fi.append(k.cyl(f"flame{i}", rnd.uniform(0.08, 0.16), rnd.uniform(0.4, 0.8), (-1.15 + rnd.uniform(-0.15, 0.15), -0.7 + rnd.uniform(-0.15, 0.15), 0.05),
                        fire_m, seg=8, r2=0.0))
    for i in range(5):
        a = 2 * math.pi * i / 5
        fi.append(k.cyl(f"log{i}", 0.06, 0.6, (-1.15 + math.cos(a) * 0.3, -0.7 + math.sin(a) * 0.3, 0.05), wood, seg=8,
                        rot=(70, 0, math.degrees(a) + 90)))
    k.light("POINT", (-1.15, -0.7, 0.6), color=(1.0, 0.5, 0.15), energy=900, size=0.3)
    # warriors with torches and tents behind
    sil = k.mat("warrior_dark", (0.05, 0.04, 0.035), rough=0.6)
    wr = k.soldier_line(-7, 7, 7.5, 9, kind="krk_pandava_archer", m=sil, seed=4, face=0, jitter=0.6, tag_name="warriors")
    tm = k.emission("torch_fire", (1.0, 0.5, 0.12), 25)
    for i, r in enumerate(wr):
        if i % 2 == 0:
            x, y = r.location.x + 0.35, r.location.y - 0.2
            fi.append(k.cyl(f"torch_pole{i}", 0.03, 2.2, (x, y, 0), wood, seg=6))
            fi.append(k.sphere(f"torch_flame{i}", 0.12, (x, y, 2.3), tm, scale=(1, 1, 1.8)))
            k.light("POINT", (x, y - 0.3, 2.4), color=(1.0, 0.5, 0.15), energy=250, size=0.2)
    for o in fi:
        k.tag(o, "fire")
    te = k.kit("krk_war_tent", (-10, 20, 0), face=25, scale=0.55)
    k.tag(te, "tents")
    k.tag(k.instance(te, (10, 22, 0), face=-25, scale=0.6), "tents")
    k.tag(k.instance(te, (-3, 30, 0), face=0, scale=0.5), "tents")
    k.light("AREA", (3, -3, 3), color=(0.4, 0.5, 0.8), energy=150, size=4, target=(0.3, 0.3, 0.8))
    k.camera((0.9, -4.6, 1.05), (0.4, 0.6, 1.0), lens=38, dof_target=(0, 0.2, 0.9), fstop=2.8)
    k.post(mist=(8, 40, (0.25, 0.25, 0.3), 0.3), bloom=0.5, bloom_threshold=1.0, vignette=0.35, contrast=10, saturation=1.1)
