"""REF-0275 Panchajanya hook: blue-skinned Krishna raises the Panchajanya conch to his lips in front of the massed
Pandava army, banners and chariot canopies against a blazing golden sunset sky, Kurukshetra dust in the air
(start beats 001-007, end beats 094-100). TARGET_CELL (5, 0) (square sheet: cells mix two frames, score rough)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Krishna Blows the Panchajanya before the Army"
TARGET_CELL = (5, 0)
CHECKLIST = [
    dict(item="Krishna raising the conch to his lips, medium shot", src="start_beats / end_beats", tags=["krishna"], min=0.08),
    dict(item="White Panchajanya conch", src="start_beats", tags=["conch"], min=0.002),
    dict(item="Massed army phalanx behind", src="start_beats", tags=["army"], min=0.04),
    dict(item="Crimson / blue battle banners", src="palette", tags=["banners"], min=0.01),
    dict(item="Dusty Kurukshetra air / sunset bloom", src="vfx_elements", tags=["dust"], min=0.05),
    dict(item="Eye-level / slightly low heroic", src="camera_angle", cam=dict(pitch_min=-5, pitch_max=15)),
    dict(item="Blazing golden sunset key, sapphire skin, brass gold, ochre dust, charcoal shadows; photoreal", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: golden sunset key, charcoal shadows and crimson banners read, but Krishna's skin is warm brown, not sapphire, the sun bloom is a dull ochre wash and the conch is a glowing white blob"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=-0.6)
    cam = Vector((0.3, -3.4, 1.35))
    k.world_sky(zenith=(0.03, 0.025, 0.03), horizon=(0.8, 0.4, 0.15), ground=(0.15, 0.08, 0.04), strength=1.0, sun_dir=(-0.3, 1, 0.12),
                sun_color=(1.0, 0.7, 0.35), sun_glow=3.0, glow_size=0.2)
    k.ground(c1=(0.18, 0.11, 0.06), c2=(0.3, 0.2, 0.1), scale=0.5)
    h = k.hero("krishna", (0, 0, 0), face=-10, pose_name="stand")

    def conch_pose(hh, mv):
        mv.arm(hh, "L", (0.3, -0.6, -0.5), (-0.4, -0.7, 0.6), (-0.5, -0.4, 0.75))
        mv.arm(hh, "R", (0.35, -0.6, -0.45), (-0.35, -0.75, 0.55), (-0.45, -0.45, 0.75))
        hh.turn("head", "X", -10)
    _s5.repose(h, conch_pose)
    k.tag(h.rig, "krishna")
    shell = k.mat("conch_m", (0.95, 0.92, 0.85), 0.25)
    k.tag(k.sphere("conch", 0.065, (0.05, -0.22, 1.52), shell, seg=16, scale=(1.0, 1.9, 1.0)), "conch")
    army = k.mat("army_m", (0.25, 0.18, 0.12), 0.7, metal=0.3)
    A = []
    for r in range(4):
        A += k.soldier_line(-14, 14, 9 + r * 3, 18, kind="krk_pandava_archer", m=army, seed=r, face=180, tag_name="army")
    A.append(k.kit("krk_rank_chariot", (-5, 8, 0), face=170, m=army))
    A.append(k.kit("krk_war_elephant", (6, 12, 0), face=190, m=army))
    _s5.tag_all(k, A, "army")
    pole = k.mat("pole", (0.2, 0.12, 0.05), 0.6)
    fl = [k.mat("flag_red", (0.6, 0.06, 0.04), 0.8), k.mat("flag_blue", (0.08, 0.12, 0.5), 0.8)]
    rnd = random.Random(2)
    B = [_s5.banner(k, (rnd.uniform(-12, 12), rnd.uniform(9, 16), 0), h=rnd.uniform(5, 7), w=1.3, flag_h=1.4, pole_m=pole,
                    flag_m=fl[i % 2], seed=i, name=f"ban{i}") for i in range(12)]
    _s5.tag_all(k, B, "banners")
    D = [k.sphere(f"dust{i}", 1.0, (rnd.uniform(-10, 10), 14 + i * 4, 1.5), k.glow_falloff(f"dust_m{i}", (1.0, 0.5, 0.2), 0.6, 1.2), seg=20,
                  scale=(12, 3, 3)) for i in range(4)]
    for o in D:
        o.visible_shadow = False
    _s5.tag_all(k, D, "dust")
    k.sun(150, 8, color=(1.0, 0.6, 0.3), strength=6)
    k.light("AREA", (2.0, -2.5, 2.5), color=(1.0, 0.75, 0.5), energy=120, size=2, target=(0, 0, 1.5))
    k.camera(tuple(cam), (0, 0.5, 1.75), lens=35)
    k.post(mist=(6, 50, (0.6, 0.35, 0.15), 0.3), bloom=0.6, bloom_threshold=0.9, vignette=0.5, saturation=1.15, contrast=16)
