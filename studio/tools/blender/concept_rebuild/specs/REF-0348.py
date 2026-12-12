"""REF-0348 as a Mahabharata frame (9:16): the Hastinapura palace sanctum. A gold-leaf Ganesha statue on a lotus pedestal
sits dead centre on the altar, framed by a cobalt-and-gold mandala disc with a glowing Om, vermilion lacquered pillars
on both sides, hanging amber lanterns, golden divine shafts from above and drifting sakura-pink petals; symmetrical
altar framing from a slightly low eye-level camera."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Hastinapura sanctum: gold Ganesha, cobalt mandala"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Gold-leaf deity statue on a lotus pedestal, centred on the altar", src="middle_beats / blender_tasks",
         tags=["statue"], min=0.04, where="center"),
    dict(item="Cobalt-gold Sanskrit mandala disc with glowing calligraphy", src="end_beats / vfx_elements",
         tags=["mandala"], min=0.05),
    dict(item="Vermilion lacquered temple pillars framing the hall", src="palette / blender_tasks", tags=["pillars"], min=0.06),
    dict(item="Warm amber hanging lanterns", src="lighting / atmosphere", tags=["lanterns"], min=0.003),
    dict(item="Symmetrical centred altar framing, slightly low eye level", src="camera_angle", cam=dict(pitch_min=-4, lens_max=40)),
    dict(item="Golden divine shafts and drifting cherry petals", src="lighting / vfx_elements / atmosphere", visual=True),
    dict(item="Cobalt blue, vermilion, burnished gold leaf, sakura pink palette", src="palette", visual=True),
]
VISUAL = {5: "partial: pink petals drift through the hall, but the golden shafts read as thin grey cylinders rather than soft light", 6: "pass: cobalt back wall and mandala, vermilion pillars and runner, burnished gold Ganesha, amber lanterns"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(348)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.06, 0.15), horizon=(0.3, 0.18, 0.08), ground=(0.12, 0.07, 0.04), strength=1.0)
    gold = k.mat("gold_leaf", (1.0, 0.68, 0.25), rough=0.28, metal=1.0)
    verm = k.mat_noise("vermilion", (0.55, 0.05, 0.02), (0.75, 0.1, 0.03), scale=6, rough=0.35, bump=0.05)
    cobalt = k.mat_noise("cobalt", (0.01, 0.04, 0.3), (0.02, 0.08, 0.45), scale=5, rough=0.5, bump=0.1)
    stone = k.mat("dark_stone", (0.12, 0.08, 0.06), rough=0.25, spec=0.6)
    # floor, back wall, ceiling beams
    k.box("floor", (14, 20, 0.2), (0, 4, -0.1), stone)
    k.box("backwall", (14, 0.4, 12), (0, 3.2, 6), cobalt)
    for i in range(4):
        k.box(f"beam{i}", (14, 0.5, 0.5), (0, -3 + i * 2, 7.2), verm)
    # altar platform and lotus pedestal
    k.box("runner", (1.6, 9.0, 0.02), (0, -4.0, 0.01), verm)
    k.box("altar", (4.2, 2.4, 0.7), (0, 0.6, 0.35), verm)
    k.box("altar_trim", (4.4, 2.6, 0.12), (0, 0.6, 0.72), gold)
    S = []
    for j, (r, z) in enumerate(((0.95, 0.8), (0.8, 0.95), (0.62, 1.08))):
        for i in range(16):
            a = 2 * math.pi * (i + 0.5 * j) / 16
            S.append(k.sphere(f"petal{j}_{i}", 0.2, (math.cos(a) * r, 0.6 + math.sin(a) * r, z), gold, seg=12,
                              scale=(1.0, 0.55, 0.45)))
    S.append(k.cyl("pedestal_core", 0.75, 0.35, (0, 0.6, 0.8), gold))
    # gold Ganesha (Hastinapura palace deity)
    g = a4.ganesha(k, (0, 0.6, 1.15), 2.4, gold, name="ganesha")
    S.append(g)
    for o in S:
        k.tag(o, "statue")
    # cobalt-gold mandala behind the statue
    mc = Vector((0, 2.9, 3.0))
    md = []
    md.append(k.disc("mandala", 2.4, tuple(mc), cobalt, rot=(90, 0, 0), seg=96))
    for j, r in enumerate((2.4, 2.05, 1.6, 1.15)):
        md.append(k.torus(f"mring{j}", r, 0.05, tuple(mc - Vector((0, 0.03, 0))), gold, rot=(90, 0, 0), seg=128, minor=6))
    for i in range(16):
        a = 2 * math.pi * i / 16
        p = mc + Vector((math.cos(a) * 1.82, -0.05, math.sin(a) * 1.82))
        md.append(k.sphere(f"mpetal{i}", 0.2, tuple(p), gold, seg=12, scale=(1.0, 0.3, 0.55)))
    om = a4.text_mesh(k, "ॐ", tuple(mc + Vector((0, -0.08, 1.85))), 0.7, k.emission("om_glow", (1.0, 0.75, 0.3), 6),
                      "om")
    md.append(om)
    for o in md:
        k.tag(o, "mandala")
    # vermilion pillars, two rows each side
    for sx in (-1, 1):
        for j, (x, y) in enumerate(((1.75, -2.8), (2.5, 0.4))):
            p = k.pillar((sx * x, y, 0), h=6.0, r=0.32, m=verm, bands=5, name=f"pil{sx}_{j}")
            k.tag(p, "pillars")
    # amber lanterns hanging between the pillars
    lamp = k.emission("lantern_glow", (1.0, 0.55, 0.15), 6)
    for sx in (-1, 1):
        for j, (x, y, z) in enumerate(((1.25, -1.6, 4.4), (1.7, 1.4, 4.9))):
            p = (sx * x, y, z)
            lt = k.cyl(f"lantern{sx}_{j}", 0.22, 0.5, (p[0], p[1], p[2] - 0.25), lamp, seg=16, r2=0.16)
            k.tag(lt, "lanterns")
            k.cyl(f"lcord{sx}_{j}", 0.01, 7.2 - p[2], (p[0], p[1], p[2] + 0.25), gold, seg=6)
            k.light("POINT", p, color=(1.0, 0.55, 0.2), energy=60, size=0.3)
    # golden divine shafts from above onto the statue + key
    for r in k.light_rays((0.0, 1.5, 9.5), (0, 0.6, 1.0), n=5, length=9, spread=6, width=(0.05, 0.16),
                          color=(1.0, 0.8, 0.4), strength=0.3, seed=2, name="shaft"):
        k.tag(r, "shafts")
    k.light("SPOT", (0, -1.0, 8.5), color=(1.0, 0.82, 0.5), energy=1200, size=0.4, target=(0, 0.6, 1.8), spot=30)
    k.light("SPOT", (0, -7.0, 2.5), color=(0.9, 0.8, 0.75), energy=250, size=0.6, target=(0, 0.6, 2.0), spot=30)
    k.light("POINT", (0, 2.2, 3.0), color=(0.3, 0.45, 1.0), energy=80, size=1.0)
    k.light("AREA", (0, -5.0, 6.5), color=(0.6, 0.7, 1.0), energy=500, size=4.0, target=(0, 3.0, 4.0))
    k.light("AREA", (0, -9.5, 2.2), color=(1.0, 0.85, 0.65), energy=300, size=3.0, target=(0, 0.6, 1.8))
    # sakura petals
    k.motes((0, -1.5, 3.5), (3.0, 2.5, 3.0), n=120, r=(0.025, 0.045), color=(1.0, 0.3, 0.55), strength=1.2, seed=4,
            name="petals")
    k.camera((0, -8.8, 1.7), (0, 0.6, 2.35), lens=32)
    k.post(bloom=0.3, bloom_threshold=1.1, vignette=0.35, contrast=10, saturation=1.1)
