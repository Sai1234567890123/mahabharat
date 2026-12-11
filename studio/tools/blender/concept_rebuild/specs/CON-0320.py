"""CON-0320 Night-tent war counsel: eye-level two-shot inside an indigo canvas tent at Kurukshetra, crowned Krishna
(warm antique gold, calm) on the left, bare-headed Arjuna (cool silver-slate, tense) on the right, moonlight wash."""
import math
TITLE = "Krishna and Arjuna in the indigo war tent at night"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crowned Krishna on the left, calm", src="description", tags=["krishna"], min=0.05, where="left"),
    dict(item="Bare-headed armoured Arjuna on the right, tense", src="description", tags=["arjuna"], min=0.05, where="right"),
    dict(item="Draped indigo canvas tent walls behind them", src="description / palette", tags=["tent"], min=0.25),
    dict(item="Camp props: centre pole, low lamp, weapon stand", src="description", tags=["props"], min=0.005),
    dict(item="Eye-level intimate medium two-shot", src="camera", cam=dict(lens_min=35, pitch_min=-6, pitch_max=6)),
    dict(item="Cool blue-indigo moonlight wash with balanced soft fill (gold vs silver armour)", src="lighting", visual=True),
    dict(item="Palette: deep indigo tent, antique gold Krishna, silver-slate Arjuna, warm flesh midtones", src="palette", visual=True),
    dict(item="Quiet nocturnal gravity, cel-shaded anime finish", src="story / art style", visual=True),
]
VISUAL = {5: "pass: blue-indigo moonlight wash over the drapes and both figures, soft fill keeps Krishna's gold and Arjuna's silver plate readable",
          6: "partial: deep indigo tent, antique-gold Krishna, silver-slate Arjuna; Arjuna's kit model still wears its crown (no separable crown mesh to hide), flesh reads cool not warm",
          7: "pass: quiet, still two-shot in a dark tent, posterized cel finish; the centre pole splits the pair a little"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k); A.register_poses2(k)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.015, 0.05), horizon=(0.02, 0.03, 0.08), strength=0.3)
    canvas = k.mat_noise("indigo_canvas", (0.03, 0.04, 0.16), (0.07, 0.09, 0.3), scale=3, rough=0.85, bump=0.5)
    k.tag(k.plane("rug", 12, 12, (0, 1, 0), k.mat_noise("rug_m", (0.06, 0.03, 0.04), (0.12, 0.06, 0.08), scale=6, rough=0.9)), "props")
    # draped canvas: a ring of folded panels around the pair, sloping roof
    for i in range(9):
        a = math.radians(-70 + i * 17.5)
        r = 3.2
        x, y = math.sin(a) * r, math.cos(a) * r + 0.3
        p = A.drape(k, f"drape{i}", 2.6, 4.6, (x, y, 0), -math.degrees(a), canvas, folds=5, depth=0.14)
        k.tag(p, "tent")
    roof = k.cyl("roof", 4.2, 1.6, (0, 0.3, 4.4), canvas, seg=16, r2=0.15)
    k.tag(roof, "tent")
    wood = k.mat("pole", (0.18, 0.1, 0.05), 0.6)
    k.tag(k.cyl("pole", 0.07, 5.5, (0.15, 1.6, 0), wood, seg=10), "props")
    # weapon stand with a bow + low oil lamp (small warm accent only)
    k.tag(k.box("stand", (0.6, 0.3, 1.0), (2.1, 1.7, 0.5), wood), "props")
    k.tag(k.bow((2.1, 1.7, 1.5), h=1.6, m=k.mat("bowm", (0.35, 0.25, 0.12), 0.5)), "props")
    k.tag(k.cyl("lamp", 0.12, 0.6, (-1.9, 1.2, 0), k.mat("brass", (0.7, 0.45, 0.15), 0.3, metal=0.9), seg=12), "props")
    k.sphere("flame", 0.05, (-1.9, 1.2, 0.68), k.emission("flame_m", (1.0, 0.6, 0.2), 30), scale=(1, 1, 1.8))
    k.light("POINT", (-1.9, 1.15, 0.8), (1.0, 0.6, 0.3), 25, 0.1)
    kr = k.hero("krishna", (-0.55, 0, 0), 22, "counsel")
    ar = k.hero("arjuna", (0.55, 0.05, 0), -28, "tense_turn")
    A.slim(kr, 0); A.slim(ar, 0)
    for o in ar.rig.children_recursive:
        if any(w in o.name.lower() for w in ("crown", "mukut", "helmet", "kirit")):
            o.hide_render = True
    # cool moonlight wash from upper right (through the tent mouth), soft balanced fill, gold kick on Krishna
    k.light("AREA", (2.8, -2.4, 3.6), (0.45, 0.6, 1.0), 520, 3.0, target=(0, 0, 1.4))
    k.light("AREA", (-2.6, -2.8, 2.0), (0.75, 0.75, 0.9), 160, 3.0, target=(0, 0, 1.3))
    k.light("SPOT", (-2.0, -1.0, 2.6), (1.0, 0.78, 0.45), 160, 0.3, target=(-0.55, 0, 1.4), spot=30)
    k.light("AREA", (0.5, 2.2, 3.0), (0.5, 0.6, 1.0), 220, 2.0, target=(0, 0, 1.6))   # cool back rim
    cam = (0.0, -2.9, 1.6)
    k.camera(cam, (0.0, 0, 1.38), lens=46)
    k.post(bloom=0.35, bloom_threshold=0.9, posterize=10, ink=0.8, contrast=8, saturation=1.1, vignette=0.3)
