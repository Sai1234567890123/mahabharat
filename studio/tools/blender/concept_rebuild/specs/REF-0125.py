"""REF-0125 Kansa's dark sabha at Mathura (the reel's final throne beat, our staging): a shadowy king sits enthroned on a
stepped black dais between towering fluted columns, emerald fog glowing behind him, while a crimson-emerald vortex churns
in the open dome overhead and crimson-pink lightning crackles down between the pillars. Low-angle hero framing looking up."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kansa's Sabha: Throne beneath the Vortex"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Shadowy figure enthroned (low-angle hero shot)", src="end beats 082-100", tags=["ruler"], min=0.01),
    dict(item="Throne on a stepped dais with ivory-gold trim", src="mahabharata_application / palette", tags=["throne"], min=0.01),
    dict(item="Towering fluted stone columns", src="art_style / shot_scale", tags=["columns"], min=0.08),
    dict(item="Swirling overhead crimson-emerald vortex", src="end beats 070-081 / vfx_elements", tags=["vortex"], min=0.03),
    dict(item="Crackling crimson-pink lightning", src="vfx_elements / lighting", tags=["lightning"], min=0.003),
    dict(item="Dense emerald fog backlighting", src="lighting / atmosphere", tags=["fog"], min=0.08),
    dict(item="Low angle looking up", src="camera_angle", cam=dict(z_max=1.0, pitch_min=10)),
    dict(item="Emerald fog vs crimson-pink lightning, obsidian black, ivory-gold accents; occult gothic grandeur", src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {7: "pass: black obsidian sabha with emerald fog glowing behind the throne and between towering fluted columns, a churning crimson-and-emerald vortex in the oculus and crimson-pink lightning cracking down; the enthroned king reads only as a black silhouette merged with the throne back (no rim separation), and the vortex is a hard graphic spiral rather than smoke"}


def fluted(k, loc, h, r, m, name):
    x, y, z = loc
    P = [k.pillar(loc, h=h, r=r, m=m, bands=2, name=name + "_core")]
    for i in range(14):
        a = 2 * math.pi * i / 14
        P.append(k.cyl(f"{name}_flute{i}", r * 0.16, h * 0.92, (x + math.cos(a) * r * 0.98, y + math.sin(a) * r * 0.98, z + r * 1.3), m, seg=6))
    return k.join(P, name)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(125)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.02, 0.01), horizon=(0.02, 0.08, 0.04), ground=(0.0, 0.0, 0.0), strength=0.6)
    k.ground(size=200, c1=(0.015, 0.02, 0.018), c2=(0.04, 0.05, 0.045), scale=1.0, bump=0.1)
    stone = k.mat_noise("stone_m", (0.05, 0.06, 0.055), (0.14, 0.16, 0.15), scale=1.5, rough=0.45, bump=0.4)
    gold = k.mat("gold_m", (0.95, 0.8, 0.5), 0.3, metal=1.0)
    # two rows of towering fluted columns receding toward the throne, ring beam overhead with the open oculus
    C = []
    for side in (-1, 1):
        for j, y in enumerate((6, 10, 14)):
            C.append(fluted(k, (side * 3.6, y, 0), 15, 0.55, stone, f"col{side}_{j}"))
    for a in range(10):   # circular colonnade ring behind the throne
        ang = math.radians(200 + a * 14)
        C.append(fluted(k, (math.cos(ang) * 7, 18 + math.sin(ang) * -4 + 4, 0), 15, 0.5, stone, f"ring{a}"))
    k.tag(k.join(C, "columns"), "columns")
    beam = k.torus("ring_beam", 6, 0.8, (0, 10, 17.5), stone, seg=64, minor=10, scale=(0.8, 1.1, 1))
    k.tag(beam, "columns")
    # dais and throne
    T = [k.box(f"step{i}", (5 - i * 1.1, 3.4 - i * 0.6, 0.3), (0, 10.5 + i * 0.25, 0.15 + i * 0.3), stone) for i in range(3)]
    T += [k.box("seat", (1.4, 1.0, 0.5), (0, 11.2, 1.15), stone),
          k.box("back", (1.6, 0.3, 3.2), (0, 11.75, 2.5), stone),
          k.cyl("back_spire", 0.5, 1.3, (0, 11.75, 4.1), stone, seg=8, r2=0.0),
          k.box("arm_L", (0.25, 1.0, 0.45), (-0.8, 11.2, 1.55), stone), k.box("arm_R", (0.25, 1.0, 0.45), (0.8, 11.2, 1.55), stone)]
    k.tag(k.join(T, "throne"), "throne")
    trim = [k.box("trim_back", (1.75, 0.05, 0.08), (0, 11.58, 4.0), gold), k.torus("trim_halo", 0.75, 0.05, (0, 11.58, 3.2), gold, rot=(90, 0, 0)),
            k.box("trim_L", (0.3, 1.05, 0.06), (-0.8, 11.2, 1.8), gold), k.box("trim_R", (0.3, 1.05, 0.06), (0.8, 11.2, 1.8), gold)]
    k.tag(k.join(trim, "trim"), "throne")
    # the king: one rigged hero, seated, re-skinned to obsidian shadow so only rims read
    h = k.hero("karna", (0, 10.95, 0.9), face=0, pose_name="seated", tag_name="ruler")
    A.reskin_hero(h, k.mat("shadow_m", (0.02, 0.02, 0.025), 0.35, spec=0.6))
    # emerald fog behind and around the throne (cheap glow masses, no volume)
    fm = k.glow_falloff("fog_m", (0.15, 0.95, 0.45), 0.9, 1.6)
    F = [k.sphere(f"fog{i}", rnd.uniform(2.5, 5), (rnd.uniform(-8, 8), rnd.uniform(13, 24), rnd.uniform(0, 7)), fm, seg=16,
                  scale=(1.6, 1.0, 1.0)) for i in range(14)]
    F += [k.sphere(f"floorfog{i}", rnd.uniform(1.0, 1.8), (rnd.choice((-1, 1)) * rnd.uniform(1.8, 3.5), rnd.uniform(8, 12), 0.1), fm,
                    seg=16, scale=(2, 1.2, 0.25)) for i in range(6)]   # kept off the camera (it sat inside them: green wash)
    fo = k.join(F, "fog"); fo.visible_shadow = False
    k.tag(fo, "fog")
    k.light("POINT", (0, 18, 3), color=(0.2, 1.0, 0.45), energy=6000, size=3)
    # vortex in the oculus: spiral arms of crimson and emerald light
    for arm in range(6):
        col = (1.0, 0.1, 0.25) if arm % 2 else (0.2, 1.0, 0.5)
        pts = []
        for i in range(40):
            t = i / 39
            a = math.radians(arm * 60 + t * 300)
            rr = 0.6 + 7.5 * t
            pts.append(Vector((math.cos(a) * rr, 10 + math.sin(a) * rr, 19 + 2.5 * t)))
        o = k.ribbon(f"vortex{arm}", pts, [0.05 + 1.1 * t ** 0.8 for t in [i / 39 for i in range(40)]],
                     k.glow_falloff(f"vortex_m{arm}", col, 1.5, 1.0), up=(0, 0, 1))
        o.visible_shadow = False
        k.tag(o, "vortex")
    k.tag(k.disc("vortex_eye", 2.0, (0, 10, 21.5), k.glow_falloff("eye_glow_m", (1.0, 0.25, 0.4), 1.6, 1.2)), "vortex")
    k.tag(k.disc("vortex_sky", 10, (0, 10, 22), k.emission("vsky_m", (0.12, 0.0, 0.03), 1.0)), "vortex")
    # crimson-pink lightning cracking down between the columns
    for i, (p0, p1) in enumerate((((-1.5, 9, 19), (-2.6, 8, 8)), ((2.0, 11, 19), (2.8, 12, 6)), ((0.5, 10, 19), (-1.2, 13, 10)))):
        k.tag(A.bolt(p0, p1, n=16, amp=0.8, width=0.14, color=(1.0, 0.15, 0.45), strength=8, seed=i, name=f"bolt{i}", branches=3,
                     up=(0, 1, 0)), "lightning")
    k.light("POINT", (0, 10, 14), color=(1.0, 0.3, 0.55), energy=3000, size=2)
    # cool rim on the king from behind-left, faint crimson key
    k.light("SPOT", (-3, 14, 5), color=(0.4, 1.0, 0.6), energy=600, size=0.3, target=(0, 11.4, 2), spot=30)
    k.light("SPOT", (2, 6, 5), color=(1.0, 0.3, 0.45), energy=250, size=0.3, target=(0, 11.4, 2), spot=25)
    k.camera((0.0, 4.0, 0.6), (0, 11, 7.0), lens=20)
    k.post(mist=(12, 80, (0.03, 0.2, 0.1), 0.2), bloom=0.6, contrast=14, saturation=1.15, vignette=0.45)
