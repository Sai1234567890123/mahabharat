"""CON-0054 Shattering Pillar Whip-Pan: fast Dutch-tilted upward camera whip racing past cracking marble/sandstone
pillars spraying splintered stone chips. Photoreal AI Epic Cinema."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Shattering Pillar Whip-Pan"
CHECKLIST = [
    dict(item="Cracking monumental stone pillars tilting at impact", src="description / assets", tags=["pillars"], min=0.22),
    dict(item="Spraying splintered stone chips & jagged rock shards", src="description / assets", tags=["shards"], min=0.02),
    dict(item="Warrior streaking past the shattering colonnade", src="animation", tags=["warrior"], min=0.02),
    dict(item="Stone dust clouds around the fracture zone", src="vfx", tags=["dust"], min=0.03),
    dict(item="Fast Dutch-tilted upward whip-pan camera", src="camera", cam=dict(lens_max=28, pitch_min=24)),
    dict(item="Cool overcast diffused daylight with crisp micro-specular highlights", src="lighting", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: soft overcast grey-teal daylight with deep shadow pockets on weathered, streaked stone and a towering colonnade converging overhead; the warrior and a small cyan arc at his grip read, but the volumetric dust is only a thin haze and the near broken-pillar base still reads pale and clean",
}
# a4 redo (14 Dec): streaked stone, 18-22 m colonnade, volumetric dust, cyan arc, desaturated grade.
# a2 fix pass (13 Dec): warrior moved onto the camera axis at (0.4, 0.2, 3.2) in front of the dust (was hidden, 0.009),
# dust puffs shrunk. Preview: auto 5/5, gate pass.


def whip_streak(h):
    """Dynamic recoiling/leaping warrior pose past shattering stone."""
    import moves
    h.turn("torso", "X", 25)
    h.turn("torso", "Y", -18, keep=True)
    moves.arm(h, "L", (0.7, -0.3, 0.2), (0.8, -0.4, 0.4), (0.85, -0.4, 0.5))
    moves.arm(h, "R", (0.4, -0.5, -0.6), (0.3, -0.7, -0.3), (0.2, -0.8, -0.2))


def build(k):
    import _agent1 as a1
    import _agent4 as a4
    k.POSES["whip_streak"] = whip_streak
    k.render_setup(samples=20, style="photoreal", exposure=-0.3)
    # overcast dust-choked sky: grey-teal, not white
    k.world_sky(zenith=(0.13, 0.16, 0.18), horizon=(0.30, 0.33, 0.33), ground=(0.10, 0.10, 0.10), strength=0.75)
    k.sun(azimuth=25, elevation=50, color=(0.95, 0.94, 0.90), strength=1.8, angle=15.0)
    k.ground(c1=(0.14, 0.13, 0.12), c2=(0.24, 0.22, 0.20), scale=0.5)

    # weathered, stained sandstone and grey marble (vertical water streaks, heavy bump) instead of clean white
    marble_m = a1.streaked_stone(k, "cracked_marble", (0.24, 0.23, 0.21), (0.38, 0.36, 0.33), streak=(0.10, 0.10, 0.09),
                                 amount=0.7, rough=0.55, bump=0.9)
    sand_m = a1.streaked_stone(k, "cracked_sand", (0.22, 0.19, 0.15), (0.38, 0.32, 0.25), streak=(0.08, 0.07, 0.06),
                               amount=0.7, rough=0.8, bump=0.9)
    pil = []
    # the shattering pillar: lower stump, upper section toppling, jagged chunks at the break
    pil.append(k.pillar((-2.4, 3.8, 0.0), h=4.2, r=0.65, m=marble_m, bands=3, name="shatter_p1_lo"))
    hi = k.pillar((-2.6, 4.1, 5.4), h=8.0, r=0.65, m=marble_m, bands=5, name="shatter_p1_hi")
    hi.rotation_euler = (0.20, -0.26, 0.15)
    pil.append(hi)
    for j in range(5):
        pil.append(a1.boulder(k, (-2.4 + 0.4 * (j - 2), 3.8 + 0.2 * (j % 2), 5.1 + 0.15 * j), (0.35, 0.3, 0.28),
                              marble_m, seed=540 + j, name=f"break_chunk{j}"))
    # a towering colonnade receding upward: 16-22 m shafts against the dust haze (small-vs-colossal scale)
    for j, (x, y, h) in enumerate(((2.8, 5.2, 18.0), (-4.2, 10.0, 20.0), (4.2, 11.5, 20.0), (-5.0, 17.0, 22.0),
                                   (5.2, 18.5, 22.0), (-0.5, 24.0, 22.0))):
        pil.append(k.pillar((x, y, 0.0), h=h, r=0.7, m=sand_m, bands=7, name=f"colonnade_p{j}"))
    pil.append(k.box("broken_lintel", (9.5, 1.6, 1.3), (0.2, 8.0, 19.8), sand_m, rot=(4, -10, 6)))
    pil.append(k.box("upper_lintel", (12.0, 1.6, 1.3), (0.0, 18.0, 23.8), sand_m))
    for o in pil:
        k.tag(o, "pillars")

    # spraying splintered chips: irregular displaced chunks, small and many, streaming away from the break
    rnd = random.Random(54)
    shards = []
    for i in range(70):
        t = rnd.random()
        px = -2.4 + t * rnd.uniform(1.0, 5.0)
        py = 3.8 + rnd.uniform(-2.4, 1.5)
        pz = 5.2 + t * rnd.uniform(-1.5, 4.0)
        m = marble_m if i % 2 == 0 else sand_m
        sz = rnd.uniform(0.1, 0.42) * (1.3 - t)
        s = k.box(f"shard{i}", (sz, sz * rnd.uniform(0.4, 0.9), sz * rnd.uniform(0.8, 1.8)), (px, py, pz), m,
                  rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180)))
        shards.append(s)
    k.tag(k.join(shards, "stone_shards"), "shards")

    # warrior plunging past the break, a brief cyan energy arc where his grip scrapes the stone
    k.hero("arjuna", (0.4, 0.2, 3.2), face=-24, pose_name="whip_streak", tag_name="warrior")
    arc_m = k.emission("cyan_arc_m", (0.35, 0.9, 1.0), 9.0)
    k.tag(a4.zigzag_bolt(k, (-0.3, 0.6, 5.3), (-1.5, 2.8, 5.9), arc_m, n=10, jitter=0.18, w=0.09, seed=54,
                         name="cyan_arc"), "warrior")
    k.light("POINT", (-1.4, 2.8, 4.9), color=(0.4, 0.9, 1.0), energy=120, size=0.1)

    # pulverised stone dust: grey-buff puffs, dim (not white), billowing from the fracture
    # real volumetric dust billowing from the fracture (grey-buff, noise-broken edges)
    for d in k.dust_kick((-1.6, 5.0, 5.4), (1.8, 1.2, 1.4), n=7, color=(0.62, 0.60, 0.56), seed=54, density=2.5,
                         name="frac_dust"):
        k.tag(d, "dust")
    for d in k.dust_kick((-2.8, 5.5, 0.8), (2.0, 1.5, 0.4), n=4, color=(0.58, 0.56, 0.52), seed=55, density=2.0,
                         name="base_dust"):
        k.tag(d, "dust")

    k.light("AREA", (-3.5, -3.0, 6.5), color=(0.78, 0.86, 0.92), energy=900, size=5.0, target=(0.4, 0.4, 4.0))
    k.camera((1.2, -3.5, 1.5), (-0.4, 3.8, 7.2), lens=22, roll=-24)
    k.post(mist=(12, 40, (0.34, 0.38, 0.39), 0.45), bloom=0.25, vignette=0.4, contrast=18, saturation=0.8)
