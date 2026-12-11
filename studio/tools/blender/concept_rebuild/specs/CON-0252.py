"""CON-0252 Rudra-force awakening (comic-mythic): Arjuna surging forward in deep space, a crackling jade-emerald
lightning aura outlining him, spiral galaxies and floating asteroids around, warm galaxy-core glow behind; tilted frame."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Rudra Surge among the Galaxies"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero lunging forward, medium-wide action portrait (Rudra-force surge)", src="description / camera_plan", tags=["hero"], min=0.05),
    dict(item="Crackling jade-emerald lightning aura and energy arcs around him", src="lighting / vfx", tags=["aura"], min=0.02),
    dict(item="Spiral galaxies framing the figure", src="description", tags=["galaxies"], min=0.02),
    dict(item="Floating asteroids", src="description", tags=["asteroids"], min=0.01),
    dict(item="Tilted heroic action framing", src="camera_plan", cam=dict(z_max=3.0)),
    dict(item="Electric jade-emerald aura vs deep violet-indigo space, warm nebula-gold core, crimson accents", src="lighting / palette", visual=True),
    dict(item="Stylized comic-book digital-painting look with bold energy arcs", src="style", visual=True),
]
VISUAL = {5: "partial: electric jade aura and arcs against near-black violet space with a warm gold galaxy core top right; no giant disc any more, but space is mostly black (little violet nebula) and asteroids barely read", 6: "partial: posterized cel/ink comic read with bold crackling arcs, but the bolt cage is dense and hides much of the lunging figure"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(252)
    k.render_setup(samples=16, style="3d", exposure=0.1)
    k.world_sky(zenith=(0.02, 0.0, 0.05), horizon=(0.06, 0.02, 0.1), strength=1.0, stars=0.8)
    cam = Vector((0.6, -4.3, 1.4))
    # nebula wall behind: violet-indigo with a warm core region
    neb = k.mat_noise("nebula", (0.02, 0.005, 0.06), (0.16, 0.05, 0.25), scale=0.12, rough=1.0, bump=0.0)
    k.tag(k.plane("space_bg", 120, 70, (0, 40, 5), neb, rot=(90, 0, 0)), "space")
    gal = [a4.spiral_galaxy(k, (4.6, 12, 2.6), 4.2, cam, color=(0.6, 0.4, 1.0), core=(1.0, 0.8, 0.45), strength=3.0, name="galaxy_a"),
           a4.spiral_galaxy(k, (-5.0, 14, 0.6), 3.6, cam, color=(0.3, 0.9, 0.7), core=(1.0, 0.75, 0.4), strength=2.5, name="galaxy_b"),
           k.sphere("core_glow", 1.2, (4.6, 12.5, 2.6), k.glow_falloff("core_glow_m", (1.0, 0.6, 0.2), 1.5, 2.5), seg=32)]
    for o in gal:
        if o is not None:
            k.tag(o, "galaxies")
    # asteroids
    rock = k.mat_noise("asteroid", (0.03, 0.025, 0.03), (0.14, 0.11, 0.1), scale=3, rough=0.9, bump=0.8)
    ast = []
    for i in range(16):
        p = (rnd.uniform(-7, 7), rnd.uniform(3, 18), rnd.uniform(-2, 6))
        if abs(p[0]) < 2 and p[1] < 8:
            continue
        o = k.sphere(f"asteroid{i}", rnd.uniform(0.2, 0.9), p, rock, seg=16, scale=(1.3, 1.0, 0.8))
        k.displace(o, strength=0.25, size=0.3, seed=i)
        ast.append(o)
    for o in ast:
        k.tag(o, "asteroids")
    # the hero, lunging toward camera
    h = k.hero("arjuna", (0, 0, 0), -15, "braced", tag_name="hero")
    h.rig.rotation_euler[0] = math.radians(-12)
    # jade lightning aura: jagged emissive bolts round him + halo + glow
    jade = k.emission("jade_bolt", (0.2, 1.0, 0.55), 9)
    au = []
    for i in range(34):
        a = rnd.uniform(0, 2 * math.pi)
        c = Vector((0, 0.1, 1.0))
        pts = []
        r = rnd.uniform(0.35, 0.7)
        for j in range(7):
            t = j / 6
            ang = a + t * rnd.uniform(0.6, 1.4)
            pts.append(c + Vector((math.cos(ang) * (r + 0.35 * t) + rnd.uniform(-0.12, 0.12), rnd.uniform(-0.2, 0.2),
                                   math.sin(ang) * (r + 0.6 * t) * 1.3 + rnd.uniform(-0.12, 0.12))))
        au.append(k.ribbon(f"bolt{i}", pts, [0.04] * 7, jade, up=(0, 1, 0)))
    for o in au:
        k.tag(o, "aura")
    k.light("POINT", (0, -0.6, 1.2), color=(0.2, 1.0, 0.55), energy=400, size=0.5)
    k.light("POINT", (1.5, 2.0, 2.5), color=(1.0, 0.6, 0.25), energy=500, size=0.5)
    k.camera(tuple(cam), (0, 0, 1.05), lens=35, roll=-14)
    k.post(posterize=10, ink=0.7, bloom=0.5, bloom_threshold=1.2, vignette=0.35, saturation=1.3, contrast=14)
