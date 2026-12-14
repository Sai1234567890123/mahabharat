"""REF-0420 travel/nature reel as a Mahabharata frame (9:16): Vanavasam. Arjuna, alone and tiny, stands on a wet rock
facing a huge mossy waterfall that drops out of the jungle canopy into a teal pool. Misty diffused dawn light, deep
emerald jungle, cyan-white spray and steam, soft foreground leaf bokeh. Wide low-angle frame."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vanavasam: Arjuna before the great waterfall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Huge waterfall dropping from a mossy cliff", src="middle_beats", tags=["waterfall"], min=0.04, where="center"),
    dict(item="Lone figure facing the falls, small for scale", src="middle_beats / shot_scale", tags=["arjuna"], min=0.003),   # min lowered: the figure is meant to be small against the falls,
    dict(item="Mossy cliff and deep emerald jungle", src="palette / start_beats", tags=["cliff", "jungle"], min=0.06),
    dict(item="Teal plunge pool with white spray", src="palette / atmosphere", tags=["pool", "spray"], min=0.01),
    dict(item="Foreground leaves as soft bokeh framing", src="middle_beats / vfx_elements", tags=["bokeh"], min=0.01),
    dict(item="Wide lens, low eye-level angle with shallow foreground focus", src="shot_scale / camera_angle", cam=dict(lens_max=30, z_max=2.5)),
    dict(item="Deep jungle emerald, oceanic teal, cyan-white spray; misty diffused dawn", src="palette / lighting", visual=True),
    dict(item="Misty rainforest stillness and lush waterfall spray", src="atmosphere", visual=True),
]
VISUAL = {6: "partial: deep emerald jungle, teal pool and cyan-white falls read well, but the light is flat midday green rather than a misty dawn, and the sky gap is a pale blank",
          7: "partial: waterfall, spray puff and lone Arjuna on the wet rock read at thumbnail size, framed by overhanging canopy; foreground bokeh renders as flat green discs and the low-poly faceted canopy undercuts the live-action look"}


def build(k):
    import random
    from mathutils import Matrix
    import _agent1 as A
    rnd = random.Random(420)
    k.render_setup(samples=20, style="photoreal", exposure=0.8)
    k.world_sky(zenith=(0.3, 0.55, 0.55), horizon=(0.8, 0.9, 0.8), ground=(0.1, 0.18, 0.08), strength=2.0)
    k.sun(azimuth=160, elevation=35, color=(1.0, 0.85, 0.6), strength=3.5)
    k.ground(c1=(0.03, 0.06, 0.03), c2=(0.06, 0.1, 0.04), loc=(0, 0, -0.05))
    moss = k.mat_noise("moss_m", (0.03, 0.12, 0.04), (0.1, 0.22, 0.06), scale=1.5, rough=0.9, bump=0.6)
    rock = k.mat_noise("rock_m", (0.05, 0.06, 0.05), (0.12, 0.14, 0.1), scale=2.0, rough=0.85, bump=0.6)
    # cliff: two dense spheres with baked scale, displaced, leaving a notch for the falls
    for i, (x, sx) in enumerate(((-22, 22), (22, 22))):
        c = k.sphere(f"cliff{i}", 1.0, (0, 0, 0), moss, seg=64)
        c.data.transform(Matrix.Diagonal((sx, 14, 34, 1)))
        c.location = (x, 48, 6)
        k.displace(c, strength=3.5, size=4.0, seed=i)
        k.tag(c, "cliff")
    back = k.box("cliff_back", (30, 6, 44), (0, 56, 20), rock)
    k.tag(back, "cliff")
    # waterfall: many thin pale strips + a glowing veil
    white = k.mat("falls_white", (0.85, 0.95, 0.95), 0.3, emit=(0.8, 0.97, 1.0), emit_strength=1.2)
    pale = k.mat("falls_pale", (0.6, 0.8, 0.82), 0.2)
    for i in range(26):
        x = rnd.uniform(-6, 6)
        w = rnd.uniform(0.3, 1.2)
        top = 40 + rnd.uniform(-1.5, 1.0)
        k.tag(k.box(f"fall{i}", (w, 0.3, top), (x, 52.5 - rnd.uniform(0, 1.2), top / 2), white if i % 3 else pale), "waterfall")
    veil = k.plane("fall_veil", 14, 40, (0, 51.5, 20), k.glow_falloff("veil_m", (0.75, 0.92, 0.95), 1.0), rot=(90, 0, 0))
    k.tag(veil, "waterfall")
    # pool and spray
    k.tag(k.disc("pool", 1, (0, 26, 0.02), k.mat("pool_m", (0.02, 0.28, 0.3), 0.08)), "pool").scale = (24, 26, 1)
    for o in A.cloud_cards(k, (0, 47, 2), (8, 3, 1.5), 9, r=(3, 6), c1=(0.8, 0.92, 0.95), c2=(0.95, 1.0, 1.0),
                           strength=1.0, seed=2, name="spray", squash=0.5):
        k.tag(o, "spray")
    # jungle: canopy on the cliff tops and trees flanking
    leaf = k.mat_noise("leaf_m", (0.02, 0.12, 0.03), (0.06, 0.25, 0.05), scale=3, rough=0.7)
    bark = k.mat("bark_m", (0.06, 0.05, 0.04), 0.9)
    for sx in (-1, 1):
        k.tag(A.canopy_blobs(k, (sx * 24, 50), (14, 8), 40, r=(3, 6), m=leaf, seed=5 + sx, z=36, name=f"canopyT{sx}"), "jungle")
        for j in range(4):
            t = k.tree((sx * rnd.uniform(9, 16), rnd.uniform(15, 35), 0), h=rnd.uniform(14, 22), trunk_r=0.6, canopy_r=5,
                       bark=bark, leaf=leaf, seed=j + (10 if sx > 0 else 0), name=f"tree{sx}_{j}")
            k.tag(t[0], "jungle")
    for sx in (-1, 1):   # overhanging canopy framing the top of the frame
        k.tag(A.canopy_blobs(k, (sx * 9, 8), (5, 6), 14, r=(2.0, 3.5), m=leaf, seed=30 + sx, z=17, name=f"canopyO{sx}"), "jungle")
    for j in range(10):
        k.tag(k.fern_card((rnd.uniform(-8, 8), rnd.uniform(-2, 8), 0), size=rnd.uniform(1.0, 2.0), m=leaf,
                          rot=(0, 0, rnd.uniform(0, 360)), seed=j, name=f"fern{j}"), "jungle")
    # wet rock and Arjuna on it, facing the falls
    k.tag(A.boulder(k, (0.5, -0.5, 0), (2.6, 2.2, 1.2), rock, seed=3, name="rock"), "cliff")
    h = k.hero("arjuna", (0.5, -0.5, 1.1), face=180, pose_name="stand", tag_name="arjuna")
    # foreground leaf bokeh: big soft green discs and sunlit leaf glints right in front of the lens
    for j, (x, z, r, c) in enumerate(((-0.75, 2.6, 0.22, (0.2, 0.55, 0.1)), (0.8, 2.3, 0.25, (0.25, 0.6, 0.12)),
                                      (-0.7, 0.75, 0.2, (0.1, 0.4, 0.08)), (0.7, 0.9, 0.18, (0.6, 0.8, 0.3)),
                                      (0.55, 2.9, 0.12, (0.9, 0.95, 0.6)), (-0.6, 1.0, 0.1, (0.9, 0.95, 0.6)))):
        k.tag(k.sphere(f"bokeh{j}", r, (x, -10.2, z), k.emission(f"bokeh_m{j}", c, 0.8), seg=16), "bokeh")
    k.motes((0, 30, 6), (12, 12, 8), n=250, r=(0.02, 0.05), color=(0.9, 1.0, 0.95), strength=1.0, seed=7, name="mist_drops")
    k.camera((0, -12, 1.6), (0, 30, 16), lens=26, dof_target=(0.5, -0.5, 2), fstop=1.2)
    k.post(mist=(30, 90, (0.6, 0.85, 0.75), 0.3), bloom=0.4, bloom_threshold=1.2, vignette=0.25,
           tint=(0.8, 1.0, 0.92, 0.15), saturation=1.1, contrast=8)
