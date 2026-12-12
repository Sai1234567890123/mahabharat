"""REF-0312 end beat as a Mahabharata frame (9:16): the vast underwater-lit caverns of Naga-loka where Bhima was carried
by the serpents. A silky blue long-exposure waterfall pours into a dark river beneath a luminous arched vault crusted
with cyan-emerald glow-worms; a natural rock bridge spans the chamber with one tiny figure and a pinpoint amber
lantern; violet-silver mist in the depth. Photoreal, near-static wide."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Glow-Worm Vault of Naga-loka"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Vast wet rock cavern with stalactite overhangs", src="end_beats / blender_tasks", tags=["cavern"], min=0.3),
    dict(item="Dense cyan-emerald glow-worm pinpoints on the vault", src="middle_beats / vfx", tags=["glowworms"], min=0.004),
    dict(item="Silky blue long-exposure waterfall", src="end_beats", tags=["waterfall"], min=0.01),
    dict(item="Dark underground river", src="end_beats", tags=["river"], min=0.06),
    dict(item="Central natural rock bridge", src="end_beats / blender_tasks", tags=["bridge"], min=0.01),
    dict(item="Tiny figure with a warm amber lantern for scale", src="end_beats / lighting", tags=["lantern"], min=0.0004),
    dict(item="Wide eye-level / low cavern view", src="camera_angle", cam=dict(z_max=4.0, lens_max=24)),
    dict(item="Near-total dark lit by cyan pinpoints, violet bounce and one tiny amber lantern (abyssal black, cyan-teal, amber pinpoint)", src="lighting", visual=True),
]
VISUAL = {7: "partial: dark cavern under a dense cyan glow-worm vault with a silky blue waterfall and the traveller on a river boulder; the vault is still busier and brighter than near-total dark, violet bounce is absent and the amber lantern is a tiny speck (re-rendered by the lead after the fixes)"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(312)
    k.render_setup(samples=20, style="photoreal", exposure=-0.5)
    k.world_sky(zenith=(0.005, 0.006, 0.01), horizon=(0.01, 0.012, 0.02), strength=1.0)
    rock = k.mat_noise("wetrock", (0.008, 0.01, 0.014), (0.04, 0.05, 0.06), scale=1.5, rough=0.25, bump=0.7)
    C = Vector((0, 12, 0))
    R = (20, 42, 30)
    from mathutils import Matrix
    cave = k.sphere("cave", 1.0, tuple(C), rock, seg=64, scale=R)
    cave.data.transform(Matrix.Diagonal((*R, 1.0)))   # bake scale: k.displace works in local units (x scale)
    cave.scale = (1, 1, 1)
    k.displace(cave, strength=3.0, size=5.0, seed=12)
    k.tag(cave, "cavern")
    # stalactites hanging from the vault
    for i in range(40):
        d = Vector((rnd.uniform(-0.9, 0.9), rnd.uniform(0.0, 0.8), 0))
        if d.length > 0.9:
            d = d.normalized() * 0.9
        z = 30 * math.sqrt(max(0.0, 1 - d.length ** 2)) * 0.95
        p = (C.x + d.x * R[0], C.y + d.y * R[1], z)
        ln = rnd.uniform(2, 6)
        k.tag(k.cyl(f"stal{i}", rnd.uniform(0.5, 1.5), ln, (p[0], p[1], p[2] - ln), rock, seg=8, r2=rnd.uniform(1.2, 2.5)), "cavern")
    # glow-worms: dense on the vault, thicker clusters on the near walls
    pts = a4.dome_points(tuple(C), R, 2600, zmin=0.25, ymin=-0.9, inset=0.93, seed=3)
    near = [p for p in a4.dome_points(tuple(C), R, 6000, zmin=-0.1, ymin=-1.0, inset=0.9, seed=4) if p.y < 0][:900]
    k.tag(a4.point_glows(k, pts, r=(0.08, 0.2), color=(0.0, 0.9, 1.0), strength=14, seed=1, name="glow_cyan"), "glowworms")
    k.tag(a4.point_glows(k, near, r=(0.03, 0.07), color=(0.1, 1.0, 0.55), strength=14, seed=2, name="glow_emerald"), "glowworms")
    # the river and the silky waterfall at the far end
    water = k.mat("river", (0.0, 0.02, 0.04), rough=0.04, spec=0.8)
    k.tag(k.plane("river", 60, 100, (0, 12, 0.0), water), "river")
    fall_m = k.emission("silk", (0.35, 0.7, 1.0), 2.2)
    for j, (x, w) in enumerate(((-2.5, 2.2), (1.5, 3.0), (4.5, 1.2))):
        pts_f = [(x + 0.1 * t, 40 - 0.6 * t, 24 - t * 3.0) for t in range(9)]
        k.tag(k.ribbon(f"fall{j}", pts_f, [w * (1 + 0.08 * t) for t in range(9)], fall_m, up=(0, 1, 0)), "waterfall")
    k.tag(k.motes((1, 34, 1.5), (6, 3, 2), n=300, r=(0.05, 0.15), color=(0.7, 0.75, 1.0), strength=1.5, seed=5, name="spray"), "waterfall")
    # mossy river rocks
    for i in range(18):
        k.sphere(f"rr{i}", rnd.uniform(0.5, 2.0), (rnd.uniform(-14, 14), rnd.uniform(6, 36), 0), rock, seg=14,
                 scale=(1.2, 1.0, 0.5))
    # natural rock bridge across the chamber and the tiny lantern-bearer
    br = k.arch((-19, 18, 5.5), (19, 18, 5.5), 4.5, 2.4, rock, name="bridge", seg=24)
    k.tag(br, "bridge")
    sil = k.silhouette_mat("figure", (0.01, 0.01, 0.012))
    # (the camera sits below the bridge deck, so the traveller stands on a river boulder in front of the falls)
    k.sphere("fig_rock", 1.3, (2.5, 10, 0), rock, seg=16, scale=(1.2, 1.0, 0.45))
    fig = a4.sage(k, (2.5, 10, 0.55), face=0, seated=False, skin=sil, cloth=sil, beard=False, look_up=0, palms=False,
                  scale=1.2, name="traveller")
    k.tag(fig, "lantern")
    k.tag(k.sphere("lantern", 0.14, (2.9, 9.7, 1.35), k.emission("amber", (1.0, 0.45, 0.08), 60), seg=10), "lantern")
    k.light("POINT", (2.9, 9.5, 1.35), color=(1.0, 0.5, 0.15), energy=60, size=0.1)
    # cool bounce + violet haze in the depth
    k.light("POINT", (0, 30, 18), color=(0.0, 0.7, 1.0), energy=1500, size=4)
    k.light("POINT", (0, 8, 22), color=(0.5, 0.35, 1.0), energy=1200, size=6)
    k.light("POINT", (0, 36, 4), color=(0.3, 0.6, 1.0), energy=600, size=3)
    k.camera((0.0, -14.0, 2.5), (0.0, 20, 9.0), lens=16)
    k.post(mist=(15, 60, (0.18, 0.16, 0.32), 0.5), bloom=0.6, bloom_threshold=0.8, vignette=0.3, contrast=10, saturation=1.1)
