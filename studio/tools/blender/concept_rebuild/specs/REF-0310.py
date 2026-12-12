"""REF-0310 as a Mahabharata frame (9:16): an overhead flat-lay of the Hastinapura bridal trousseau before Draupadi's
wedding procession. Maroon brocade and a peacock-emerald runner, a brass thali with lit diyas and kumkum / turmeric
heaps, a silver idol, a brass lota, bowls of red chilies and turmeric, a Pahari-style miniature of blue Krishna, the
painted corner of a carved wooden chest, scattered marigolds and a crimson gulal burst with warm sparks.
Clean soft studio key, maximalist craft density."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Trousseau of Hastinapura: Flat-Lay"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Maroon brocade and patterned textile ground", src="palette / blender_tasks", tags=["textile"], min=0.15),
    dict(item="Brass and silver ritual vessels and idol", src="start_beats / blender_tasks", tags=["vessels"], min=0.04),
    dict(item="Bowls of red chilies and spices", src="end_beats", tags=["spices"], min=0.03),
    dict(item="Classical miniature painting of blue Krishna", src="middle_beats", tags=["miniature"], min=0.03),
    dict(item="Painted carved wooden chest", src="start_beats / blender_tasks", tags=["chest"], min=0.02),
    dict(item="Crimson gulal powder burst and warm sparks", src="vfx_elements", tags=["gulal"], min=0.015),
    dict(item="Flat-lay overhead camera", src="camera_angle", cam=dict(pitch_max=-75)),
    dict(item="Clean soft studio key with warm festive glow", src="lighting", visual=True),
    dict(item="Deep maroon, vermilion, turmeric gold, peacock cyan, emerald, paper cream", src="palette", visual=True),
]
VISUAL = {7: "pass: clean soft overhead studio key with gentle shadows, warm glints on the brass thali and lota, floating warm sparks; the diya flames are small",
          8: "partial: deep maroon + turmeric-gold brocade, vermilion chilies and kumkum, peacock-cyan bowls, emerald in the miniature, cream paper all present; the gulal burst is only a faint crimson haze round the heap (no real cloud), the runner reads as fine multicolour stripes and the marigolds as coral beads"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(310)
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    k.world_sky(zenith=(0.3, 0.28, 0.26), horizon=(0.3, 0.28, 0.26), strength=0.6)
    maroon = (0.07, 0.008, 0.012)
    brocade = a4.palette_mat("brocade", [maroon, maroon, (0.55, 0.35, 0.06), maroon, (0.18, 0.02, 0.03), maroon],
                             scale=9.0, kind="checker", rough=0.6, bump=0.1, grime=0.2, metal=0.2)
    k.tag(k.plane("brocade", 5, 5, (0, 0, 0), brocade), "textile")
    runner = a4.palette_mat("runner", [(0.0, 0.25, 0.28), (0.02, 0.18, 0.06), (0.6, 0.4, 0.05), (0.0, 0.25, 0.28), (0.3, 0.02, 0.02)],
                            scale=5.0, kind="stripes", direction="Y", rough=0.7, bump=0.05, grime=0.1)
    k.tag(k.plane("runner", 0.55, 5, (-0.65, 0, 0.004), runner, rot=(0, 0, 18)), "textile")
    brass = k.mat("brass", (0.75, 0.48, 0.14), 0.28, metal=1.0)
    silver = k.mat("silver", (0.8, 0.8, 0.82), 0.22, metal=1.0)
    # brass thali with diyas, kumkum and turmeric heaps
    T = (0.32, 0.55)
    k.tag(k.cyl("thali", 0.4, 0.03, (*T, 0.01), brass, seg=48), "vessels")
    k.tag(k.torus("thali_rim", 0.4, 0.015, (*T, 0.04), brass, seg=48, minor=6), "vessels")
    flame = k.emission("diya_flame", (1.0, 0.55, 0.15), 25)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.4
        p = (T[0] + 0.25 * math.cos(a), T[1] + 0.25 * math.sin(a))
        k.tag(k.cyl(f"diya{i}", 0.06, 0.035, (*p, 0.04), k.mat("clay", (0.45, 0.16, 0.06), 0.8), seg=14, r2=0.08), "vessels")
        k.sphere(f"diyaflame{i}", 0.03, (p[0], p[1], 0.09), flame, seg=8, scale=(1, 1, 2))
        k.light("POINT", (p[0], p[1], 0.14), color=(1.0, 0.55, 0.2), energy=1.5, size=0.02)
    k.tag(k.cyl("kumkum", 0.08, 0.07, (T[0] - 0.05, T[1] + 0.02, 0.04), k.mat("kumkum", (0.75, 0.02, 0.03), 0.9), seg=16, r2=0.01), "spices")
    k.tag(k.cyl("haldi", 0.07, 0.06, (T[0] + 0.09, T[1] - 0.06, 0.04), k.mat("haldi", (0.85, 0.5, 0.02), 0.9), seg=16, r2=0.01), "spices")
    # silver idol on its own small plate (seen from above: halo, crown and arms)
    fig = a4.figurine(k, (0, 0, 0), 0.25, silver, rnd, name="idol")
    idol = k.join(fig, "idol")
    idol.location = (0.6, 1.05, 0.0)
    k.tag(idol, "vessels")
    k.tag(k.cyl("idolplate", 0.17, 0.02, (0.6, 1.05, 0.0), silver, seg=32), "vessels")
    # brass lota
    k.tag(k.sphere("lota", 0.17, (-0.45, 1.05, 0.15), brass, seg=24, scale=(1, 1, 0.85)), "vessels")
    k.tag(k.cyl("lota_neck", 0.07, 0.12, (-0.45, 1.05, 0.26), brass, seg=24, r2=0.1), "vessels")
    # bowls of red chilies and turmeric / cardamom
    bowl_m = k.mat("bowl", (0.0, 0.28, 0.32), 0.4)
    red = k.mat("chili", (0.6, 0.02, 0.01), 0.35)
    k.tag(k.cyl("bowl_chili", 0.24, 0.09, (-0.42, 0.25, 0), bowl_m, seg=32, r2=0.28), "spices")
    for i in range(70):
        r = 0.22 * math.sqrt(rnd.random())
        a = rnd.uniform(0, 2 * math.pi)
        c = k.cyl(f"chili{i}", 0.017, 0.13, (-0.42 + r * math.cos(a), 0.25 + r * math.sin(a), 0.08), red, seg=6, r2=0.004,
                  rot=(rnd.uniform(70, 110), 0, rnd.uniform(0, 360)))
        k.tag(c, "spices")
    k.tag(k.cyl("bowl_haldi", 0.2, 0.08, (-0.15, -0.28, 0), brass, seg=32, r2=0.23), "spices")
    k.tag(k.sphere("haldi_mound", 0.2, (-0.15, -0.28, 0.07), k.mat("haldi2", (0.8, 0.35, 0.0), 0.95), seg=24, scale=(1, 1, 0.35)), "spices")
    k.tag(k.cyl("bowl_elaichi", 0.14, 0.07, (0.55, -0.05, 0), bowl_m, seg=32, r2=0.16), "spices")
    k.tag(k.sphere("elaichi", 0.14, (0.55, -0.05, 0.06), k.mat_noise("elaichi", (0.1, 0.25, 0.05), (0.25, 0.4, 0.1), scale=60), seg=20,
                   scale=(1, 1, 0.3)), "spices")
    # Pahari-style miniature: cream paper, vermilion border, blue Krishna with flute under an emerald tree
    M = (-0.25, -0.85)
    k.tag(k.box("mini_paper", (0.62, 0.82, 0.006), (*M, 0.006), k.mat("paper", (0.85, 0.78, 0.6), 0.9), rot=(0, 0, -8)), "miniature")
    k.tag(k.box("mini_border", (0.54, 0.74, 0.006), (*M, 0.009), k.mat("vermil", (0.7, 0.08, 0.03), 0.8), rot=(0, 0, -8)), "miniature")
    k.tag(k.box("mini_field", (0.48, 0.68, 0.006), (*M, 0.012), k.mat("field", (0.25, 0.4, 0.15), 0.8), rot=(0, 0, -8)), "miniature")
    k.tag(k.box("mini_sky", (0.48, 0.2, 0.006), (M[0] + 0.03, M[1] + 0.24, 0.015), k.mat("minisky", (0.1, 0.2, 0.5), 0.8), rot=(0, 0, -8)), "miniature")
    blue = k.mat("krishnablue", (0.05, 0.12, 0.45), 0.6)
    pit = k.mat("pitambara", (0.9, 0.6, 0.02), 0.6)
    k.tag(k.disc("mk_head", 0.035, (M[0] + 0.02, M[1] + 0.06, 0.02), blue), "miniature")
    k.tag(k.box("mk_body", (0.06, 0.11, 0.004), (M[0] + 0.015, M[1] - 0.03, 0.02), blue, rot=(0, 0, -8)), "miniature")
    k.tag(k.box("mk_dhoti", (0.08, 0.1, 0.004), (M[0] + 0.0, M[1] - 0.13, 0.021), pit, rot=(0, 0, -8)), "miniature")
    k.tag(k.box("mk_flute", (0.12, 0.008, 0.004), (M[0] + 0.07, M[1] + 0.01, 0.022), k.mat("flute", (0.6, 0.4, 0.1), 0.6), rot=(0, 0, 20)), "miniature")
    k.tag(k.disc("mk_tree", 0.11, (M[0] - 0.14, M[1] + 0.05, 0.02), k.mat("tree", (0.02, 0.22, 0.06), 0.8)), "miniature")
    k.tag(k.disc("mk_peacock", 0.04, (M[0] + 0.15, M[1] - 0.18, 0.02), k.mat("peacock", (0.0, 0.4, 0.45), 0.5)), "miniature")
    # painted carved wooden chest corner at the top edge
    teak = k.mat_noise("teak", (0.12, 0.05, 0.02), (0.25, 0.12, 0.05), scale=10, rough=0.6, bump=0.3)
    painted = a4.palette_mat("chestpaint", [(0.6, 0.06, 0.03), (0.0, 0.3, 0.3), (0.7, 0.45, 0.05), (0.03, 0.2, 0.06)],
                             scale=12.0, kind="voronoi", rough=0.6, bump=0.3, grime=0.3)
    k.tag(k.box("chest", (1.2, 0.6, 0.45), (0.15, 1.65, 0.225), teak, rot=(0, 0, 4)), "chest")
    k.tag(k.box("chest_lid_panel", (1.0, 0.42, 0.02), (0.15, 1.62, 0.46), painted, rot=(0, 0, 4)), "chest")
    for sx in (-1, 1):
        k.tag(k.box(f"chest_strap{sx}", (0.06, 0.62, 0.48), (0.15 + sx * 0.5, 1.66, 0.24), brass, rot=(0, 0, 4)), "chest")
    # marigolds
    mari = k.mat_noise("marigold", (0.85, 0.12, 0.0), (1.0, 0.35, 0.0), scale=80, rough=0.8, bump=0.5)
    for i in range(26):
        k.sphere(f"marigold{i}", rnd.uniform(0.03, 0.045), (rnd.uniform(-0.85, 0.85), rnd.uniform(-1.4, 1.3), 0.02), mari, seg=12,
                 scale=(1, 1, 0.6))
    # crimson gulal: heap on the cloth and a burst cloud drifting up out of it, warm sparks
    gm = k.mat("gulal", (0.8, 0.02, 0.1), 0.95)
    G = (0.4, -1.05)
    k.tag(k.cyl("gulal_heap", 0.16, 0.08, (*G, 0), gm, seg=24, r2=0.01), "gulal")
    for i in range(12):
        r = rnd.uniform(0.12, 0.32)
        p = (G[0] + rnd.gauss(0, 0.16), G[1] + rnd.gauss(0, 0.14), rnd.uniform(0.15, 1.2))
        k.tag(k.disc(f"gulal_puff{i}", r, p, a4.soft_glow(f"gp{i}", (0.9, 0.03, 0.2), strength=1.6, power=1.5, noise=0.7),
                     seg=32), "gulal")
    k.tag(k.motes((G[0], G[1], 0.4), (0.3, 0.3, 0.35), n=400, r=(0.003, 0.008), color=(0.9, 0.05, 0.15), strength=1.0, seed=3,
                  name="gulal_dust"), "gulal")
    k.motes((0.0, 0.2, 0.5), (0.8, 1.2, 0.3), n=60, r=(0.003, 0.007), color=(1.0, 0.6, 0.2), strength=25, seed=4, name="sparks")
    # soft studio key and fill
    k.light("AREA", (-1.2, 0.8, 3.0), color=(1.0, 0.92, 0.8), energy=260, size=2.5, target=(0, 0, 0))
    k.light("AREA", (1.4, -1.2, 2.5), color=(1.0, 0.85, 0.75), energy=80, size=2.5, target=(0, 0, 0))
    k.camera((0.0, 0.0, 3.2), (0.0, 0.001, 0.0), lens=35)
    k.post(bloom=0.3, bloom_threshold=1.2, vignette=0.2, contrast=8, saturation=1.15)
