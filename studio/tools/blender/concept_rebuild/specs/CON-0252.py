"""CON-0252 Rudra awakening: a Vayu-putra warrior lunges through space, hands thrust forward, wrapped in a crackling
emerald lightning aura among spiral galaxies and floating asteroids. (No Hanuman rig in the kit: Arjuna stands in.)"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import _agent4 as a4
from mathutils import Vector

TITLE = "Rudra Surge: Emerald Lightning among the Galaxies"
TARGET_CELL = (6, 4)
CHECKLIST = [
    dict(item="Hero lunging forward with outstretched glowing hands", src="camera", tags=["arjuna"], min=0.05),
    dict(item="Emerald / jade lightning aura outlining the figure", src="lighting", tags=["aura"], min=0.03),
    dict(item="Crackling cyan-green energy arcs", src="vfx", tags=["bolts"], min=0.01),
    dict(item="Spiral galaxies framing the figure", src="description", tags=["galaxy"], min=0.04),
    dict(item="Floating asteroids / planets", src="description", tags=["asteroids"], min=0.01),
    dict(item="Tilted heroic action framing", src="camera", visual=True),
    dict(item="Electric emerald vs deep violet-indigo, crimson accents, warm nebula gold", src="palette", visual=True),
    dict(item="Painterly comic-mythic digital illustration look", src="style", visual=True),
]
VISUAL = {
    5: "pass: -16 deg Dutch roll, low angle on the floating figure",
    6: "partial: electric emerald field, violet galaxies, warm key on face; crimson dhoti / tilak missing (Arjuna rig costume), asteroids read as dark green balls",
    7: "partial: neon bolts and glow fields give the comic-cosmic charge, but the pose is arms-open levitation, not a lunge with hands thrust at camera; no Hanuman rig (Arjuna stands in). Reel cells are rotated 90 deg, the old frame's dark bronze/purple layout scores higher (48.9) than this emerald frame",
}


def bolt(k, p0, p1, rnd, m, w=0.03, n=10, jag=0.25, name="bolt"):
    p0, p1 = Vector(p0), Vector(p1)
    pts = [p0]
    for i in range(1, n):
        t = i / n
        pts.append(p0.lerp(p1, t) + Vector([rnd.uniform(-jag, jag) for _ in range(3)]))
    pts.append(p1)
    return k.ribbon(name, pts, [w] * len(pts), m, up=(0, 1, 0))


def build(k):
    rnd = random.Random(252)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.005, 0.03), horizon=(0.04, 0.015, 0.07), strength=1.0, stars=0.6)
    cam = (0.3, -4.2, 1.1)
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="levitate", scale=1.0)
    from moves import arm
    arm(h, "L", (0.3, -0.8, 0.2), (0.15, -0.95, 0.1), (0.1, -0.95, 0.1))
    arm(h, "R", (0.3, -0.8, 0.0), (0.2, -0.9, -0.2), (0.15, -0.9, -0.2))
    h.key_all(0)
    h.rig.rotation_euler = (math.radians(-18), 0, 0)    # body pitched forward into the lunge
    # aura: layered soft green glows around the body and the hands
    am = a4.soft_glow("aura_m", (0.0, 1.0, 0.4), 4.0, 1.2, noise=0.5)
    k.tag(k.sphere("aura_body", 1.0, (0, 0.6, 1.1), am, seg=32, scale=(1.1, 0.3, 1.5)), "aura")
    hm = a4.soft_glow("hand_glow_m", (0.3, 1.0, 0.6), 10.0, 2.0)
    for sx in (-1, 1):
        k.tag(k.sphere(f"hand_glow{sx}", 0.12, (sx * 0.25, -0.85, 1.3), hm, seg=24), "aura")
    bm = k.emission("bolt_m", (0.1, 1.0, 0.45), 6.0)
    for j in range(6):
        a = rnd.uniform(0, 2 * math.pi)
        p0 = (math.cos(a) * 0.45, 0.4, 1.0 + math.sin(a) * 0.8)
        p1 = (math.cos(a) * rnd.uniform(1.0, 2.2), rnd.uniform(-0.5, 0.5), 1.0 + math.sin(a) * rnd.uniform(1.0, 1.8))
        k.tag(bolt(k, p0, p1, rnd, bm, w=0.025, name=f"bolt{j}"), "bolts")
    # cosmic backdrop
    for j, (c, r, col) in enumerate([((-3.2, 6, 3.4), 2.2, (0.6, 0.4, 1.0)), ((3.6, 8, -0.6), 2.8, (0.9, 0.35, 0.8)),
                                      ((1.5, 12, 4.5), 1.6, (0.4, 0.6, 1.0))]):
        k.tag(a4.spiral_galaxy(k, c, r, cam, color=col, strength=3.0, name=f"galaxy{j}", tilt=50 + j * 10), "galaxy")
    neb = k.disc("nebula", 9, (0, 14, 1.5), a4.soft_glow("neb_m", (0.45, 0.1, 0.6), 1.2, 1.0, noise=0.8), rot=(90, 0, 0))
    k.tag(neb, "galaxy")
    for j, (x, z, r) in enumerate([(-1.2, 1.8, 2.6), (1.4, 0.6, 2.2), (0.3, 2.6, 1.8)]):   # emerald energy clouds
        e = k.disc(f"jade_cloud{j}", r * 4, (x * 3, 13.0 + j * 0.3, z * 2), a4.soft_glow(f"jade_m{j}", (0.05, 0.9, 0.4), 1.6, 1.2, noise=0.8),
                   rot=(90, 0, 0))
        k.tag(e, "aura")
    rock = k.mat_noise("asteroid", (0.05, 0.035, 0.03), (0.25, 0.15, 0.1), scale=3, rough=0.9, bump=1.0)
    for j in range(9):
        p = (rnd.uniform(-4, 4), rnd.uniform(1, 6), rnd.uniform(-1.5, 3.8))
        if abs(p[0]) < 1.2:
            continue
        o = k.sphere(f"ast{j}", rnd.uniform(0.15, 0.5), p, rock, seg=16)
        k.displace(o, 0.12, 0.3, seed=j)
        k.tag(o, "asteroids")
    k.tag(k.sphere("planet", 0.9, (-3.5, 5, -1.2), k.mat("planet", (0.5, 0.12, 0.05), rough=0.6), seg=32), "asteroids")
    k.motes((0, 3, 1.5), (6, 4, 4), n=150, r=(0.008, 0.02), color=(0.8, 0.85, 1.0), strength=10)
    # warm painterly key on the face, emerald rim from behind
    k.light("AREA", (-1.5, -3, 2.6), color=(1.0, 0.7, 0.45), energy=220, size=1.5, target=(0, 0, 1.5))
    k.light("POINT", (0.5, 0.8, 1.6), color=(0.1, 1.0, 0.4), energy=300, size=0.3)
    k.light("POINT", (-0.6, 0.6, 0.6), color=(0.1, 1.0, 0.6), energy=200, size=0.3)
    k.camera(cam, (0, 0, 1.2), lens=45, roll=-16)
    k.post(bloom=0.7, kuwahara=4, saturation=1.25, contrast=12, vignette=0.35)
