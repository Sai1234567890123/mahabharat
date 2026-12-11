"""CON-0255 Indrastra ground impact on dark Kurukshetra dust: Arjuna braced at the centre of a pitch-dark arena, a
blinding white-violet lightning strike wreathing him, branching arcs tearing radially across the ground, expanding
shockwave rings, a warm orange plasma flash at the impact, sparks and lingering ash smoke. Elevated 3/4 iso camera."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Indrastra Impact: Lightning Rings on the Dark Kurukshetra Dust"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lightning-wreathed warrior at the centre of the impact (full body)", src="description", tags=["arjuna"], min=0.02),
    dict(item="Branching white-violet lightning arcs tearing radially across the ground and down from the sky", src="story_purpose / vfx", tags=["lightning"], min=0.02),
    dict(item="Radial shockwave floor rings", src="camera_plan / vfx_elements", tags=["shockwave"], min=0.03),
    dict(item="Warm orange plasma flash at the impact", src="style lighting / palette", tags=["fireball"], min=0.004),
    dict(item="Sparks and lingering ash smoke", src="vfx_elements", tags=["smoke"], min=0.03),
    dict(item="Dark Kurukshetra dust arena floor", src="story_purpose", tags=["ground"], min=0.25),
    dict(item="Elevated three-quarter isometric camera", src="camera_plan", cam=dict(z_min=4.0, pitch_max=-20)),
    dict(item="Pitch-dark arena lit only by blinding cyan-white / electric-violet arcs with an orange-magenta impact flash", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: violet-white branching arcs radiating over shockwave rings with an orange-magenta plasma flash and sparks around braced Arjuna; but bloom and ring glows wash the arena into pale lilac instead of pitch-dark charcoal, smoke reads as soft lilac lumps"}


def bolt(k, p0, p1, m, rnd, name, jag=0.35, segs=10, w=0.05, branches=2):
    from mathutils import Vector
    p0, p1 = Vector(p0), Vector(p1)
    pts = []
    for i in range(segs + 1):
        t = i / segs
        p = p0.lerp(p1, t)
        if 0 < i < segs:
            p += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1) * 0.3)) * jag * (p1 - p0).length / segs * 2
        pts.append(p)
    out = [k.ribbon(name, pts, [w * (1 - 0.6 * i / segs) for i in range(segs + 1)], m, up=(0, 0, 1))]
    for b in range(branches):
        j = rnd.randint(2, segs - 2)
        d = (p1 - p0).normalized()
        side = Vector((-d.y, d.x, 0)) * rnd.choice((-1, 1))
        q1 = pts[j] + (d + side * rnd.uniform(0.6, 1.2)).normalized() * (p1 - p0).length * rnd.uniform(0.2, 0.4)
        out += bolt(k, pts[j], q1, m, rnd, f"{name}_b{b}", jag, max(4, segs // 2), w * 0.6, 0)
    return out


def build(k):
    rnd = random.Random(255)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.003, 0.002, 0.006), horizon=(0.01, 0.006, 0.015), strength=0.5)
    gm = k.mat_noise("dark_dust", (0.012, 0.011, 0.012), (0.05, 0.045, 0.045), scale=0.8, rough=0.95, bump=0.6)
    k.tag(k.plane("arena", 80, 80, (0, 0, 0), gm), "ground")
    k.hero("arjuna", (0, 0, 0), -20, "braced", tag_name="arjuna")
    core = k.emission("bolt_white", (0.85, 0.9, 1.0), 40)
    vio = k.emission("bolt_violet", (0.55, 0.25, 1.0), 25)
    li = []
    # sky strike down onto him and his aura
    li += bolt(k, (0.4, 1.0, 14), (0.05, 0.05, 1.9), core, rnd, "strike", jag=0.5, segs=14, w=0.09, branches=3)
    # radial ground arcs
    for i in range(14):
        a = 2 * math.pi * i / 14 + rnd.uniform(-0.15, 0.15)
        L = rnd.uniform(4, 9)
        li += bolt(k, (math.cos(a) * 0.6, math.sin(a) * 0.6, 0.05), (math.cos(a) * L, math.sin(a) * L, 0.05),
                   core if i % 3 == 0 else vio, rnd, f"arc{i}", jag=0.45, segs=9, w=0.16, branches=2)
    # wreath arcs around the body
    for i in range(5):
        a = rnd.uniform(0.5, 3.0)
        z0 = rnd.uniform(0.2, 1.6)
        li += bolt(k, (math.cos(a) * 0.5, math.sin(a) * 0.5, z0), (math.cos(a + 1.5) * 0.6, math.sin(a + 1.5) * 0.6, z0 + rnd.uniform(-0.6, 0.6)),
                   vio, rnd, f"wreath{i}", jag=0.4, segs=6, w=0.025, branches=0)
    for o in li:
        k.tag(o, "lightning")
    for o in k.shock_rings((0, 0, 0.03), (2.4, 4.2, 6.2), color=(0.6, 0.35, 1.0), strength=10, thick=0.05, name="shockwave"):
        k.tag(o, "shockwave")
    fb = [k.sphere("plasma_core", 0.35, (0.3, 0.7, 0.2), k.emission("plasma_m", (1.0, 0.45, 0.1), 30), scale=(1.4, 1.0, 0.6)),
          k.sphere("plasma_glow", 1.2, (0.3, 0.7, 0.3), k.glow_falloff("plasma_glow_m", (1.0, 0.3, 0.35), 3.0, 2.0), seg=24,
                   scale=(1.4, 1.2, 0.5))]
    for o in fb:
        k.tag(o, "fireball")
    sm_m = k.mat_noise("ash_smoke", (0.04, 0.035, 0.05), (0.12, 0.1, 0.13), scale=1.5, rough=1.0, bump=0.3)
    sm = []
    for i in range(22):
        a = rnd.uniform(0.3, 2 * math.pi - 0.9)
        r = rnd.uniform(4.5, 8.0)
        o = k.sphere(f"smoke{i}", rnd.uniform(0.4, 0.9), (math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.1, 0.5)), sm_m, seg=16,
                     scale=(1.4, 1.4, 0.7))
        k.displace(o, strength=0.3, size=0.4, seed=i)
        sm.append(o)
    sm.append(k.motes((0, 0, 1.2), (4, 4, 1.4), n=260, r=(0.01, 0.035), color=(1.0, 0.6, 0.25), strength=20, seed=3, name="sparks"))
    for o in sm:
        k.tag(o, "smoke")
    k.light("POINT", (0, 0.6, 2.6), color=(0.6, 0.45, 1.0), energy=2500, size=0.3)
    k.light("POINT", (0.5, -1.2, 0.8), color=(1.0, 0.45, 0.15), energy=800, size=0.3)
    k.camera((4.4, -5.3, 4.3), (0, 0, 0.85), lens=40)
    k.post(bloom=0.9, bloom_threshold=0.8, vignette=0.4, contrast=12, saturation=1.2)
