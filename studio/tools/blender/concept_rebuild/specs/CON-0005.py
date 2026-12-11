"""CON-0005 Armor Bracing Under Agneyastra (Kurukshetra, Karna vs Arjuna)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Armor Bracing Under Agneyastra"
CHECKLIST = [
    dict(item="Armored Maharathi (Karna) chest-and-head close-up", src="description / assets", tags=["karna"], min=0.25),
    dict(item="Forearm raised shielding the eyes", src="description / animation", tags=["karna"], min=0.25, visual=True),
    dict(item="Blinding golden-orange heat waves washing past", src="description", tags=["heatwave"], min=0.04),
    dict(item="Low 50 mm hero close-up (shake)", src="camera", cam=dict(lens_min=45, lens_max=60, pitch_min=0)),
    dict(item="Intense orange key + blue rim", src="lighting", visual=True),
    dict(item="Ember sparks streaming past", src="vfx", tags=["sparks"], min=0.003),
]
TARGET_CELL = (3, 9)
VISUAL = {1: "pass: right forearm thrown across the brow, palm out, eyes behind it; left fist low",
          4: "partial: warm orange key on skin and gold armour, blue-violet background; blue rim on his shoulders is faint"}
# Preview 3: 3/5 auto (karna 0.227 < 0.25 because a heat-wave sheet in front hid him), vs_target_cell 6.2 (the reel cell is a
# lit mech chest on violet; ours is much warmer). After it the front sheets were cut to one and the sparks dimmed: not previewed.


def shield_eyes(h):
    """right forearm thrown up across the brow, palm out to the blast; left fist clenched low, chin tucked"""
    from moves import arm
    h.move("torso", (0, 0.05, -0.05))
    h.turn("chest", "X", -6, keep=True)
    arm(h, "R", (0.45, -0.7, 0.55), (-0.85, -0.1, 0.5), (-0.9, -0.2, 0.3), palm=(0, -1, 0.2))
    arm(h, "L", (0.3, -0.25, -0.9), (0.25, -0.7, -0.45), (0.2, -0.8, -0.3))
    h.fingers("L", 85)
    h.fingers("R", 10, spread=10)
    h.turn("head", "X", 10)
    h.turn("head", "Z", 12)


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.POSES["shield_eyes"] = shield_eyes
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.015, 0.05), horizon=(0.03, 0.04, 0.12), ground=(0.02, 0.02, 0.04), strength=1.0)
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="shield_eyes", tag_name="karna")
    # blast key: huge orange-gold source in front, above-right
    k.light("AREA", (1.6, -3.0, 2.6), color=(1.0, 0.55, 0.15), energy=1400, size=2.5, target=(0, 0, 1.6))
    k.light("AREA", (0.6, -4.0, 1.0), color=(1.0, 0.7, 0.3), energy=500, size=3, target=(0, 0, 1.4))
    # blue rim from behind-left
    k.light("AREA", (-1.4, 1.6, 2.2), color=(0.25, 0.55, 1.0), energy=1500, size=1.2, target=(0, 0, 1.5))
    # background: blast glow behind his right shoulder + dark smoke
    bg = k.disc("blast_bg", 3.0, (3.5, 9.0, 3.5), k.glow_falloff("blast_bg_m", (1.0, 0.45, 0.1), 4.0, 1.5), rot=(90, 0, 0))
    bg.visible_shadow = False
    # heat waves: translucent rippling golden sheets sweeping across frame in front of and behind him
    import random
    rnd = random.Random(4)
    waves = []
    for i in range(5):           # one thin sheet in front (x range keeps it low/right of his face), the rest behind him
        y = rnd.choice([0.5, 0.9, 1.4, 1.8]) if i else -0.75
        z0 = rnd.uniform(1.0, 2.0) if i else 1.15
        pts = [(x, y + 0.08 * math.sin(x * 3 + i), z0 + 0.12 * math.sin(x * 2.2 + i * 1.7)) for x in [-1.5 + 0.2 * j for j in range(16)]]
        widths = [rnd.uniform(0.04, 0.12) * (0.4 + 0.6 * math.sin(math.pi * j / 15)) for j in range(16)]
        w = k.ribbon(f"heatwave{i}", pts, widths, k.glow_falloff(f"heat_m{i}", (1.0, 0.62, 0.2), rnd.uniform(0.6, 1.4), 0.8),
                     up=(0, 1, 0))
        w.visible_shadow = False
        waves.append(w)
    k.tag(k.join(waves, "heatwaves"), "heatwave")
    sp = a1.embers(k, (0.0, -0.3, 1.5), (1.4, 0.8, 0.6), n=140, color=(1.0, 0.7, 0.3), strength=12.0, seed=9, name="sparks",
                   length=(0.05, 0.2), width=(0.006, 0.014), dir=(1, 0.2, 0.15))
    k.tag(sp, "sparks")
    # 50 mm low close-up, slight dutch for shake
    k.camera((0.25, -1.45, 1.3), (-0.02, 0.0, 1.52), lens=50, roll=-4, dof_target=(0, -0.1, 1.65), fstop=2.0)
    k.post(bloom=0.8, bloom_threshold=0.9, vignette=0.4, contrast=10, saturation=1.1)
