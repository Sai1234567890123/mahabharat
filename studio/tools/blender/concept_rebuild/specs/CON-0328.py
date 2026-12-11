"""CON-0328 Single-take knockback beat (2D anime sakuga): in a dark smoky stone arena lit by an amber doorway glow on
the left, an armoured Kaurava foe tumbles foreshortened past the lens through a brown dust cloud and cyan lightning
burst, revealing Bhima charging behind with his mace raised, white strike flash and speed-lines; Dutch angle."""
import math
TITLE = "Bhima's foe tumbles past the lens as he charges through the lightning"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero charging in behind with weapon raised for the counter-strike", src="story / description", tags=["hero"], min=0.03),
    dict(item="Armoured foe tumbling foreshortened past the foreground", src="description / animation", tags=["foe"], min=0.04),
    dict(item="Rolling brown impact dust cloud", src="vfx", tags=["dust"], min=0.08),
    dict(item="Jagged cyan lightning arcs and white strike flash / speed-lines", src="vfx", tags=["lightning"], min=0.01),
    dict(item="Dark smoky stone arena with an amber doorway glow on the left", src="lighting / art style", tags=["arena"], min=0.15),
    dict(item="Tilted low Dutch angle", src="camera", cam=dict(z_max=1.6, pitch_min=-5)),
    dict(item="Dark smoky arena, warm amber doorway glow against flashing cyan-white lightning", src="lighting", visual=True),
    dict(item="Palette: charcoal, earthy brown dust, pale olive armour, crimson cape, electric cyan, amber glow", src="palette", visual=True),
]
VISUAL = {6: "partial: dark charcoal arena, amber glow on the left, cyan-white strike flash and bolts; the left dust bank catches the cyan light and reads pale grey-green rather than earthy brown",
          7: "partial: charcoal, crimson cape, cyan lightning, amber glow read; the foe in the lower-left corner is a dark olive shape that is hard to read as a tumbling body, the mace is not visible and Bhima is the Arjuna rig standing, not leaping"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="anime", exposure=-0.2)
    k.world_sky(zenith=(0.02, 0.02, 0.025), horizon=(0.06, 0.05, 0.045), ground=(0.03, 0.03, 0.03), strength=1.0)
    k.ground(120, c1=(0.08, 0.07, 0.06), c2=(0.15, 0.12, 0.09), scale=1.5)
    stone = k.mat_noise("arena_stone", (0.06, 0.06, 0.065), (0.16, 0.15, 0.15), scale=3, rough=0.9, bump=0.5)
    # arena: curved back wall of stone blocks, a tall doorway on the left glowing amber, pillars
    arena = [k.box("back_wall", (30, 1.5, 12), (2, 11, 6), stone), k.box("left_wall", (1.5, 24, 12), (-9, 2, 6), stone)]
    arena.append(k.box("door_frame_l", (0.8, 1.0, 6.5), (-6.8, 10.1, 3.25), stone))
    arena.append(k.box("door_frame_r", (0.8, 1.0, 6.5), (-3.8, 10.1, 3.25), stone))
    arena.append(k.box("door_lintel", (3.8, 1.0, 0.8), (-5.3, 10.1, 6.6), stone))
    for x in (2.5, 7.5):
        arena.append(k.pillar((x, 9.5, 0), h=12, r=0.7, m=stone, name=f"pil{x}"))
    for o in arena:
        k.tag(o if not isinstance(o, (list, tuple)) else o[0], "arena")
    door = k.plane("doorway", 2.2, 6.0, (-5.3, 10.25, 3.0), k.emission("amber", (1.0, 0.55, 0.15), 8.0), rot=(90, 0, 0))
    k.tag(door, "arena")
    k.light("AREA", (-5.3, 9.0, 3.0), (1.0, 0.5, 0.15), 3000, 3.0, target=(-1, 2, 1))
    k.light("AREA", (-7.0, 1.0, 4.0), (1.0, 0.55, 0.2), 600, 3.0, target=(0, 2, 1))
    # Bhima charging behind (arjuna rig as stand-in, mace raised); kit gada in his right hand
    hero = k.hero("arjuna", (1.1, 1.6, 0), -20, "arms_raised")
    A.slim(hero, 1)
    k.tag(hero.rig, "hero")
    hp = A.hand(hero, "R")
    g = k.kit("krk_gada", tuple(hp), -15, scale=1.2)
    g.rotation_euler = (math.radians(-160), 0, math.radians(-15))
    k.tag(g, "hero")
    cape = k.mat("crimson", (0.7, 0.04, 0.03), 0.6)
    k.tag(A.drape(k, "cape", 0.9, 1.3, (1.1, 1.9, 0.25), -20, cape, folds=3, depth=0.08), "hero")
    # foe tumbling past the lens: pale olive armoured kit soldier, upside down, very close and low
    foe = k.kit("krk_kaurava_soldier_b", (-1.2, -1.0, 1.1), 0, scale=1.0,
                m=k.mat("olive_armour", (0.55, 0.58, 0.38), 0.4, metal=0.3))
    foe.rotation_euler = (math.radians(150), math.radians(40), math.radians(30))
    k.tag(foe, "foe")
    # brown dust cloud rolling behind the foe, impact dust at the hero's feet
    dm = k.mat("dust_m", (0.33, 0.24, 0.15), 0.95)
    k.tag(A.blobs(k, "dust_l", (-3.2, 3.5, 0.2), (1.6, 1.5, 0.3), 9, (0.6, 1.1), dm, seed=2, squash=(1.4, 1.0, 0.6)), "dust")
    k.tag(A.blobs(k, "dust_r", (3.6, 3.8, 0.2), (1.4, 1.5, 0.3), 8, (0.6, 1.1), dm, seed=3, squash=(1.4, 1.0, 0.6)), "dust")
    k.tag(A.blobs(k, "dust_f", (0.6, 5.2, 0.1), (2.0, 0.6, 0.1), 8, (0.4, 0.8), dm, seed=6, squash=(1.5, 1.0, 0.5)), "dust")
    k.tag(A.blobs(k, "dust_hi", (-3.6, 5.5, 3.0), (1.0, 0.8, 1.0), 6, (0.5, 0.9), dm, seed=5), "dust")
    # cyan lightning arcs + white strike flash + vertical white speed-lines
    cy = k.emission("cyan_m", (0.35, 0.95, 1.0), 14)
    for i in range(4):
        k.tag(A.bolt(k, (-1.2 + i * 0.2, 0.8, 0.3), (-2.5 - i * 0.5, 3.5, 3.0 - i * 0.3), 9, 0.35, cy, i, f"bolt{i}", w=0.08), "lightning")
    k.tag(k.halo((-0.7, 0.6, 0.9), 0.5, (0.85, 1.0, 1.0), 12, face_to=(1.2, -3.8, 0.9), rings=2, rays=14, name="flash"), "lightning")
    wm = k.emission("speed_m", (1.0, 1.0, 1.0), 6)
    for i in range(7):
        x = 1.8 + i * 0.2
        k.tag(k.box(f"speed{i}", (0.015, 0.015, 1.2 + (i % 3) * 0.4), (x, 1.9, 2.6 + (i % 2) * 0.4), wm), "lightning")
    k.light("POINT", (-0.5, 1.0, 1.0), (0.4, 0.9, 1.0), 150, 0.5)
    k.light("AREA", (2.5, -1.0, 3.5), (0.5, 0.8, 1.0), 250, 2.0, target=(1.1, 1.6, 1.2))
    k.motes((0, 2, 1.5), (4, 2, 1.5), 60, (0.01, 0.025), (1.0, 0.7, 0.3), 8.0, seed=4, name="sparks")
    cam = (1.2, -3.8, 0.9)
    k.camera(cam, (-0.2, 3.0, 1.6), lens=24, roll=-14)
    k.post(mist=(6, 25, (0.12, 0.1, 0.08), 0.35), bloom=0.6, bloom_threshold=0.9, posterize=9, ink=0.9, contrast=10,
           saturation=1.1, vignette=0.3)
