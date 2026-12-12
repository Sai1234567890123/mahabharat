"""REF-0032 Hastinapura palace courtyard colonnade (reel 9:16): elevated three-quarter view diagonally down a sunlit
sandstone colonnade; an armoured foreground warrior (Karna) faces patrolling guards, gilded lions on plinths, crimson
and ivory banners hanging between pillars, warm afternoon sun with crisp colonnade shadows and dust motes."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hastinapura Courtyard Colonnade with Patrolling Guards"
CHECKLIST = [
    dict(item="Sandstone colonnade with arches receding diagonally", src="middle/end beats / blender_tasks", tags=["colonnade"], min=0.15),
    dict(item="Foreground armoured warrior anchor", src="start beats / shot_scale", tags=["warrior"], min=0.01),
    dict(item="Patrolling guards along the walkway", src="middle beats / blender_tasks", tags=["guards"], min=0.003),
    dict(item="Gilded lion statues", src="start beats / blender_tasks", tags=["lions"], min=0.006),
    dict(item="Crimson and ivory banners", src="start beats / palette", tags=["banners"], min=0.01),
    dict(item="Elevated three-quarter angle looking down the colonnade", src="camera_angle", cam=dict(z_min=3.0, pitch_max=-5)),
    dict(item="Warm directional afternoon sun, crisp colonnade shadows, dust shafts", src="lighting / vfx", visual=True),
    dict(item="Palette sandstone ochre, crimson/ivory, bronze-gold, cool slate shadow", src="palette", visual=True),
]
TARGET_CELL = (4, 5)
VISUAL = {6: "partial: warm afternoon sun with crisp pillar shadows and dust motes; no visible dust shafts, foreground warrior smaller than the reel's anchor", 7: "partial: sandstone ochre, crimson runner and red-ivory banners, gilt lions; sky pale, cool slate shadows weak. Reel sheet is rotated 90 deg so cell scores are rough"}


def build(k):
    import _s2
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.35, 0.5, 0.75), horizon=(1.0, 0.75, 0.45), ground=(0.4, 0.3, 0.2), strength=1.0)
    k.sun(azimuth=235, elevation=32, color=(1.0, 0.82, 0.6), strength=5.0)
    sand = k.mat_noise("sandstone", (0.55, 0.36, 0.2), (0.75, 0.55, 0.33), scale=3, rough=0.8, bump=0.3)
    floor = k.mat_noise("paving", (0.5, 0.36, 0.24), (0.68, 0.5, 0.34), scale=1.2, rough=0.7, bump=0.2)
    k.box("courtyard_floor", (60, 90, 0.2), (0, 30, -0.1), floor)
    rug = k.mat_noise("rug", (0.45, 0.03, 0.06), (0.7, 0.12, 0.2), scale=8, rough=0.9, bump=0.1)
    k.tag(k.box("runner", (5, 80, 0.05), (0, 30, 0.02), rug), "banners")
    H = k.hall(length=60, width=14, h=8, spacing=5, m=sand, wall_m=sand, arches=True, back_wall=True, roof=False, name="colon")
    _s2.tag_all(k, H, "colonnade")
    # banners hanging between the pillars on the left side (camera-facing)
    red = _s2.stripe_mat("banner_m", (0.65, 0.04, 0.04), (0.9, 0.85, 0.75), n=4, axis=2)
    B = [_s2.banner(k, (-7, y + 2.5, 8.5), 2.2, 6.0, red, face=90, name=f"banner_l{i}") for i, y in enumerate(range(0, 50, 10))]
    B += [_s2.banner(k, (7, y + 2.5, 8.5), 2.2, 6.0, red, face=90, name=f"banner_r{i}") for i, y in enumerate(range(0, 50, 10))]
    _s2.tag_all(k, B, "banners")
    gold = k.mat("gilt", (0.85, 0.6, 0.2), 0.3, metal=1.0)
    L = [_s2.lion(k, (x, y, 0), 180 if x < 0 else 180, gold, s=1.3, plinth_m=sand, name=f"lion{i}")
         for i, (x, y) in enumerate(((-4, 6), (4, 6), (-4, 26), (4, 26)))]
    _s2.tag_all(k, L, "lions")
    armor = k.mat("guard_armor", (0.35, 0.25, 0.12), 0.4, metal=0.7)
    k.soldier_line(-3.5, 3.5, 9, 4, kind="krk_kaurava_soldier", m=armor, seed=2, face=180, jitter=0.6, tag_name="guards")
    k.soldier_line(-3, 3, 34, 4, kind="krk_kaurava_soldier", m=armor, seed=5, face=20, jitter=0.8, tag_name="guards")
    k.hero("karna", (-3.4, -6.2, 0), face=210, pose_name="stand", tag_name="warrior")
    k.motes((0, 15, 4), (8, 18, 4), n=300, r=(0.01, 0.025), color=(1.0, 0.85, 0.55), strength=6, seed=3, name="dust")
    k.camera((-6.5, -12, 4.5), (1.5, 18, 1.5), lens=24)
    k.post(mist=(25, 80, (0.95, 0.78, 0.55), 0.25), bloom=0.4, bloom_threshold=1.0, vignette=0.25, contrast=8, saturation=1.1)
