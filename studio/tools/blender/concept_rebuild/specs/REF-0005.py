"""REF-0005 Overhead mandala-floor reveal (reel 9:16): in the vast pillared Surya mandapa of Hastinapura, Karna kneels
spent at the centre of a circular rose-and-gold mosaic floor, dwarfed from an extreme bird's-eye crane, held in a soft
rose-pink light shaft inside deep burgundy/indigo shadow. Original Mahabharata scene keeping only the reel's overhead
scale, circular floor, light shaft and palette (no characters, costume or cathedral design copied)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna Spent on the Surya Mandala Floor"
CHECKLIST = [
    dict(item="Lone figure collapsed/kneeling at the floor's centre", src="start/middle beats", tags=["karna"], min=0.004, where="center"),
    dict(item="Circular ornate mosaic floor (mandala)", src="middle beats / composition", tags=["mosaic"], min=0.15),
    dict(item="Massive stone pillars ringing the hall", src="start beats", tags=["pillars"], min=0.08),
    dict(item="Soft rose-pink light shaft on the figure", src="lighting / vfx", tags=["shaft"], min=0.01),
    dict(item="Extreme bird's-eye overhead crane view", src="camera_angle / shot_scale", cam=dict(pitch_max=-60, lens_max=35)),
    dict(item="Cathedral chiaroscuro: burgundy/indigo shadows around a rose-magenta pool", src="lighting / palette", visual=True),
    dict(item="Sacred vastness that isolates and dwarfs the figure; painted 2D look", src="atmosphere / art_style", visual=True),
]
TARGET_CELL = None
VISUAL = {5: "partial: burgundy/indigo dark surround with a rose-magenta centre reads, but the light shaft renders as a big pale blob in the top-right corner instead of a soft beam", 6: "fail: GATE FAIL after 3 previews: closer camera made Karna readable but pushed the pillars out of frame (0.000) and the mandala reads as a flat target/bullseye; needs wider lens with taller camera, slimmer shaft and petal/tile detail in the rings"}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.01, 0.03), horizon=(0.03, 0.02, 0.05), ground=(0.02, 0.01, 0.02), strength=0.3)
    k.ground(c1=(0.12, 0.03, 0.05), c2=(0.2, 0.06, 0.08), scale=0.4)
    # mosaic mandala: concentric inlaid rings and petal tiles, flush with the floor
    cols = [(0.55, 0.12, 0.2), (0.75, 0.55, 0.25), (0.2, 0.15, 0.4), (0.8, 0.35, 0.45), (0.6, 0.45, 0.2)]
    M = []
    for i, R in enumerate((1.6, 2.6, 3.7, 4.9, 6.2, 7.4)):
        M.append(k.torus(f"inlay{i}", R, 0.22 + 0.04 * i, (0, 0, 0.01), k.mat(f"inlay_m{i}", cols[i % 5], 0.4), scale=(1, 1, 0.08)))
    petal_m = k.mat("petal_m", (0.7, 0.3, 0.4), 0.4)
    for j in range(24):
        a = math.radians(15 * j)
        p = k.sphere(f"petal{j}", 0.5, (math.cos(a) * 4.3, math.sin(a) * 4.3, 0.01), petal_m, seg=12, scale=(1.4, 0.45, 0.04))
        p.rotation_euler = (0, 0, a)
        M.append(p)
    for o in M:
        k.tag(o, "mosaic")
    # ring of massive carved pillars
    stone = k.mat_noise("mandapa_stone", (0.16, 0.08, 0.1), (0.28, 0.16, 0.18), scale=3, rough=0.85, bump=0.3)
    for i in range(12):
        a = math.radians(30 * i + 15)
        k.tag(k.pillar((math.cos(a) * 9.5, math.sin(a) * 9.5, 0), h=16, r=0.9, m=stone, name=f"pil{i}"), "pillars")
    # Karna kneeling, spent, at the centre
    k.hero("karna", (0, 0, 0), face=20, pose_name="kneel", tag_name="karna")
    # rose-pink shaft from an oculus high above
    k.light("SPOT", (10.0, 8.0, 30), color=(1.0, 0.45, 0.6), energy=6e4, size=2, target=(0, 0, 0), spot=12)
    for o in a1.open_rays(k, (10.0, 8.0, 30), (0, 0, 0), n=6, length=28, spread=3, width=(0.6, 2.2), color=(1.0, 0.5, 0.65),
                          strength=0.5, seed=4, name="shaft"):
        k.tag(o, "shaft")
    k.light("AREA", (0, -14, 10), color=(0.25, 0.25, 0.7), energy=1500, size=12, target=(0, 0, 0))   # indigo fill
    k.camera((0.3, -2.2, 11.0), (0.0, 0.0, 0.0), lens=32)
    k.post(mist=(20, 60, (0.12, 0.04, 0.08), 0.3), bloom=0.7, bloom_threshold=0.85, kuwahara=6, vignette=0.45, saturation=1.1)
