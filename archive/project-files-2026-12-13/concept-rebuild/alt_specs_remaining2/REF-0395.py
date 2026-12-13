"""REF-0395 Elder's monologue (Bhishma counsel beat), monochrome stage portrait: a chest-up figure speaks out of a
pitch-black void under a hard overhead/front stage key that carves his hair, grey beard and patterned shawl, one hand
raised in an open gesture (middle/end beats). The reel is a real person on stage: we do NOT recreate him. Our Karna rig
stands in with a primitive grey beard, rendered fully grayscale. TARGET_CELL (3, 4)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Bhishma's Counsel: Monochrome Stage Portrait"
TARGET_CELL = (3, 4)
CHECKLIST = [
    dict(item="Chest-up speaker filling the frame", src="start_beats / middle_beats", tags=["elder"], min=0.2),
    dict(item="Grey beard catching the key light", src="lighting", tags=["beard"], min=0.005),
    dict(item="Dark patterned shawl / kurta", src="palette", tags=["shawl"], min=0.05),
    dict(item="Pitch-black backdrop", src="lighting / palette", tags=["backdrop"], min=0.2),
    dict(item="Straight-on slightly below eye level", src="camera_angle", cam=dict(pitch_min=0, pitch_max=12)),
    dict(item="Hard overhead/front key, pure grayscale, crisp white highlights on hair/beard", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending"}


def build(k):
    import math
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    cam = Vector((0.05, -1.55, 1.38))
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), strength=0.0)
    k.tag(k.box("backdrop", (10, 0.2, 6), (0, 2.5, 2), k.mat("void", (0.008, 0.008, 0.008), 1.0, spec=0.0)), "backdrop")
    h = k.hero("karna", (0, 0, 0), face=-8, pose_name="stand")

    def gesture(hh, mv):
        mv.arm(hh, "L", (0.35, -0.4, -0.75), (0.1, -0.85, 0.5), (0.1, -0.6, 0.8))
        hh.turn("head", "X", -5)
    _s5.repose(h, gesture)
    k.tag(h.rig, "elder")
    grey = k.mat_noise("beard_grey", (0.3, 0.3, 0.3), (0.6, 0.6, 0.6), scale=30, rough=0.8)
    rnd = random.Random(2)
    B = [k.sphere(f"beard{i}", rnd.uniform(0.025, 0.04), (rnd.uniform(-0.05, 0.05), -0.09 + rnd.uniform(-0.015, 0.015), 1.58 + rnd.uniform(-0.06, 0.01)),
                  grey, seg=10) for i in range(14)]
    _s5.tag_all(k, B, "beard")
    sh = k.mat_noise("shawl_pattern", (0.02, 0.02, 0.02), (0.12, 0.12, 0.12), scale=40, rough=0.9, bump=0.6)
    S = k.sphere("shawl", 1.0, (0, 0.03, 1.22), sh, seg=24, scale=(0.26, 0.15, 0.22))
    k.tag(S, "shawl")
    k.light("SPOT", (0.3, -0.9, 3.0), color=(1, 1, 1), energy=500, size=0.2, target=(0, 0, 1.55), spot=35)
    k.light("AREA", (-0.8, -1.5, 1.6), color=(1, 1, 1), energy=15, size=1, target=(0, 0, 1.5))
    k.camera(tuple(cam), (0, 0, 1.5), lens=40)
    k.post(vignette=0.3, saturation=0.0, contrast=16, grain=0.04)
