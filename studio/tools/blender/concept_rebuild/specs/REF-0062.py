"""REF-0062 Vana Parva ashram waterfall establishing shot (reel 9:16): locked eye-level wide into a sacred rainforest
gorge, a tall cyan-white cascade dropping between mossy cliffs into rising spray mist, diagonal pale-gold god-rays from
the upper left through the canopy, dark olive-black fern silhouettes and a giant trunk framing the foreground, tiny
red-orange blossoms at the base, floating motes. Painterly (kuwahara) finish. Original layout."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ashram Waterfall in the Sacred Rainforest"
TARGET_CELL = (1, 4)
CHECKLIST = [
    dict(item="Tall cyan-white waterfall cascade", src="start beats", tags=["waterfall"], min=0.04),
    dict(item="Mossy cliffs / mid-ground rocks flanking", src="camera_angle / middle beats", tags=["cliffs"], min=0.15),
    dict(item="Dark foreground fern silhouettes and giant trunk framing", src="start / end beats", tags=["ferns"], min=0.08),
    dict(item="Diagonal pale-gold god-rays from upper left", src="lighting", tags=["rays"], min=0.02),
    dict(item="Rising spray mist and floating light motes", src="vfx", tags=["mist"], min=0.02),
    dict(item="Tiny warm red-orange blossoms at the base", src="end beats", tags=["blossoms"], min=0.0005),
    dict(item="Locked eye-level wide establishing", src="camera_angle", cam=dict(z_min=1.0, z_max=3.0, lens_max=35)),
    dict(item="Emerald / misty cyan / lime-gold / olive-black palette, painterly gouache feel", src="palette / art_style", visual=True),
]
VISUAL = {7: "partial: emerald/misty-cyan/gold palette and soft kuwahara read painterly; diagonal gold rays and pale cascade good; left mossy rock column reads like a rounded blob with a thin base, ferns read as twigs, no visible foam ribbons"}


def build(k):
    import random
    import _s1 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.2)
    k.world_sky(zenith=(0.35, 0.55, 0.45), horizon=(0.8, 0.9, 0.7), ground=(0.1, 0.15, 0.1), strength=1.2)
    k.sun(azimuth=135, elevation=45, color=(1.0, 0.92, 0.65), strength=3.0)
    k.ground(c1=(0.04, 0.08, 0.05), c2=(0.08, 0.14, 0.08), scale=0.6)
    moss = k.mat_noise("moss_rock", (0.08, 0.16, 0.1), (0.22, 0.32, 0.22), scale=0.4, rough=0.9, bump=0.8)
    C = []
    for i, (x, y, sx, sz) in enumerate(((-9, 30, 10, 40), (9, 30, 10, 42), (0, 40, 22, 46), (-8, 22, 5, 20), (8.5, 21, 5, 18))):
        c = k.box(f"cliff{i}", (sx, 10, sz), (x, y, sz / 2 - 1), moss)
        k.displace(c, strength=2.0, size=3.0, seed=i)
        sub = c.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 3
        c.modifiers.move(len(c.modifiers) - 1, 0)
        C.append(c)
    for i in range(10):
        r = random.Random(i)
        C.append(k.sphere(f"rock{i}", r.uniform(0.8, 2.0), (r.uniform(-6, 6), r.uniform(18, 26), 0.2), moss, seg=12, scale=(1.3, 1, 0.7)))
    S.tag_all(C, "cliffs")
    water = k.emission("fall_m", (0.75, 0.95, 0.95), 3.0)
    W = [k.plane("fall", 4.5, 36, (0, 34.6, 19), water, rot=(90, 0, 0)),
         S.streaks((0, 34.2, 19), (1.8, 0.2, 17), n=120, dirn=(0, 0, -1), length=(1.5, 4.0), width=(0.05, 0.15),
                   color=(0.9, 1.0, 1.0), strength=3.5, seed=2, name="foam")]
    pool = k.plane("pool", 14, 10, (0, 26, 0.15), k.mat("pool_m", (0.1, 0.3, 0.3), rough=0.1))
    W.append(pool)
    S.tag_all(W, "waterfall")
    mist = [k.sphere("spray", 1.0, (0, 30, 2.0), k.glow_falloff("spray_m", (0.75, 0.95, 0.85), 1.0, 1.5), seg=24, scale=(9, 4, 3.5)),
            k.motes((0, 14, 5), (8, 8, 6), n=180, r=(0.03, 0.06), color=(1.0, 0.95, 0.7), strength=8, seed=3)]
    S.tag_all(mist, "mist")
    rays = S.tag_all(k.light_rays((-22, 20, 40), (4, 26, 0), n=8, length=55, spread=6, width=(0.8, 2.2), color=(1.0, 0.95, 0.6),
                                  strength=0.9, seed=4), "rays")
    # foreground frame: giant trunk on the right, fern silhouettes along the bottom and left
    dark = k.mat("fg_dark", (0.01, 0.018, 0.01), rough=1)
    F = [k.cyl("trunk", 1.2, 30, (3.0, 3.0, -1), dark, seg=16, r2=1.0)]
    for i in range(9):
        r = random.Random(20 + i)
        F.append(k.fern_card((r.uniform(-4.5, 4.5), r.uniform(0.5, 3.5), r.uniform(-0.3, 0.3)), size=r.uniform(1.8, 3.0), m=dark,
                             rot=(r.uniform(60, 90), 0, r.uniform(-40, 40)), seed=i, name=f"fern{i}"))
    canopy = k.mat_noise("canopy", (0.02, 0.05, 0.03), (0.05, 0.1, 0.05), scale=2, rough=0.9)
    for i in range(6):
        r = random.Random(40 + i)
        F.append(k.sphere(f"canopy{i}", r.uniform(3, 5), (r.uniform(-10, 10), r.uniform(18, 26), r.uniform(27, 32)), canopy, seg=12,
                          scale=(1.5, 1, 0.6)))
    S.tag_all(F, "ferns")
    bl = k.emission("blossom_m", (1.0, 0.25, 0.05), 1.5)
    BL = [k.sphere(f"blossom{i}", 0.035, (random.Random(i).uniform(-3, 3), random.Random(i + 9).uniform(1.5, 3.5), 0.5), bl, seg=8)
          for i in range(14)]
    S.tag_all(BL, "blossoms")
    k.camera((0, -4.0, 1.8), (0, 30, 12), lens=24)
    k.post(mist=(10, 50, (0.6, 0.8, 0.7), 0.45), bloom=0.5, bloom_threshold=0.9, kuwahara=5, vignette=0.3, saturation=1.1)
