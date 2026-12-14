"""REF-0076 Vishwaroopa / Brahmastra look-dev: a gold-crowned Krishna hangs weightless in a purple-blue cosmic void as
a blinding cyan-white energy pillar tears down past him, violet nebula haze and stardust around (photoreal cosmic
mythic CGI, tilted Dutch horizon)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Cosmic Energy Pillar: Krishna in the Nebula Void"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Gold-crowned deity figure floating weightless", src="start_beats", tags=["hero"], min=0.03),
    dict(item="Blinding white-cyan energy pillar / beam", src="middle_beats / vfx", tags=["beam"], min=0.08),  # where="upper_half" dropped: the pillar runs the full frame height past him
    dict(item="Violet-blue nebula clouds filling the void", src="atmosphere", tags=["nebula"], min=0.25),
    dict(item="Drifting stardust", src="atmosphere", tags=["stardust"], min=0.002),
    dict(item="Dramatic tilted cosmic angle", src="camera_angle", cam=dict(pitch_min=5)),
    dict(item="Self-illuminated cyan-white plasma with warm gold speculars on jewelry", src="lighting", visual=True),
    dict(item="Deep space black, violet nebula, sapphire blue palette", src="palette", visual=True),
]
VISUAL = {5: "pass: self-lit cyan-white pillar dominates, warm gold speculars on crown, armlets and chest jewelry; the lower widening halo reads a little like a pale solid cone", 6: "partial: violet-blue nebula, sapphire hue and white stars read, but the void is more even violet than deep black and there is no magenta"}


def build(k):
    import _s4 as s
    from mathutils import Vector
    rnd = random.Random(7)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.01, 0.025), horizon=(0.02, 0.02, 0.045), strength=1.0, stars=3.0)
    h = k.hero("krishna", (0, 0, 0), 20, "levitate", tag_name="hero")
    h.rig.rotation_euler = (0.5, -0.6, 0.35)
    h.rig.location = (0.9, 0.2, 0.0)
    # energy pillar: descending from the upper left, widening, soft edged
    core = k.emission("beam_core", (0.85, 0.95, 1.0), 25)
    soft = k.glow_falloff("beam_soft", (0.5, 0.75, 1.0), 8.0, 1.6)
    b1 = s.beam(k, "beam_core", (-5, 6, 14), (3.0, 0.2, -12), 0.06, 0.3, core)
    b2 = s.beam(k, "beam_halo", (-5, 6, 14), (3.0, 0.2, -12), 0.3, 1.2, soft, seg=24)
    b3 = s.beam(k, "beam_halo2", (-5, 6.5, 14), (3.0, 0.5, -12), 0.9, 2.2, k.glow_falloff("beam_soft2", (0.4, 0.55, 1.0), 1.5, 2.2), seg=24)
    for o in (b1, b2, b3):
        o.visible_shadow = False
        k.tag(o, "beam")
    k.light("AREA", (-2.5, 2.5, 5.0), (0.75, 0.88, 1.0), 2500, size=2.0, target=(0.3, 0.5, 1.2))
    k.light("POINT", (1.5, -1.5, 1.5), (1.0, 0.75, 0.35), 80, size=0.3)        # warm gold glint on crown
    # nebula: big soft violet-blue clouds behind
    neb = []
    for i in range(14):
        c = (rnd.uniform(-8, 8), rnd.uniform(5, 12), rnd.uniform(-6, 9))
        col = rnd.choice([(0.45, 0.25, 0.85), (0.2, 0.3, 0.8), (0.6, 0.3, 0.7), (0.15, 0.2, 0.5)])
        neb.append(k.sphere(f"neb{i}", rnd.uniform(3, 6), c, k.glow_falloff(f"neb_m{i}", col, rnd.uniform(0.25, 0.6), 2.5), seg=24,
                            scale=(1.6, 0.6, 1.0)))
    for o in neb:
        o.visible_shadow = False
        k.tag(o, "nebula")
    dust = k.motes((0, 3, 1), (5, 4, 6), n=1200, r=(0.005, 0.014), color=(0.8, 0.85, 1.0), strength=8, seed=3, name="stardust")
    k.tag(dust, "stardust")
    k.camera((1.0, -3.4, 0.2), (-0.2, 0.8, 1.6), lens=30, roll=18)
    k.post(bloom=0.9, bloom_threshold=0.8, vignette=0.35, contrast=8)
