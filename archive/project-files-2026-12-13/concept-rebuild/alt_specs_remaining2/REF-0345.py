"""REF-0345 Yamuna wave-ride: young Krishna glides upright atop a surging luminous turquoise river wave through an indigo
canyon fringed with violet foliage, foam ribbons trailing, warm golden rim light on his blue skin and saffron silk,
bokeh motes in the air (start/middle beats 020-040). The reel is a sideways-shot vertical video (frames rotated in the
sheet); we keep the shot upright, so the cell score is rough. TARGET_CELL (2, 8)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Krishna Rides the Turquoise Yamuna Wave"
TARGET_CELL = (2, 8)
CHECKLIST = [
    dict(item="Krishna gliding atop the wave", src="start_beats", tags=["krishna"], min=0.02),
    dict(item="Luminous turquoise cresting wave", src="start_beats / vfx", tags=["wave"], min=0.2),
    dict(item="Foam ribbons", src="vfx_elements", tags=["foam"], min=0.02),
    dict(item="Indigo canyon walls with violet foliage", src="middle_beats / palette", tags=["canyon"], min=0.15),
    dict(item="Floating bokeh motes", src="vfx_elements", tags=["motes"], min=0.0008),
    dict(item="Low wave-level tracking angle", src="camera_angle", cam=dict(z_max=2.5)),
    dict(item="Cool indigo/turquoise bounce with warm golden rim on blue skin and saffron cloth", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending"}


def build(k):
    import math
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    cam = Vector((1.5, -6, 1.6))
    k.world_sky(zenith=(0.05, 0.08, 0.25), horizon=(0.6, 0.75, 0.9), ground=(0.02, 0.05, 0.1), strength=1.0)
    wm = k.mat("wave_turq", (0.1, 0.65, 0.6), 0.1, emit=(0.15, 0.8, 0.75), emit_strength=0.6, spec=0.8)
    W = []
    for j in range(8):
        y = -4 + j * 4
        pts = [(x, y + 0.6 * math.sin(x * 0.5 + j), 0.6 * math.sin(x * 0.7 + j) + (1.2 if abs(x) < 3 else 0.3)) for x in range(-10, 11)]
        W.append(k.ribbon(f"wave{j}", pts, [4.2] * len(pts), wm, up=(0, 0.5, 0.87)))
    W.append(k.plane("river", 30, 60, (0, 20, 0), wm))
    _s5.tag_all(k, W, "wave")
    fm = k.mat("foam", (0.9, 0.97, 1.0), 0.3, emit=(0.8, 0.95, 1.0), emit_strength=0.8)
    rnd = random.Random(4)
    FO = []
    for j in range(10):
        y0 = rnd.uniform(-3, 20)
        pts = [(x * 0.8, y0 + 0.3 * math.sin(x), 0.9 + 0.3 * math.sin(x * 0.9 + j)) for x in range(-8, 9)]
        FO.append(k.ribbon(f"foam{j}", pts, [rnd.uniform(0.15, 0.4)] * len(pts), fm, up=(0, 0, 1)))
    _s5.tag_all(k, FO, "foam")
    h = k.hero("krishna", (0, 0, 1.0), face=-25, pose_name="levitate")
    k.tag(h.rig, "krishna")
    rock = k.mat_noise("indigo_rock", (0.02, 0.03, 0.1), (0.08, 0.08, 0.25), scale=3)
    vio = k.mat_noise("violet_leaf", (0.15, 0.08, 0.4), (0.35, 0.2, 0.7), scale=5)
    C = []
    for side in (-1, 1):
        c = k.box(f"canyon{side}", (6, 60, 30), (side * 13, 20, 8), rock)
        k.displace(c, strength=2.0, size=2.0, seed=side + 3)
        C.append(c)
        for i in range(14):
            C.append(k.sphere(f"foliage{side}_{i}", rnd.uniform(1.2, 2.5), (side * rnd.uniform(8, 10), rnd.uniform(0, 40), rnd.uniform(2, 14)),
                              vio, seg=10, smooth=False))
    _s5.tag_all(k, C, "canyon")
    k.tag(k.motes((0, 4, 2.5), (6, 6, 2.5), n=150, r=(0.03, 0.08), color=(0.7, 0.85, 1.0), strength=10, seed=2, name="motes"), "motes")
    k.sun(160, 15, color=(1.0, 0.75, 0.4), strength=4)
    k.light("AREA", (0, 1, -0.5), color=(0.2, 0.9, 0.85), energy=300, size=4, target=(0, 0, 2))
    k.camera(tuple(cam), (0, 2, 2.0), lens=26)
    k.post(bloom=0.7, bloom_threshold=0.85, vignette=0.3, saturation=1.2, contrast=10)
