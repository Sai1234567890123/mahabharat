"""REF-0283 (reel, start beats: the energy blast on the bridge) as a Mahabharata frame: Arjuna looses a divyastra
from a stone causeway above the burning Kurukshetra plain. The arrow leaves the Gandiva as a cyan-white star-flare
wrapped in magenta energy, a golden shockwave ring bursts across the bridge stones at his feet, and a crimson storm
vortex wheels over the burning battlefield. Extreme low angle, golden-hour rim light against slate-blue storm shadow,
painterly hand-brushed look. Arjuna is the one rig, 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Arjuna's divyastra over the burning plain"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Archer hero at full draw, centred", src="start_beats / mahabharata_application", tags=["arjuna"],
         min=0.03, where="center"),
    dict(item="Glowing cyan / magenta energy arrow blast", src="start_beats / vfx_elements", tags=["blast"],
         min=0.01),
    dict(item="Golden shockwave ring across the stone bridge", src="start_beats / vfx_elements", tags=["shock"],
         min=0.005),
    dict(item="Crowded stone bridge / causeway", src="start_beats", tags=["bridge"], min=0.08),
    dict(item="Burning battlefield below", src="start_beats / atmosphere", tags=["fires"], min=0.005),
    dict(item="Extreme low-angle hero reveal", src="camera_angle", cam=dict(z_max=0.9, pitch_min=5)),
    dict(item="Golden-hour rim light against cool steel-blue storm shadow under a crimson sky vortex, emissive spell "
              "flashes", src="lighting / start_beats", visual=True),
    dict(item="Sunset amber, slate storm blue, bronze/gold, electric magenta/cyan; painterly stylized CG",
         src="palette / art_style", visual=True),
]
VISUAL = {
    6: "partial: warm golden-hour rim on Arjuna, a hot cyan-white/magenta divyastra and a gold deck shockwave against a "
       "crimson-amber sky, but the storm shadow is muted mauve rather than steel blue and the vortex reads as "
       "scattered red cloud banks, not a spiral",
    7: "partial: sunset amber, crimson, gold and electric magenta/cyan read with a brushed kuwahara look; slate blue is "
       "weak, the star flare sits off the top-right edge and the bridge crowd is reduced to one soldier in frame",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A1
    import _agent3 as A3
    rnd = random.Random(283)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.14, 0.22), horizon=(0.75, 0.2, 0.1), ground=(0.08, 0.05, 0.04), strength=0.9)
    k.sun(azimuth=150, elevation=10, color=(1.0, 0.65, 0.3), strength=4.0, angle=2)
    cam = Vector((-1.0, -4.2, 0.7))

    # stone causeway along X: deck, parapet behind, piers
    stone = k.mat_noise("bridge_stone", (0.22, 0.2, 0.2), (0.36, 0.32, 0.3), scale=2.5, rough=0.85, bump=0.4)
    B = [k.box("deck", (80, 7, 1.0), (0, 0.5, -0.5), stone),
         k.box("kerb", (80, 0.5, 0.25), (0, 3.8, 0.12), stone)]
    for o in B:
        k.tag(o, "bridge")
    # soldiers crowding the bridge behind him (dark, under storm shadow)
    k.soldier_line(-9, -2.5, 2.6, 6, kind="krk_pandava_archer", seed=1, tag_name="bridge")
    k.soldier_line(4.5, 11, 2.6, 6, kind="krk_pandava_archer", seed=2, tag_name="bridge")

    # burning plain far below: ground, fires and smoke
    k.ground(size=600, c1=(0.06, 0.04, 0.03), c2=(0.12, 0.07, 0.04), scale=0.3, loc=(0, 0, -6))
    fire = k.glow_falloff("fire_m", (1.0, 0.45, 0.1), 1.6, 1.4)
    F = []
    for i in range(20):
        F.append(k.sphere(f"fire{i}", rnd.uniform(4, 9), (rnd.uniform(-90, 90), rnd.uniform(80, 250), -5),
                          fire, seg=12, scale=(1.4, 1.0, 0.7)))
    for o in F:
        o.visible_shadow = False
        k.tag(o, "fires")
    # crimson storm vortex: a ring of cloud banks spiralling round a bright centre, slate-blue outer clouds
    A3.cloud_cards(k, (10, 180, 60), (70, 10, 25), 10, r=(14, 28), c1=(0.22, 0.25, 0.36), c2=(0.3, 0.32, 0.45),
                   strength=0.4, seed=3, squash=0.35, name="storm")
    V = []
    for i in range(14):
        a = i * 0.55
        r = 8 + i * 3.2
        V.append(k.sphere(f"vortex{i}", 6 + i * 0.6, (10 + math.cos(a) * r, 170, 55 + math.sin(a) * r * 0.6),
                          k.glow_falloff(f"vortex_m{i}", (0.85, 0.12 + 0.02 * (i % 3), 0.08), 1.2, 1.5), seg=16,
                          scale=(2.0, 0.4, 0.6)))
    for o in V:
        o.visible_shadow = False
        k.tag(o, "vortex")

    # Arjuna at full draw, firing to screen right
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="bow_full_draw", tag_name="arjuna")
    grip, _ = A1.drawn_bow(k, h, tag_name="arjuna")
    # divyastra: cyan-white core streak, wider magenta sheath, star flare at the head
    p1 = grip + Vector((1.8, -0.6, 1.5))
    mid = (grip + p1) / 2
    core = A3.streak(k, "blast_core", [grip + Vector((0.1, 0, 0)), mid, p1], [0.05, 0.12, 0.2],
                     k.emission("cyan_core", (0.6, 1.0, 1.0), 2.5), cam)
    sheath = A3.streak(k, "blast_sheath", [grip + Vector((0.3, 0.05, 0)), mid + Vector((0, 0.05, 0)),
                                           p1 + Vector((0, 0.05, 0))], [0.08, 0.45, 0.8],
                       k.glow_falloff("magenta_m", (1.0, 0.1, 0.8), 1.4, 1.2), cam)
    star = A3.starburst(k, p1, 10, r=(0.6, 1.8), w=0.1, m=k.emission("flare_m", (0.8, 1.0, 1.0), 2.5),
                        cam=tuple(cam), seed=4, name="flare")
    for o in (core, sheath, star):
        o.visible_shadow = False
        k.tag(o, "blast")
    # golden shockwave ring on the deck at his feet
    gold = k.emission("shock_gold", (1.0, 0.7, 0.2), 1.3)
    S = [k.torus(f"shock{i}", r, 0.05, (0, 0, 0.04), gold, seg=96, minor=6) for i, r in enumerate([1.3, 2.3])]
    for o in S:
        o.visible_shadow = False
        k.tag(o, "shock")
    k.light("POINT", grip + Vector((0.8, -0.3, 0.2)), color=(0.5, 0.9, 1.0), energy=120, size=0.2)
    k.light("SPOT", (-3.0, -3.0, 2.0), color=(0.35, 0.45, 0.7), energy=500, size=1.0, target=(0, 0, 1.2), spot=40)

    k.light("SPOT", (2.5, 4.0, 3.0), color=(1.0, 0.6, 0.25), energy=1500, size=0.3, target=(0, 0, 1.3), spot=30)
    k.camera(tuple(cam), (0.9, 1.0, 1.9), lens=28)
    k.post(mist=(30, 250, (0.6, 0.25, 0.18), 0.3), bloom=0.4, kuwahara=5, vignette=0.3, saturation=1.1, contrast=12)
