"""CON-0320 Kurukshetra night war-counsel tent: medium two-shot, crowned Krishna (warm antique gold) left, bare-headed
Arjuna (cool silver armour, tense) right, inside a deep indigo canvas tent under blue moonlight wash. Cel anime."""
import math
TITLE = "Night tent counsel two-shot: Krishna gold, Arjuna silver, indigo canvas"
CHECKLIST = [
    dict(item="Krishna standing frame-left in the two-shot", src="description", tags=["krishna"], min=0.06, where="left"),
    dict(item="Arjuna standing frame-right, tense", src="description", tags=["arjuna"], min=0.06, where="right"),
    dict(item="Deep indigo draped canvas tent behind them", src="description / palette", tags=["tent"], min=0.3),
    dict(item="Antique-gold chest plate on Krishna", src="lighting / palette", tags=["gold"], min=0.004),
    dict(item="Eye-level intimate medium two-shot", src="camera", cam=dict(lens_min=30, pitch_min=-8, pitch_max=8)),
    dict(item="Cool blue-indigo moonlight wash on drapes, soft fill keeping gold vs silver armour detail", src="lighting", visual=True),
    dict(item="Palette indigo, antique gold, silver-slate, warm flesh; cel anime look", src="palette / style", visual=True),
]
TARGET_CELL = (1, 2)
VISUAL = {5: "pass: cool indigo moon wash over the canvas folds, soft fill keeping Krishna's gold collar and Arjuna's silver armour apart", 6: "partial: indigo/gold/silver palette in a posterized cel look; Arjuna's model still wears a crown (text wants him bare-headed) and the blue wash tints Krishna's skin heavily"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(320)
    k.render_setup(samples=20, style="anime", exposure=0.2)
    k.world_sky(zenith=(0.01, 0.015, 0.06), horizon=(0.02, 0.03, 0.1), strength=0.4)
    k.ground(c1=(0.05, 0.05, 0.08), c2=(0.08, 0.07, 0.1), scale=0.8)
    A.register_poses(k)
    kr = k.hero("krishna", (-0.55, 0.0, 0), face=8, pose_name="stand")
    ar = k.hero("arjuna", (0.55, 0.35, 0), face=-12, pose_name="side_glare")
    for h in (kr, ar):
        A.slim(h, 0)
    k.tag(kr.rig, "krishna"); k.tag(ar.rig, "arjuna")
    hk = A.bone_world(kr, "chest")
    # antique gold chest plate on Krishna (a shallow shield-like plate over the chest)
    gold = k.mat("antique_gold", (0.75, 0.5, 0.18), 0.35, metal=1.0)
    hd = A.bone_world(kr, "head")
    for j, (R_, z) in enumerate(((0.14, -0.1), (0.17, -0.18))):
        col = k.torus(f"gold_collar{j}", R_, 0.022, tuple(hd + Vector((0, -0.02, z))), gold, rot=(12, 0, 0))
        k.tag(col, "gold")

    # indigo tent canvas: folded back drape (wavy strips) + sloped side panels + roof
    canvas = k.mat_noise("canvas", (0.02, 0.03, 0.32), (0.04, 0.06, 0.5), scale=6, rough=0.85, bump=0.2)
    strips = []
    for i in range(-14, 15):
        x = i * 0.35
        y = 2.2 + 0.12 * math.sin(i * 1.7) + rnd.uniform(-0.05, 0.05)
        strips.append(k.cyl(f"fold{i}", 0.2, 4.2, (x, y, 0), canvas, seg=16))
    back = k.join(strips, "tent_back")
    k.tag(back, "tent")
    for sx in (-1, 1):
        sp = k.box(f"tent_side{sx}", (0.05, 5, 4.2), (sx * 3.2, 0.2, 2.1), canvas, rot=(0, 0, sx * 20))
        k.tag(sp, "tent")
    roof = k.box("tent_roof", (8, 6, 0.05), (0, 0.5, 3.9), canvas, rot=(12, 0, 0))
    k.tag(roof, "tent")
    # tent pole between them, far back

    # cool blue moonlight wash from upper right, soft warm-neutral fill from camera, blue rims
    k.light("AREA", (2.5, -1.5, 3.2), (0.35, 0.45, 1.0), 500, 3.0, target=(0, 0.3, 1.4))
    k.light("AREA", (0, -3.5, 1.7), (0.9, 0.8, 0.7), 120, 3.0, target=(0, 0.2, 1.4))
    k.light("AREA", (-2.0, 2.0, 2.5), (0.3, 0.4, 1.0), 300, 2.0, target=(0, 0.2, 1.5))
    k.light("AREA", (0, 1.0, 3.5), (0.15, 0.25, 1.0), 900, 4.0, target=(0, 2.2, 1.5))
    k.camera((0.05, -2.9, 1.65), (0.0, 0.2, 1.55), lens=50)
    k.post(posterize=10, ink=0.9, contrast=10, saturation=1.25, vignette=0.2)
