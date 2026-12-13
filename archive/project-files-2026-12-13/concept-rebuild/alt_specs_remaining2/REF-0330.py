"""REF-0330 Heaven-beam strike (ink recap style): on a grey monochrome battlefield under a black storm sky, a blinding
pillar of golden light columns drops from the heavens onto Karna as he braces in his final stand (middle beats
034-068). The reel is a letterboxed 9:16 edit (black bars above and below a central band), so the frame is a band
between black mattes (two black cards in front of the lens). TARGET_CELL (6, 4)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Golden Heaven-Beams Fall on Karna's Final Stand"
TARGET_CELL = (6, 4)
CHECKLIST = [
    dict(item="Vertical golden heaven-beam columns", src="middle_beats / vfx", tags=["beams"], min=0.03),
    dict(item="Braced warrior under the beams", src="middle_beats / mahabharata_application", tags=["karna"], min=0.005),
    dict(item="Grey monochrome battlefield ground", src="palette", tags=["ground"], min=0.05),
    dict(item="Dark storm sky", src="lighting", tags=["storm"], min=0.03),
    dict(item="Golden impact glow / sparks at the base", src="vfx_elements", tags=["impact"], min=0.002),
    dict(item="Steep low reveal / wide", src="camera_angle", cam=dict(pitch_min=-10, pitch_max=15)),
    dict(item="Flat dark grey storm light punctuated by self-lit gold; monochrome charcoal + gold; letterboxed", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    cam = Vector((0, -9.5, 1.4))
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.06, 0.06, 0.06), ground=(0.05, 0.05, 0.05), strength=0.6)
    k.tag(k.ground(c1=(0.12, 0.12, 0.12), c2=(0.3, 0.3, 0.3), scale=0.8, bump=0.8), "ground")
    h = k.hero("karna", (0.3, 0.6, 0), face=-15, pose_name="braced")
    k.tag(h.rig, "karna")
    rnd = random.Random(2)
    B = []
    for i in range(7):
        x = -2.2 + i * 0.75 + rnd.uniform(-0.15, 0.15)
        B.append(k.sphere(f"beam{i}", 1.0, (x, 3.2, 8), k.glow_falloff(f"beam_m{i}", (1.0, 0.8, 0.35), 6 + 3 * (i % 2), 1.3), seg=20,
                          scale=(0.28, 0.28, 8.5)))
    B.append(k.sphere("beam_halo", 1.0, (0, 2.6, 6), k.glow_falloff("beam_halo_m", (1.0, 0.7, 0.25), 0.8, 1.5), seg=24, scale=(3.2, 1.0, 7)))
    for o in B:
        o.visible_shadow = False
    _s5.tag_all(k, B, "beams")
    I = [k.sphere("impact", 1.0, (0, 2.3, 0.1), k.glow_falloff("impact_m", (1.0, 0.75, 0.3), 8, 1.0), seg=24, scale=(2.5, 1.5, 0.35)),
         k.motes((0, 2.3, 0.6), (2.5, 1.2, 0.6), n=150, r=(0.01, 0.03), color=(1.0, 0.8, 0.4), strength=25, seed=3, name="impact_sparks")]
    for o in I:
        o.visible_shadow = False
    _s5.tag_all(k, I, "impact")
    sm = k.mat_noise("storm_m", (0.01, 0.01, 0.01), (0.12, 0.12, 0.12), scale=2, rough=1.0, bump=0.0)
    S = [k.sphere(f"storm{i}", rnd.uniform(5, 9), (rnd.uniform(-14, 14), rnd.uniform(25, 35), rnd.uniform(6, 14)), sm, seg=12,
                  scale=(1.8, 1, 0.6)) for i in range(10)]
    _s5.tag_all(k, S, "storm")
    k.light("POINT", (0, 1.5, 3.5), color=(1.0, 0.8, 0.4), energy=900, size=1.5)
    k.light("AREA", (0, -5, 10), color=(0.8, 0.8, 0.8), energy=400, size=10, target=(0, 2, 0))
    k.light("POINT", (0.3, -0.6, 2.2), color=(1.0, 0.8, 0.45), energy=120, size=0.5)
    camo = k.camera(tuple(cam), (0, 2, 2.6), lens=22)
    _s5.letterbox(k, camo, band=0.38)
    k.post(bloom=0.8, bloom_threshold=0.85, kuwahara=4, vignette=0.3, saturation=0.9, contrast=14)
