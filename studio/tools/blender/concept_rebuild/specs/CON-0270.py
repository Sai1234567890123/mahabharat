"""CON-0270 Vanaparva night encounter, final beat of the breakdown: low wide behind-hero framing of a lone Krishna on a
dark fog-filled cliff meadow of pale white flowers, golden mantra-yantra spell circles glowing on the ground around
him, and the colossal rakshasa Kirmira rising out of the fog beyond, its cyan eyes and core burning through the haze.
Moonlit slate-indigo fog, 3D lookdev."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Kirmira Rises over the Night Meadow"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone small hero seen from behind in the foreground meadow", src="description / camera", tags=["hero"], min=0.006, where="center"),
    dict(item="Colossal rakshasa silhouette rising from the fog", src="description / style", tags=["monster"], min=0.08),
    dict(item="Glowing golden mantra-yantra spell circles on the ground", src="vfx / lighting", tags=["runes"], min=0.01),
    dict(item="Dark meadow of pale white flowers", src="camera / palette", tags=["flowers"], min=0.01),
    dict(item="Cyan bioluminescent monster eyes and core glow", src="lighting / vfx", tags=["monster_glow"], min=0.0008),
    dict(item="Low wide behind-hero framing", src="camera", cam=dict(z_max=2.2, lens_max=30)),
    dict(item="Dark moonlit fog lit by amber rune circles and cyan monster glow", src="lighting", visual=True),
    dict(item="Charcoal-navy fog, silver-white flowers, amber-gold runes, icy cyan highlights", src="palette", visual=True),
]
VISUAL = {6: "pass: dark slate-indigo fog and a moonlit haze, the amber rune circles and the hovering summoning disc light Krishna from in front, cyan eyes, chest core and halo burn through the fog behind the giant; the summoning disc is a bit too bright and flat",
          7: "partial: charcoal-navy fog, amber-gold runes and icy cyan accents read; the meadow flowers are dim grey specks rather than silver-white, and the rakshasa is a blocky primitive silhouette (cylinder arms, sphere head), not a bioluminescent creature design"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(270)
    k.render_setup(samples=20, style="3d", exposure=0.3)
    k.world_sky(zenith=(0.012, 0.016, 0.035), horizon=(0.09, 0.1, 0.16), ground=(0.02, 0.02, 0.03), strength=1.0,
                sun_dir=Vector((0.3, 1, 0.35)).normalized(), sun_color=(0.6, 0.7, 1.0), sun_glow=1.5, glow_size=0.05)
    k.sun(azimuth=200, elevation=25, color=(0.55, 0.65, 1.0), strength=0.35)
    k.ground(c1=(0.02, 0.025, 0.03), c2=(0.05, 0.055, 0.06), scale=1.2, rough=0.95, bump=0.4)
    # basalt cliffs either side, framing the meadow toward the monster
    rock = k.mat_noise("basalt", (0.02, 0.022, 0.03), (0.06, 0.06, 0.075), scale=2, rough=0.8, bump=0.6)
    k.mountains((-60, 140, 0), 120, 45, depth=10, m=rock, seed=3, name="cliffL", peaks=5)
    k.mountains((70, 150, 0), 120, 50, depth=10, m=rock, seed=4, name="cliffR", peaks=5)
    k.grass((0, 30), (30, 30), n=5000, h=(0.2, 0.55), m=k.mat("meadow", (0.02, 0.03, 0.03), rough=0.9), seed=1)
    fl = k.mat("flower_white", (0.8, 0.82, 0.88), rough=0.5, emit=(0.6, 0.75, 1.0), emit_strength=0.15)
    k.tag(a4.flower_meadow(k, (0, 22), (22, 20), 1800, fl, r=(0.03, 0.07), seed=2), "flowers")
    # Krishna, small, seen from behind (faces +Y toward the giant)
    k.hero("krishna", (0.6, 7.0, 0), face=180, pose_name="braced", tag_name="hero")
    # concentric golden spell circles on the ground around and ahead of him
    gold = (1.0, 0.62, 0.18)
    for i, (c, r) in enumerate((((0.6, 7.0, 0.04), 3.4), ((-4.5, 17, 0.04), 2.4), ((6, 22, 0.04), 2.0))):
        k.tag(k.halo(c, r, color=gold, strength=4, face_to=(c[0], c[1], 10), rings=2, name=f"rune{i}", rays=12), "runes")
        k.tag(a4.chakra(k, (c[0], c[1], 0.05), r * 0.4, (c[0], c[1], 10), color=gold, strength=6, teeth=12, name=f"yantra{i}"),
              "runes")
    k.light("POINT", (0.6, 7.0, 0.6), color=gold, energy=250, size=1.0)
    # a vertical rotating rune disc hovering ahead of him (the summoning circle)
    k.tag(a4.chakra(k, (0.6, 11.5, 2.6), 1.7, (0.6, -1.5, 1.4), color=gold, strength=2.2, teeth=24, name="summon"), "runes")
    k.tag(k.halo((0.6, 11.6, 2.6), 2.4, color=gold, strength=1.2, face_to=(0.6, -1.5, 1.4), rings=2, name="summon_ring"), "runes")
    # colossal rakshasa rising from the fog
    skin = k.mat_noise("rakshasa", (0.01, 0.012, 0.02), (0.035, 0.04, 0.06), scale=3, rough=0.6, bump=0.6)
    M = Vector((0, 85, 0))
    P = [k.cyl("m_body", 11, 34, tuple(M), skin, seg=20, r2=14),
         k.sphere("m_chest", 1.0, tuple(M + Vector((0, 0, 38))), skin, scale=(19, 10, 10)),
         k.sphere("m_head", 6.5, tuple(M + Vector((0, -2, 52))), skin, scale=(1.0, 0.9, 1.1))]
    for sx in (-1, 1):
        P.append(k.cyl(f"m_horn{sx}", 1.6, 13, tuple(M + Vector((sx * 4, -1, 56))), skin, r2=0.1, rot=(0, sx * 35, 0)))
        P.append(a4.tube(k, [M + Vector((sx * 17, 0, 40)), M + Vector((sx * 31, -6, 28)), M + Vector((sx * 30, -12, 50))],
                         4.5, 3.0, skin, name=f"m_arm{sx}"))
        P.append(k.sphere(f"m_hand{sx}", 4.0, tuple(M + Vector((sx * 30, -12, 52))), skin, scale=(1.0, 0.8, 1.3)))
    for o in P:
        k.tag(o, "monster")
    cy = k.emission("cyan_eye", (0.3, 0.95, 1.0), 25)
    for sx in (-1, 1):
        k.tag(k.sphere(f"m_eye{sx}", 0.9, tuple(M + Vector((sx * 2.4, -7.6, 53))), cy, seg=12, scale=(1.4, 0.6, 0.7)), "monster_glow")
    k.tag(k.sphere("m_core", 2.2, tuple(M + Vector((0, -10.5, 38))), k.emission("cyan_core", (0.3, 0.9, 1.0), 12), seg=16), "monster_glow")
    k.tag(k.disc("m_halo", 24, tuple(M + Vector((0, 10, 48))), k.glow_falloff("m_halo_m", (0.3, 0.85, 1.0), 0.5, 2.5),
                 rot=(90, 0, 0)), "monster_halo")
    # fog banks: soft lavender glow cards low over the meadow and around the giant's legs
    for i in range(7):
        y = 20 + i * 11
        k.disc(f"fog{i}", 30 + i * 4, (rnd.uniform(-8, 8), y, 1.5 + i * 0.8),
               a4.soft_glow(f"fog{i}_m", (0.3, 0.32, 0.45), 0.35, 1.2, noise=0.6), rot=(90, 0, 0)).scale = (1.6, 0.25, 1)
    k.tag(k.motes((0, 12, 2), (8, 8, 2), n=120, r=(0.02, 0.04), color=gold, strength=8, seed=3, name="sparks"), "sparks")
    k.camera((-0.6, -1.5, 1.4), (0.6, 40, 12), lens=24)
    k.post(mist=(15, 120, (0.16, 0.17, 0.26), 0.55), bloom=0.6, bloom_threshold=1.0, vignette=0.35, contrast=8, saturation=1.05)
