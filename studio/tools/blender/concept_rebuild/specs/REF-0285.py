"""REF-0285 (reel, middle beats: 'when the wheel sank into the earth') as a Mahabharata frame: Karna's final stand.
Karna strains at his chariot wheel, sunk to the hub in the mud of Kurukshetra, the wrecked chariot tilted behind
him, a giant amber sun disc low in a haze of ash and embers. His face and armour are split-lit: cold cyan-teal key
from the left, burning orange rim from the sun. Tight medium-wide three-quarter angle, weathered bronze, deep
shadows, molten amber haze. Karna is the one rig, 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna's final stand: the wheel sinks into the earth"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna straining at the stuck wheel, centred", src="middle_beats / mahabharata_application",
         tags=["karna"], min=0.04, where="center"),
    dict(item="Chariot wheel sunk into the mud", src="middle_beats / blender_tasks", tags=["wheel"], min=0.03),
    dict(item="Muddy battlefield ground", src="blender_tasks / atmosphere", tags=["mud"], min=0.08),
    dict(item="Giant glowing amber sun disc behind", src="lighting / vfx_elements", tags=["sun"], min=0.03),
    dict(item="Dense battlefield embers and ash", src="vfx_elements / atmosphere", tags=["embers"], min=0.001),
    dict(item="Weathered bronze wrecked chariot behind him", src="blender_tasks", tags=["chariot"], min=0.02),
    dict(item="Backlit amber sun with razor cyan-teal vs burning-orange split light on Karna",
         src="lighting", visual=True),
    dict(item="Scorching amber-orange, charcoal black, molten gold, cold cyan-teal accents; chiaroscuro hybrid look",
         src="palette / art_style", visual=True),
]
VISUAL = {
    6: "partial: a big amber sun disc backlights Karna with a hot orange rim and long shadows, but the cyan-teal key "
       "only tints the wheel rim and his left edge; no clear teal/orange split on the face at this distance",
    7: "partial: scorching amber haze, charcoal mud and molten-gold sun read strongly; teal is a thin accent and the "
       "braced pose reads as bracing beside the wheel more than lifting it",
}


def build(k):
    import bpy
    from mathutils import Vector
    rnd = random.Random(285)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.08, 0.1), horizon=(0.9, 0.42, 0.1), ground=(0.04, 0.02, 0.01), strength=0.9)
    k.sun(azimuth=200, elevation=8, color=(1.0, 0.5, 0.15), strength=4.0, angle=2)

    mud = k.mat_noise("mud", (0.06, 0.035, 0.02), (0.14, 0.08, 0.04), scale=1.2, rough=0.5, bump=0.5)
    k.tag(k.box("mud_ground", (120, 160, 0.2), (0, 40, -0.1), mud), "mud")
    bronze = k.mat_noise("bronze", (0.35, 0.2, 0.08), (0.55, 0.34, 0.14), scale=6, rough=0.45, metal=0.9, bump=0.3)
    wood = k.mat("dark_wood", (0.08, 0.04, 0.02), 0.8)

    # sun disc low behind (solid emission + soft glow)
    sc = Vector((-40, 160, 30))
    k.tag(k.sphere("sun_core", 14, sc, k.emission("sun_m", (1.0, 0.5, 0.1), 5.0), seg=48), "sun")
    g = k.sphere("sun_glow", 24, sc + Vector((0, 8, 0)), k.glow_falloff("sun_glow_m", (1.0, 0.4, 0.08), 1.2, 1.6),
                 seg=48)
    g.visible_shadow = False

    # the sunk wheel: centre below hub height, so the lower third is buried
    w = k.wheel((-1.05, -0.2, 0.55), r=1.0, spokes=10, m=wood, rim_m=bronze, face=90, name="wheel")
    w.rotation_euler[1] = math.radians(8)
    k.tag(w, "wheel")
    k.tag(k.sphere("mud_heap", 0.9, (-1.05, -0.2, -0.05), mud, seg=16, scale=(1.6, 0.8, 0.3)), "mud")
    # wrecked chariot tilted behind
    ch = k.kit("krk_chariot_wreck", (1.8, 9.0, 0), face=30)
    ch.rotation_euler[1] = math.radians(-8)
    k.tag(ch, "chariot")

    # Karna braced, straining at the wheel
    h = k.hero("karna", (0.15, 0.1, 0), face=-20, pose_name="braced", tag_name="karna")
    # split light: teal key from the left-front, orange rim from behind-left (sun side) and right
    k.light("SPOT", (-3.5, -2.5, 2.2), color=(0.15, 0.6, 0.72), energy=400, size=0.3, target=(0, 0, 1.3), spot=30)
    k.light("SPOT", (2.5, 3.0, 2.4), color=(1.0, 0.45, 0.1), energy=1600, size=0.3, target=(0, 0, 1.3), spot=30)
    k.light("SPOT", (-1.5, 4.0, 2.0), color=(1.0, 0.55, 0.15), energy=900, size=0.3, target=(0, 0, 1.3), spot=30)

    em = k.motes((0, 2, 2), (4, 4, 2.5), n=180, r=(0.008, 0.025), color=(1.0, 0.55, 0.15), strength=8.0, seed=5)
    k.tag(em, "embers")
    ash = k.motes((0, 2, 2), (4, 4, 2.5), n=120, r=(0.008, 0.02), color=(0.5, 0.45, 0.4), strength=0.6, seed=6,
                  name="ash")
    k.camera((1.6, -4.4, 1.0), (-0.2, 1.0, 1.2), lens=38)
    k.post(mist=(10, 120, (0.75, 0.35, 0.1), 0.35), bloom=0.4, grain=0.05, vignette=0.4,
           tint=(1.0, 0.65, 0.35, 0.1), saturation=1.1, contrast=18)
