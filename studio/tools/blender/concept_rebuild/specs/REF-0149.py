"""REF-0149 Rudra's fire dance in the misty ruin courtyard (reel 9:16, dark-fantasy with neon trails): a crimson-skirted,
green-fringed Rudra/Kirata dancer (Arjuna rig in costume, no Shiva rig exists) whirls arms-raised on a red-brick floor
between dark weathered walls and hanging lamps, a rain of molten embers falling from above, neon green and red energy
trails curling round him and a fiery halo behind. Kiratarjuniya / Shiva Tandava mood. Original design."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Rudra's ember dance in the ruin courtyard"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Fiery crimson-skirted dancer centred in the courtyard", src="start_beats", tags=["rudra"], min=0.06, where="center"),
    dict(item="Misty ruin courtyard walls and lamps", src="start_beats / lighting", tags=["ruins"], min=0.2),
    dict(item="Rain of molten embers from above", src="vfx_elements", tags=["embers"], min=0.01),
    dict(item="Neon green / red energy trails", src="vfx_elements / palette", tags=["trails"], min=0.01),
    dict(item="Medium-wide, slight low angle", src="shot_scale / camera_angle", cam=dict(pitch_min=-2, pitch_max=15, lens_max=40)),
    dict(item="Crimson ember glow against misty overcast ruin light", src="lighting", visual=True),
    dict(item="Palette: neon crimson, electric green, deep cyan, molten orange", src="palette", visual=True),
]
VISUAL = {5: "partial: crimson ember glow and a dense molten ember rain read against dark ruin walls with teal-grey mist at the edges, but the red floor glow still dominates and the overcast daylight feel is weak",
          6: "partial: neon crimson, electric green trails and molten orange embers present; deep cyan only as a faint mist tint, skirt still renders pinkish (flared cone) and the crown is a plain cone"}


def build(k):
    import math
    import _s1 as S
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.02, 0.05, 0.06), horizon=(0.05, 0.09, 0.1), ground=(0.02, 0.03, 0.03), strength=1.0)
    stone = k.mat_noise("ruin_stone", (0.05, 0.06, 0.06), (0.14, 0.15, 0.14), scale=3, rough=0.9, bump=0.6)
    brick = k.mat_noise("brick", (0.12, 0.04, 0.025), (0.3, 0.1, 0.05), scale=6, rough=0.8, bump=0.5)
    R = [k.plane("floor", 14, 20, (0, 4, 0), brick),
         k.box("back_wall", (12, 1, 9), (0, 8, 4.5), stone),
         k.box("wall_l", (1, 14, 9), (-4.2, 3, 4.5), stone),
         k.box("wall_r", (1, 14, 9), (4.2, 3, 4.5), stone)]
    for i, (x, y) in enumerate(((-3.0, 6.5), (3.0, 6.5), (-3.0, 2.0), (3.0, 2.0))):
        R.append(k.pillar((x, y, 0), h=7.5, r=0.35, m=stone, name=f"col{i}"))
    lamp = k.emission("lamp_m", (1.0, 0.6, 0.2), 25)
    for i, (x, y, z) in enumerate(((-2.4, 5, 4.2), (2.4, 5, 4.0), (-2.6, 2.5, 3.5), (2.6, 2.5, 3.6), (-1.2, 7, 5), (1.3, 7, 5.2))):
        R.append(k.cyl(f"lamp_cord{i}", 0.01, 8 - z, (x, y, z), k.mat("cord", (0.05, 0.04, 0.03)), seg=4))
        R.append(k.sphere(f"lamp{i}", 0.12, (x, y, z), lamp, seg=12))
        k.light("POINT", (x, y, z - 0.2), (1.0, 0.5, 0.15), 40, 0.2)
    S.tag_all(R, "ruins")
    # dancer: Arjuna rig in a crimson flared skirt, green fringe, red crown; fiery halo
    h = k.hero("arjuna", (0, 3.6, 0), 0, "arms_raised", tag_name="rudra")
    red = k.mat("crimson_skirt", (0.7, 0.02, 0.03), rough=0.5, emit=(0.6, 0.02, 0.02), emit_strength=0.5)
    D = [k.cyl("skirt", 0.22, 0.55, (0, 3.6, 0.65), red, seg=32, r2=0.7),
         k.cyl("crown", 0.14, 0.3, (0, 3.62, 1.78), red, seg=16, r2=0.04)]
    D[0].scale.z = -1; D[0].location.z = 1.15
    D.append(S.streaks((0, 3.75, 1.5), (0.45, 0.15, 0.6), n=60, dirn=(0, 0, -1), length=(0.4, 0.9), width=(0.02, 0.04),
                       color=(0.15, 0.9, 0.1), strength=3, seed=3, name="green_fringe"))
    S.tag_all(D, "rudra")
    halo = S.rune_ring((0, 4.4, 2.0), 1.2, face_to=(0, -2.4, 0.9), color=(1.0, 0.15, 0.03), strength=12, name="fire_halo")
    S.tag_all(halo, "rudra")
    k.light("POINT", (0, 2.6, 1.2), (1.0, 0.1, 0.05), 150, 0.5)
    k.light("AREA", (0, -1.5, 5), (0.3, 0.75, 0.8), 300, 6, target=(0, 4, 1))  # misty cyan overcast fill
    k.light("SPOT", (0, 1, 7), (1.0, 0.35, 0.1), 400, 0.5, target=(0, 3.6, 0), spot=40)
    # embers raining from above
    E = [S.streaks((0, 4.5, 5.5), (2.2, 2.0, 2.8), n=260, dirn=(0, 0, -1), length=(0.15, 0.5), width=(0.015, 0.035),
                   color=(1.0, 0.35, 0.05), strength=25, seed=5, name="ember_rain"),
         k.motes((0, 4.5, 4.5), (2.5, 2.5, 3), n=150, r=(0.01, 0.03), color=(1, 0.6, 0.1), strength=30, seed=6, name="embers2")]
    S.tag_all(E, "embers")
    # neon energy trails curling round him
    T = []
    for j, (c, r0, ph) in enumerate((((0.1, 1.0, 0.2), 0.9, 0.0), ((1.0, 0.05, 0.1), 1.1, 2.5))):
        pts = [(math.cos(ph + t * 0.4) * r0 * (1 + 0.04 * t), 3.6 + math.sin(ph + t * 0.4) * r0 * 0.5, 0.3 + t * 0.12) for t in range(16)]
        T.append(k.ribbon(f"trail{j}", pts, [0.26 * math.sin(math.pi * i / 15) + 0.02 for i in range(16)],
                          k.emission(f"trail_m{j}", c, 18), up=(0, 0, 1)))
    S.tag_all(T, "trails")
    k.camera((0, -2.4, 0.9), (0, 3.6, 2.0), lens=30)
    k.post(mist=(3, 12, (0.15, 0.32, 0.34), 0.45), bloom=0.6, bloom_threshold=0.8, contrast=12, saturation=1.25, vignette=0.35, tint=(1.0, 0.85, 0.85, 0.1))
