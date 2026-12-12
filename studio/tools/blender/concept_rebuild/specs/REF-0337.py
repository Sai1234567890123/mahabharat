"""REF-0337 end beat as a Mahabharata frame (9:16): Kamyaka forest at night. Arjuna, seen from behind
on a misty meadow of pale white flowers, raises his arms and summons nine glowing amber rune circles (an astra
mandala) against a giant horned rakshasa (Hidimba's kin) rising out of the fog, its ribcage and eyes glowing icy cyan.
Low wide behind-hero framing, dark navy fog lit by the warm rune light."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Astra Mandala against the Rakshasa"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero summoning, seen from behind in the foreground", src="end_beats / camera_angle", tags=["hero"], min=0.02),
    dict(item="Nine glowing amber-orange rune circles", src="end_beats / vfx", tags=["runes"], min=0.02),
    dict(item="Giant horned shadow monster rising beyond", src="end_beats / middle_beats", tags=["rakshasa"], min=0.05),
    dict(item="Icy cyan glowing ribcage and eyes on the monster", src="middle_beats / lighting", tags=["cyan"], min=0.002),
    dict(item="Night meadow of pale silver-white flowers", src="art_style / palette", tags=["flowers"], min=0.01, where="bottom"),
    dict(item="Dark misty fog banks", src="lighting / atmosphere", tags=["fog"], min=0.05),
    dict(item="Low wide behind-hero framing looking out across the meadow", src="camera_angle", cam=dict(z_max=1.8, lens_max=28)),
    dict(item="Dark moonlit fog lit mainly by warm amber runes plus cyan monster glow; charcoal-navy, silver-white, amber-gold, icy cyan", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: charcoal-navy night, warm amber rune mandala rimming the hero, icy cyan ribcage and eyes, silver-white flower specks all read; the monster silhouette is faint against the fog, the horns and wings barely show, and the top third is empty black"}


def build(k):
    import bpy
    import _agent2 as A
    import _agent4 as a4
    rnd = random.Random(337)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.006, 0.014), horizon=(0.06, 0.08, 0.12), ground=(0.01, 0.012, 0.015), strength=1.0, stars=0.4)
    k.sun(azimuth=200, elevation=25, color=(0.55, 0.65, 0.9), strength=0.35)
    k.ground(size=500, c1=(0.015, 0.025, 0.02), c2=(0.03, 0.045, 0.035), scale=0.5, bump=0.4)
    cam = Vector((0.9, -4.5, 1.1))
    h = k.hero("arjuna", (0, 0, 0), face=180, pose_name="arms_raised", tag_name="hero")
    # nine rune circles: one big mandala ahead of him + eight smaller ones in an arc
    rm = k.emission("rune_m", (1.0, 0.55, 0.12), 5)
    rm2 = k.emission("rune_m2", (1.0, 0.75, 0.3), 3)

    def rune(c, R, name):
        P = [k.torus(name + "_o", R, 0.03 * R, tuple(c), rm, rot=(90, 0, 0), seg=96, minor=6),
             k.torus(name + "_i", R * 0.72, 0.02 * R, tuple(c), rm2, rot=(90, 0, 0), seg=96, minor=6)]
        for t in range(16):
            a = 2 * math.pi * t / 16
            p = Vector(c) + Vector((math.cos(a) * R * 0.86, 0, math.sin(a) * R * 0.86))
            P.append(k.box(f"{name}_g{t}", (0.035 * R, 0.01, 0.12 * R), tuple(p), rm2, rot=(0, -math.degrees(a), 0)))
        for t in range(6):
            a = 2 * math.pi * t / 6
            p0 = Vector(c) + Vector((math.cos(a) * R * 0.72, 0, math.sin(a) * R * 0.72))
            p1 = Vector(c) + Vector((math.cos(a + 2 * math.pi / 3) * R * 0.72, 0, math.sin(a + 2 * math.pi / 3) * R * 0.72))
            P.append(k.ribbon(f"{name}_s{t}", [tuple(p0), tuple(p1)], [0.02 * R, 0.02 * R], rm2, up=(0, 1, 0)))
        o = k.join(P, name)
        o.visible_shadow = False
        return o
    k.tag(rune(Vector((0, 3.0, 2.2)), 1.25, "rune0"), "runes")
    for i in range(8):
        a = math.radians(-70 + 140 * i / 7)
        c = Vector((math.sin(a) * 2.9, 4.0 + math.cos(a) * 0.5, 1.9 + math.cos(a) * 1.6))
        k.tag(rune(c, rnd.uniform(0.45, 0.65), f"rune{i + 1}"), "runes")
    # giant horned rakshasa in the fog
    dark = k.mat("rak_skin", (0.02, 0.022, 0.03), 0.8)
    J = dict(pelvis=(0, 0, 0.95), chest=(0, 0, 1.45), head=(0, -0.05, 1.78), sL=(0.3, 0, 1.5), eL=(0.6, -0.15, 1.2), hL=(0.7, -0.35, 0.95),
             sR=(-0.3, 0, 1.5), eR=(-0.6, -0.15, 1.2), hR=(-0.7, -0.35, 0.95), pL=(0.15, 0, 0.9), kL=(0.22, -0.05, 0.5), fL=(0.25, 0, 0.05),
             pR=(-0.15, 0, 0.9), kR=(-0.22, -0.05, 0.5), fR=(-0.25, 0, 0.05))
    body = a4.figure(k, J, dark, name="rak_body", s=1.0, head_r=0.15, muscle=1.6)
    P = [body]
    for s in (-1, 1):
        P.append(a4.tube(k, [(s * 0.1, -0.02, 1.88), (s * 0.3, 0, 2.05), (s * 0.38, 0.05, 2.3), (s * 0.3, 0.1, 2.45)], 0.05, 0.005, dark,
                         name=f"horn{s}", seg=8))
        P.append(k.ribbon(f"wing{s}", [(s * 0.3, 0.1, 1.6), (s * 0.9, 0.2, 2.1), (s * 1.5, 0.25, 2.0), (s * 1.8, 0.3, 1.3)],
                          [0.2, 0.6, 0.7, 0.3], dark, up=(0, 1, 0)))
    rak = k.join(P, "rakshasa")
    S = 16.0
    rak.scale = (S, S, S)
    rak.location = (1.5, 40, -2)
    k.tag(rak, "rakshasa")
    cy = k.emission("rak_cyan", (0.2, 0.9, 1.0), 6)
    base = Vector((1.5, 40, -2))
    C = [k.sphere(f"eye{s}", 0.028 * S, tuple(base + Vector((s * 0.06 * S, -0.22 * S, 1.8 * S))), cy, seg=10) for s in (-1, 1)]
    for j in range(5):
        z = (1.3 + j * 0.06) * S
        r = (0.22 - j * 0.015) * S
        rib = k.torus(f"rib{j}", r, 0.008 * S, tuple(base + Vector((0, -0.3 * S, z))), cy, rot=(90, 0, 0), seg=48, minor=6, scale=(1.1, 1, 0.5))
        C.append(rib)
    C.append(k.cyl("spine_glow", 0.012 * S, 0.5 * S, tuple(base + Vector((0, -0.3 * S, 1.15 * S))), cy, seg=8))
    for o in C:
        o.visible_shadow = False
        k.tag(o, "cyan")
    # pale flowers on the meadow
    fm = k.mat("flower_w", (0.85, 0.88, 0.92), 0.5)
    k.grass((0, 4), (8, 8), n=2500, h=(0.15, 0.4), m=k.mat("mgrass", (0.02, 0.04, 0.03), 0.9), seed=3)
    k.tag(a4.flower_meadow(k, (0, 3), (6, 6), 1200, fm, r=(0.02, 0.04), seed=1), "flowers")
    # fog banks between the hero and the monster
    for i in range(7):
        d = k.disc(f"fog{i}", rnd.uniform(10, 18), (rnd.uniform(-15, 15), rnd.uniform(14, 30), rnd.uniform(0, 5)),
                   a4.soft_glow(f"fog{i}_m", (0.18, 0.22, 0.3), 0.6, 1.3, noise=0.6), rot=(90, 0, rnd.uniform(0, 90)))
        d.visible_shadow = False
        k.tag(d, "fog")
    for i in range(4):
        d = k.disc(f"backfog{i}", rnd.uniform(20, 28), (rnd.uniform(-12, 14), rnd.uniform(55, 65), rnd.uniform(14, 34)),
                   a4.soft_glow(f"backfog{i}_m", (0.32, 0.4, 0.55), 1.3, 1.1, noise=0.5), rot=(90, 0, rnd.uniform(0, 90)))
        d.visible_shadow = False
        k.tag(d, "fog")
    # lights: warm rune glow on the hero's back and meadow, cyan glow on the monster
    k.light("POINT", (0, 2.6, 2.4), color=(1.0, 0.55, 0.15), energy=900, size=1.0)
    k.light("POINT", (0, -1.2, 2.0), color=(1.0, 0.6, 0.25), energy=150, size=0.5)
    k.light("POINT", tuple(base + Vector((0, -6, 15))), color=(0.2, 0.8, 1.0), energy=6000, size=2.0)
    k.camera(tuple(cam), (0.3, 20, 9), lens=24)
    k.post(mist=(10, 70, (0.05, 0.07, 0.11), 0.4), bloom=0.6, bloom_threshold=0.9, vignette=0.35, contrast=10, saturation=1.05)
