"""CON-0053 90-Degree Citadel Rampart Plunge: straight-down aerial dive following a warrior plunging past the corner
of a 66 m sandstone fort tower; the jharokha-studded walls converge to the vanishing point far below, where city
rooftops sit under drifting valley fog. Photoreal AI Epic Cinema."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "90° Citadel Rampart Plunge"
CHECKLIST = [
    dict(item="Plunging warrior diving straight down beside the fort wall", src="description / animation", tags=["warrior"], min=0.02, where="center"),
    dict(item="High sandstone citadel fort tower dropping vertically into the abyss", src="description / assets", tags=["tower"], min=0.22),
    dict(item="City rooftops far below veiled in cool valley mist", src="description / set", tags=["city"], min=0.04),
    dict(item="Cool valley mist below the ramparts", src="description / vfx", tags=["mist"], min=0.04),
    dict(item="90-degree downward tracking camera", src="camera", cam=dict(lens_max=28, z_min=20.0, pitch_max=-75)),
    dict(item="Cool overcast diffused daylight with dizzying altitude scale", src="lighting / story", visual=True),
    dict(item="Desaturated sandstone, dusty teal fog and crimson accent palette", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: soft cool daylight, the ashlar walls of the tower corner converge to the drop with the spread-eagled warrior falling at frame centre, but at 24 mm straight down the far wall with its cornices reads like a ceiling, the city 66 m below is flat grey-blue blocks, and there is no radial blur",
    6: "partial: warm sandstone walls with crimson banners against cool grey-blue fog and rooftops; desaturated as asked, but the merlon row at the top-left edge reads as pale blank slabs and the fog is weak",
}

WX, WY, TOP = -3.2, 4.6, 66.0        # wall L face (x), wall T face (y), tower top


def plunge_spread(h):
    """skydiver spread: arms out and a little forward, head lifted to look down the drop"""
    import moves
    moves.arm(h, "L", (0.85, -0.25, 0.35), (0.8, -0.45, 0.4), (0.75, -0.5, 0.4))
    moves.arm(h, "R", (0.85, -0.25, 0.35), (0.8, -0.45, 0.4), (0.75, -0.5, 0.4))
    h.turn("head", "X", -20)
    h.fingers("L", 20); h.fingers("R", 20)


def build(k):
    import _agent5 as a5
    k.POSES["plunge_spread"] = plunge_spread
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.36, 0.42, 0.48), horizon=(0.58, 0.62, 0.66), ground=(0.30, 0.32, 0.34), strength=1.0)
    k.sun(azimuth=150, elevation=52, color=(0.9, 0.94, 1.0), strength=2.2, angle=8.0)
    k.ground(c1=(0.20, 0.21, 0.21), c2=(0.30, 0.30, 0.29), scale=0.3, loc=(0, 0, -0.05))

    # --- Tower: two sheer ashlar faces meeting at the corner (x=WX, y=WY), cornices, windows, jharokhas
    sand_l = a5.ashlar_mat("ashlar_L", u="Y", v="Z", scale=1.6)
    sand_t = a5.ashlar_mat("ashlar_T", u="X", v="Z", scale=1.6)
    trim = k.mat_noise("cornice_trim", (0.36, 0.25, 0.15), (0.52, 0.38, 0.24), scale=3.0, rough=0.85, bump=0.5)
    dark = k.mat("window_dark", (0.02, 0.018, 0.016), rough=0.9, spec=0.1)
    T = [k.box("tower_L", (14.0, 70.0, TOP), (WX - 7.0, WY - 35.0, TOP / 2), sand_l),
         k.box("tower_T", (60.0, 14.0, TOP), (WX + 30.0, WY + 7.0, TOP / 2), sand_t)]
    for z in (12, 24, 36, 48, 58):
        T.append(k.box(f"cornice_L{z}", (0.9, 70.0, 0.5), (WX + 0.45, WY - 35.0, z), trim))
        T.append(k.box(f"cornice_T{z}", (60.0, 0.9, 0.5), (WX + 30.0, WY - 0.45, z), trim))
    for zi, z in enumerate((5, 17, 29, 41, 52, 62)):
        for j in range(7):
            y = WY - 4.0 - j * 5.0
            if (zi + j) % 3 == 1:
                T.append(k.box(f"jharokha_L{zi}_{j}", (1.1, 2.4, 0.35), (WX + 0.55, y, z - 1.2), trim))
                T.append(k.sphere(f"jharokha_dome_L{zi}_{j}", 0.9, (WX + 0.65, y, z + 1.6), trim, seg=16, scale=(0.75, 1.3, 0.7)))
            T.append(k.box(f"win_L{zi}_{j}", (0.08, 0.9, 1.8), (WX + 0.03, y, z), dark))
            x = WX + 4.0 + j * 5.0
            if (zi + j) % 3 == 0:
                T.append(k.box(f"jharokha_T{zi}_{j}", (2.4, 1.1, 0.35), (x, WY - 0.55, z - 1.2), trim))
                T.append(k.sphere(f"jharokha_dome_T{zi}_{j}", 0.9, (x, WY - 0.65, z + 1.6), trim, seg=16, scale=(1.3, 0.75, 0.7)))
            T.append(k.box(f"win_T{zi}_{j}", (0.9, 0.08, 1.8), (x, WY - 0.03, z), dark))
    for j in range(24):
        T.append(k.box(f"merlon_L{j}", (0.9, 0.9, 1.3), (WX - 0.45, WY - 0.9 - j * 1.6, TOP + 0.65), trim))
        T.append(k.box(f"merlon_T{j}", (0.9, 0.9, 1.3), (WX + 0.9 + j * 1.6, WY + 0.45, TOP + 0.65), trim))
    for o in T:
        k.tag(o, "tower")
    # crimson banner hanging from a jharokha on the left wall (accent)
    ban_m = k.mat_noise("banner_crimson", (0.42, 0.04, 0.04), (0.6, 0.08, 0.06), scale=20.0, rough=0.8, bump=0.3)
    k.tag(k.ribbon("banner", [(WX + 0.15, WY - 9.0, 61.0), (WX + 0.3, WY - 9.2, 56.0), (WX + 0.2, WY - 9.0, 51.0)],
                   [1.2, 1.15, 1.0], ban_m, up=(1, 0, 0)), "tower")

    # --- Warrior: one rigged hero, body laid face-down, head-first, spread like a skydiver ~11 m below camera
    h = k.hero("arjuna", (0.3, -0.9, 66.2), face=0, pose_name="plunge_spread", tag_name="warrior")
    h.rig.rotation_mode = "XYZ"
    h.rig.rotation_euler = (math.radians(115), 0, math.radians(-25))
    # a few chunks of broken parapet falling with him
    stone = k.mat_noise("rubble", (0.4, 0.28, 0.17), (0.55, 0.4, 0.26), scale=6.0, rough=0.9, bump=0.6)
    import random
    rnd = random.Random(53)
    for i in range(9):
        b = k.box(f"falling_stone{i}", (rnd.uniform(0.15, 0.5),) * 3, (rnd.uniform(-1.5, 4), rnd.uniform(-5, 2.5), rnd.uniform(44, 60)), stone,
                  rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90)))
        k.tag(b, "tower")

    # --- City far below: rooftops, courtyard, temple, under fog
    city_m = k.mat_noise("city_sand", (0.34, 0.22, 0.13), (0.52, 0.38, 0.24), scale=0.8, rough=0.9, bump=0.3)
    k.tag(k.city_blocks((14, -18), (18, 20), n=170, h=(3, 8), m=city_m, seed=53, avoid=[(0, 0, 3.5)]), "city")
    for i, (x, y) in enumerate(((6, -8), (-1, -12), (11, 1), (3, -24))):
        k.tag(k.cyl(f"shikhara{i}", 2.2, 9.0, (x, y, 0), city_m, seg=12, r2=0.3), "city")

    # --- Cool valley fog drifting across the lower third of the drop
    fog = a5.mist_card_mat("valley_fog", color=(0.58, 0.65, 0.70), alpha=0.6, strength=0.6, scale=0.05)
    for i, (x, y, z, sx, sy) in enumerate(((10, -10, 14, 30, 30), (4, -16, 22, 22, 18), (16, -2, 9, 20, 16))):
        c = k.plane(f"fog_sheet{i}", sx, sy, (x, y, z), fog)
        c.visible_shadow = False
        k.tag(c, "mist")

    cam = k.camera((-0.6, -1.6, 71.0), (-0.6, -1.5, 0.0), lens=24)
    cam.rotation_euler = (math.radians(3.0), 0.0, 0.0)          # straight down, frame-top = +Y (wall T top, wall L left)
    k.post(mist=(30, 70, (0.5, 0.56, 0.6), 0.15), bloom=0.1, vignette=0.35, contrast=12, saturation=0.85)
