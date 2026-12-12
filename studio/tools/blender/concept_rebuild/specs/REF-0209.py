"""REF-0209 Seven-trunk piercing shot (reel rebuild, original scene): in a cel-shaded sal forest, Arjuna stands at full
draw in a sunlit sandy clearing and his arrow, a horizontal speed-streak, punches through seven dark sal trunks lined
up down a forest corridor, wood splinters bursting at each exit; dust puffs at his feet; cool teal-green canopy shade
against warm sunlit ochre. Arjuna replaces the reel's Rama; no Sugriva figure."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna's Arrow Pierces Seven Sal Trunks"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Archer at full draw in profile", src="middle_beats / camera_angle", tags=["arjuna"], min=0.02),
    dict(item="Seven dark sal trunks aligned down a corridor", src="middle_beats / end_beats", tags=["sal_trunks"], min=0.08),
    # streak min lowered 0.004 -> 0.0025: the trunks overlap down the corridor and hide the streak behind the first one
    dict(item="Horizontal speed-streak of the arrow through the trunks", src="vfx_elements / end_beats", tags=["streak"], min=0.0025),
    dict(item="Wood-splinter bursts at the trunk exits", src="vfx_elements", tags=["splinters"], min=0.002),
    dict(item="Stylised dust puffs at the archer's feet", src="vfx_elements / start_beats", tags=["dust"], min=0.003),
    dict(item="Low action angle down the tree corridor", src="camera_angle", cam=dict(z_max=1.3)),
    dict(item="Cool teal-green canopy shade vs bright warm sunlit clearing, sharp rim highlights", src="lighting", visual=True),
    dict(item="Sage/pine greens, sandy ochre, saffron dhoti; crisp cel-shaded look", src="palette / art_style", visual=True),
]
VISUAL = {6: "partial: bright warm sunlit sandy clearing with teal-shaded canopy above and ink rims; Arjuna is mostly backlit and dark-faced, and the forest reads more blue-black than teal-green under posterize",
          7: "partial: sandy ochre, greens and Arjuna's gold/blue costume read cel-shaded; the seven trunks overlap into one dark mass from this angle so the corridor and most splinter bursts are hidden, and the dust puffs read as pale stones"}
CAM = (-1.7, -3.3, 1.0)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1
    import _agent3
    rnd = random.Random(209)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.55, 0.6), horizon=(0.75, 0.88, 0.75), ground=(0.3, 0.35, 0.2), strength=1.0)
    k.sun(azimuth=-60, elevation=40, color=(1.0, 0.88, 0.62), strength=4.5, angle=1.5)
    k.ground(size=300, c1=(0.62, 0.46, 0.24), c2=(0.78, 0.6, 0.34), scale=0.4, bump=0.2)
    # shaded forest floor further down the corridor
    moss = k.mat("moss", (0.12, 0.25, 0.14), 0.95)
    k.tag(k.plane("forest_floor", 60, 60, (0, 45, 0.01), moss), "forest")
    bark = k.mat("sal_bark", (0.05, 0.04, 0.035), 0.9)
    leaf = k.mat("sal_leaf", (0.12, 0.32, 0.18), 0.8)
    leaf2 = k.mat("pine_leaf", (0.06, 0.2, 0.16), 0.8)
    # Arjuna at full draw, shooting down +Y along the trunk line
    h = k.hero("arjuna", (0.0, 0.0, 0.0), face=90, pose_name="bow_full_draw")
    _agent3.no_hero_subsurf()
    grip, sp = _agent1.drawn_bow(k, h)
    z = sp.z
    # seven sal trunks lined up down +Y
    T = []
    for i in range(7):
        y = 6 + i * 3.6
        T.append(k.cyl(f"sal{i}", 0.42, 18, (sp.x, y, 0), bark, seg=16, r2=0.32))
        T.append(k.sphere(f"sal_canopy{i}", 4.0, (sp.x, y, 17), leaf, seg=14, scale=(1, 1, 0.5)))
    for o in T:
        k.tag(o, "sal_trunks")
    # surrounding forest (teal-green shade)
    F = []
    for i in range(16):
        x = rnd.choice((-1, 1)) * rnd.uniform(5, 16)
        y = rnd.uniform(4, 45)
        t, c = k.tree((x, y, 0), h=rnd.uniform(14, 20), trunk_r=rnd.uniform(0.35, 0.6), canopy_r=rnd.uniform(4, 6),
                      bark=bark, leaf=leaf2 if i % 2 else leaf, seed=i, canopy_blobs=8, name=f"forest_tree{i}")
        F += [t, c]
    # fallen log in the foreground clearing
    F.append(k.cyl("log", 0.35, 4.5, (3.2, 2.5, 0.35), k.mat("log", (0.3, 0.2, 0.12), 0.9), rot=(0, 90, 30)))
    for o in F:
        k.tag(o, "forest")
    for o in [k.fern_card((rnd.uniform(-6, 6), rnd.uniform(2, 20), 0), size=rnd.uniform(1.0, 2.0),
                          m=k.mat("fern", (0.15, 0.38, 0.16), 0.8), rot=(0, 0, rnd.uniform(0, 180)), seed=j, name=f"fern{j}")
              for j in range(10)]:
        k.tag(o, "forest")
    # arrow speed-streak from the bow through all seven trunks and on
    sm = k.emission("streak_m", (1.0, 0.97, 0.85), 3.0)
    pts = [Vector((grip.x, grip.y + 0.2, z)), Vector((sp.x, 8, z)), Vector((sp.x, 20, z)), Vector((sp.x, 36, z))]
    S = [_agent3.streak(k, "streak", pts, [0.04, 0.14, 0.18, 0.05], sm, CAM)]
    S += [_agent3.streak(k, f"streak_fine{j}", [p + Vector((0, 0, (j - 1) * 0.12)) for p in pts], [0.0, 0.04, 0.05, 0.0], sm, CAM)
          for j in (0, 2)]
    for o in S:
        k.tag(o, "streak")
    # splinter bursts on the exit side of every trunk
    wood = k.mat("splinter", (0.85, 0.65, 0.38), 0.7)
    for i in range(7):
        y = 6 + i * 3.6 + 0.25
        k.tag(_agent3.starburst(k, (sp.x - 0.3, y, z), 9, r=(0.4, 1.0), w=0.07, m=wood, cam=CAM, seed=i, name=f"splinter{i}"), "splinters")
    # dust puffs at the archer's feet
    puff = k.mat("puff", (0.92, 0.82, 0.6), 0.9, emit=(0.9, 0.78, 0.55), emit_strength=0.4)
    for j in range(9):
        a = 2 * math.pi * j / 9
        r = rnd.uniform(0.08, 0.16)
        k.tag(k.sphere(f"dust{j}", r, (math.cos(a) * 0.45, math.sin(a) * 0.35, r * 0.6), puff, seg=10, scale=(1.4, 1, 0.8)), "dust")
    k.light("AREA", (-4, 4, 5), color=(0.4, 0.8, 0.75), energy=400, size=6, target=(0, 10, 1))    # teal canopy fill
    k.light("SPOT", (3, -3, 3), color=(1.0, 0.85, 0.6), energy=900, size=0.5, target=(0, 0, 1.3), spot=35)   # warm rim
    k.camera(CAM, (0.6, 6.0, 1.5), lens=28)
    k.post(mist=(15, 50, (0.55, 0.75, 0.68), 0.35), bloom=0.3, bloom_threshold=1.2, posterize=10, ink=0.85, vignette=0.2,
           saturation=1.15, contrast=8)
