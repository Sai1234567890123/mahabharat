"""CON-0320 Night war-counsel two-shot in the Kurukshetra camp tent: crowned Krishna (warm antique gold, calm) on the
left, bare-headed Arjuna (cool silver armor, tense brow) on the right, under an indigo moonlit tent canvas."""
import math
TITLE = "Night tent counsel: Krishna and Arjuna two-shot in indigo"
CHECKLIST = [
    dict(item="Crowned Krishna in warm antique gold on the left", src="description", tags=["krishna"], min=0.1, where="left"),
    dict(item="Arjuna in silver-toned armor on the right", src="description", tags=["arjuna"], min=0.05, where="right"),
    dict(item="Draped indigo canvas tent behind them", src="description / camera", tags=["tent"], min=0.25),
    dict(item="Eye-level intimate medium two-shot", src="camera", cam=dict(lens_min=40, z_min=1.3, z_max=1.9, pitch_min=-8, pitch_max=8)),
    dict(item="Cool blue-indigo moonlight wash across the drapes, soft balanced fill on both faces", src="lighting", visual=True),
    dict(item="Palette: deep indigo cloth, antique gold Krishna vs silver-slate Arjuna, warm flesh", src="palette", visual=True),
    dict(item="Quiet nocturnal gravity: calm Krishna, tense Arjuna", src="story", visual=True),
]
TARGET_CELL = (2, 3)
VISUAL = {}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    A.register_poses(k)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.02, 0.03, 0.12), horizon=(0.03, 0.05, 0.18), ground=(0.01, 0.01, 0.03), strength=0.5)
    indigo = k.mat("tent_indigo", (0.04, 0.06, 0.38), 0.75)
    indigo_dk = k.mat("tent_indigo_dk", (0.02, 0.03, 0.2), 0.8)
    # tent: folded back drape (row of flattened cylinders), sloped canvas roof, side panel
    folds = []
    for i in range(36):
        x = -4.5 + i * 0.25
        f = k.cyl(f"fold{i}", 0.16, 5.0, (x, 3.0 + 0.12 * math.sin(i * 1.3), 2.0), indigo if i % 2 else indigo_dk, seg=10)
        f.scale.y = 0.6
        folds.append(f)
    drape = k.join(folds, "drape")
    roof = k.plane("roof", 12, 7, (0, 0.5, 4.2), indigo_dk, rot=(-18, 0, 0))
    roof = k.displace(roof, 0.25, 0.8)
    side = k.plane("side_drape", 6, 5, (4.0, 0.5, 2.0), indigo, rot=(90, 0, 70))
    side = k.displace(side, 0.3, 0.6, seed=2)
    pole = k.cyl("tent_pole", 0.07, 5, (3.0, 2.2, 2.5), k.mat("pole", (0.18, 0.1, 0.05), 0.6), seg=12)
    for o in (drape, roof, side, pole):
        k.tag(o, "tent")
    k.box("floor_rug", (10, 8, 0.05), (0, 0.5, 0.0), k.mat("rug", (0.12, 0.05, 0.05), 0.9))
    # heroes: Krishna near-left calm, Arjuna right a step behind with tense side glance
    kr = k.hero("krishna", (-0.45, 0.0, 0.0), face=12, pose_name="stand", scale=1.0)
    ar = k.hero("arjuna", (0.55, 0.9, 0.0), face=-18, pose_name="side_glare", scale=1.0)
    A.slim(kr, 1); A.slim(ar, 1)
    kh = A.bone_world(kr, "head"); ah = A.bone_world(ar, "head")
    # moonlight: cool blue key from upper right through the tent flap, blue wash on drapes, soft warm-neutral fill
    k.light("AREA", (2.8, -1.8, 3.4), (0.45, 0.55, 1.0), 420, 2.5, target=tuple((kh + ah) / 2))
    k.light("AREA", (0.0, 1.6, 4.0), (0.25, 0.35, 1.0), 300, 4.0, target=(0, 3.0, 1.5))
    k.light("AREA", (-2.2, -2.4, 1.7), (1.0, 0.85, 0.7), 90, 2.0, target=tuple(kh))
    k.light("AREA", (1.4, 2.4, 2.4), (0.6, 0.7, 1.0), 160, 1.0, target=tuple(ah))
    mid = (kh + ah) / 2
    cam = Vector((mid.x + 0.1, -2.8, mid.z - 0.12))
    k.camera(tuple(cam), (mid.x + 0.05, mid.y, mid.z - 0.45), lens=45, dof_target=tuple(kh), fstop=4)
    k.post(bloom=0.25, bloom_threshold=1.2, vignette=0.3, contrast=8, saturation=1.15, tint=(0.75, 0.8, 1.0, 0.15))
