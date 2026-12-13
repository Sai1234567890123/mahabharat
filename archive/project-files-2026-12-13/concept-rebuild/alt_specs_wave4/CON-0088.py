"""CON-0088 Two-Frame Solid-Gold Impact Silhouette (REF-0030): Karna flashed into pure flat gold emission at the audio
impact peak, sharp spark shards streaking off him, pitch-black debris in the foreground, crimson-black arena behind."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Two-Frame Solid-Gold Impact Silhouette"
TARGET_CELL = (5, 8)
CHECKLIST = [
    dict(item="Hero flashed into pure flat gold emission (silhouette)", src="description", tags=["karna"], min=0.03),
    dict(item="Sharp spark shards streaking around the hero", src="description / vfx", tags=["sparks"], min=0.01),
    dict(item="Pitch-black foreground debris", src="description", tags=["debris"], min=0.04, where="lower_third"),
    dict(item="Golden aura flash behind the hero", src="vfx", tags=["aura"], min=0.02),
    dict(item="Locked medium-low impact camera", src="camera", cam=dict(z_max=1.4, lens_min=28, lens_max=50)),
    dict(item="Pure 2-colour graphic gold / black compositor look", src="lighting", visual=True),
    dict(item="Deep crimson-black arena behind the gold flash", src="palette / style", visual=True),
]
VISUAL = {
    5: "pass: hero is a flat gold emission silhouette inside a gold aura with white-gold spark shards and black debris; the arena adds a third (crimson) tone, so not strictly 2-colour",
    6: "pass: deep crimson-black arena wall glows behind the flash; matches the reel cell's dark red-brown with gold core",
}


def build(k):
    import math
    import random
    import _agent2 as A
    rnd = random.Random(88)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.005, 0.004), horizon=(0.12, 0.025, 0.015), ground=(0.02, 0.005, 0.004), strength=1.0)
    k.ground(c1=(0.08, 0.02, 0.012), c2=(0.16, 0.05, 0.025), scale=0.4)
    # crimson-brown arena wall curving behind
    wall = k.mat_noise("arena", (0.3, 0.05, 0.03), (0.45, 0.1, 0.05), scale=0.3, rough=0.9)
    w = k.cyl("arena_wall", 14, 9, (0, 6, 0), wall, seg=48, r2=17)
    w.scale = (1.4, 1.0, 1.0)

    gold = k.emission("flat_gold", (1.0, 0.72, 0.15), 6.0)
    cam = (-0.5, -5.4, 0.9)
    h = k.hero("karna", (0.5, 0, 0), face=-15, pose_name="arms_raised", scale=1.0, silhouette=gold)
    aura = k.halo((0.5, 0.45, 1.25), 1.25, color=(1.0, 0.5, 0.08), strength=2.2, face_to=cam, rays=14, name="aura")
    k.tag(aura, "aura")
    k.light("AREA", (0, -3, 5), (1.0, 0.15, 0.08), 6000, 8.0, target=(0, 8, 3))
    k.light("POINT", (0.5, -0.6, 1.3), (1.0, 0.6, 0.15), 900, 0.5)

    # spark shards: thin tapered radial slivers mostly flung up-right, plus streaked embers
    sm = k.glow_falloff("shard_m", (1.0, 0.85, 0.4), 10.0, 1.0)
    sh = []
    for i in range(46):
        a = math.radians(rnd.uniform(-40, 110) if i % 4 else rnd.uniform(0, 360))
        r0, L = rnd.uniform(0.6, 1.4), rnd.uniform(0.6, 2.4)
        c = (0.5, -0.3, 1.25)
        p0 = (c[0] + r0 * math.cos(a), c[1], c[2] + r0 * math.sin(a))
        p1 = (c[0] + (r0 + L) * math.cos(a), c[1] - rnd.uniform(0, 0.4), c[2] + (r0 + L) * math.sin(a))
        sh.append(k.ribbon(f"shard{i}", [p0, p1], [rnd.uniform(0.03, 0.08), 0.0], sm, up=(0, 1, 0)))
    s = k.join(sh, "sparks"); s.visible_shadow = False
    k.tag(s, "sparks")
    em = A.embers((1.6, -0.4, 2.2), (2.2, 0.6, 1.4), n=220, color=(1.0, 0.75, 0.25), strength=14, seed=8, streak=0.35,
                  dirn=(0.7, 0, 0.6))
    k.tag(em, "sparks")

    # pitch-black debris chunks in the foreground
    blk = k.silhouette_mat("debris_m", (0.005, 0.003, 0.003))
    dl = []
    for i in range(26):
        x, y = rnd.uniform(-2.2, 1.6), rnd.uniform(-3.4, -2.2)
        z = rnd.uniform(0.05, 0.35) if i % 3 else rnd.uniform(0.4, 1.5)
        o = k.sphere(f"deb{i}", rnd.uniform(0.07, 0.3), (x, y, z), blk, seg=6, scale=(rnd.uniform(0.6, 1.8), 0.6, rnd.uniform(0.4, 1.0)),
                     smooth=False)
        o.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
        dl.append(o)
    dl.append(k.sphere("rubble", 1.6, (-0.9, -2.9, -0.55), blk, seg=8, scale=(2.2, 0.9, 0.75), smooth=False))
    d = k.join(dl, "debris")
    k.displace(d, 0.08, 0.3, 3)
    k.tag(d, "debris")

    k.camera(cam, (0.3, 0, 1.25), lens=35, roll=-4)
    k.post(bloom=0.9, posterize=6, ink=0.6, contrast=16, saturation=1.2, vignette=0.4)
