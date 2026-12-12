"""REF-0411 as a Mahabharata frame (9:16): night war-camp astra invocation on a moonlit shore. Arjuna (rig) stands
on wet coastal rocks in low-angle profile at full draw of the golden Gandiva, aiming out over dark rolling surf; a
glowing golden arrow trail skims the waves toward the full moon. Behind him a torch-lit Pandava host waits on the
rocky spit. Cool silver-blue moonlight on the sea against warm orange torchlight on the army and hero."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Arjuna's night astra on the moonlit shore"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna at full draw on the coastal rocks, low-angle medium-full", src="middle_beats / shot_scale",
         tags=["arjuna"], min=0.03),
    dict(item="Torch-lit army massed behind him on the shore", src="start_beats / blender_tasks", tags=["army"], min=0.015),
    dict(item="Flickering torches across the army", src="lighting / atmosphere", tags=["torches"], min=0.002),
    dict(item="Dark rolling ocean with white surf", src="start_beats / palette", tags=["ocean"], min=0.12),
    dict(item="Full moon over the sea", src="lighting / palette", tags=["moon"], min=0.002),
    dict(item="Low-angle hero shot", src="camera_angle", cam=dict(pitch_min=2, z_max=1.6)),
    dict(item="Dual-temperature night: silver-blue moonlit waves vs orange torchlight on army and hero", src="lighting / palette",
         visual=True),
    dict(item="Glowing golden arrow energy trail skimming the waves, drifting torch sparks", src="vfx_elements / end_beats",
         visual=True),
]
VISUAL = {
    6: "partial: cool moon glitter on the navy sea vs warm orange torches and a warm rim on Arjuna read; the hero rock reads as a smooth plinth with a white foam ring, and the top third is near-black sky",
    7: "pass: bright golden arrow trail streaks from the Gandiva out over the waves toward the moon, orange sparks drift above the torches",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    import _agent4 as A4
    rnd = random.Random(411)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.035, 0.085), horizon=(0.08, 0.12, 0.2), ground=(0.005, 0.008, 0.015), strength=1.0,
                stars=0.6)
    k.sun(azimuth=200, elevation=22, color=(0.6, 0.72, 1.0), strength=1.2)
    # sea: dark navy, rough enough to break the moon glitter into a band
    sea = k.mat_noise("sea", (0.004, 0.01, 0.025), (0.02, 0.04, 0.08), scale=3.0, rough=0.2, bump=0.5)
    k.tag(k.plane("ocean", 600, 600, (0, 250, -0.3), sea), "ocean")
    foam = k.mat_noise("foam", (0.5, 0.55, 0.6), (0.85, 0.9, 0.95), scale=6, rough=0.6, bump=0.3)
    for i in range(7):                    # breaking surf lines
        y = 6 + i * 5 + rnd.uniform(-1, 1)
        f = k.ribbon(f"surf{i}", [(x, y + 0.6 * math.sin(x * 0.3 + i), -0.25) for x in range(-30, 31, 3)],
                     [0.35 - 0.03 * i] * 21, foam, up=(0, 0, 1))
        k.tag(f, "ocean")
    # rocks: hero rock in front, rocky spit along the left for the army
    rock = k.mat_noise("wet_rock", (0.02, 0.02, 0.025), (0.07, 0.065, 0.06), scale=3, rough=0.55, bump=0.8)
    k.tag(A4.rock_mass(k, "hero_rock", (0, 0, -0.6), (0.95, 0.9, 1.5), rock, disp=0.2, size=1.0, seed=1, flat_top=0.8), "rocks")
    k.tag(k.torus("rock_foam", 1.05, 0.12, (0, 0, -0.28), foam, scale=(1, 1, 0.3)), "ocean")   # surf breaking on his rock
    for i in range(6):
        k.tag(A4.rock_mass(k, f"spit{i}", (-1.5 - i * 0.6, 5 + i * 2.6, -0.8), (3.2, 2.2, 1.4), rock, disp=0.4, seed=10 + i,
                           seg=32, flat_top=0.6), "rocks")
    # army on the spit: silhouette soldiers with torches held high
    dark = k.mat("army_dark", (0.02, 0.015, 0.012), 0.7)
    flame = k.emission("torch_flame", (1.0, 0.5, 0.12), 12.0)
    pole = k.mat("pole", (0.05, 0.03, 0.02), 0.8)
    n = 0
    for row in range(4):
        y = 5.5 + row * 3.0
        x0 = 0.8 - row * 0.5
        for j in range(6):
            x = x0 - j * 1.1 + rnd.uniform(-0.3, 0.3)
            yy = y + rnd.uniform(-0.6, 0.6)
            fig, hand = A.torch_bearer(k, (x, yy, 0.1), dark, face=rnd.uniform(-40, 10), h=1.75, seed=n, name=f"warrior{n}")
            k.tag(fig, "army")
            if n % 2 == 0:
                p, fl = A.mashal(k, (hand.x, hand.y, hand.z + 0.35), pole, flame, h=0.9, name=f"torch{n}",
                                 light=(n % 4 == 0), energy=80)
                k.tag(p, "army")
                k.tag(fl, "torches")
            n += 1
    k.soldier_line(-8, 2, 19, 10, kind="krk_pandava_archer", m=dark, seed=3, face=200, tag_name="army")
    k.tag(k.motes((-2, 10, 3.0), (4, 6, 1.5), n=160, r=(0.01, 0.025), color=(1.0, 0.55, 0.15), strength=10, seed=2,
                  name="sparks"), "torches")
    # moon
    k.tag(k.sphere("moon", 14, (150, 330, 105), k.emission("moon_m", (0.85, 0.9, 1.0), 8.0), seg=24), "moon")
    # hero: full draw firing to screen right (+X), out over the sea
    h = k.hero("arjuna", (0.0, 0.0, 0.62), face=0, pose_name="bow_full_draw", tag_name="arjuna")
    grip, sp = A.drawn_bow(k, h, tag_name="arjuna")
    k.light("POINT", (-1.6, -0.6, 2.2), color=(1.0, 0.55, 0.2), energy=160, size=0.3)     # torchlight on his near side
    k.light("SPOT", (3.5, 4.0, 3.5), color=(0.6, 0.75, 1.0), energy=600, size=0.5, target=(0, 0, 1.6), spot=25)  # moon rim
    # glowing golden arrow + energy trail skimming the waves
    gold = k.emission("arrow_glow", (1.0, 0.72, 0.25), 5.0)
    tip = grip + Vector((0.5, 0, 0))
    k.tag(k.ribbon("arrow_head", [tuple(sp), tuple(tip)], [0.03, 0.05], gold, up=(0, 1, 0)), "trail")
    pts = [tip + Vector((1.5 * i, 0.9 * i, -0.13 * i)) for i in range(12)]
    k.tag(k.ribbon("trail", [tuple(p) for p in pts], [0.08 + 0.015 * i for i in range(12)], gold, up=(0, 1, 0)), "trail")
    k.light("POINT", tuple(tip + Vector((0.4, 0.4, 0))), color=(1.0, 0.75, 0.3), energy=40, size=0.2)
    k.camera((-0.5, -4.4, 1.1), (0.9, 2.0, 1.9), lens=32)
    k.post(bloom=0.5, bloom_threshold=1.0, vignette=0.35, saturation=1.1, contrast=10)
