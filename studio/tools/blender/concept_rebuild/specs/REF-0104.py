"""REF-0104 Night-raid pipeline breakdown (9:16): three stacked bands showing the same Kurukshetra camp beat at three
stages: top = black-and-white storyboard (grey figures and tents on paper), middle = cyan/green low-poly 3D proxy
blocking with a flat cel fighter and a red targeting ring, bottom = dark painted composite: lantern-lit war camp at night,
a warrior drawing his sword amid glowing red/yellow reticle rings and billowing beige cel smoke (Ashwatthama's raid)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Night Raid: Storyboard / Proxy / Final Breakdown"
TARGET_CELL = None
CHECKLIST = [
    dict(item="B&W storyboard band", src="art_style", tags=["storyboard"], min=0.15),
    dict(item="Cyan/green low-poly 3D proxy blocking band", src="art_style / blender_tasks", tags=["proxy"], min=0.06),
    dict(item="Warm lanterns / string lights in the dark composite", src="lighting / palette", tags=["lanterns"], min=0.003),
    dict(item="Warrior fighter in the final band", src="start_beats", tags=["warrior"], min=0.004),
    dict(item="Glowing red/yellow circular targeting reticles", src="vfx_elements / start_beats", tags=["reticle"], min=0.004),
    dict(item="Billowing stylized cel smoke", src="vfx_elements / end_beats", tags=["smoke"], min=0.02),
    dict(item="Locked eye-level breakdown framing", src="camera (breakdown sheet)", cam=dict(pitch_max=6, pitch_min=-6)),
    dict(item="Charcoal night, lantern amber, dusty smoke beige, red rings, cyan-green proxy accents", src="palette", visual=True),
]
VISUAL = {7: "pass: three clear stages: grey-on-paper storyboard, cyan/green proxy blocks with a flat orange cel fighter and red ring, dark camp with amber string lanterns, red/yellow reticles and beige cel smoke; the final-band warrior is small and dark, the smoke puffs read a little like boulders, no motion streaks"}


def build(k):
    import random
    import _agent2 as A
    rnd = random.Random(5)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), ground=(0, 0, 0), strength=0.0)
    W, H = 16.0, 6.9
    zt, zm, zb = 14.6, 7.3, 0.0

    def tents(z0, m, tag, xs=(-4.2, 0.6, 4.6)):
        for i, x in enumerate(xs):
            t = k.kit("krk_war_tent", (x, 5 + (i % 2) * 1.5, z0 + 0.6), 15 * (i - 1), 0.42, m)
            k.tag(t, tag)

    # --- top: storyboard on paper
    z0 = zt - H / 2
    k.tag(k.plane("paper", W, H, (0, 9, zt), k.emission("paper_m", (0.92, 0.91, 0.88), 1.0), rot=(90, 0, 0)), "storyboard")
    k.tag(k.box("paper_ground", (W, 12, 0.6), (0, 3, z0 + 0.3), k.emission("paper_g", (0.8, 0.8, 0.78), 1.0)), "storyboard")
    tents(z0, k.emission("sb_grey", (0.55, 0.55, 0.55), 1.0), "storyboard")
    sk = k.emission("sb_dark", (0.12, 0.12, 0.12), 1.0)
    for i, x in enumerate((-2.0, 2.4)):
        k.tag(k.kit("krk_kaurava_soldier", (x, 1.5, z0 + 0.6), 20 - 40 * i, 1.4, sk), "storyboard")
    k.tag(k.torus("sb_ring", 1.0, 0.05, (2.4, 0.5, z0 + 3.2), sk, rot=(90, 0, 0), seg=48, minor=6), "storyboard")
    # --- middle: cyan/green low-poly proxy blocking on a grey viewport floor
    z0 = zm - H / 2
    k.plane("vp_back", W, H, (0, 9, zm), k.emission("vp_back_m", (0.2, 0.21, 0.23), 1.0), rot=(90, 0, 0))
    k.box("vp_floor", (W, 12, 0.6), (0, 3, z0 + 0.3), k.emission("vp_floor_m", (0.32, 0.33, 0.35), 1.0))
    cyan = k.mat("proxy_cyan", (0.1, 0.8, 0.85), rough=0.5, emit=(0.1, 0.8, 0.85), emit_strength=0.5)
    green = k.mat("proxy_green", (0.2, 0.85, 0.35), rough=0.5, emit=(0.2, 0.85, 0.35), emit_strength=0.5)
    for i in range(9):
        x = -6.5 + i * 1.6 + rnd.uniform(-0.3, 0.3)
        h = rnd.uniform(1.2, 3.2)
        k.tag(k.box(f"proxy_stall{i}", (1.2, 1.4, h), (x, 5.5 + rnd.uniform(-1, 1), z0 + 0.6 + h / 2), cyan if i % 3 else green), "proxy")
    for i in range(3):
        k.tag(k.cyl(f"proxy_tent{i}", 1.3, 1.8, (-4 + 4 * i, 3.5, z0 + 0.6), green, seg=6, r2=0.0, smooth=False), "proxy")
    k.tag(k.kit("krk_pandava_archer", (0.4, 1.0, z0 + 0.6), 0, 1.7, k.mat("cel_orange", (0.9, 0.45, 0.2), rough=0.6)), "proxy")
    k.tag(k.torus("proxy_ring", 1.0, 0.06, (3.4, 0.5, z0 + 3.0), k.emission("proxy_ring_m", (1.0, 0.15, 0.1), 6), rot=(90, 0, 0), seg=48, minor=6), "reticle")
    k.light("AREA", (0, -6, z0 + 6), color=(1, 1, 1), energy=800, size=8, target=(0, 4, z0 + 1))
    # --- bottom: dark painted composite, lantern-lit night camp
    z0 = zb - H / 2
    k.plane("night_back", W, H, (0, 10, zb), k.emission("night_m", (0.025, 0.02, 0.03), 1.0), rot=(90, 0, 0))
    k.box("night_floor", (W, 14, 0.6), (0, 3, z0 + 0.3), k.mat("night_floor_m", (0.06, 0.045, 0.035), rough=0.9))
    tents(z0, k.mat("tent_night", (0.25, 0.12, 0.07), rough=0.8), "camp")
    L = []
    lm = k.emission("lantern_m", (1.0, 0.65, 0.25), 18)
    for j, (zz, y) in enumerate(((z0 + 4.6, 3.0), (z0 + 5.4, 6.0))):
        pts = A.bezier((-8, y, zz), (0, y, zz - 0.8), (8, y, zz), n=22)
        for i, p in enumerate(pts):
            L.append(k.sphere(f"lan{j}_{i}", 0.09, p, lm, seg=8))
        L.append(k.ribbon(f"string{j}", pts, [0.015] * len(pts), k.emission("string_m", (0.3, 0.2, 0.1), 1.0), up=(0, 1, 0)))
    k.tag(k.join(L, "lanterns"), "lanterns")
    for x in (-5, 0, 5):
        k.light("POINT", (x, 3.5, z0 + 4.2), color=(1.0, 0.6, 0.25), energy=150, size=0.4)
    h = k.hero("karna", (-0.6, 1.2, z0 + 0.6), face=-20, pose_name="sword_draw", tag_name="warrior", scale=1.7)
    s, g, tip = A.hold_sword(h, "R", 1.7, k.mat("blade", (0.8, 0.8, 0.85), metal=1.0, rough=0.2))
    k.tag(s, "warrior")
    k.light("AREA", (1.5, -2, z0 + 3.5), color=(1.0, 0.7, 0.35), energy=300, size=2, target=(-0.6, 1.2, z0 + 2.6))
    for i, (x, zz, r, col) in enumerate(((2.8, z0 + 2.4, 0.75, (1.0, 0.1, 0.06)), (-3.6, z0 + 3.4, 0.55, (1.0, 0.8, 0.15)),
                                         (4.6, z0 + 4.6, 0.4, (1.0, 0.1, 0.06)))):
        rings = [k.torus(f"ret{i}a", r, 0.035, (x, 0.2, zz), k.emission(f"ret{i}_m", col, 12), rot=(90, 0, 0), seg=64, minor=6),
                 k.torus(f"ret{i}b", r * 0.55, 0.02, (x, 0.2, zz), k.emission(f"ret{i}_m2", col, 12), rot=(90, 0, 0), seg=48, minor=6)]
        for a in range(4):
            ang = math.pi / 2 * a
            rings.append(k.box(f"ret{i}t{a}", (0.04, 0.02, r * 0.4), (x + math.cos(ang) * r * 1.1, 0.2, zz + math.sin(ang) * r * 1.1),
                               k.emission(f"ret{i}_m3", col, 12), rot=(0, -math.degrees(ang) + 90, 0)))
        k.tag(k.join(rings, f"reticle{i}"), "reticle")
    sm = k.mat("smoke_cel", (0.75, 0.66, 0.54), rough=1.0, emit=(0.55, 0.45, 0.35), emit_strength=0.8)
    k.tag(A.cloud_bank((4.5, 2.5, z0 + 1.6), (2.5, 1.0, 0.6), n=9, r=(0.6, 1.2), m=sm, seed=3, name="smokeR", squash=0.55, disp=0.1), "smoke")
    k.tag(A.cloud_bank((-5.5, 3.5, z0 + 1.3), (1.5, 1.0, 0.5), n=6, r=(0.5, 1.0), m=sm, seed=4, name="smokeL", squash=0.55, disp=0.1), "smoke")
    k.tag(A.embers((0, 1, z0 + 2.5), (6, 1, 1.8), n=60, color=(1.0, 0.6, 0.2), strength=15, seed=2), "lanterns")
    # black dividers between the bands
    dm = k.emission("divider_m", (0, 0, 0), 0.0)
    for zz in (3.65, 10.95):
        k.box(f"divider{zz}", (W + 2, 0.2, 0.3), (0, -3, zz), dm)
    k.camera((0, -60, 7.3), (0, 0, 7.3), lens=100)
    k.post(posterize=10, ink=0.8, saturation=1.1, contrast=8, vignette=0.15)
