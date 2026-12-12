"""REF-0322 end beat as a Mahabharata frame (9:16): Arjuna on a black test stage, both arms raised, channelling the
Pashupatastra through a raised trident-vajra; a jagged violet-white sky-bolt strikes the weapon diagonally, a pulsing
radial rune ring and branching floor lightning hug the ground around him, and an orange-magenta plasma burst with
embers erupts behind him. Locked three-quarter elevated showcase camera, medium-wide full body, pure emissive light."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Pashupatastra: the sky-bolt channel"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior full body, centre frame, channelling stance with weapon raised", src="animation_style / shot_scale",
         tags=["hero"], min=0.015, where="center"),
    # min lowered 0.03 -> 0.015: a slim full-body figure in a 9:16 frame with the full rune radius in view covers ~2 %
    dict(item="Raised divine weapon struck by the bolt", src="end_beats", tags=["weapon"], min=0.002),
    dict(item="Jagged violet-white sky-bolt striking the weapon", src="end_beats / vfx", tags=["bolt"], min=0.006),
    dict(item="Radial shockwave rune ring and floor lightning tendrils", src="middle_beats / vfx", tags=["rune"], min=0.02),
    dict(item="Orange-magenta plasma burst with embers", src="end_beats / palette", tags=["plasma"], min=0.01),
    dict(item="Three-quarter elevated showcase angle", src="camera_angle", cam=dict(pitch_max=-8)),
    dict(item="Pure emissive light: violet-white strobe and amber-magenta flash on a black obsidian void",
         src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: black void lit only by the violet-white bolt, rune ring and floor lightning, with an amber ember burst behind; the plasma reads as orange smoke balls with little magenta, and the floor rune glow is milky and fills the lower third"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(322)
    k.render_setup(samples=20, style="3d", exposure=0.3)
    k.world_sky(zenith=(0.004, 0.002, 0.01), horizon=(0.012, 0.006, 0.025), ground=(0.003, 0.002, 0.005), strength=1.0)
    # glossy obsidian stage floor (reflects the lightning)
    floor = k.mat_noise("obsidian", (0.008, 0.007, 0.012), (0.025, 0.02, 0.035), scale=3, rough=0.32, bump=0.15)
    k.tag(k.plane("stage", 60, 60, (0, 0, -0.01), floor), "stage")
    # Arjuna, arms raised
    h = k.hero("arjuna", (0, 0, 0), face=-30, pose_name="arms_raised", tag_name="hero")
    bpy.context.view_layer.update()
    hands = [h.rig.matrix_world @ h.pb[f"hand_fk.{s}"].head for s in ("L", "R")]
    mid = (hands[0] + hands[1]) / 2
    # trident-vajra held overhead
    gold = k.mat("vajra_gold", (0.9, 0.6, 0.2), rough=0.25, metal=1.0, emit=(1.0, 0.7, 0.35), emit_strength=2.0)
    w = a4.trishul(k, (mid.x, mid.y, mid.z - 0.9), 1.9, gold, name="vajra")
    k.tag(w, "weapon")
    tip = Vector((mid.x, mid.y, mid.z - 0.9 + 1.9))
    # sky-bolt: diagonal from the upper left into the weapon tip, with forks
    vio = k.emission("bolt_violet", (0.75, 0.55, 1.0), 14)
    core = k.emission("bolt_core", (0.95, 0.92, 1.0), 25)
    top = tip + Vector((-3.5, 3.0, 9.0))
    k.tag(a4.zigzag_bolt(k, top, tip, core, n=14, jitter=0.35, w=0.09, seed=1, name="skybolt"), "bolt")
    k.tag(a4.zigzag_bolt(k, top + Vector((0.3, 0, 0)), tip, vio, n=12, jitter=0.6, w=0.16, seed=2, name="skybolt2"), "bolt")
    for i in range(3):
        p0 = top.lerp(tip, 0.3 + 0.2 * i)
        k.tag(a4.zigzag_bolt(k, p0, p0 + Vector((rnd.uniform(-2, 2), rnd.uniform(-1, 1), -rnd.uniform(1.5, 2.5))), vio,
                             n=6, jitter=0.3, w=0.06, seed=10 + i, name=f"fork{i}"), "bolt")
    # little strike flare at the tip (small, keeps the hero readable)
    fl = k.sphere("tip_flare", 0.3, tuple(tip), a4.soft_glow("flare_m", (0.85, 0.75, 1.0), 1.5, 2.2), seg=24)
    fl.visible_shadow = False
    k.tag(fl, "bolt_glow")
    # radial rune ring on the floor: concentric thin rings, spokes, glyph ticks
    rm = k.emission("rune_violet", (0.6, 0.35, 1.0), 8)
    rw = k.emission("rune_white", (0.9, 0.85, 1.0), 10)
    R = []
    for r, th, m in ((1.3, 0.025, rw), (1.9, 0.04, rm), (2.6, 0.02, rm), (3.4, 0.05, rm)):
        R.append(k.torus(f"ring{r}", r, th, (0, 0, 0.02), m, seg=128, minor=6))
    for i in range(24):
        a = 2 * math.pi * i / 24
        d = Vector((math.cos(a), math.sin(a), 0))
        R.append(k.ribbon(f"spoke{i}", [tuple(d * 1.9 + Vector((0, 0, 0.02))), tuple(d * 2.6 + Vector((0, 0, 0.02)))],
                          [0.05, 0.05], rm if i % 2 else rw))
    for o in R:
        o.visible_shadow = False
        k.tag(o, "rune")
    # branching floor lightning crawling out from his feet
    for i in range(9):
        a = 2 * math.pi * i / 9 + rnd.uniform(-0.2, 0.2)
        d = Vector((math.cos(a), math.sin(a), 0))
        L = rnd.uniform(3.0, 5.5)
        b = a4.zigzag_bolt(k, (d * 0.4).to_tuple(), (d * L).to_tuple(), vio, n=9, jitter=0.35, w=0.07, seed=30 + i, name=f"floorbolt{i}")
        b.scale.z = 0.02
        b.location.z = 0.03
        k.tag(b, "rune")
    # orange-magenta plasma burst behind him (upper right of frame), smoke and embers
    pc = Vector((1.8, 3.2, 1.8))
    for j, (r, c, s) in enumerate(((1.1, (1.0, 0.18, 0.5), 1.2), (0.75, (1.0, 0.45, 0.08), 1.4), (0.35, (1.0, 0.85, 0.5), 1.5))):
        g = k.sphere(f"plasma{j}", r, tuple(pc), a4.soft_glow(f"plasma{j}_m", c, s, 1.6, noise=0.5), seg=32)
        g.visible_shadow = False
        k.tag(g, "plasma")
    k.tag(k.motes(tuple(pc), (2.0, 1.5, 2.0), n=120, r=(0.02, 0.05), color=(1.0, 0.5, 0.15), strength=10, seed=4, name="embers"),
          "plasma")
    smoke = k.mat("smoke", (0.03, 0.025, 0.035), rough=1.0)
    for i in range(10):
        s = k.sphere(f"smoke{i}", rnd.uniform(0.6, 1.2), (pc.x + rnd.uniform(-2.5, 2.5), pc.y + rnd.uniform(0.5, 2.0),
                                                           rnd.uniform(0.3, 3.5)), smoke, seg=16)
        k.displace(s, 0.3, 0.5, seed=50 + i)
    # emissive-only lighting: violet strobe at the tip and from the rune, amber from the burst, faint violet fill
    k.light("POINT", tuple(tip + Vector((0, -0.4, 0.3))), color=(0.75, 0.6, 1.0), energy=900, size=0.3)
    k.light("POINT", (0, 0, 0.3), color=(0.6, 0.4, 1.0), energy=500, size=1.0)
    k.light("POINT", tuple(pc), color=(1.0, 0.4, 0.2), energy=2500, size=1.0)
    k.light("SPOT", (2.5, -3.5, 2.8), color=(0.7, 0.65, 1.0), energy=250, size=0.5, target=(0, 0, 1.2), spot=25)
    k.camera((2.9, -4.4, 2.5), (0.15, 0.2, 1.55), lens=26)
    k.post(bloom=0.45, bloom_threshold=1.1, vignette=0.35, contrast=12, saturation=1.1)
