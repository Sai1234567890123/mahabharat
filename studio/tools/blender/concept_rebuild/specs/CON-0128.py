"""CON-0128 Indrakila forest shrine: wide symmetrical low-angle shot up mossy stone temple stairs, past two weathered
guardian statues and a stone gate, toward a tiered shrine on the ridge; steep cliffs and overhanging trees frame it,
heavy mist and pale god-rays through the canopy. Sage green, slate grey mist, weathered stone, pale overcast sky."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _agent2 as a2

TITLE = "Indrakila Shrine Stairs in Mist"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Mossy stone staircase climbing the frame centre", src="original_shot_description", tags=["stairs"], min=0.08, where="center"),
    dict(item="Stone temple gate on the stairs", src="original_shot_description", tags=["gate"], min=0.015),
    dict(item="Tiered pagoda shrine at the top", src="original_shot_description", tags=["pagoda"], min=0.01),
    dict(item="Guardian statues flanking the stairs", src="camera_plan", tags=["guardians"], min=0.02),
    dict(item="Overhanging foliage and steep rock cliffs framing the shot", src="camera_plan / atmosphere", tags=["foliage", "cliffs"], min=0.03),
    dict(item="Low-angle symmetrical framing looking up the stairs", src="camera_plan", cam=dict(z_max=2.0, pitch_min=3)),
    dict(item="Volumetric misty backlight and god-rays through canopy, soft bounce on wet moss", src="lighting_plan", visual=True),
    dict(item="Sage green, slate grey mist, weathered stone, pale overcast sky", src="palette", visual=True),
]
VISUAL = {
    6: 'partial: soft misty backlight and depth haze read well, but the fake god-rays are thin grainy strips rather than true volumetric shafts (no volume_box)',
    7: "pass: sage-green moss, slate-grey mist and weathered stone under a pale overcast sky; the research's pastel-viewport / greyscale promo split is not reproduced (concept text wins)",
}


def build(k):
    import bpy
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.62, 0.68, 0.7), horizon=(0.82, 0.85, 0.84), ground=(0.3, 0.33, 0.3), strength=1.0)
    k.sun(azimuth=180, elevation=38, color=(0.95, 0.97, 0.92), strength=2.2)
    moss = k.mat_noise("moss_stone", (0.2, 0.3, 0.16), (0.38, 0.4, 0.36), scale=3.0, rough=0.8, bump=0.4)
    stone = k.mat_noise("old_stone", (0.4, 0.41, 0.4), (0.27, 0.3, 0.26), scale=2.0, rough=0.85, bump=0.5)
    rock = k.mat_noise("cliff_rock", (0.28, 0.3, 0.29), (0.18, 0.22, 0.17), scale=1.2, rough=0.9, bump=0.6)
    leaf = k.mat_noise("leaf", (0.12, 0.2, 0.09), (0.22, 0.3, 0.15), scale=6, rough=0.8, bump=0.2)
    bark = k.mat("bark", (0.12, 0.1, 0.08), 0.9)
    roof = k.mat_noise("roof", (0.18, 0.22, 0.2), (0.3, 0.33, 0.3), scale=5, rough=0.7, bump=0.3)
    k.ground(size=300, c1=(0.16, 0.22, 0.12), c2=(0.26, 0.3, 0.22), scale=0.4, loc=(0, 0, -0.02))
    # staircase: 22 steps, 1 m deep, 0.5 m rise, cheek walls on both sides
    S = []
    for i in range(22):
        S.append(k.box(f"step{i}", (5.0, 1.0, 0.5), (0, 3 + i * 1.0, 0.25 + i * 0.5), moss if i % 3 else stone))
    for sx in (-1, 1):
        for i in range(0, 22, 2):
            S.append(k.box(f"cheek{sx}_{i}", (0.7, 2.0, 1.4), (sx * 2.85, 3.5 + i, 0.7 + i * 0.5), stone))
    S.append(k.box("landing", (12, 14, 11), (0, 31, 5.5), moss))
    k.tag(k.join(S, "stairs"), "stairs")
    # gate (torana) on the stairs: two square pillars, a lintel and a cornice
    G = []
    for sx in (-1, 1):
        G.append(k.box(f"gp{sx}", (0.8, 0.8, 6.5), (sx * 3.1, 14, 6.5 + 3.25), stone))
    G.append(k.box("lintel", (7.6, 1.0, 0.8), (0, 14, 13.2), stone))
    G.append(k.box("cornice", (8.6, 1.4, 0.4), (0, 14, 13.8), moss))
    G.append(k.cyl("finial", 0.5, 1.2, (0, 14, 14.0), stone, seg=8, r2=0.05))
    k.tag(k.join(G, "gate"), "gate")
    # tiered shrine on the ridge: stone cella with five shrinking hipped roofs
    P = [k.box("cella", (6, 6, 5), (0, 32, 11 + 2.5), stone)]
    z = 16
    for t in range(5):
        w = 9.0 - t * 1.5
        P.append(k.cyl(f"roof{t}", w * 0.72, 1.6, (0, 32, z), roof, seg=4, r2=w * 0.45, rot=(0, 0, 45)))
        P.append(k.box(f"drum{t}", (w * 0.55, w * 0.55, 0.9), (0, 32, z + 1.6 + 0.45), stone))
        z += 2.5
    P.append(k.cyl("spire", 0.8, 3.0, (0, 32, z), stone, seg=8, r2=0.05))
    k.tag(k.join(P, "pagoda"), "pagoda")
    # weathered guardian statues at the foot of the stairs
    gm = k.mat_noise("guard_stone", (0.36, 0.38, 0.34), (0.22, 0.28, 0.19), scale=2.5, rough=0.85, bump=0.6)
    for sx in (-1, 1):
        g = k.guardian_statue((sx * 4.3, 2.0, 0), h=4.6, m=gm, face=0, name=f"guard{sx}")
        k.tag(g, "guardians")
    # steep cliffs on both sides
    for sx in (-1, 1):
        c = a2.cliff_wall((sx * 17, 22, 18), size=(14, 50, 40), m=rock, seed=3 + sx, name=f"cliff{sx}", strength=3.0)
        k.tag(c, "cliffs")
    # overhanging trees from the cliff tops and foreground ferns
    for sx, y, h in ((-1, 6, 13), (1, 8, 14), (-1, 20, 12), (1, 24, 11)):
        t = k.tree((sx * 9.5, y, 0), h=h, trunk_r=0.6, canopy_r=6, bark=bark, leaf=leaf, seed=int(y), roots=12 if y < 10 else 0)
        k.tag(t[0] if isinstance(t, tuple) else t, "foliage")
    for i, (x, y) in enumerate(((-3.6, -0.5), (3.4, -0.3), (-5.5, 1.0), (5.6, 1.2))):
        f = k.fern_card((x, y, 0), size=2.4, m=leaf, rot=(0, 0, 20 * (i % 2 * 2 - 1)), seed=i)
        k.tag(f, "foliage")
    # pale god-rays slanting down through the canopy toward the stairs
    for r in k.light_rays((16, 34, 34), (-6, 10, 0), n=6, length=50, spread=5, width=(0.3, 1.2),
                          color=(0.88, 0.95, 0.88), strength=0.22, seed=4):
        k.tag(r, "rays")
    k.light("AREA", (0, -6, 4), color=(0.8, 0.88, 0.82), energy=500, size=8, target=(0, 6, 2))
    k.camera((0, -5.5, 1.3), (0, 18, 10.5), lens=24)
    k.post(mist=(10, 60, (0.74, 0.79, 0.77), 0.45), bloom=0.15, vignette=0.25, saturation=0.85, contrast=10)
