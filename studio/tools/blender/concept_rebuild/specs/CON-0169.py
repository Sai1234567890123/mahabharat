"""CON-0169 Look: high-angle wide over a jade lily-pad lagoon; a wooden rowboat glides past a sunken mossy guardian
statue and a ruined stone arch, tree trunks in morning mist behind, dappled gold sun from upper right."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Rowboat Past the Sunken Guardian, Lily Lagoon"
TARGET_CELL = (3, 1)
CHECKLIST = [
    dict(item="Wooden rowboat gliding on the lagoon", src="description", tags=["boat"], min=0.01),
    dict(item="Sunken moss-covered stone guardian statue", src="description", tags=["statue"], min=0.02),
    dict(item="Ruined stone arch over the lagoon", src="description", tags=["arch"], min=0.01),
    dict(item="Jade lagoon water with floating lily pads", src="description / palette", tags=["water", "lily"], min=0.05),
    dict(item="Foreground foliage framing and background tree trunks", src="style / vfx", tags=["foliage", "trunks"], min=0.03),
    dict(item="Elevated ~45-degree crane angle looking down across the water", src="camera", cam=dict(pitch_max=-25)),
    dict(item="Dappled golden morning sun from upper right with volumetric mist and god rays", src="lighting", visual=True),
    dict(item="Jade/emerald water, chartreuse foliage, weathered stone, umber boat wood, pink-white lotus accents", src="palette", visual=True),
]
VISUAL = {6: "partial: warm sun from upper right with visible mist and motes, but no canopy dappling and the far lagoon goes to a flat grey-green haze; reel cell is darker and moodier",
          7: "partial: jade water, chartreuse lily pads, mossy statue, umber boat and pink lotus dots all present; foliage reads as blobby mounds, boat as a simple hull"}


def build(k):
    import bpy
    from mathutils import Vector
    rnd = random.Random(9)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.45, 0.55, 0.45), horizon=(0.75, 0.8, 0.6), ground=(0.2, 0.3, 0.15), strength=0.6)
    k.sun(215, 35, color=(1.0, 0.85, 0.55), strength=3.5)
    # lagoon: dark jade bed + glossy translucent-looking water sheet
    bed = k.mat_noise("bed", (0.01, 0.08, 0.05), (0.05, 0.25, 0.15), scale=1.5, rough=0.8)
    k.plane("bed", 120, 120, (0, 20, -0.6), bed)
    wm = k.mat_noise("water", (0.005, 0.06, 0.04), (0.04, 0.26, 0.17), scale=0.5, rough=0.05, bump=0.1)
    k.tag(k.plane("water", 120, 120, (0, 20, 0), wm), "water")
    # lily pads + algae flecks + lotus
    lm = k.mat_noise("lily", (0.15, 0.3, 0.03), (0.5, 0.6, 0.1), scale=6, rough=0.5)
    L = []
    for i in range(1100):
        x, y = rnd.uniform(-16, 16), rnd.uniform(-8, 30)
        L.append(k.disc(f"lp{i}", rnd.uniform(0.12, 0.35), (x, y, 0.02), lm, seg=10))
    k.tag(k.join(L, "lily"), "lily")
    pk = k.mat("lotus", (1.0, 0.75, 0.8), 0.5)
    for i in range(14):
        k.tag(k.sphere(f"lotus{i}", 0.13, (rnd.uniform(-10, 10), rnd.uniform(-2, 20), 0.08), pk, seg=8, scale=(1, 1, 0.6)), "lily")
    # rowboat: tapered hull (scaled sphere sunk to the waterline), dark inner, thwarts and a fishing net heap
    wood = k.mat_noise("boatwood", (0.2, 0.1, 0.05), (0.5, 0.33, 0.18), scale=8, rough=0.6, bump=0.6)
    inner = k.mat_noise("inner", (0.12, 0.06, 0.03), (0.35, 0.2, 0.1), scale=8, rough=0.7)
    B = [k.sphere("hull", 1.0, (0, 0, 0.0), wood, seg=24, scale=(1.0, 3.0, 0.5)),
         k.sphere("hull_in", 0.95, (0, 0, 0.12), inner, seg=24, scale=(0.78, 2.8, 0.45))]
    for j in range(3):
        B.append(k.box(f"thwart{j}", (1.6, 0.22, 0.08), (0, -1.4 + j * 1.4, 0.4), wood))
    B.append(k.sphere("cargo", 0.5, (0.1, 0.5, 0.35), k.mat("cargo", (0.6, 0.5, 0.35), 0.9), seg=10, scale=(1, 1.4, 0.6)))
    boat = k.join(B, "boat")
    boat.location = (-0.5, 3.0, 0.05)
    boat.scale = (1.4, 1.4, 1.4)
    boat.rotation_euler = (0, 0, math.radians(-55))
    k.tag(boat, "boat")
    k.light("POINT", (-1.2, 2.2, 1.2), color=(1.0, 0.6, 0.3), energy=15, size=0.3)
    # sunken guardian statue (mossy), leaning, half under water, and the ruined arch behind
    moss = k.mat_noise("moss_stone", (0.18, 0.22, 0.12), (0.45, 0.55, 0.25), scale=3, rough=0.9, bump=1.0)
    st = k.guardian_statue((1.0, 13.0, -5.0), h=16, m=moss, face=200, name="statue")
    st.rotation_euler = (math.radians(-15), math.radians(18), math.radians(200))
    k.tag(st, "statue")
    stone = k.mat_noise("arch_stone", (0.3, 0.3, 0.27), (0.55, 0.55, 0.48), scale=4, rough=0.9, bump=1.0)
    A = [k.cyl("acol0", 0.8, 10, (4.0, 17, -1.0), stone, seg=12), k.cyl("acol1", 0.8, 10, (10.0, 17, -1.0), stone, seg=12),
         k.arch((4.0, 17, 9), (10.0, 17, 9), 2.8, 1.2, stone, name="arch_top", pointed=1.0)]
    for o in A:
        k.tag(o, "arch")
    # misty background trunks
    bark = k.mat_noise("bark", (0.12, 0.11, 0.08), (0.35, 0.32, 0.25), scale=3, rough=0.9, bump=1.0)
    for i in range(9):
        k.tag(k.cyl(f"trunk{i}", rnd.uniform(1.0, 2.0), 40, (rnd.uniform(-16, 16), rnd.uniform(19, 27), -2), bark, seg=12), "trunks")
    # foliage framing: chartreuse bush mounds on banks + grass + ferns at the near edge and the right bank
    fol = k.mat_noise("foliage", (0.03, 0.07, 0.01), (0.4, 0.5, 0.06), scale=5, rough=0.7, bump=0.8)
    F = []
    for i in range(60):
        side = rnd.choice([-1, 1])
        x = side * rnd.uniform(9, 18)
        y = rnd.uniform(-8, 28)
        F.append(k.sphere(f"bush{i}", rnd.uniform(0.8, 1.6), (x, y, rnd.uniform(-0.6, 0.4)), fol, seg=12, scale=(1, 1, 0.7)))
    for i in range(30):
        F.append(k.sphere(f"nb{i}", rnd.uniform(1.0, 2.2), (rnd.uniform(-14, 6), rnd.uniform(-9, -5), rnd.uniform(-0.5, 0.8)), fol, seg=12))
    dark = k.mat_noise("darkfol", (0.01, 0.03, 0.01), (0.12, 0.2, 0.04), scale=5, rough=0.8, bump=0.8)
    for i in range(14):
        F.append(k.sphere(f"fg{i}", rnd.uniform(1.0, 1.8), (rnd.choice([-1, 1]) * rnd.uniform(6, 13), rnd.uniform(-4, 1), rnd.uniform(0, 1.0)), dark, seg=12))
    for o in F:
        k.displace(o, 0.4, 0.6, 1)
    k.tag(k.join(F, "bushes"), "foliage")
    gm = k.mat("grass", (0.35, 0.5, 0.06), 0.7)
    k.tag(k.grass((13, 8), (4, 16), n=4000, h=(0.5, 1.5), m=gm, seed=2), "foliage")
    k.tag(k.grass((-12, 8), (3, 16), n=3000, h=(0.5, 1.5), m=gm, seed=3), "foliage")
    fm = k.mat("fern", (0.08, 0.2, 0.04), 0.7)
    for i in range(6):
        k.tag(k.fern_card((rnd.uniform(-10, 8), rnd.uniform(-7, -5), 0), 2.5, fm, rot=(60, 0, rnd.uniform(-30, 30)), seed=i), "foliage")
    # mist + god rays from upper right
    k.volume_box((60, 40, 14), (0, 30, 6), density=0.006, color=(0.85, 0.9, 0.75))
    k.motes((0, 8, 2), (10, 10, 3), n=200, r=(0.02, 0.05), color=(1.0, 0.9, 0.6), strength=4, seed=4)
    k.camera((-3.0, -15.0, 15.0), (1.5, 12.0, 1.0), lens=26)
    k.post(mist=(25, 60, (0.7, 0.78, 0.6), 0.35), bloom=0.6, vignette=0.35, contrast=8, saturation=1.1)
