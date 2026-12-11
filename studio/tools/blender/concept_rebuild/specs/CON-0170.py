"""CON-0170 Night hearth by the ghats (LOOK): wide night shot of a lone seated Arjuna beside an open ground bonfire inside
a carved jaali-lattice stone enclosure; pilgrim crowd silhouettes and multi-storey ghat buildings recede behind under
cyan streetlamps; woodsmoke haze, amber-vs-teal live-action night grade."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Night Hearth by the Ghats"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone seated figure beside the fire", src="description", tags=["arjuna"], min=0.01),
    dict(item="Open ground bonfire with blazing amber core", src="description / palette", tags=["fire"], min=0.005),
    dict(item="Carved jaali-lattice stone enclosure", src="description", tags=["jaali"], min=0.05),
    dict(item="Pilgrim crowd silhouettes behind", src="description / vfx", tags=["crowd"], min=0.01),
    dict(item="Multi-storey ghat buildings and stone steps receding behind", src="description", tags=["ghat"], min=0.08),
    dict(item="Cool cyan-teal streetlamp practicals", src="lighting_plan", tags=["lamps"], min=0.0005),
    dict(item="Slightly low eye-level camera", src="camera_plan", cam=dict(z_max=1.6, lens_max=35)),
    dict(item="Warm fire key from below vs cyan-teal streetlamps and indigo shadows; smoke haze catching lamp beams", src="lighting_plan / vfx", visual=True),
    dict(item="Midnight indigo/charcoal shadows, amber-gold fire, terracotta stone glow, cyan-emerald accents", src="palette", visual=True),
]
VISUAL = {7: "partial: strong amber fire key from below on the seated figure and jaali vs cyan streetlamps and teal-lit ghat towers; smoke is only a speckle of warm haze motes over the fire (no true volumetric smoke catching the lamp beams), lamp beams faint",
          8: "pass: indigo/charcoal night, blazing amber-gold fire, terracotta-lit stone jaali, cyan practical accents"}
CAM = (-0.6, -6.5, 0.9)


def build(k):
    import _agent3
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.004, 0.006, 0.02), horizon=(0.06, 0.12, 0.2), ground=(0.01, 0.01, 0.02), strength=1.0)
    stone = k.mat_noise("ghat_stone", (0.12, 0.07, 0.04), (0.3, 0.18, 0.1), scale=3, rough=0.85, bump=0.5)
    k.tag(k.ground(200, c1=(0.08, 0.05, 0.035), c2=(0.18, 0.11, 0.07), scale=2, bump=0.5), "ground")
    # jaali enclosure: back screen with a doorway gap, two side screens, all on plinths
    J = [_agent3.lattice(k, (-4.0, 3.2), (-0.8, 3.2), 1.6, stone, base=0.35, name="jaali_bl"),
         _agent3.lattice(k, (0.8, 3.2), (4.0, 3.2), 1.6, stone, base=0.35, name="jaali_br"),
         _agent3.lattice(k, (-4.0, -2.5), (-4.0, 3.2), 1.6, stone, base=0.35, name="jaali_l"),
         _agent3.lattice(k, (4.0, -2.5), (4.0, 3.2), 1.6, stone, base=0.35, name="jaali_r")]
    for x in (-4.0, -0.8, 0.8, 4.0):
        J.append(k.box(f"jaali_post{x}", (0.3, 0.3, 2.4), (x, 3.2, 1.2), stone))
    for o in J:
        k.tag(o, "jaali")
    # bonfire: log stack, flame tongues, embers
    logm = k.mat("charred", (0.05, 0.03, 0.02), 0.9)
    F = []
    import math
    for i in range(6):
        a = math.radians(i * 60)
        F.append(k.cyl(f"log{i}", 0.07, 0.9, (0.9 + math.cos(a) * 0.25, 0.6 + math.sin(a) * 0.25, 0.15), logm, seg=8,
                       rot=(math.degrees(math.sin(a)) * 0.9, -math.degrees(math.cos(a)) * 0.9, 0)))
    flame = k.glow_falloff("flame", (1.0, 0.5, 0.12), 14, 1.6)
    core = k.emission("flame_core", (1.0, 0.8, 0.35), 30)
    F.append(k.cyl("flame_outer", 0.38, 1.1, (0.9, 0.6, 0.15), flame, seg=16, r2=0.02))
    F.append(k.cyl("flame_core", 0.2, 0.7, (0.9, 0.6, 0.15), core, seg=12, r2=0.02))
    for i, (dx, dy, h) in enumerate(((0.18, 0.05, 0.8), (-0.15, 0.1, 0.9), (0.05, -0.15, 0.7))):
        F.append(k.cyl(f"tongue{i}", 0.12, h, (0.9 + dx, 0.6 + dy, 0.3), flame, seg=10, r2=0.01))
    F.append(k.motes((0.9, 0.6, 1.9), (0.6, 0.6, 1.4), n=90, r=(0.008, 0.02), color=(1.0, 0.55, 0.15), strength=25,
                     seed=4, name="sparks"))
    for o in F:
        k.tag(o, "fire")
    k.light("POINT", (0.9, 0.6, 0.7), color=(1.0, 0.5, 0.15), energy=1400, size=0.4)
    k.light("POINT", (0.9, 0.3, 0.25), color=(1.0, 0.4, 0.1), energy=300, size=0.3)
    # lone seated figure beside the fire
    k.hero("arjuna", (-0.4, 0.8, 0), face=60, pose_name="kneel")
    _agent3.no_hero_subsurf()
    # ghat steps rising behind + multi-storey buildings
    G = []
    for i in range(8):
        G.append(k.box(f"ghat_step{i}", (60, 1.2, 0.45), (0, 9 + i * 1.2, 0.225 + i * 0.45), stone))
    bld = k.mat_noise("ghat_bld", (0.08, 0.06, 0.06), (0.2, 0.14, 0.1), scale=1, rough=0.9, bump=0.3)
    G.append(k.city_blocks((0, 30), (40, 8), n=60, h=(9, 22), m=bld, seed=3, name="ghat_buildings"))
    for i, x in enumerate((-16, -9, 6, 14)):
        G.append(k.spire((x, 24, 3.6), h=16, r=2.5, m=bld, name=f"ghat_shikhara{i}"))
    for o in G:
        k.tag(o, "ghat")
    win = k.emission("windows", (1.0, 0.55, 0.2), 6)
    W = [k.box(f"win{i}", (0.5, 0.05, 0.8), (x, 21.6, z), win) for i, (x, z) in
         enumerate(((-12, 8), (-7, 11), (-3, 9), (3, 12), (8, 9), (11, 13), (17, 10), (-18, 12)))]
    for o in W:
        k.tag(o, "ghat")
    # pilgrim crowd silhouettes on the steps
    sil = k.silhouette_mat("pilgrim_sil", (0.01, 0.012, 0.018))
    C = [_agent3.figures(k, -14, 14, 5.5, 8.5, 38, sil, seed=1, name="crowd_a"),
         _agent3.figures(k, -16, 16, 10, 13, 40, sil, seed=2, name="crowd_b")]
    C[1].location.z = 1.5
    for o in C:
        k.tag(o, "crowd")
    # cyan streetlamps with beams
    lampm = k.emission("lamp_cyan", (0.3, 1.0, 0.9), 40)
    pole = k.mat("iron", (0.02, 0.02, 0.02), 0.5, metal=0.8)
    for i, (x, y) in enumerate(((-7, 7), (6.5, 6), (-2, 12))):
        k.cyl(f"lamp_pole{i}", 0.06, 4.2, (x, y, 0), pole, seg=8)
        k.tag(k.sphere(f"lamp{i}", 0.18, (x, y, 4.3), lampm, seg=12), "lamps")
        k.light("SPOT", (x, y, 4.2), color=(0.25, 0.85, 0.9), energy=900, size=0.3, target=(x, y - 1, 0), spot=70)
        k.light_rays((x, y, 4.2), (x, y - 1.5, 0), n=4, length=4.5, spread=18, width=(0.4, 1.0), color=(0.3, 0.9, 0.9),
                     strength=0.06, seed=i, name=f"beam{i}")
    # rising woodsmoke: thin warm haze motes above the fire (the ribbon version read as a solid wedge)
    k.motes((0.9, 0.9, 2.8), (0.9, 0.6, 1.6), n=220, r=(0.03, 0.08), color=(0.45, 0.3, 0.22), strength=0.25, seed=9,
            name="smoke_haze")
    k.light("AREA", (3, 16, 6), color=(0.15, 0.4, 0.6), energy=600, size=10, target=(0, 2, 1))     # teal rim from behind
    k.light("AREA", (0, 4, 14), color=(0.2, 0.45, 0.6), energy=9000, size=30, target=(0, 20, 6))  # cyan wash on ghats
    k.camera(CAM, (0.2, 3.0, 1.4), lens=26)
    k.post(mist=(10, 40, (0.03, 0.08, 0.12), 0.5), bloom=0.9, bloom_threshold=0.8, vignette=0.35, saturation=1.15,
           contrast=12, grain=0.03)
