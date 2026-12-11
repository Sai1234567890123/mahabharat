"""CON-0020 Corridor Gold-Ornament Catch-Lights (Hastinapur palace): a warrior in vermilion dhoti and burnished gold
keyura armlets strides through a near-dark palace corridor lit only by grazing warm lamp light; extreme low-key indigo
shadows catching metallic gold edges. Medium-wide tracking. 3D lookdev (Arjuna rig as the warrior)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Corridor Gold-Ornament Catch-Lights"
CHECKLIST = [
    dict(item="Warrior striding down the corridor, readable medium-wide", src="description", tags=["hero"], min=0.04, where="center"),
    dict(item="Near-dark carved palace corridor (pillars, walls, ceiling)", src="description / assets", tags=["corridor"], min=0.3),
    dict(item="Wall lamps giving grazing warm light", src="description / lighting", tags=["lamps"], min=0.002),
    dict(item="Medium-wide tracking camera at walking height", src="camera", cam=dict(lens_min=28, lens_max=50, z_max=2.0)),
    dict(item="Extreme low-key indigo shadows catching metallic gold edges", src="lighting", visual=True),
    dict(item="Stealthy palace tension, regal splendour", src="story / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {4: "partial: indigo shadows with warm lamp pools and gold catch-lights on the armlets and pillar bands read, but the fix overshot: the corridor is mid-key lavender, not extreme low-key near-dark", 5: "partial: warrior striding down a carved pillared corridor between wall diyas reads with tension (Arjuna rig; his dhoti is the rig's green, not vermilion); halve the lamp/rim energy in the final"}


def build(k):
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.003, 0.003, 0.012), horizon=(0.006, 0.006, 0.02), ground=(0.003, 0.003, 0.01), strength=3.0)
    k.ground(c1=(0.03, 0.03, 0.06), c2=(0.06, 0.05, 0.09), scale=0.5)
    stone = k.mat_noise("corridor_stone", (0.05, 0.05, 0.1), (0.12, 0.11, 0.2), scale=3, rough=0.7, bump=0.5)
    H = k.hall(length=30, width=5, h=4.2, spacing=3, m=stone, wall_m=stone, arches=True, back_wall=True, roof=True, name="corridor")
    for o in (H if isinstance(H, (list, tuple)) else [H]):
        k.tag(o, "corridor")
    # the warrior mid-stride, coming toward camera
    k.hero("arjuna", (0, 4.4, 0), face=0, pose_name="sword_draw", tag_name="hero")
    # burnished gold armlets / belt as catch-light carriers
    gold = k.mat("keyura_gold", (1.0, 0.72, 0.3), 0.18, metal=1.0)
    for sx in (-1, 1):
        k.tag(k.torus(f"keyura{sx}", 0.065, 0.018, (sx * 0.27, 4.4, 1.36), gold, rot=(0, 90, 0)), "hero")
    k.tag(k.torus("kati_band", 0.17, 0.02, (0, 4.4, 1.0), gold), "hero")
    # wall lamps (diyas on brackets) alternating sides, grazing warm light along the walls
    flame = k.emission("lamp_flame", (1.0, 0.55, 0.18), 30)
    bracket = k.mat("lamp_brass", (0.7, 0.45, 0.15), 0.3, metal=1.0)
    for i, y in enumerate((1.5, 4.5, 7.5, 10.5, 13.5, 16.5, 22.5)):
        x = -2.1 if i % 2 == 0 else 2.1
        k.tag(k.cyl(f"lamp_cup{i}", 0.09, 0.08, (x, y, 1.9), bracket, seg=12, r2=0.06), "lamps")
        f = k.sphere(f"lamp_fl{i}", 0.04, (x, y, 2.02), flame, seg=8, scale=(1, 1, 2.2))
        f.visible_shadow = False
        k.tag(f, "lamps")
        k.light("POINT", (x * 0.92, y, 2.1), color=(1.0, 0.55, 0.2), energy=350, size=0.08)
    k.light("SPOT", (1.9, 2.0, 2.4), color=(1.0, 0.6, 0.25), energy=2500, size=0.1, target=(0, 4.4, 1.3), spot=30)  # grazing key on the hero
    k.light("AREA", (0, 11, 3.6), color=(0.25, 0.3, 0.9), energy=1500, size=3, target=(0, 4.4, 1.2))   # faint indigo back rim
    k.camera((0.5, -0.8, 1.45), (0.0, 8.0, 1.3), lens=35)
    k.post(bloom=0.7, bloom_threshold=0.8, vignette=0.5, contrast=14, saturation=1.1)
