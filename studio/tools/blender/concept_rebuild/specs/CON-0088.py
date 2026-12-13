"""CON-0088 Two-Frame Solid-Gold Impact Silhouette (Kurukshetra, Karna_Vs_Arjuna). REF-0030 impact-frame look:
Karna flashed into pure flat gold emission at the audio peak, sharp spark shards bursting round him, pitch-black debris
silhouetted in the foreground, everything else crushed to a crimson-black two-colour graphic."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Two-Frame Solid-Gold Impact Silhouette"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero flashed into pure flat gold emission (solid silhouette)", src="description", tags=["karna"], min=0.04, where="center"),
    dict(item="Sharp spark shards bursting radially around him", src="description / vfx", tags=["shards"], min=0.008),
    dict(item="Pitch-black foreground debris silhouettes", src="description", tags=["debris"], min=0.05),
    dict(item="Radial gold impact-burst lines behind (impact frame node)", src="assets / vfx", tags=["burst"], min=0.03),
    dict(item="Dark crimson-black enclosed arena behind", src="palette / atmosphere", tags=["arena"], min=0.05),
    dict(item="Medium-low locked impact framing", src="camera / camera_angle", cam=dict(z_max=1.4, pitch_min=0, lens_min=30, lens_max=50)),
    dict(item="Pure 2-colour graphic override: gold on crimson-black, no mid-tones", src="lighting", visual=True),
    dict(item="Explosive transformation rush reads at thumbnail size", src="vfx", visual=True),
]
VISUAL = {6: "partial: flat gold silhouette, burst lines and white-gold shards on black with no mid-tones; the crimson arena crushes to pure black, so it is gold-on-black rather than gold-on-crimson",
          7: "partial: the arms-raised flash with radial burst reads instantly at thumbnail, but the pitch-black foreground debris is invisible against the black ground and only shows where it cuts the burst lines"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.0, 0.005), horizon=(0.12, 0.01, 0.02), ground=(0.02, 0.0, 0.0), strength=1.0)
    gold = k.emission("gold_flat", (1.0, 0.6, 0.06), 1.4)
    gold_line = k.emission("gold_line", (1.0, 0.55, 0.05), 1.6)
    core = k.emission("gold_core", (1.0, 0.9, 0.55), 5.0)
    black = k.mat("pitch", (0.005, 0.003, 0.003), rough=1.0, spec=0.0)
    # arena: crimson-black ground and a ring of dark pillars / tiered wall
    k.ground(size=400, c1=(0.06, 0.005, 0.008), c2=(0.1, 0.01, 0.012), scale=0.3, bump=0.0)
    crim = k.mat("arena_wall", (0.16, 0.012, 0.02), rough=0.9)
    P = []
    for i in range(22):
        a = math.radians(-70 + i * 140 / 21)
        x, y = math.sin(a) * 26, 6 + math.cos(a) * 26
        P.append(k.cyl(f"col{i}", 0.9, 16, (x, y, 8), crim, seg=10))
    P.append(k.cyl("tiers", 30, 5, (0, 6, 2.5), crim, seg=64))
    arena = k.join(P, "arena"); k.tag(arena, "arena")
    k.light("POINT", (0, 3, 4), color=(1.0, 0.2, 0.08), energy=700, size=2)

    # Karna as a solid flat-gold silhouette
    h = k.hero("karna", (0, 6, 0), face=8, pose_name="arms_raised", scale=1.05, silhouette=gold)
    # radial impact-burst lines behind him (gold ink spikes on the arena wall plane)
    rnd = random.Random(2)
    c = Vector((0, 7.5, 1.5))
    B = []
    for i in range(56):
        a = 2 * math.pi * i / 56 + rnd.uniform(-0.05, 0.05)
        d = Vector((math.cos(a), 0, math.sin(a)))
        r0, r1 = rnd.uniform(2.6, 3.4), rnd.uniform(9, 22)
        B.append(k.ribbon(f"burst{i}", [c + d * r0, c + d * r1], [rnd.uniform(0.18, 0.42), 0.0], gold_line, up=(0, 1, 0)))
    bo = k.join(B, "burst"); bo.visible_shadow = False
    k.tag(bo, "burst")
    ring = k.torus("aura_ring", 2.3, 0.03, (0, 7.2, 1.3), gold_line, rot=(90, 0, 0), seg=96, minor=6)
    ring.visible_shadow = False
    k.tag(ring, "burst")
    # sharp spark shards: thin triangles flying out from his body
    S = []
    for i in range(70):
        dirn = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 0.2), rnd.uniform(-0.4, 1))).normalized()
        p0 = Vector((0, 6, 1.2)) + dirn * rnd.uniform(1.1, 3.0)
        L = rnd.uniform(0.3, 0.9)
        S.append(k.ribbon(f"shard{i}", [p0, p0 + dirn * L], [rnd.uniform(0.04, 0.1), 0.0], core if i % 3 == 0 else gold,
                          up=(0, 1, 0)))
    so = k.join(S, "shards"); so.visible_shadow = False
    k.tag(so, "shards")
    # pitch-black foreground debris: jagged chunks hurled past the lens
    D = []
    for i in range(18):
        side = -1 if i % 2 else 1
        d = rnd.uniform(1.3, 3.2)          # distance in front of the lens (camera at y=-0.2)
        p = Vector((0.2 + side * rnd.uniform(0.3, 0.5) * d, -0.2 + d, 0.6 + rnd.uniform(-0.28, 0.22) * d))
        o = k.cyl(f"deb{i}", rnd.uniform(0.03, 0.06) * d, rnd.uniform(0.11, 0.26) * d, tuple(p), black, seg=rnd.choice((3, 4, 5)), r2=0.0,
                  smooth=False, rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180)))
        D.append(o)
    D.append(k.box("rubble_l", (1.0, 0.7, 0.95), (-0.55, 1.4, 0.0), black, rot=(10, 20, 30)))
    D.append(k.box("rubble_r", (0.9, 0.8, 1.0), (1.0, 1.5, 0.0), black, rot=(-15, 5, -25)))
    do = k.join(D, "debris"); k.tag(do, "debris")
    k.camera((0.2, -0.2, 0.6), (0, 6, 1.3), lens=38)
    k.post(bloom=0.15, bloom_threshold=3.0, posterize=5, contrast=14, saturation=1.3, vignette=0.35)
