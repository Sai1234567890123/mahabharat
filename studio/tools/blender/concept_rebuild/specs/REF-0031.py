"""REF-0031 Ashwatthama's nocturnal fury power-up (reel 9:16, letterboxed like the reel): a pitch-black warrior
silhouette, low angle, powering up against a blinding cream-white core with radiating crimson-orange burst lines, molten
clouds and rising embers. Figure is the Arjuna rig in a black silhouette material standing in for Ashwatthama (no rig of
his own). Original staging, no reel character design."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ashwatthama Powers Up in the Molten Night"
TARGET_CELL = (7, 5)
CHECKLIST = [
    dict(item="Pitch-black warrior silhouette powering up centre frame", src="end_beats / palette", tags=["silhouette"], min=0.01),
    dict(item="Blinding cream-white radiant core behind the figure", src="lighting / palette", tags=["core"], min=0.02),
    dict(item="Radiating crimson-orange burst lines / energy pillars", src="vfx_elements", tags=["burst"], min=0.02),
    dict(item="Molten fiery clouds", src="atmosphere / end_beats", tags=["clouds"], min=0.05),
    dict(item="Glowing embers rising", src="atmosphere", tags=["embers"], min=0.002),
    dict(item="Low-angle power shot", src="camera_angle", cam=dict(z_max=1.4, pitch_min=2)),
    dict(item="Extreme high-contrast silhouette backlighting", src="lighting", visual=True),
    dict(item="Crimson / burnt orange / cream-white / black palette, anime cel look", src="palette / art_style", visual=True),
]
VISUAL = {6: "pass: near-black silhouette against a blinding cream core and hot ray burst", 7: "pass: crimson/orange/cream/black, posterized cel look with ink; letterboxed band like the reel. Figure is the Arjuna rig as a silhouette (no Ashwatthama rig); no spiked hair"}


def build(k):
    import math
    import _s1 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.03, 0.02), horizon=(0.9, 0.3, 0.1), ground=(0.1, 0.01, 0.0), strength=1.0)
    g = k.ground(c1=(0.05, 0.01, 0.005), c2=(0.12, 0.03, 0.01), scale=0.5)
    sil = k.emission("ash_sil", (0.004, 0.001, 0.001), 1.0)
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="power_up", silhouette=sil, tag_name="silhouette")
    S.silhouette(h, sil)
    core = [k.sphere("core", 2.2, (0, 14, 2.2), k.emission("core_m", (1.0, 0.93, 0.8), 18), seg=32, scale=(1.2, 0.2, 1.0)),
            k.sphere("core_glow", 6.0, (0, 15, 2.5), k.glow_falloff("core_glow_m", (1.0, 0.55, 0.25), 5, 1.2), seg=32)]
    S.tag_all(core, "core")
    cam_loc = Vector((0, -6.5, 0.5))
    burst = []
    import random
    rnd = random.Random(3)
    mcol = k.emission("burst_m", (1.0, 0.35, 0.12), 8)
    mhot = k.emission("burst_hot", (1.0, 0.8, 0.6), 14)
    for i in range(46):
        a = 2 * math.pi * i / 46 + rnd.uniform(-0.05, 0.05)
        r0 = rnd.uniform(2.5, 4)
        r1 = rnd.uniform(9, 22)
        p0 = Vector((math.cos(a) * r0, 16, 2.5 + math.sin(a) * r0))
        p1 = Vector((math.cos(a) * r1, 16, 2.5 + math.sin(a) * r1))
        burst.append(k.ribbon(f"ray{i}", [p0, p1], [rnd.uniform(0.15, 0.5), 0.0], mhot if i % 3 == 0 else mcol, up=(0, 1, 0)))
    S.tag_all(burst, "burst")
    cl = [S.flat_clouds((0, 22, 1.0), (18, 3, 2), n=16, r=(3, 6), c1=(0.5, 0.08, 0.03), c2=(1.0, 0.4, 0.12), seed=2, emit=2.0,
                        name="molten"),
          S.flat_clouds((0, 10, -0.5), (12, 2, 0.5), n=10, r=(1.5, 3), c1=(0.2, 0.02, 0.01), c2=(0.6, 0.12, 0.04), seed=4, emit=1.2,
                        name="molten_lo")]
    S.tag_all(cl, "clouds")
    em = S.streaks((0, 3, 3), (6, 6, 3.5), n=160, dirn=(0.1, 0, 1), length=(0.05, 0.25), width=(0.02, 0.05),
                   color=(1.0, 0.5, 0.15), strength=20, seed=6, name="embers")
    k.tag(em, "embers")
    k.light("AREA", (0, 8, 2.5), color=(1.0, 0.45, 0.2), energy=800, size=6, target=(0, 0, 1))
    cam = k.camera(tuple(cam_loc), (0, 4, 2.0), lens=30)
    S.letterbox(cam, band=0.38)
    k.post(bloom=0.25, bloom_threshold=2.0, posterize=9, ink=0.8, contrast=12, saturation=1.2)
