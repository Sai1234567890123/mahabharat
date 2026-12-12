"""REF-0415 Rakshasa brute idle-pose lookdev (Bakasura / Hidimba prototype): a bulky mace-wielding asura with a huge
crimson belly, ivory-grey armour plates and a beaked helmet stands in a wide combat-idle stance on a grey studio floor,
spiked gada in hand, neutral studio / matcap-like light (middle beats: assembled brute in the viewport). Built from
primitives (no asura rig). The reel is a split-screen WIP vs reference; we show the single lit WIP. TARGET_CELL (6, 4)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Rakshasa Brute Idle Lookdev with Spiked Gada"
TARGET_CELL = (6, 4)
CHECKLIST = [
    dict(item="Bulky brute with crimson belly and ivory-grey armour", src="middle_beats / palette", tags=["brute"], min=0.08),
    dict(item="Beaked helmet / visor", src="start_beats", tags=["helmet"], min=0.003),
    dict(item="Spiked mace in hand", src="middle_beats", tags=["mace"], min=0.003),
    dict(item="Grey studio floor plane and backdrop", src="end_beats / palette", tags=["backdrop"], min=0.4),
    dict(item="Front three-quarter full-character framing", src="camera_angle", cam=dict(pitch_min=-15, pitch_max=5)),
    dict(item="Neutral studio light, studio grey + crimson + ivory, readable bulky silhouette", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending"}


def build(k):
    import math
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0, look="AgX - Base Contrast")
    cam = Vector((2.2, -5.0, 1.9))
    k.world_sky(zenith=(0.22, 0.22, 0.23), horizon=(0.24, 0.24, 0.25), ground=(0.2, 0.2, 0.2), strength=1.0)
    grey = k.mat("studio_grey", (0.1, 0.1, 0.105), 0.9, spec=0.1)
    bd = [k.box("floor", (12, 12, 0.1), (0, 0, -0.05), k.mat("floor_grey", (0.35, 0.35, 0.36), 0.8)),
          k.box("wall", (40, 1, 30), (0, 12, 15), grey), k.box("ground_far", (80, 80, 0.05), (0, 20, -0.1), grey)]
    _s5.tag_all(k, bd, "backdrop")
    red = k.mat("belly_red", (0.5, 0.06, 0.04), 0.5)
    ivory = k.mat("armour_ivory", (0.75, 0.74, 0.72), 0.35, metal=0.3)
    dark = k.mat("cloth_dark", (0.08, 0.08, 0.09), 0.8)
    B = [k.sphere("belly", 0.75, (0, 0, 1.45), red, seg=32, scale=(1.1, 0.95, 1.0)),
         k.sphere("chest_plate", 0.7, (0, 0.05, 2.1), ivory, seg=24, scale=(1.35, 0.8, 0.55)),
         k.sphere("shoulderL", 0.38, (0.95, 0.05, 2.15), ivory, seg=16), k.sphere("shoulderR", 0.38, (-0.95, 0.05, 2.15), ivory, seg=16),
         k.cyl("armL", 0.17, 0.9, (1.15, 0, 1.25), ivory, seg=12, r2=0.2, rot=(0, -12, 0)),
         k.cyl("armR", 0.17, 0.9, (-1.15, 0, 1.25), ivory, seg=12, r2=0.2, rot=(0, 12, 0)),
         k.sphere("fistL", 0.18, (1.25, -0.05, 1.15), ivory, seg=12), k.sphere("fistR", 0.18, (-1.25, -0.05, 1.15), ivory, seg=12),
         k.cyl("legL", 0.22, 0.85, (0.45, 0, 0.05), dark, seg=12, rot=(0, 10, 0)), k.cyl("legR", 0.22, 0.85, (-0.45, 0, 0.05), dark, seg=12, rot=(0, -10, 0)),
         k.sphere("bootL", 0.25, (0.55, -0.1, 0.12), ivory, seg=12, scale=(1, 1.4, 0.6)), k.sphere("bootR", 0.25, (-0.55, -0.1, 0.12), ivory, seg=12, scale=(1, 1.4, 0.6)),
         k.box("belt", (1.6, 1.3, 0.18), (0, 0, 0.95), dark)]
    _s5.tag_all(k, B, "brute")
    H = [k.sphere("helmet", 0.3, (0, -0.05, 2.65), ivory, seg=20, scale=(1, 1.05, 1.1)),
         k.cyl("beak", 0.16, 0.45, (0, -0.25, 2.6), ivory, seg=8, r2=0.0, rot=(100, 0, 0)),
         k.box("crest", (0.06, 0.4, 0.25), (0, 0.0, 2.95), red)]
    _s5.tag_all(k, H, "helmet")
    gada = k.kit("krk_gada", (-1.3, -0.15, 0.72), face=0, scale=1.2)
    gada.rotation_euler = (math.radians(90), 0, 0)
    spikes = k.mat("spike", (0.6, 0.6, 0.62), 0.3, metal=0.8)
    for i in range(8):
        a = 2 * math.pi * i / 8
        k.tag(k.cyl(f"spike{i}", 0.05, 0.22, (-1.3 + math.cos(a) * 0.15, -0.15 + math.sin(a) * 0.15, 1.45), spikes, seg=6, r2=0.0,
                    rot=(math.degrees(-math.sin(a)) * 0.9, math.degrees(math.cos(a)) * 0.9, 0)), "mace")
    k.tag(gada, "mace")
    k.light("AREA", (3, -4, 5), color=(1, 1, 1), energy=700, size=4, target=(0, 0, 1.5))
    k.light("AREA", (-3, -2, 3), color=(1, 1, 1), energy=200, size=3, target=(0, 0, 1.5))
    k.light("AREA", (0, 3, 4), color=(1, 1, 1), energy=300, size=3, target=(0, 0, 2))
    k.camera(tuple(cam), (0, 0, 1.5), lens=35)
    k.post(saturation=1.0, contrast=4, vignette=0.1)
