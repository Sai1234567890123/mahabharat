"""CON-0330 Day-14 night astra clash (dark neon 3D lookdev): on wet black ruined ramparts in a pitch-dark night,
Karna (right) fires a crimson astra beam while the giant Ghatotkacha (left, a dark silhouette) answers with an emerald
beam; the beams meet dead centre in a radial shockwave and flying crystal shards; the figures are lit only by the
emerald and crimson glow; low, slightly tilted symmetrical face-off framing."""
import math
import random
TITLE = "Ghatotkacha's emerald astra meets Karna's crimson beam at night"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna firing the crimson beam (rim-lit hero)", src="story / description", tags=["karna"], min=0.02),
    dict(item="Giant Ghatotkacha silhouette opposite him", src="story", tags=["ghatotkacha"], min=0.03),
    dict(item="Emerald and crimson energy beams meeting at centre", src="vfx", tags=["beams"], min=0.02),
    dict(item="Radial shockwave and flying crystal shards at the clash", src="vfx", tags=["shock"], min=0.01),
    dict(item="Dark wet ruined rampart / rooftop set", src="required_assets / art style", tags=["set"], min=0.12),
    dict(item="Low, slightly tilted symmetrical face-off camera", src="camera", cam=dict(z_max=1.6, pitch_min=0)),
    dict(item="Pitch-black night lit almost solely by emerald and crimson emissive light, sharp rim lights", src="lighting", visual=True),
    dict(item="Palette: void black, neon emerald, glowing crimson, icy cyan flash", src="palette", visual=True),
]
VISUAL = {6: "partial: pitch-black night with emerald and crimson glow and wet floor reflections reads; the giant is only a faint green-rimmed shape and Karna shows warm costume colour rather than a pure coloured rim",
          7: "partial: void black, neon emerald and crimson read; the icy cyan flash is a pale grey disc at the clash (face-on halo) and red light blooms into blobs at the bottom right"}
# a5 fix: Karna moved to (1.9, 0.4, 0); shock rings, flash and beam glows toned down.


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.002, 0.002, 0.004), horizon=(0.006, 0.008, 0.012), ground=(0.0, 0.0, 0.0), strength=1.0, stars=0.3)
    # wet black stone rampart top, broken parapets, ruined towers behind
    wet = k.mat_noise("wet_stone", (0.01, 0.01, 0.012), (0.04, 0.04, 0.045), scale=4, rough=0.12, bump=0.3)
    S = [k.box("rampart", (30, 10, 2), (0, 3, -1.0), wet)]
    for i, x in enumerate((-11, -7, 7, 11)):
        S.append(k.box(f"merlon{i}", (1.4, 0.8, 1.2 + (i % 2) * 0.6), (x, -1.4, 0.6), wet))
    for i, (x, h) in enumerate(((-14, 12), (-9, 7), (10, 9), (15, 14), (-4, 5), (4, 6))):
        S.append(k.box(f"tower{i}", (3, 3, h), (x, 16 + (i % 3) * 3, h / 2 - 2), wet, rot=(0, (i - 2) * 3, 0)))
    for o in S:
        k.tag(o, "set")
    # Karna right, beam toward centre
    ka = k.hero("karna", (1.9, 0.4, 0), 50, "bow_full_draw")
    A.slim(ka, 1)
    kh = tuple(A.hand(ka, "L"))
    # Ghatotkacha: a giant dark figure built from a kit soldier scaled 2.3x, silhouette
    gh = k.kit("krk_kaurava_soldier_b", (-3.6, 4.0, 0), -80, scale=2.7, m=k.silhouette_mat("gh_sil", (0.008, 0.01, 0.008)))
    k.tag(gh, "ghatotkacha")
    eye = k.emission("gh_eye", (0.3, 1.0, 0.4), 30)
    for dx in (-0.08, 0.08):
        k.tag(k.sphere(f"gh_eye{dx}", 0.04, (-3.3, 3.95 + dx, 4.4), eye, seg=8), "ghatotkacha")
    # beams: emerald from the left giant's hands, crimson from Karna's bow, meeting at x ~ -0.2
    clash = (-0.4, 3.1, 2.0)
    g_m = k.glow_falloff("green_beam", (0.15, 1.0, 0.35), 6.0, 1.3)
    r_m = k.glow_falloff("red_beam", (1.0, 0.08, 0.06), 6.0, 1.3)
    gb = A.beam(k, "green_beam_core", (-2.6, 3.8, 3.0), clash, 0.22, 0.35, g_m)
    rb = A.beam(k, "red_beam_core", kh, clash, 0.18, 0.32, r_m)
    for b in (gb, rb):
        b.visible_shadow = False
        k.tag(b, "beams")
    k.tag(k.ribbon("green_core", [(-2.6, 3.8, 3.0), clash], [0.06, 0.08], k.emission("gcore", (0.7, 1.0, 0.75), 25), up=(0, 1, 0)), "beams")
    k.tag(k.ribbon("red_core", [kh, clash], [0.05, 0.08], k.emission("rcore", (1.0, 0.6, 0.5), 25), up=(0, 1, 0)), "beams")
    cam = (0.0, -3.8, 0.7)
    # shockwave + icy cyan flash + crystal shards
    k.tag(k.halo(clash, 0.3, (0.7, 1.0, 1.0), 4, face_to=cam, rings=1, rays=18, name="flash"), "shock")
    for o in k.shock_rings(clash, [0.45, 0.7], color=(0.6, 1.0, 0.9), strength=3, thick=0.03):
        o.rotation_euler = (math.radians(90), 0, 0)
        k.tag(o, "shock")
    sh = k.emission("shard_m", (0.6, 1.0, 0.95), 10)
    rnd = random.Random(3)
    for i in range(26):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.6, 2.4)
        p = (clash[0] + math.cos(a) * r, clash[1] + rnd.uniform(-0.6, 0.4), clash[2] + math.sin(a) * r * 0.8)
        c = k.cyl(f"shard{i}", 0.04, rnd.uniform(0.15, 0.4), p, sh if i % 3 else g_m, seg=4, r2=0.0,
                  rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), 0), smooth=False)
        k.tag(c, "shock")
    # the only light: green from the left, red from the right, a cyan pop at the clash
    k.light("POINT", (-2.0, 3.0, 2.4), (0.15, 1.0, 0.3), 1800, 0.5)
    k.light("POINT", (1.8, 2.8, 1.6), (1.0, 0.05, 0.05), 1500, 0.5)
    k.light("POINT", clash, (0.6, 1.0, 1.0), 600, 0.3)
    k.light("SPOT", (6.5, 6.5, 2.5), (1.0, 0.1, 0.08), 1500, 0.2, target=(1.9, 0.4, 1.2), spot=30)
    k.light("SPOT", (-7.5, 7.5, 4.0), (0.15, 1.0, 0.3), 2500, 0.2, target=(-3.6, 4.0, 2.8), spot=35)
    k.camera(cam, (-0.3, 3.0, 1.9), lens=22, roll=-6)
    k.post(bloom=0.9, bloom_threshold=0.7, contrast=12, saturation=1.2, vignette=0.35)
