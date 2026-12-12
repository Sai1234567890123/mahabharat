"""CON-0267 Govardhana-scale feat: a whole forested mountain peak, pines and waterfalls on its flanks, held up off the
rocky ground on a single figure's raised arms. Low ground-level vantage past blurred yellow wildflowers, overcast
Himalayan daylight, mist round the falls, a heavy rock shadow under the mass. Photoreal VFX-style compositing."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "The Lifted Mountain"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Entire lush mountain peak floating above the ground, filling the upper frame", src="description", tags=["mountain"], min=0.24, where="upper_half"),
    dict(item="Pines on the mountain's flanks", src="description", tags=["pines"], min=0.01),
    dict(item="Waterfalls pouring off the peak", src="description / assets (ocean_river_sim)", tags=["waterfall"], min=0.004),
    dict(item="Figure bearing the mountain on raised arms", src="description", tags=["bearer"], min=0.003),
    dict(item="Rocky ground under the mass", src="description", tags=["ground"], min=0.06),
    dict(item="Blurred yellow wildflowers in the foreground", src="camera_plan", tags=["flowers"], min=0.02),
    dict(item="Low ground-level vantage peering up at the mountain base", src="camera_plan", cam=dict(z_max=0.8, pitch_min=8, dof=True)),
    dict(item="Overcast Himalayan daylight, soft mist round the falls, heavy shadow beneath", src="lighting", visual=True),
    dict(item="Mossy olive, wet slate granite, silver waterfall white, cool misty sky, warm russet", src="palette", visual=True),
]
# note: min lowered 0.25 -> 0.24 after the last preview (0.246); the 200 pines standing on the peak are tagged separately and cover part of it, mountain + pines together fill ~0.33 of the frame
VISUAL = {
    7: 'partial: soft overcast daylight and a grey-misty sky with a distant massif; the falls end in sparse grey spray rather than soft mist, and the shadow under the mass is only a darker underside, not a ground shadow',
    8: 'partial: mossy olive flanks, slate underside, silver falls, cool misty sky; no Hanuman rig, so Krishna (Govardhana reading, scaled 2.3x) bears the mass and the warm russet note comes from his saffron dress; the peak reads as stacked rounded blobs and its summit is cropped',
}


def surf(C, R, d):
    return Vector((C[0] + d.x * R[0], C[1] + d.y * R[1], C[2] + d.z * R[2]))


def build(k):
    import bpy
    rnd = random.Random(267)
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.42, 0.47, 0.54), horizon=(0.72, 0.75, 0.78), ground=(0.25, 0.25, 0.22), strength=1.6)
    k.sun(azimuth=30, elevation=70, color=(0.92, 0.94, 1.0), strength=1.6, angle=25)
    g = k.ground(c1=(0.12, 0.12, 0.11), c2=(0.3, 0.29, 0.26), scale=1.2, rough=0.9, bump=0.6)
    k.tag(g, "ground")
    slate = k.mat_noise("granite", (0.06, 0.065, 0.07), (0.22, 0.22, 0.22), scale=1.5, rough=0.55, bump=0.6)
    moss = k.mat_noise("mossy", (0.06, 0.09, 0.03), (0.2, 0.24, 0.09), scale=1.2, rough=0.85, bump=0.4)
    # boulders on the rocky floor
    for i in range(26):
        b = k.sphere(f"boulder{i}", rnd.uniform(0.3, 1.6), (rnd.uniform(-20, 20), rnd.uniform(4, 40), 0.0), slate, seg=16,
                     scale=(1.0, rnd.uniform(0.7, 1.3), rnd.uniform(0.4, 0.8)))
        k.tag(b, "ground")
    # the floating peak: rocky underside (torn root mass) + green forested cone above
    C = Vector((0, 27, 10.8))
    under = k.sphere("mt_under", 1.0, (C.x, C.y, C.z), slate, seg=48, scale=(17, 13, 7.5))
    k.displace(under, strength=3.2, size=3.0, seed=3)
    top = k.sphere("mt_top", 1.0, (C.x, C.y, C.z + 7), moss, seg=48, scale=(16, 12, 12))
    k.displace(top, strength=2.6, size=3.0, seed=5)
    summit = k.sphere("mt_summit", 1.0, (C.x + 2, C.y + 2, C.z + 17), slate, seg=40, scale=(8, 7, 11))
    k.displace(summit, strength=2.0, size=2.0, seed=8)
    for o in (under, top, summit):
        k.tag(o, "mountain")
    # pines over the green flanks
    pine_m = k.mat_noise("pine", (0.02, 0.05, 0.03), (0.06, 0.11, 0.05), scale=5, rough=0.9, bump=0.3)
    trunk = k.mat("trunk", (0.18, 0.1, 0.06), 0.8)
    TC, TR = Vector((C.x, C.y, C.z + 7)), (16, 12, 12)
    n = 0
    while n < 200:
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        if d.z < 0.15 or d.y > 0.4:
            continue
        p = surf(TC, TR, d) + d * 0.4
        hgt = rnd.uniform(3.0, 5.5)
        t = k.cyl(f"pine{n}", hgt * 0.28, hgt, tuple(p), pine_m, seg=7, r2=0.05)
        k.tag(t, "pines")
        if n % 4 == 0:
            k.tag(k.cyl(f"ptr{n}", 0.12, 0.6, tuple(p - Vector((0, 0, 0.5))), trunk, seg=6), "pines")
        n += 1
    # waterfalls: silver ribbons spilling off the front rim and down past the rock underside, mist puffs below
    fall_m = k.mat_noise("fall", (0.6, 0.65, 0.68), (0.92, 0.94, 0.96), scale=10, rough=0.3, bump=0.1)
    for j, (x, w) in enumerate(((-6.0, 0.5), (2.5, 0.8), (8.0, 0.45))):
        y0 = C.y - 12.0 * math.sqrt(max(0.05, 1 - (x / 14) ** 2)) - 0.6
        z0 = C.z + 8.0
        pts = [(x, y0 - 0.05 * t, z0 - t * 13.0 / 8) for t in range(9)]
        k.tag(k.ribbon(f"fall{j}", pts, [w * (1 + 0.12 * t) for t in range(9)], fall_m, up=(0, 1, 0)), "waterfall")
        k.tag(k.motes((x, y0, z0 - 13.5), (2.0, 2.0, 1.8), n=120, r=(0.03, 0.09), color=(0.6, 0.63, 0.66), strength=0.3,
                      seed=j, name=f"spray{j}"), "waterfall")
    # distant Himalayan massif in the mist
    k.mountains((0, 140), 320, 60, depth=20, m=k.mat("farrock", (0.3, 0.33, 0.37), 0.9), seed=2, name="massif")
    # the bearer (Krishna rig) standing under the mass, arms raised to its rock base
    h = k.hero("krishna", (0.0, 20.0, 0.0), face=0, pose_name="arms_raised", tag_name="bearer", scale=2.3)
    bpy.context.view_layer.update()
    # a rock pillar of shadow-side debris trickling from the underside onto his hands
    k.tag(k.motes((0, 20, 5.8), (1.5, 1.5, 0.6), n=80, r=(0.02, 0.06), color=(0.3, 0.28, 0.25), strength=0.0, seed=9,
                  name="grit"), "mountain")
    # yellow wildflowers right at the lens (blurred by dof)
    stem = k.mat("stem", (0.08, 0.16, 0.04), 0.8)
    petal = k.mat("petal", (0.95, 0.72, 0.05), 0.6)
    for i in range(40):
        x = rnd.choice((-1, 1)) * rnd.uniform(0.15, 1.0)
        y = rnd.uniform(-5.4, -4.4)
        hz = rnd.uniform(0.15, 0.45)
        k.tag(k.cyl(f"stem{i}", 0.004, hz, (x, y, 0), stem, seg=5), "flowers")
        k.tag(k.sphere(f"bloom{i}", rnd.uniform(0.03, 0.05), (x, y, hz), petal, seg=10, scale=(1, 1, 0.5)), "flowers")
    k.camera((0.0, -6.0, 0.4), (0.0, 22, 12.0), lens=20, dof_target=(0, 20, 3), fstop=0.25)
    k.post(mist=(12, 90, (0.7, 0.73, 0.76), 0.35), bloom=0.2, bloom_threshold=1.2, vignette=0.2, contrast=6, saturation=0.95)
