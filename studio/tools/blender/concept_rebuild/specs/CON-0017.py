"""CON-0017 Shattered Sky Omen Before War (Kurukshetra). REF-0006's opening wide: jagged black spires on the right
against a crimson-pink sky with a glowing magenta rift in the upper left. Rebuilt as a low 24 mm establish of
Kurukshetra sandstone ridges under a storm-torn crimson/violet horizon tear."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Shattered Sky Omen Before War"
TARGET_CELL = (1, 3)
CHECKLIST = [
    dict(item="Jagged dark sandstone ridges silhouetted in the foreground", src="description / assets", tags=["ridges"],
         min=0.2),
    dict(item="Storm-torn crimson/violet horizon tear glowing in the sky", src="description / vfx", tags=["tear"],
         min=0.01, where="upper_half"),
    dict(item="Volumetric storm dome of dark cloud", src="assets", tags=["storm"], min=0.05),
    dict(item="Low 24 mm wide establish", src="camera", cam=dict(lens_max=26, z_max=3, pitch_min=0)),
    dict(item="Deep foreground silhouette vs glowing storm sky", src="lighting", visual=True),
    dict(item="Abyssal black, neon magenta-purple, crimson red; ominous dark-mythic omen", src="palette / vfx",
         visual=True),
]
VISUAL = {4: "pass: black spire mass and ridge line fully silhouetted against a glowing crimson-magenta sky",
          5: "partial: black/magenta/crimson omen palette reads; the rift is a clean neon zigzag rather than a torn cloud "
             "edge, no cyan accents, and the far ridges read as smooth domes rather than sandstone; cell is a 9:16 cut "
             "of a 16:9 strip so the score is rough (39 vs old 36)"}


def build(k):
    import math
    import random
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.015, 0.0, 0.02), horizon=(0.9, 0.3, 0.42), ground=(0.05, 0.0, 0.02), strength=1.0)
    rock = k.mat_noise("ridge_rock", (0.02, 0.008, 0.012), (0.05, 0.02, 0.025), scale=2.0, rough=0.9, bump=0.6)
    k.ground(c1=(0.03, 0.01, 0.015), c2=(0.06, 0.02, 0.025), scale=0.3)
    rnd = random.Random(3)
    R = []
    # leaning shard spires on the right, rising toward the upper right; lower jagged teeth along the left horizon
    for i in range(14):
        t = i / 13
        x = 8 + t * 34 + rnd.uniform(-2, 2)
        y = 40 + rnd.uniform(-8, 12) + t * 10
        h = 10 + t * 38 + rnd.uniform(-5, 6)
        o = k.cyl(f"spire{i}", rnd.uniform(3, 6) + t * 3, h, (x, y, -1), rock, seg=5, r2=rnd.uniform(0.2, 0.8),
                  smooth=False, rot=(rnd.uniform(-8, 8), rnd.uniform(-22, -6), rnd.uniform(0, 70)))
        R.append(o)
    for i in range(22):
        x = -60 + i * 3.4 + rnd.uniform(-1, 1)
        h = rnd.uniform(2, 7)
        R.append(k.cyl(f"tooth{i}", rnd.uniform(0.8, 1.8), h, (x, 70 + rnd.uniform(-6, 6), -0.5), rock, seg=5, r2=0.1,
                       smooth=False, rot=(0, rnd.uniform(-15, 15), rnd.uniform(0, 60))))
    R.append(k.mountains((-20, 140, -6), 220, 26, depth=15, m=k.silhouette_mat("ridge_far", (0.03, 0.005, 0.015)), seed=5, peaks=11))
    for o in R:
        k.tag(o, "ridges")
    # the tear: jagged magenta rift in the upper left sky, bright core + wide glow
    pts = [(-70, 170, 60), (-52, 170, 70), (-40, 170, 64), (-24, 170, 78), (-12, 170, 72), (2, 170, 86)]
    tear = [k.ribbon("tear_glow", pts, [9, 12, 10, 12, 8, 3], k.glow_falloff("tear_glow_m", (0.85, 0.08, 0.7), 4, 1.5),
                     up=(0, 1, 0)),
            k.ribbon("tear_core", [(x, y - 1, z) for x, y, z in pts], [1.5, 2.2, 1.6, 2.4, 1.4, 0.3],
                     k.emission("tear_core_m", (1.0, 0.6, 1.0), 12), up=(0, 1, 0))]
    for i in range(10):   # crackle spikes off the rift
        x, y, z = pts[rnd.randint(0, 4)]
        tear.append(k.ribbon(f"spike{i}", [(x, y - 2, z), (x + rnd.uniform(-12, 12), y - 2, z + rnd.uniform(-14, 10))],
                             [0.8, 0.0], k.emission("spike_m", (0.9, 0.3, 1.0), 8), up=(0, 1, 0)))
    for o in tear:
        o.visible_shadow = False
        k.tag(o, "tear")
    # storm dome: dark cloud masses framing the rift
    storm = k.cloud_blobs((-20, 190, 75), (90, 15, 25), 18, r=(12, 26), color=(0.12, 0.02, 0.08), density=0.6, seed=2,
                          name="storm")
    for o in (storm if isinstance(storm, (list, tuple)) else [storm]):
        k.tag(o, "storm")
    k.light("AREA", (-30, 150, 70), color=(1.0, 0.15, 0.6), energy=1.5e5, size=60, target=(0, 40, 10))   # rift glow
    
    k.motes((-10, 20, 4), (25, 8, 4), n=50, r=(0.04, 0.1), color=(1.0, 0.3, 0.2), strength=6, seed=4, name="embers")
    k.camera((0, -10, 1.6), (6, 60, 22), lens=24, roll=-4)
    k.post(mist=(60, 250, (0.5, 0.08, 0.18), 0.25), bloom=0.8, bloom_threshold=0.8, vignette=0.45, contrast=12,
           saturation=1.15)
