"""CON-0169 Dwaitavana lotus lagoon (LOOK): high-angle wide establishing shot of a wooden rowboat with Krishna gliding
past a sunken moss-covered guardian statue and a ruined stone arch over a lily-pad lagoon; dappled golden morning
light from upper right through the canopy, emerald/jade water, morning mist among tree trunks (3D lookdev)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Dwaitavana Lotus Lagoon: Rowboat Past the Sunken Guardian"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Wooden rowboat gliding on the lagoon", src="description", tags=["boat"], min=0.01),
    dict(item="Krishna (hero focus) seated in the boat", src="hero_focus", tags=["krishna"], min=0.001),
    dict(item="Sunken moss-covered stone guardian statue", src="description", tags=["statue"], min=0.02),
    dict(item="Ruined stone arch over the water", src="description", tags=["arch"], min=0.02),
    dict(item="Jade/emerald lagoon water filling the frame", src="lighting_plan / palette", tags=["water"], min=0.2),
    dict(item="Floating lily pads with pink-white lotus accents", src="vfx_requirements / palette", tags=["lilies"], min=0.01),
    dict(item="Background tree trunks and overhanging canopy / foreground foliage", src="vfx / shot_scale", tags=["trees"], min=0.05),
    dict(item="Elevated ~45-degree crane perspective looking down across the water", src="camera_plan", cam=dict(z_min=8, pitch_max=-25)),
    dict(item="Dappled golden morning light from upper right with god rays and drifting mist", src="lighting / vfx", visual=True),
    dict(item="Emerald moss, chartreuse algae, weathered stone, warm oak boat, misty gold palette", src="palette", visual=True),
]
VISUAL = {8: "partial: warm light from upper right and green haze among hanging roots, but the fake god-ray shafts read as pale smoky sticks rather than dappled beams; no true leaf dapple",
          9: "pass: deep jade water, chartreuse/emerald pads, mossy grey-green stone arch and guardian, warm orange oak boat, a few pink-white lotus"}
CAM = (-3.0, -1.5, 13.5)


def build(k):
    import _agent3
    rnd = random.Random(7)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.35, 0.5, 0.35), horizon=(0.85, 0.85, 0.55), ground=(0.2, 0.3, 0.15), strength=1.0)
    k.sun(azimuth=-130, elevation=48, color=(1.0, 0.85, 0.55), strength=4.5, angle=3)   # from upper right, behind-right
    water = k.mat_noise("lagoon", (0.005, 0.06, 0.05), (0.02, 0.15, 0.1), scale=0.35, rough=0.03, bump=0.08, detail=4)
    k.tag(k.plane("lagoon", 160, 160, (0, 20, 0), water), "water")
    # lily pads + lotus flowers
    pad = k.mat_noise("lilypad", (0.12, 0.3, 0.05), (0.3, 0.5, 0.1), scale=6, rough=0.5, bump=0.1)
    lotus = k.mat("lotus", (1.0, 0.7, 0.78), 0.5)
    L = []
    algae = k.mat_noise("algae", (0.35, 0.5, 0.06), (0.6, 0.72, 0.12), scale=6, rough=0.6, bump=0.1)
    clumps = ((-11, 9), (12, 17), (-4, 29), (-14, 20))
    for i in range(220):
        cx, cy = clumps[i % 4] if i % 2 else (rnd.uniform(-18, 18), rnd.uniform(-2, 40))
        x, y = (cx + rnd.gauss(0, 2.2), cy + rnd.gauss(0, 1.6)) if i % 2 else (cx, cy)
        if abs(x - 0.5) < 2.6 and abs(y - 12) < 3.5:
            continue
        L.append(k.disc(f"pad{i}", rnd.uniform(0.3, 0.7), (x, y, 0.03 + 0.0007 * i), algae if i % 2 else pad, seg=16))
        if i % 9 == 0:
            L.append(k.sphere(f"lotus{i}", 0.22, (x + 0.1, y, 0.18), lotus, seg=10, scale=(1, 1, 0.8)))
    for o in L:
        k.tag(o, "lilies")
    # boat with Krishna
    wood = k.mat_noise("boat_oak", (0.2, 0.08, 0.03), (0.42, 0.2, 0.08), scale=6, rough=0.6, bump=0.25)
    k.tag(_agent3.boat(k, (0.5, 12, -0.05), length=5.0, beam=1.5, face=25, wood=wood), "boat")
    k.hero("krishna", (0.5, 12, 0.1), face=-150, pose_name="kneel")
    _agent3.no_hero_subsurf()
    # sunken mossy guardian statue, tilted, half under water
    moss = k.mat_noise("mossy_stone", (0.12, 0.2, 0.06), (0.42, 0.42, 0.3), scale=2.5, rough=0.9, bump=0.7)
    g = k.guardian_statue((8.5, 20, -5.5), h=14, m=moss, face=-20)
    g.rotation_euler = (math.radians(-8), math.radians(10), math.radians(-20))
    k.tag(g, "statue")
    # ruined stone arch on two broken pillars, standing in the water behind the boat
    stone = k.mat_noise("weathered_stone", (0.3, 0.3, 0.22), (0.5, 0.48, 0.36), scale=2, rough=0.9, bump=0.6)
    A = [k.pillar((-6.5, 23, -0.5), h=5.5, r=0.7, m=moss, name="arch_pl"),
         k.pillar((1.5, 23, -0.5), h=5.5, r=0.7, m=moss, name="arch_pr"),
         k.arch((-6.5, 23, 4.9), (1.5, 23, 4.9), 3.2, 0.9, m=stone, name="arch_span"),
         k.box("arch_rubble", (2.2, 1.6, 1.0), (3.6, 21.5, 0.1), stone)]
    for o in A:
        k.tag(o, "arch")
    # mossy tree trunks behind, overhanging canopy, foreground foliage
    bark = k.mat_noise("moss_bark", (0.1, 0.09, 0.05), (0.25, 0.28, 0.12), scale=3, rough=0.9, bump=0.5)
    leaf = k.mat_noise("canopy", (0.08, 0.2, 0.04), (0.35, 0.5, 0.1), scale=2, rough=0.8, bump=0.4)
    T = []
    for i, (x, y, h) in enumerate(((-16, 38, 22), (-10, 33, 18), (12, 31, 18), (-6, 46, 26), (6, 44, 24), (16, 36, 22), (24, 22, 20), (-22, 22, 20),
                                    (14, 52, 26), (-14, 54, 26))):
        T.extend(k.tree((x, y, 0), h=h, trunk_r=1.2, canopy_r=8, bark=bark, leaf=leaf, seed=i, roots=12, name=f"tree{i}"))
    fern = k.mat("fern", (0.08, 0.22, 0.04), 0.7)
    for i, (x, y, r) in enumerate(((-9, -1, 20), (-6.5, -2, -10), (8, 0, -20), (11, 2, 15))):
        T.append(k.fern_card((x, y, -0.2), size=3.2, m=fern, rot=(70, 0, r), seed=i, name=f"fern{i}"))
    for o in T:
        k.tag(o, "trees")
    # dappled god rays from upper right, mist and drifting petals
    k.light_rays((26, 40, 34), (0, 14, 0), n=9, length=50, spread=12, width=(0.4, 1.4), color=(1.0, 0.85, 0.5),
                 strength=0.25, seed=3)
    k.motes((0, 16, 0.08), (14, 14, 0.04), n=35, r=(0.03, 0.05), color=(1.0, 0.75, 0.8), strength=1.5, seed=2, name="petals")
    k.light("AREA", (6, 8, 12), color=(1.0, 0.85, 0.6), energy=900, size=6, target=(0.5, 12, 0.5))   # dapple on boat
    k.camera(CAM, (1.5, 22.0, 1.0), lens=26)
    k.post(mist=(22, 50, (0.7, 0.72, 0.5), 0.4), bloom=0.5, bloom_threshold=0.9, vignette=0.25, saturation=1.1,
           contrast=6)
