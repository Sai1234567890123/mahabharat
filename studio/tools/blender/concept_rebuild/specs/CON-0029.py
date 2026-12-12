"""CON-0029 Kurukshetra Ill-Omen Vulture Swarm: wide upward slow pan over the chariot ranks, hundreds of layered
crow/vulture silhouettes spiralling in hazy rose-amber clouds above raised spears and banners; atmospheric haze
layering the flock depth. 3D look-dev."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kurukshetra Ill-Omen Vulture Swarm"
CHECKLIST = [
    dict(item="Hundreds of crow/vulture silhouettes spiralling", src="description / assets", tags=["flock"], min=0.02, where="upper_half"),
    dict(item="Chariots with raised spears below", src="description", tags=["chariots"], min=0.06),
    dict(item="Hazy rose-amber cloud layers", src="description / assets", tags=["clouds"], min=0.15),
    dict(item="Wide upward framing", src="camera", cam=dict(lens_max=28, pitch_min=8)),
    dict(item="Atmospheric haze layering the flock depth", src="lighting", visual=True),
    dict(item="Ominous yet epic sky scale over the battlefield", src="vfx / story", visual=True),
]
TARGET_CELL = None
VISUAL = {4: "partial: near birds read dark and crisp, far flock fades pinkish into the mist, but the cloud layers are a flat pale haze rather than distinct rose-amber banks", 5: "pass: a dense spiralling swarm of carrion birds hangs over silhouetted chariot ranks and spears, ominous and wide"}


def build(k):
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=-0.2)
    sd = Vector((-0.3, 1.0, 0.25)).normalized()
    k.world_sky(zenith=(0.25, 0.16, 0.2), horizon=(0.95, 0.55, 0.32), ground=(0.3, 0.2, 0.14), strength=1.2, sun_dir=sd,
                sun_color=(1.0, 0.7, 0.4), sun_glow=3.0, glow_size=0.006)
    k.sun(azimuth=165, elevation=14, color=(1.0, 0.65, 0.4), strength=3.0)
    k.ground(c1=(0.3, 0.2, 0.12), c2=(0.45, 0.32, 0.2), scale=0.3, bump=0.3)
    sil = k.silhouette_mat("rank_sil", (0.05, 0.03, 0.025))
    rnd = random.Random(1)
    src = k.kit("krk_rank_chariot", (-9, 14, 0), 175, 1.0, sil)
    R = [src]
    for i, (x, y) in enumerate(((-2, 18), (5, 15), (12, 20), (-15, 24), (20, 28), (1, 30), (-8, 34))):
        R.append(k.instance(src, (x, y, 0), rnd.uniform(160, 200)))
    spear = k.mat("spears", (0.04, 0.03, 0.025), 0.6)
    S = []
    for j in range(70):
        x = rnd.uniform(-22, 24); y = rnd.uniform(13, 36)
        c = k.cyl(f"spear{j}", 0.03, rnd.uniform(3.5, 5.0), (x, y, 0.8), spear, seg=5, rot=(rnd.uniform(-8, 8), rnd.uniform(-8, 8), 0))
        S.append(c)
    for o in R + S:
        k.tag(o, "chariots")
    # layered flock: near big dark birds, far small hazy ones, spiralling column
    near = k.mat("vulture_near", (0.03, 0.02, 0.018), 0.9)
    far = k.mat("vulture_far", (0.25, 0.15, 0.14), 0.9)
    F = [A.flock(k, (0, 45, 28), (22, 14, 14), 160, span=(1.4, 2.4), m=near, seed=2, spiral=3.0, name="flock_near"),
         A.flock(k, (5, 110, 50), (50, 30, 25), 260, span=(2.0, 3.2), m=far, seed=4, spiral=2.0, name="flock_far")]
    for o in F:
        k.tag(o, "flock")
    C = A.cloud_cards(k, (0, 150, 55), (140, 40, 30), 24, r=(20, 40), c1=(0.7, 0.38, 0.38), c2=(1.0, 0.65, 0.4),
                      strength=1.0, seed=6, squash=0.4, power=2.5)
    for o in C:
        k.tag(o, "clouds")
    k.camera((0.0, 0.0, 1.7), (0.0, 40.0, 13.0), lens=24)
    k.post(mist=(30, 160, (0.95, 0.62, 0.45), 0.45), bloom=0.5, bloom_threshold=1.0, vignette=0.3, saturation=1.05)
