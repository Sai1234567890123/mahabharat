"""REF-0304 middle beat as an original Yoganidra / Vishwaroopa title relief (9:16): a dark burnished-bronze sculptural
head of Krishna-Narayana resting amid swirling obsidian cosmic tendrils, a glowing golden solar-eclipse corona ring
below and behind the face giving chiaroscuro rim light, tiny golden orbital rings and faint dust in a black void."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Yoganidra Relief: Bronze Narayana over the Eclipse Ring"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark sculptural bronze deity head (medium-wide relief framing)", src="middle_beats", tags=["deity"], min=0.06),
    dict(item="Glowing golden solar-eclipse corona ring below the face", src="middle_beats / lighting", tags=["eclipse"], min=0.02),
    dict(item="Swirling dark metallic cosmic tendrils / obsidian waves", src="start/middle beats / atmosphere", tags=["tendrils"], min=0.08),
    dict(item="Tiny floating golden orbital rings", src="vfx_elements", tags=["rings"], min=0.002),
    dict(item="Frontal sculptural reveal", src="camera_angle", cam=dict(lens_min=35)),
    dict(item="High-contrast chiaroscuro rim light from the eclipse halo; obsidian black, dark bronze, champagne gold, amber corona, cool steel glints", src="lighting / palette", visual=True),
]
VISUAL = {5: "partial: dark burnished-bronze crowned head and shoulders in chiaroscuro against the eclipse, obsidian tendrils and tiny gold orbital rings in black void; the eclipse reads as a pale cream disc with a dark core rather than a thin amber corona ring, the face itself stays mostly in shadow, and it is a standing bust not a resting head"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(304)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.004, 0.003, 0.002), strength=0.2)
    bronze = k.mat_noise("dark_bronze", (0.04, 0.025, 0.012), (0.2, 0.12, 0.05), scale=6, rough=0.3, metal=0.9, bump=0.4)
    h = k.hero("krishna", (0, 0, 0), 0, "stand", tag_name="deity", silhouette=bronze)
    hp = a4.head_point(h, 0.5)
    cam = (hp.x, hp.y - 2.4, hp.z + 0.1)
    ec = a4.eclipse(k, (hp.x, hp.y + 2.0, hp.z - 0.42), 0.4, cam, corona=(1.0, 0.62, 0.25), strength=8, name="eclipse")
    k.tag(ec, "eclipse")
    obs = k.mat("obsidian", (0.01, 0.009, 0.01), rough=0.15, metal=0.8)
    tw = a4.obsidian_waves(k, (hp.x, hp.y + 0.9, hp.z - 0.3), (1.2, 0.6, 1.0), 20, obs, r=(0.1, 0.3), seed=3, name="tendrils")
    for o in (tw if isinstance(tw, list) else [tw]):
        k.tag(o, "tendrils")
    gold = k.emission("orbit_gold", (1.0, 0.75, 0.35), 8)
    for i in range(9):
        p = (hp.x + rnd.uniform(-0.9, 0.9), hp.y + rnd.uniform(-0.6, 0.6), hp.z + rnd.uniform(-0.9, 0.9))
        k.tag(k.torus(f"orbit{i}", rnd.uniform(0.03, 0.07), 0.006, p, gold, rot=(rnd.uniform(40, 90), rnd.uniform(-30, 30), 0), seg=32,
                      minor=6), "rings")
    k.light("POINT", (hp.x, hp.y + 0.9, hp.z - 0.6), color=(1.0, 0.6, 0.25), energy=60, size=0.3)
    k.light("AREA", (hp.x - 0.4, hp.y - 0.5, hp.z - 0.6), color=(1.0, 0.6, 0.25), energy=8, size=0.4, target=tuple(hp))
    k.light("SPOT", (hp.x + 1.2, hp.y - 1.0, hp.z + 1.0), color=(0.7, 0.8, 0.9), energy=60, size=0.2, target=tuple(hp), spot=25)
    k.motes(tuple(hp), (1.2, 1.0, 1.4), n=200, r=(0.002, 0.006), color=(1.0, 0.8, 0.5), strength=4, seed=2, name="dust")
    k.camera(cam, (hp.x, hp.y, hp.z - 0.12), lens=70, dof_target=tuple(hp), fstop=5.6)
    k.post(bloom=0.45, bloom_threshold=1.2, vignette=0.45, contrast=14, saturation=1.0)
