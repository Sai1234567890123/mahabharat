"""REF-0405 The king rises in the palace (Karna crowned King of Anga, Hastinapura plate): a gold-clad Karna stands up
from his throne on a terraced terracotta-and-cream marble palace hall, diagonal golden god-rays slicing through hazy air
past dark pillars, clouds drifting beyond the open colonnade (end beats 084-100: final animated clip). The reel's top
half is black UI; we frame the shot in the lower part of the frame under a black card. No UI or text. TARGET_CELL (9, 5)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna Rises as King of Anga in the Golden Hall"
TARGET_CELL = (9, 5)
CHECKLIST = [
    dict(item="Gold-clad king rising before the throne", src="end_beats", tags=["karna"], min=0.01),
    dict(item="Diagonal golden god-rays", src="vfx_elements / lighting", tags=["rays"], min=0.03),
    dict(item="Dark pillars rim-lit around him", src="lighting", tags=["pillars"], min=0.03),
    dict(item="Terraced terracotta / cream marble palace", src="palette / middle_beats", tags=["palace"], min=0.05),
    dict(item="Throne", src="end_beats", tags=["throne"], min=0.003),
    dict(item="Slight low-angle heroic push-in", src="camera_angle", cam=dict(pitch_min=0)),
    dict(item="Golden-hour god-rays in haze; terracotta, sienna, cream marble, antique gold, espresso shadows; painterly", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    cam = Vector((0.0, -1.2, 0.9))
    k.world_sky(zenith=(0.5, 0.35, 0.2), horizon=(0.95, 0.7, 0.4), strength=1.2)
    marble = k.mat_noise("cream_marble", (0.7, 0.55, 0.38), (0.85, 0.72, 0.55), scale=3, rough=0.4)
    terra = k.mat_noise("terracotta", (0.4, 0.15, 0.06), (0.55, 0.25, 0.1), scale=4)
    dark = k.mat("espresso", (0.06, 0.03, 0.02), 0.7)
    P = [k.box("floor", (20, 30, 0.3), (0, 8, -0.15), marble)]
    for i in range(4):
        P.append(k.box(f"terrace{i}", (20, 2, 0.35), (0, 2.2 + i * 1.0, 0.17 + i * 0.35), marble))
    P.append(k.box("back_wall", (20, 1, 12), (0, 12, 6), terra))
    P.append(k.box("arch_open", (5, 1.2, 6), (0, 11.9, 4), k.mat("sky_open", (1.0, 0.8, 0.5), 1.0, emit=(1.0, 0.8, 0.5), emit_strength=2.0)))
    _s5.tag_all(k, P, "palace")
    pil = [k.pillar((x, y, 0), h=8, r=0.45, m=dark, name=f"pil{i}") for i, (x, y) in enumerate(((-3.5, 1), (3.5, 1), (-5, 6), (5, 6), (-3.5, 9), (3.5, 9)))]
    _s5.tag_all(k, pil, "pillars")
    gold = k.mat("throne_gold", (0.85, 0.6, 0.25), 0.3, metal=1.0)
    T = [k.box("throne_seat", (1.4, 1.0, 0.5), (0, 5.8, 1.65), gold), k.box("throne_back", (1.6, 0.25, 2.2), (0, 6.3, 2.5), gold)]
    _s5.tag_all(k, T, "throne")
    h = k.hero("karna", (0, 4.9, 1.4), face=0, pose_name="arms_raised")
    k.tag(h.rig, "karna")
    rnd = random.Random(3)
    R = []
    for i in range(6):
        r = k.sphere(f"ray{i}", 1.0, (rnd.uniform(-4, 3), rnd.uniform(3, 9), 5), k.glow_falloff(f"ray_m{i}", (1.0, 0.75, 0.4), 1.5, 1.5), seg=20,
                     scale=(0.5, 0.5, 9))
        r.rotation_euler = (0.2, 0.75, 0)
        r.visible_shadow = False
        R.append(r)
    _s5.tag_all(k, R, "rays")
    k.motes((0, 5, 2.5), (4, 3, 2), n=120, r=(0.01, 0.03), color=(1.0, 0.85, 0.5), strength=8, seed=4, name="dust_motes")
    k.sun(220, 35, color=(1.0, 0.75, 0.45), strength=5)
    k.light("AREA", (0, 2, 4), color=(1.0, 0.8, 0.55), energy=500, size=3, target=(0, 5, 2))
    camo = k.camera(tuple(cam), (0, 5, 4.9), lens=24)
    _s5.letterbox(k, camo, band=0.46, offset=-0.27)
    k.post(bloom=0.7, bloom_threshold=0.85, kuwahara=5, vignette=0.3, saturation=1.1, contrast=10)
