"""REF-0049 Moon-vs-lantern night at a forest ashram pavilion (reel 9:16): eye-level along a misty stone path lined
with warm paper lanterns on timber posts, to a modular wooden pavilion with a ribbed dome and hanging navy crest
banners; a robed figure (Krishna rig) kneels inside; a cool blue moon glows through bare branches. Original ashram
staging, no reel assets or faces."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Lantern Path to the Moonlit Ashram Pavilion"
TARGET_CELL = (5, 2)
CHECKLIST = [
    dict(item="Modular wooden pavilion with ribbed dome", src="start beats / blender_tasks", tags=["pavilion"], min=0.05),
    dict(item="Warm hanging lanterns along the path", src="middle beats / lighting", tags=["lanterns"], min=0.004),
    dict(item="Navy crest banners hanging from the pavilion", src="middle beats / blender_tasks", tags=["banners"], min=0.005),
    dict(item="Kneeling robed figure on the lantern path", src="middle beats (063)", tags=["krishna"], min=0.004),
    dict(item="Misty moonlit forest framing", src="atmosphere / end beats", tags=["forest"], min=0.1),
    dict(item="Moon through the branches", src="end beats / vfx", tags=["moon"], min=0.002),
    dict(item="Eye-level pathway shot", src="camera_angle", cam=dict(z_min=1.0, z_max=2.2)),
    dict(item="Cool blue moonlight vs warm amber lanterns, night fog", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: cool blue moon haze vs warm amber lanterns reads well; fog is a mist grade only, path is over-lit, trees are blob canopies with stick branches. Reel frames are rotated 90 deg on the sheet, so vs_target_cell is rough"}


def build(k):
    import math
    import random
    import _s1 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.01, 0.02, 0.05), horizon=(0.04, 0.08, 0.14), ground=(0.01, 0.015, 0.02), strength=1.0)
    k.ground(c1=(0.03, 0.04, 0.035), c2=(0.06, 0.07, 0.05), scale=0.8)
    k.sun(azimuth=200, elevation=25, color=(0.5, 0.65, 1.0), strength=0.35)
    stone = k.mat_noise("path_stone", (0.12, 0.12, 0.13), (0.2, 0.2, 0.21), scale=3, rough=0.7)
    path = k.box("path", (2.2, 30, 0.06), (0, 10, 0.03), stone)
    k.tag(path, "ground")
    timber = k.mat_noise("timber", (0.12, 0.06, 0.03), (0.22, 0.12, 0.06), scale=8, rough=0.6)
    navy = k.mat("navy_banner", (0.02, 0.03, 0.12), rough=0.8)
    # pavilion at the end of the path: 8 posts, ring beam, ribbed dome
    cx, cy, R = 0, 16, 3.2
    P = []
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 8
        P.append(k.cyl(f"pav_post{i}", 0.15, 3.2, (cx + math.cos(a) * R, cy + math.sin(a) * R, 0), timber, seg=10))
    P.append(k.torus("pav_beam", R, 0.18, (cx, cy, 3.25), timber, seg=48, minor=6))
    P.append(k.cyl("pav_floor", R + 0.4, 0.35, (cx, cy, 0), stone, seg=32))
    for i in range(12):                              # dome ribs
        a = 2 * math.pi * i / 12
        pts = [Vector((cx + math.cos(a) * R * math.cos(t), cy + math.sin(a) * R * math.cos(t), 3.3 + R * 0.9 * math.sin(t)))
               for t in [j / 10 * math.pi / 2 for j in range(11)]]
        P.append(k.ribbon(f"pav_rib{i}", pts, [0.16] * 11, timber, up=(math.cos(a), math.sin(a), 0)))
    P.append(k.sphere("pav_finial", 0.25, (cx, cy, 3.3 + R * 0.9 + 0.1), timber, seg=12))
    S.tag_all(P, "pavilion")
    B = []
    for i in (-1, 1):
        B.append(k.box(f"banner{i}", (1.0, 0.03, 2.2), (cx + i * 1.4, cy - R * 0.95, 2.1), navy))
    S.tag_all(B, "banners")
    # lanterns on posts along the path
    paper = k.emission("lantern_paper", (1.0, 0.42, 0.1), 5)
    L = []
    for j, y in enumerate((1, 4.5, 8, 11.5)):
        for s in (-1, 1):
            x = s * 1.6
            L.append(k.cyl(f"lpost{j}{s}", 0.06, 2.4, (x, y, 0), timber, seg=6))
            lam = k.sphere(f"lantern{j}{s}", 0.13, (x - s * 0.35, y, 2.05), paper, seg=12, scale=(1, 1, 1.35))
            k.tag(lam, "lanterns")
            k.light("POINT", (x - s * 0.35, y - 0.3, 1.95), color=(1.0, 0.55, 0.2), energy=25, size=0.2)
    S.tag_all(L, "pavilion")
    for s in (-1, 1):
        lam = k.sphere(f"lantern_pav{s}", 0.22, (cx + s * 2.2, cy - R * 0.7, 2.6), paper, seg=12, scale=(1, 1, 1.35))
        k.tag(lam, "lanterns")
    k.light("POINT", (cx, cy - 1, 2.6), color=(1.0, 0.55, 0.2), energy=120, size=0.3)
    # robed seated figure in the pavilion
    h = k.hero("krishna", (0.15, 6.0, 0.06), face=-10, pose_name="kneel")
    k.light("POINT", (0.9, 5.2, 1.6), color=(1.0, 0.55, 0.2), energy=40, size=0.2)
    # forest: dark tall trunks + canopy blobs either side, bare branch lines across the moon
    rnd = random.Random(7)
    bark = k.mat("bark_dark", (0.015, 0.018, 0.02), rough=0.9)
    leaf = k.mat_noise("leaf_dark", (0.01, 0.025, 0.02), (0.02, 0.05, 0.035), scale=5, rough=0.9)
    F = []
    for i in range(16):
        s = -1 if i % 2 else 1
        x = s * rnd.uniform(3.5, 9)
        y = rnd.uniform(-2, 30)
        F += k.tree((x, y, 0), h=rnd.uniform(10, 16), trunk_r=rnd.uniform(0.2, 0.4), canopy_r=rnd.uniform(2.5, 4), bark=bark,
                    leaf=leaf, seed=i, name=f"tree{i}", canopy_blobs=6)
    for i in range(10):
        p0 = Vector((rnd.uniform(-6, 6), 40, rnd.uniform(11, 16)))
        F.append(k.ribbon(f"branch{i}", [p0, p0 + Vector((rnd.uniform(-5, 5), 0, rnd.uniform(-2, 3)))], [0.12, 0.03], bark,
                          up=(0, 1, 0)))
    S.tag_all(F, "forest")
    moon = k.sphere("moon", 2.2, (1.5, 60, 15), k.emission("moon_m", (0.75, 0.85, 1.0), 12), seg=32)
    k.tag(moon, "moon")
    mg = k.sphere("moon_glow", 6, (1.5, 61, 15), k.glow_falloff("moon_glow_m", (0.4, 0.55, 1.0), 1.2, 2.0), seg=32)
    mg.visible_shadow = False
    k.camera((0.3, -4.5, 1.6), (0, 16, 3.6), lens=28)
    k.post(mist=(4, 40, (0.08, 0.14, 0.24), 0.5), bloom=0.7, bloom_threshold=0.8, vignette=0.35, contrast=6)
