"""CON-0104 EP01 Arjuna vs Karna: medium-close heroic framing of Krishna and Arjuna on the burning battlefield. Fiery
crimson/amber under-lighting from the battle fires, a cool electric-blue divine glow on Krishna, heat haze and embers,
red/cyan glitch-bar accents over a high-contrast ink-dark frame. Slight dutch, low angle."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Krishna and Arjuna in the Fire: Warm/Cool Divine Calm"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna in medium-close heroic framing", src="original_shot_description", tags=["krishna"], min=0.08),
    dict(item="Arjuna beside him (two-shot)", src="original_shot_description", tags=["arjuna"], min=0.04),
    dict(item="Battle fire and embers (crimson/amber under-light source)", src="lighting_plan / required_assets", tags=["fire"], min=0.01),
    dict(item="Cool blue divine glow around Krishna", src="lighting_plan", tags=["divine_glow"], min=0.01),
    dict(item="Red/cyan glitch scanline bars", src="style vfx_elements", tags=["glitch"], min=0.005),
    dict(item="Slight dutch / low angle", src="camera_plan", cam=dict(z_max=1.5, pitch_min=0, lens_min=35)),
    dict(item="Warm/cool contrast: crimson-gold fire below vs electric Krishna-blue; deep charcoal", src="lighting_plan / palette", visual=True),
    dict(item="Intense mythic heat-haze battlefield energy", src="story_purpose / vfx", visual=True),
]
VISUAL = {}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.015, 0.02), horizon=(0.35, 0.06, 0.02), ground=(0.03, 0.01, 0.01), strength=1.0)
    k.ground(size=300, c1=(0.05, 0.03, 0.025), c2=(0.12, 0.05, 0.03), scale=0.5, bump=0.4)
    # Krishna (rigged), calm, blue divine glow behind his head
    k.hero("krishna", (0.35, 0.6, 0), face=-12, pose_name="mudra", scale=1.0)
    cam = (0.1, -2.6, 1.15)
    k.tag(k.halo((0.45, 0.85, 1.62), 0.55, color=(0.15, 0.55, 1.0), strength=10, face_to=cam, rays=12, name="krishna_halo"),
          "divine_glow")
    k.light("POINT", (0.5, 1.2, 1.7), color=(0.2, 0.5, 1.0), energy=250, size=0.4)
    k.light("AREA", (1.6, -0.6, 2.2), color=(0.35, 0.65, 1.0), energy=120, size=1.0, target=(0.35, 0.6, 1.5))
    # Arjuna: a Pandava archer at his side, nearer, lit from below by fire
    am = k.mat("arjuna_m", (0.28, 0.16, 0.08), rough=0.5)
    ar = k.kit("krk_pandava_archer", (-0.65, 0.0, 0), 20, 1.0, am)
    k.tag(ar, "arjuna")
    # battle fires behind and below
    for i, (x, y, s) in enumerate(((-3.0, 4, 1.2), (2.8, 5, 1.5), (-1.0, 8, 2.0), (4.5, 9, 1.8), (-5, 7, 1.4))):
        fire = A.flame_ribbon([Vector((x, y, 0)), Vector((x + 0.15, y, 0.7 * s)), Vector((x - 0.1, y, 1.4 * s)), Vector((x, y, 2.1 * s))],
                              1.0 * s, name=f"fire{i}", up=(0, 1, 0))
        for o in fire:
            k.tag(o, "fire")
    k.tag(A.embers((0, 3, 1.5), (4, 3, 1.6), n=220, color=(1.0, 0.4, 0.08), strength=25, seed=2, streak=0.25, dirn=(0.2, 0, 1)), "fire")
    sil = k.silhouette_mat(color=(0.03, 0.01, 0.01))
    k.kit("krk_chariot_wreck", (-5, 12, 0), 40, 1.0, sil)
    k.kit("krk_ape_banner", (5.5, 13, 0), 0, 1.0, sil)
    # crimson/amber under-light (fire bounce) on both figures
    k.light("AREA", (0, -1.0, 0.1), color=(1.0, 0.25, 0.05), energy=220, size=2.0, target=(0, 0.3, 1.4))
    k.light("SPOT", (-1.5, 3.5, 0.4), color=(1.0, 0.35, 0.08), energy=900, size=0.3, target=(-0.2, 0.3, 1.3), spot=40)
    # glitch bars: thin emissive red / cyan horizontal strips across the frame plane
    rnd = random.Random(7)
    G = []
    for i in range(9):
        col = (1.0, 0.05, 0.05) if i % 2 else (0.0, 1.0, 1.0)
        z = rnd.uniform(0.4, 2.1)
        x = rnd.uniform(-0.6, 0.6)
        G.append(k.plane(f"glitch{i}", rnd.uniform(0.4, 1.4), rnd.uniform(0.008, 0.03), (x, -1.4, z),
                         k.emission(f"glitch_m{i}", col, 4.0, alpha=0.8), rot=(90, 0, 0)))
    go = k.join(G, "glitch"); go.visible_shadow = False
    k.tag(go, "glitch")
    k.camera(cam, (0.0, 0.6, 1.45), lens=40, roll=6)
    k.post(mist=(5, 25, (0.3, 0.06, 0.02), 0.35), bloom=0.7, kuwahara=4, saturation=1.2, contrast=14, vignette=0.4)
