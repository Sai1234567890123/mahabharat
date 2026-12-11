"""CON-0094 S1E01 "The Scribe": wide establishing shot of an overgrown hermitage ruin valley, misty slate-blue peaks,
mossy towers, a warm amber lamp glowing on resting swords in the foreground. REF-0201."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "The Scribe: Overgrown Ruin Valley Establishing"
TARGET_CELL = (2, 3)
CHECKLIST = [
    dict(item="Ancient carved ruin towers / domes on the rock, overgrown", src="description / style", tags=["ruins"], min=0.04),
    dict(item="Mossy rock massif and forest reclaiming the ruins", src="assets (ancient_forest_biome)", tags=["forest"], min=0.08),
    dict(item="Misty slate-blue peaks across the valley", src="style palette / vfx", tags=["peaks"], min=0.02),
    dict(item="Resting swords with the warm amber lamp focal point", src="lighting", tags=["swords"], min=0.0015, where="bottom"),
    dict(item="Low-to-eye-level wide establishing lens", src="camera", cam=dict(lens_max=35, z_max=2.5)),
    dict(item="Cool misty daylight fill + single warm amber focal highlight", src="lighting", visual=True),
    dict(item="Moss green / sandstone ochre / slate-blue mist palette, photoreal UE5 look", src="palette / style", visual=True),
]
VISUAL = {5: "partial: cool hazy daylight with the amber lamp as the single warm point on the resting swords, but the lamp is small and the "
             "sunlit rock reads flat/matte rather than golden-bounced",
          6: "partial: moss/ochre/slate-blue palette is right, but the massif reads as smooth clay-like stone columns and the ridges as "
             "rounded blobs, far from the reel's photoreal carved detail (vs_target_cell 39, above old 25)"}


def build(k):
    rnd = random.Random(94)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.3, 0.7), horizon=(0.7, 0.8, 0.9), ground=(0.1, 0.1, 0.09), strength=1.5)
    k.sun(azimuth=320, elevation=30, color=(1.0, 0.8, 0.55), strength=4.0)

    moss = k.mat_noise("moss", (0.03, 0.06, 0.02), (0.09, 0.13, 0.05), scale=3, rough=0.9, bump=0.6)
    rock = k.mat_noise("ruin_stone", (0.18, 0.12, 0.07), (0.42, 0.3, 0.18), scale=2.5, rough=0.85, bump=0.8)
    dark = k.mat_noise("wet_stone", (0.02, 0.02, 0.02), (0.07, 0.065, 0.06), scale=4, rough=0.5, bump=0.7)
    leaf = k.mat_noise("leaf", (0.02, 0.06, 0.02), (0.07, 0.14, 0.04), scale=4, rough=0.8, bump=0.3)
    bark = k.mat("bark", (0.06, 0.04, 0.03), rough=0.9)
    far = k.mat("far_peaks", (0.32, 0.4, 0.5), rough=0.9)

    g = k.ground(size=3000, c1=(0.08, 0.1, 0.03), c2=(0.25, 0.18, 0.09), scale=0.4, bump=0.6)
    k.tag(g, "forest")

    # right-hand rock massif carrying the ruin (dominates the right half like the reel's valley shot)
    P = []
    for i in range(16):
        P.append(k.cyl(f"mass{i}", rnd.uniform(4, 8), rnd.uniform(16, 42), (rnd.uniform(10, 42), rnd.uniform(18, 75), -2), rock,
                       seg=7, r2=rnd.uniform(2.5, 5), smooth=False))
    mass = k.join(P, "massif")
    k.displace(mass, 3.0, 3.0, seed=3)
    k.displace(mass, 0.6, 0.6, seed=8)
    k.tag(mass, "forest")
    # ruins: towers, domes, pillars on and in front of the massif
    R = []
    for j, (x, y, z, h, r) in enumerate([(14, 40, 18, 16, 2.2), (26, 55, 30, 20, 3.0), (6, 70, 10, 22, 2.0), (34, 38, 22, 12, 2.6)]):
        R.append(k.cyl(f"tower{j}", r, h, (x, y, z), rock, seg=12, r2=r * 0.85))
        R.append(k.sphere(f"dome{j}", r * 1.05, (x, y, z + h), rock, seg=16, scale=(1, 1, 0.8)))
    sp = k.spire((0, 0, 0), h=18, r=3.5, m=rock, tiers=7, name="ruin_spire")
    sp.location = (20, 30, 12)
    R.append(sp)
    for j in range(6):
        R.append(k.pillar((8 + j * 2.6, 22, 0), h=rnd.uniform(3, 6.5), r=0.45, m=rock, name=f"ruin_pillar{j}"))
    R.append(k.box("ruin_lintel", (9, 1.2, 0.8), (14.5, 22, 6.6), rock))
    ruins = k.join(R, "ruins")
    k.tag(ruins, "ruins")

    # forest: trees on the massif, a big framing tree at the left edge
    for j in range(10):
        x, y = rnd.uniform(8, 42), rnd.uniform(30, 80)
        t, c = k.tree((x, y, rnd.uniform(5, 25)), h=rnd.uniform(8, 14), trunk_r=0.5, canopy_r=rnd.uniform(3, 6), bark=bark,
                      leaf=leaf, seed=j, name=f"tr{j}")
        k.tag(t, "forest"); k.tag(c, "forest")
    t, c = k.tree((-9, 10, 0), h=12, trunk_r=1.0, canopy_r=7, bark=bark, leaf=leaf, seed=31, roots=0, name="frame_tree")
    k.tag(t, "forest"); k.tag(c, "forest")
    fg = k.join([k.sphere(f"fgrock{i}", rnd.uniform(0.8, 2.2), (rnd.uniform(-6, 9), rnd.uniform(-2, 4), -0.4), moss, seg=12,
                          scale=(1.5, 1, 0.6)) for i in range(9)], "fg_rocks")
    k.displace(fg, 0.3, 1.0, seed=5)
    k.tag(fg, "forest")
    k.grass((0, 8), (20, 14), n=4000, h=(0.1, 0.3), m=k.mat("grass_m", (0.12, 0.16, 0.05), rough=0.8), seed=2)

    # valley: misty layered ridges and slate-blue peaks on the left
    for j, (yy, hh) in enumerate([(220, 45), (380, 90)]):
        rd = k.mountains((-120, yy, 0), 500, hh, depth=30, m=(leaf if j == 0 else k.mat("ridge2", (0.12, 0.18, 0.2), rough=0.9)), seed=20 + j, peaks=24)
        k.displace(rd, hh * 0.1, hh * 0.2, seed=j)
        k.tag(rd, "peaks")
    pk = k.mountains((-80, 600, 0), 1200, 330, depth=80, m=far, seed=7, peaks=9)
    k.tag(pk, "peaks")
    cl = k.mat("cloud", (0.95, 0.95, 0.97), rough=1.0, emit=(0.9, 0.92, 0.95), emit_strength=0.8)
    for j in range(8):
        c = k.sphere(f"cloud{j}", rnd.uniform(40, 90), (rnd.uniform(-500, 200), rnd.uniform(700, 900), rnd.uniform(380, 520)), cl,
                     seg=12, scale=(2.2, 1, 0.5))
        k.displace(c, 10, 30, seed=j)

    # focal: two swords resting against a mossy stone, warm amber lamp between them
    blade = k.mat("blade", (0.6, 0.55, 0.5), rough=0.25, metal=1.0)
    st = k.box("rest_stone", (1.0, 0.6, 0.7), (1.2, 1.6, 0.35), dark)
    S = [k.sword((0.9, 1.25, 0.05), length=1.4, m=blade, rot=(-20, 15, 0), name="sw1"),
         k.sword((1.5, 1.3, 0.05), length=1.4, m=blade, rot=(-18, -12, 0), name="sw2")]
    for s in S:
        k.tag(s, "swords")
    lamp = k.sphere("lamp", 0.09, (1.2, 1.15, 0.78), k.emission("lamp_m", (1.0, 0.6, 0.2), 60), seg=12)
    k.tag(lamp, "swords")
    k.light("POINT", (1.2, 1.05, 0.85), (1.0, 0.55, 0.18), 120, 0.1)

    k.motes((2, 6, 2), (8, 8, 2.5), n=150, r=(0.01, 0.025), color=(1, 0.9, 0.7), strength=3, seed=4, name="pollen")
    k.camera((-0.5, -5.5, 1.5), (6, 40, 9), lens=24, dof_target=(1.2, 1.4, 0.5), fstop=8)
    k.post(mist=(60, 500, (0.62, 0.7, 0.8), 0.5), bloom=0.4, vignette=0.3, contrast=6, saturation=1.05)
