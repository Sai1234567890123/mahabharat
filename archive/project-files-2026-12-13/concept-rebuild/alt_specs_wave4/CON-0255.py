"""CON-0255 Indrastra / Vajra ground-impact FX reference: Arjuna at the centre of a radial white-violet lightning burst."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Indrastra Impact: Lightning Rings around Arjuna on a Black Stage"
TARGET_CELL = (6, 4)
CHECKLIST = [
    dict(item="Lightning-wreathed warrior at the centre of the impact", src="description", tags=["arjuna"], min=0.004, where="center"),
    dict(item="Branching white-violet lightning arcs tearing across the floor", src="description / vfx", tags=["arcs"], min=0.006),
    dict(item="Expanding radial ground shockwave rings", src="camera / vfx", tags=["rings"], min=0.02),
    dict(item="Swirling dust / plasma smoke around the strike", src="lighting / vfx", tags=["smoke"], min=0.02),
    dict(item="Elevated three-quarter isometric arena camera", src="camera", cam=dict(z_min=4, pitch_max=-15)),
    dict(item="Pitch-dark floor lit almost only by the bolts", src="lighting", visual=True),
    dict(item="Charcoal black, electric violet-indigo, cyan-white arcs, ash-grey smoke", src="palette", visual=True),
]
VISUAL = {
    5: "pass: black stage lit only by the sky bolt, ground arcs and violet rings; warrior picked out by the strike light",
    6: "partial: black, electric violet and ice-white arcs read; ash-grey smoke too faint, rings read as clean neon UI circles rather than scorched decals",
}


def build(k):
    import _agent4 as a4
    rnd = random.Random(255)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.002), horizon=(0.003, 0.002, 0.006), strength=0.3)
    k.ground(80, c1=(0.01, 0.01, 0.012), c2=(0.04, 0.038, 0.045), scale=2.0, rough=0.5, bump=0.8)
    h = k.hero("arjuna", (0, 0, 0), 20, "braced", 1.0)
    core = k.emission("arc_core", (0.85, 0.85, 1.0), 12)
    viol = k.emission("arc_violet", (0.55, 0.35, 1.0), 8)
    A = []
    # sky bolt striking the warrior
    A += a4.bolt(k, (0.6, 1.5, 12), (0.1, 0, 1.6), core, r=0.05, segs=18, branches=3, depth=2, rnd=rnd, name="sky")
    # radial ground arcs crawling outward
    for i in range(14):
        a = 2 * math.pi * i / 14 + rnd.uniform(-0.2, 0.2)
        R = rnd.uniform(3.0, 6.0)
        A += a4.bolt(k, (0.3 * math.cos(a), 0.3 * math.sin(a), 0.05), (R * math.cos(a), R * math.sin(a), 0.05),
                     viol if i % 2 else core, r=0.035, jag=0.25, segs=12, branches=2, depth=1, rnd=rnd, name=f"g{i}")
    for o in A:
        k.tag(o, "arcs")
    for o in k.shock_rings((0, 0, 0.04), [1.4, 2.8, 4.4], color=(0.55, 0.4, 1.0), strength=3, thick=0.03, name="rings"):
        k.tag(o, "rings")
    k.tag(k.disc("impact_glow", 1.6, (0, 0, 0.02), k.glow_falloff("impact_m", (0.6, 0.5, 1.0), 1.5, 3.0)), "rings")
    for o in k.dust_kick((0, 0, 0.6), (4.5, 4.5, 0.5), n=26, color=(0.25, 0.23, 0.32), seed=2, density=0.35, name="smoke"):
        k.tag(o, "smoke")
    k.motes((0, 0, 1.5), (5, 5, 2), n=120, r=(0.004, 0.01), color=(0.7, 0.6, 1.0), strength=10, seed=3, name="sparks")
    k.light("POINT", (0.2, -0.5, 2.2), color=(0.6, 0.5, 1.0), energy=300, size=0.5)
    k.light("POINT", (0, 0, 0.4), color=(0.7, 0.6, 1.0), energy=120, size=1.0)
    k.camera((8.8, -11.2, 8.0), (0, 0, 0.9), lens=40)
    k.post(bloom=0.5, vignette=0.4, contrast=12, saturation=1.15)
