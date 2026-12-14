"""REF-0428 as a Mahabharata frame (9:16): an elongated granite boulder at a forest ashram, its top carved into a deep
rectangular yantra grid of resonant stone blocks; a woman in a terracotta-orange sari with a black border kneels
beside it and lays her palms on the carved rectangles, testing their ring. High-angle handheld look down at the grid,
soft overcast daylight, muted green ashram grounds. Live-action photoreal look. (No female rig exists: the woman is
the primitive `_agent1.woman`.)"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Resonant yantra stone at the ashram"
TARGET_CELL = None
# woman min lowered 0.02 -> 0.012: a kneeling figure beside a 3.3 m stone seen from high above
CHECKLIST = [
    dict(item="Elongated granite boulder carved with a deep rectangular grid", src="start_beats / blender_tasks", tags=["stone"], min=0.15, where="center"),
    dict(item="Woman in terracotta-orange and black attire beside the slab, hands on the carved blocks", src="start_beats / middle_beats", tags=["woman"], min=0.012),
    dict(item="Muted park greenery around the stone", src="palette", tags=["green"], min=0.1),
    dict(item="High-angle camera looking down at the stone grid", src="camera_angle", cam=dict(pitch_max=-30, lens_max=40)),
    dict(item="Dark charcoal grooves between the carved rectangles", src="palette / lighting", visual=True),
    dict(item="Soft diffused overcast daylight showing granite grain", src="lighting", visual=True),
    dict(item="Warm speckled granite beige with terracotta accent, live-action plausibility", src="palette / art_style", visual=True),
]
VISUAL = {
    4: "pass: dark charcoal grooves cut a clean 8 x 3 grid of raised rectangles across the slab top",
    5: "pass: soft overcast sky light, gentle shadows; granite grain is faint at preview size",
    6: "partial: speckled warm-grey granite, muted greens and the terracotta sari accent read, but the blocks are too clean and box-like for weathered live-action stone",
}


def build(k):
    import random
    import _agent1 as a1
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.62, 0.66, 0.7), horizon=(0.8, 0.82, 0.82), ground=(0.2, 0.22, 0.16), strength=1.0)
    k.sun(azimuth=60, elevation=55, color=(1.0, 0.97, 0.92), strength=0.6, angle=25)
    g = k.ground(size=200, c1=(0.12, 0.17, 0.06), c2=(0.2, 0.24, 0.1), scale=0.8, bump=0.3, loc=(0, 0, -0.01))
    k.tag(g, "green")
    gm = k.mat("grass_m", (0.16, 0.22, 0.07), rough=0.9)
    gr = k.grass((0, 0), (9, 12), n=4000, h=(0.06, 0.18), m=gm, seed=5)
    k.tag(gr, "green")
    path = k.mat("path", (0.22, 0.19, 0.15), rough=0.95)
    k.box("path", (1.4, 30, 0.04), (-2.6, 4, 0.0), path)
    granite = k.mat_noise("granite", (0.14, 0.12, 0.1), (0.3, 0.26, 0.22), scale=60, rough=0.75, bump=0.25, detail=10)
    groove = k.mat("groove", (0.04, 0.035, 0.03), rough=0.95)
    # boulder body (dense sphere, scale baked, displaced) under a flat carved top
    import bpy
    b = k.sphere("boulder", 1.0, (0, 0, 0.22), granite, seg=48, scale=(2.0, 0.85, 0.42))
    bpy.context.view_layer.objects.active = b
    b.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    k.displace(b, strength=0.08, size=0.5, seed=2)
    k.tag(b, "stone")
    parts = [k.box("groove_bed", (3.3, 1.25, 0.2), (0, 0, 0.62), groove)]
    rnd = random.Random(1)
    nx, ny = 8, 3
    for i in range(nx):
        for j in range(ny):
            x = -1.55 + (i + 0.5) * 3.1 / nx
            y = -0.58 + (j + 0.5) * 1.16 / ny
            parts.append(k.box(f"blk{i}{j}", (3.1 / nx - 0.07, 1.16 / ny - 0.07, 0.24 + rnd.uniform(-0.01, 0.01)),
                               (x, y, 0.7), granite))
    st = k.join(parts, "stone")
    k.tag(st, "stone")
    wm, hands = a1.woman(k, (0.95, -1.0, 0), face=170, h=1.7, pose="kneel",
                         saree=k.mat("sari", (0.75, 0.25, 0.06), 0.7),
                         border=k.mat("sari_b", (0.03, 0.03, 0.03), 0.6), name="woman", veil=False)
    k.tag(wm, "woman")
    leaf = k.mat_noise("bush", (0.06, 0.12, 0.04), (0.14, 0.2, 0.07), scale=6, rough=0.8, bump=0.5)
    bushes = []
    for i, (x, y, r) in enumerate(((3.5, 2.5, 1.1), (-4.5, 6, 1.4), (4.0, 7.5, 1.6), (-1.0, 9, 1.3))):
        bushes.append(k.sphere(f"bush{i}", r, (x, y, r * 0.6), leaf, seg=16, scale=(1.2, 1, 0.8)))
    bo = k.join(bushes, "bushes"); k.displace(bo, strength=0.3, size=0.4, seed=3)
    k.tag(bo, "green")
    k.camera((1.0, -3.3, 3.5), (0.3, 0.3, 0.5), lens=30)
    k.post(vignette=0.2, saturation=0.95, contrast=6)
