"""REF-0101 Sutradhar prologue as a 2.5D parallax stage (Dice Game recap). Reel beat matched: a running black silhouette
throws a giant cast shadow on a glowing sepia newsprint wall, angled story cards float in depth, a cyan pixel-grid floor,
and a crimson shattered-glass starburst at the climax. Original Mahabharata cards (dice, palace arch), no reel designs."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Sutradhar Parallax Stage: Shadow on the Newsprint Wall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Glowing sepia newsprint/parchment backdrop wall", src="art_style / lighting", tags=["parchment"], min=0.3),
    dict(item="Running obsidian-black silhouette in profile (casting a giant shadow)", src="middle_beats / animation_style", tags=["figure"],
         min=0.015),
    dict(item="Angled 2D story cards floating at different depths (parallax planes)", src="start_beats / blender_tasks", tags=["cards"],
         min=0.03),
    dict(item="Cool cyan pixel-grid floor", src="end_beats / palette", tags=["grid"], min=0.06, where="lower_third"),
    dict(item="Crimson shattered-glass starburst", src="end_beats / vfx_elements", tags=["burst"], min=0.008),
    dict(item="Eye-level camera with oblique parallax glide", src="camera_angle / camera_movement", cam=dict(z_max=2.4, lens_max=50)),
    dict(item="Warm amber/sepia backlight vs cool cyan grid glow and a crimson climax; giant real cast shadow on the wall",
         src="lighting / palette / vfx_elements", visual=True),
    dict(item="Editorial noir, kinetic storybook depth", src="atmosphere", visual=True),
]
VISUAL = {6: "partial: warm sepia newsprint wall, cyan grid floor and crimson starburst all read; the low key lights the runner bronze instead of obsidian and his cast shadow on the wall is faint, not giant", 7: "pass: layered cards, wall and grid give a clear 2.5D storybook stage; pose reads as a crouched lunge more than a run"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(11)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.035, 0.025), horizon=(0.2, 0.13, 0.07), ground=(0.03, 0.03, 0.03), strength=0.6)
    # sepia newsprint wall: parchment plane + columns of dark print lines and a few block headlines
    paper = k.mat_noise("parchment", (0.86, 0.68, 0.42), (0.72, 0.52, 0.3), scale=0.6, rough=0.95, bump=0.05)
    ink = k.mat("print_ink", (0.22, 0.14, 0.08), rough=0.9)
    wall = k.plane("wall", 16, 16, (0, 7, 5), paper, rot=(90, 0, 0))
    P = []
    for col in range(6):
        x0 = -6.6 + col * 2.25
        z = 11.5
        while z > 0.4:
            if rnd.random() < 0.08:
                P.append(k.box(f"head{col}_{z:.1f}", (2.0, 0.02, 0.32), (x0 + 1.0, 6.98, z), ink)); z -= 0.55
                continue
            L = rnd.uniform(1.4, 2.0)
            P.append(k.box(f"line{col}_{z:.1f}", (L, 0.02, 0.06), (x0 + L / 2, 6.98, z), ink))
            z -= 0.16
    k.tag(wall, "parchment")
    k.tag(k.join(P, "newsprint"), "parchment")
    # cyan pixel-grid floor
    floor = k.mat("grid_floor", (0.02, 0.06, 0.07), rough=0.5)
    k.tag(k.plane("floor", 16, 16, (0, 1, 0), floor), "grid")
    cyan = k.emission("grid_cyan", (0.2, 0.95, 1.0), 4)
    G = []
    for i in range(-16, 17):
        G.append(k.box(f"gx{i}", (0.03, 16, 0.01), (i * 0.5, 1, 0.01), cyan))
    for j in range(-14, 15):
        G.append(k.box(f"gy{j}", (16, 0.03, 0.01), (0, 1 + j * 0.5, 0.01), cyan))
    k.tag(k.join(G, "grid_lines"), "grid")
    # the running silhouette (messenger racing to the hall), mid-stride in profile
    sil = k.silhouette_mat()
    h = k.hero("arjuna", (0.0, -0.6, 0), face=90, pose_name="sword_draw", scale=1.0, silhouette=sil, tag_name="figure")
    # low warm key from behind the camera: throws the giant shadow up the newsprint wall
    k.light("SPOT", (-0.9, -4.6, 0.7), color=(1.0, 0.72, 0.4), energy=12000, size=0.1, target=(0.9, 7, 3.5), spot=70, blend=0.5)
    k.light("AREA", (0, 5.5, 13), color=(1.0, 0.7, 0.4), energy=200, size=10, target=(0, 7, 4))
    # angled story cards floating in depth (dice, palace arch, conch), parchment with crimson/black motifs
    crimson = k.mat("crimson", (0.75, 0.04, 0.03), rough=0.5)
    cards = []
    for i, (loc, rot, w, hgt) in enumerate((((-2.3, 0.2, 3.4), (90, 0, 28), 1.3, 1.7), ((2.4, 1.2, 4.2), (90, 0, -32), 1.2, 1.6),
                                            ((-1.9, 3.8, 6.2), (90, 0, 18), 1.6, 1.1), ((2.0, -1.2, 1.6), (90, 0, -40), 0.9, 1.2))):
        c = k.plane(f"card{i}", w, hgt, loc, paper, rot=rot)
        cards.append(c)
        n = Vector((math.sin(math.radians(rot[2])), -math.cos(math.radians(rot[2])), 0)) * 0.02
        if i % 2 == 0:   # pair of dice
            for d in range(2):
                cards.append(k.box(f"die{i}{d}", (0.28, 0.28, 0.28), tuple(Vector(loc) + n * 8 + Vector(((d - 0.5) * 0.4, 0, -0.1))), crimson,
                                   rot=(20, 30 + d * 25, 10)))
        else:            # palace arch motif
            cards.append(k.box(f"arch{i}", (w * 0.6, 0.02, hgt * 0.55), tuple(Vector(loc) + n), crimson, rot=rot))
    k.tag(k.join(cards, "cards"), "cards")
    # crimson shattered-glass starburst at the climax, upper right behind the runner
    cg = k.glow_falloff("burst_m", (1.0, 0.08, 0.05), 14, 0.9)
    c0 = Vector((1.6, 5.6, 5.2))
    S = []
    for i in range(22):
        a = 2 * math.pi * i / 22 + rnd.uniform(-0.1, 0.1)
        d = Vector((math.cos(a), -0.1, math.sin(a)))
        L = rnd.uniform(1.2, 3.2)
        S.append(k.ribbon(f"ray{i}", [c0 + d * 0.3, c0 + d * L], [rnd.uniform(0.08, 0.2), 0.0], cg, up=(0, 1, 0)))
    shard = k.mat("glass_shard", (1.0, 0.2, 0.15), rough=0.05, emit=(1.0, 0.1, 0.05), emit_strength=5)
    for i in range(18):
        p = c0 + Vector((rnd.uniform(-2.6, 2.6), rnd.uniform(-0.6, 0.2), rnd.uniform(-2.4, 2.4)))
        S.append(k.cyl(f"shard{i}", rnd.uniform(0.06, 0.16), rnd.uniform(0.2, 0.5), tuple(p), shard, seg=3, r2=0.0, smooth=False,
                       rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), 0)))
    S.append(k.sphere("burst_core", 0.35, tuple(c0), k.emission("burst_core_m", (1, 0.85, 0.8), 30), seg=12))
    bo = k.join(S, "burst"); bo.visible_shadow = False
    k.tag(bo, "burst")
    k.light("POINT", tuple(c0 + Vector((0, -1, 0))), color=(1.0, 0.1, 0.05), energy=800, size=0.5)
    # oblique eye-level parallax camera
    k.camera((-2.0, -6.5, 1.6), (0.4, 4.0, 3.2), lens=32, roll=-3)
    k.post(bloom=0.6, posterize=10, ink=0.9, saturation=1.1, contrast=8, vignette=0.3)
