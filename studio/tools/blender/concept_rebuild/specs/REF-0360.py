"""REF-0360 Ascetics on the river ghat (Vanaprastha / pilgrimage beat): saffron-robed sadhus sit against an aged stone
ghat wall under a hazy cyan sky, broad worn steps running down to the river, flat overcast daylight with faded film
colour (middle beats 034-066). The reel is a letterboxed 9:16 documentary edit, so the frame is a band between black
mattes (two black cards in front of the lens). Figures are primitives (no ascetic rig). TARGET_CELL (4, 5)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Saffron Ascetics on the Stone Ghat by the Ganga"
TARGET_CELL = (4, 5)
CHECKLIST = [
    dict(item="Saffron-robed ascetics seated by the wall", src="middle_beats", tags=["sadhus"], min=0.03),
    dict(item="Aged stone ghat wall", src="middle_beats / mahabharata_application", tags=["wall"], min=0.08),
    dict(item="Broad ghat steps down to the river", src="mahabharata_application", tags=["steps"], min=0.04),
    dict(item="Hazy cyan sky", src="palette", tags=["sky_band"], min=0.03),
    dict(item="Riverside haze / distant crowd", src="vfx_elements", tags=["crowd"], min=0.003),
    dict(item="Slightly low-angle seated portrait framing", src="camera_angle", cam=dict(z_max=1.6, pitch_min=-6, pitch_max=10)),
    dict(item="Flat overcast daylight, vintage teal sky, saffron ochre, earthy stone, film grain; letterboxed", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    cam = Vector((1.2, -4.2, 1.0))
    k.world_sky(zenith=(0.45, 0.7, 0.72), horizon=(0.7, 0.85, 0.82), ground=(0.4, 0.38, 0.3), strength=1.4)
    stone = k.mat_noise("ghat_stone", (0.3, 0.24, 0.16), (0.45, 0.38, 0.27), scale=5, rough=0.9, bump=0.5)
    k.tag(k.box("ghat_wall", (12, 1.2, 2.2), (-3, 1.5, 1.1), stone), "wall")
    k.tag(k.box("ghat_tower", (2.5, 2.5, 6), (-6.5, 3, 3), stone), "wall")
    S = [k.box(f"step{i}", (30, 1.0, 0.25), (0, -1.0 + i * -0.9 + 6, -0.125 - i * 0.25 + 0.0), stone) for i in range(0)]
    for i in range(10):
        S.append(k.box(f"step{i}", (30, 0.9, 0.3), (6, 0.6 - i * 0.9, -0.15 - i * 0.3), stone))
    _s5.tag_all(k, S, "steps")
    k.plane("river", 200, 200, (0, -60, -3.0), k.mat("river_m", (0.25, 0.3, 0.28), 0.2, spec=0.6))
    saf = k.mat("saffron", (0.85, 0.35, 0.05), 0.8)
    skin = k.mat("skin", (0.3, 0.17, 0.1), 0.6)
    D = []
    for i, (x, y) in enumerate(((-0.6, 0.6), (0.35, 0.65), (-1.7, 0.6))):
        D.append(k.sphere(f"lap{i}", 1.0, (x, y, 0.14), saf, seg=16, scale=(0.42, 0.34, 0.16)))
        D.append(k.cyl(f"torso{i}", 0.17, 0.55, (x, y, 0.2), saf, seg=12, r2=0.13))
        D.append(k.cyl(f"neck{i}", 0.05, 0.1, (x, y, 0.75), skin, seg=8))
        D.append(k.sphere(f"head{i}", 0.11, (x, y - 0.01, 0.92), skin, seg=14, scale=(0.9, 1.0, 1.1)))
        D.append(k.cyl(f"armL{i}", 0.045, 0.45, (x + 0.2, y - 0.05, 0.68), skin, seg=6, rot=(25, 150, 0)))
        D.append(k.cyl(f"armR{i}", 0.045, 0.45, (x - 0.2, y - 0.05, 0.68), skin, seg=6, rot=(25, -150, 0)))
    _s5.tag_all(k, D, "sadhus")
    cm = k.mat("crowd_m", (0.35, 0.3, 0.25), 0.8)
    crowd = _s5.crowd(k, -7, -2.5, 1.4, 1.7, 7, cm, h=(1.5, 1.7), seed=3, name="crowd")
    crowd.location.z = 2.2
    k.tag(crowd, "crowd")
    sky = k.box("sky_band", (60, 1, 20), (0, 40, 10), k.mat("haze", (0.6, 0.85, 0.85), 1.0, emit=(0.55, 0.8, 0.8), emit_strength=1.0))
    k.tag(sky, "sky_band")
    k.sun(150, 40, color=(1.0, 0.97, 0.9), strength=2.0)
    camo = k.camera(tuple(cam), (-0.6, 0.4, 0.95), lens=22)
    _s5.letterbox(k, camo, band=0.5)
    k.post(grain=0.08, vignette=0.3, saturation=0.9, contrast=8, tint=(0.4, 0.95, 0.9, 0.08))
