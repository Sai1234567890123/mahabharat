"""REF-0109 stylised flame sprite study as a Mahabharata asset: the Agni flame of a temple oil lamp, a teardrop of
lime-yellow fire with a white-yellow core, tongues curling upward, centred straight-on against a dark backdrop
(the sprite-sheet framing of the reel, original lamp, no text)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Agni Lamp Flame Sprite"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Centred stylised teardrop flame with curling tongues", src="start/middle beats", tags=["flame"], min=0.05, where="center"),
    dict(item="Bright white-yellow inner core", src="lighting / palette", tags=["core"], min=0.01),
    dict(item="Temple oil lamp the flame burns on (Agni / diya application)", src="mahabharata_application", tags=["lamp"], min=0.02),
    dict(item="Straight-on centred sprite view", src="camera_angle", cam=dict(pitch_max=8, pitch_min=-8)),
    dict(item="Self-lit gradient: white core to lime/chartreuse rim on a pitch-black backdrop", src="lighting / palette", visual=True),
]
VISUAL = {4: "partial: self-lit lime/chartreuse teardrop with a white-yellow core and two upward tongues on pitch black reads as the stylised sprite; the gradient is a hard two-step rather than smooth, and the brass diya and ledge are almost invisible in the dark (the lamp share is mostly the dark ledge)"}


def build(k):
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.01, 0.01), horizon=(0.02, 0.02, 0.02), ground=(0.01, 0.01, 0.01), strength=1.0)
    # dark stone ledge and backdrop
    k.tag(k.box("ledge", (3, 1.2, 0.2), (0, 0.3, -0.1), k.mat("ledge_m", (0.06, 0.05, 0.05), rough=0.9)), "lamp")
    k.box("backdrop", (6, 0.1, 6), (0, 1.5, 1.5), k.mat("bd_m", (0.025, 0.025, 0.03), rough=1.0))
    # brass diya
    brass = k.mat("brass", (0.6, 0.42, 0.15), rough=0.3, metal=1.0)
    d = k.sphere("diya", 0.32, (0, 0, 0.12), brass, seg=24, scale=(1.0, 1.0, 0.4))
    st = k.cyl("diya_stem", 0.08, 0.1, (0, 0, 0.02), brass, seg=16)
    k.tag(k.join([d, st], "lamp_body"), "lamp")
    # flame: three tiers of glowing ribbons, lime outer, yellow mid, white core, tip curling upward and splitting
    base = Vector((0, 0, 0.22))
    outer = [base + Vector((0.06 * math.sin(t * 5.0) * t, 0, 0.95 * t)) for t in [i / 16 for i in range(17)]]
    lay = ((0.55, 1.0, 0.08, 2.0, 1.0), (1.0, 1.0, 0.35, 3.5, 0.62))
    for o in A.flame_ribbon(outer, 0.55, layers=lay, name="flame", up=(0, 1, 0)):
        k.tag(o, "flame")
    for j, s in enumerate((-1, 1)):
        tongue = [base + Vector((s * 0.12 + s * 0.12 * t + 0.05 * math.sin(t * 7), -0.01, 0.35 + 0.75 * t)) for t in [i / 12 for i in range(13)]]
        for o in A.flame_ribbon(tongue, 0.18, layers=((0.55, 1.0, 0.1, 2.0, 1.0),), name=f"tongue{j}", up=(0, 1, 0)):
            k.tag(o, "flame")
    core = [base + Vector((0.02 * math.sin(t * 4), -0.02, 0.5 * t)) for t in [i / 10 for i in range(11)]]
    for o in A.flame_ribbon(core, 0.2, layers=((1.0, 1.0, 0.9, 6, 1.0),), name="core", up=(0, 1, 0)):
        k.tag(o, "core")
    k.light("POINT", (0, -0.2, 0.6), color=(0.85, 1.0, 0.4), energy=8, size=0.2)
    k.camera((0, -3.4, 0.6), (0, 0, 0.6), lens=50)
    k.post(bloom=0.3, bloom_threshold=2.0, contrast=6, vignette=0.2)
