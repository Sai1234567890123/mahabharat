"""CON-0334 Blender View-Layer + Grease Pencil FX compositing look for a prophetic vision: a stark monochrome B&W
chiaroscuro stone palace corridor lit by bright directional window rim slits, Arjuna in ink-hatched silhouette,
selective color-pop 2D orange fire wisps, a bright horizontal anamorphic lens flare streak, and 2D stylized
speech/mantra bubbles."""
import math
import random

TITLE = "Prophetic vision corridor: B&W chiaroscuro with 2D fire wisps, flare & speech bubbles"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna in high-contrast ink-hatched silhouette in the corridor", src="description / story", tags=["arjuna"], min=0.04),
    dict(item="Stark monochrome high-contrast stone corridor with directional light slits", src="description / lighting", tags=["corridor"], min=0.20),
    dict(item="Selective color-pop 2D orange Grease Pencil fire wisps", src="vfx / palette", tags=["fire_fx"], min=0.015),
    dict(item="Horizontal anamorphic lens flare streak", src="lighting / vfx", tags=["flare"], min=0.004),
    dict(item="Stylized 2D comic speech/mantra bubbles", src="vfx / assets", tags=["bubbles"], min=0.015),
    dict(item="Eye-level corridor framing", src="camera", cam=dict(z_min=1.0, z_max=2.2, pitch_min=-8, pitch_max=8)),
    dict(item="Stark monochrome chiaroscuro with bright rim light, lens flare, and selective orange fire pop", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k)

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.02, 0.025), horizon=(0.06, 0.06, 0.07), ground=(0.015, 0.015, 0.018), strength=0.6)

    # Dark monochrome corridor with bright rim slits on the left wall
    dark_stone = k.mat_noise("noir_stone", (0.04, 0.04, 0.045), (0.14, 0.14, 0.15), scale=3.0, rough=0.88, bump=0.4)
    pale_stone = k.mat_noise("noir_floor", (0.12, 0.12, 0.13), (0.32, 0.32, 0.34), scale=2.2, rough=0.75, bump=0.3)
    slit_em = k.emission("slit_white", (0.98, 0.98, 1.0), 10.0)

    corr = [
        k.box("floor", (8.0, 32.0, 0.4), (0, 12.0, -0.2), pale_stone),
        k.box("ceil", (8.0, 32.0, 0.4), (0, 12.0, 4.4), dark_stone),
        k.box("wall_r", (0.6, 32.0, 4.6), (3.8, 12.0, 2.1), dark_stone),
        k.box("back_wall", (8.0, 0.6, 4.6), (0, 26.0, 2.1), dark_stone),
    ]
    for i in range(6):
        y = -1.0 + i * 4.5
        corr.append(k.box(f"wall_l_seg{i}", (0.6, 3.2, 4.6), (-3.8, y, 2.1), dark_stone))
        corr.append(k.pillar((-3.1, y + 1.6, 0.0), h=3.4, r=0.28, m=dark_stone, name=f"pil_l{i}"))
        corr.append(k.pillar((3.1, y + 1.6, 0.0), h=3.4, r=0.28, m=dark_stone, name=f"pil_r{i}"))
        if i < 5:
            slit = k.plane(f"slit{i}", 1.1, 3.4, (-3.9, y + 2.25, 2.1), slit_em, rot=(0, 90, 0))
            corr.append(slit)
            k.light("AREA", (-3.3, y + 2.25, 2.2), (0.95, 0.97, 1.0), 420, 1.4, target=(1.2, y + 2.25, 0.8))
    end_door = k.plane("end_door", 2.2, 3.4, (0, 25.6, 1.7), slit_em, rot=(90, 0, 0))
    corr.append(end_door)
    for o in corr:
        k.tag(o, "corridor")

    # Arjuna in monochrome ink-hatched silhouette in foreground-midground
    hatch = A.hatch_mat("arjuna_hatch", (0.65, 0.66, 0.68), (0.04, 0.04, 0.05), scale=85.0)
    ar = k.hero("arjuna", (0.35, 2.2, 0.0), 22, "sword_draw", tag_name="arjuna", silhouette=hatch)
    A.slim(ar, 1)
    k.light("AREA", (-2.6, 0.8, 2.6), (1.0, 1.0, 1.0), 320, 1.5, target=(0.35, 2.2, 1.4))

    # Selective color-pop 2D Grease Pencil style orange fire wisps
    fire_o = k.emission("gp_fire_o", (1.0, 0.36, 0.04), 8.0)
    fire_y = k.emission("gp_fire_y", (1.0, 0.72, 0.14), 10.0)
    rnd = random.Random(11)
    for i in range(9):
        x = -1.6 + i * 0.42 + rnd.uniform(-0.12, 0.12)
        y = 1.2 + (i % 3) * 0.9
        h = rnd.uniform(0.65, 1.45)
        pts = [(x, y, 0.05), (x + rnd.uniform(-0.18, 0.18), y, h * 0.45), (x + rnd.uniform(-0.22, 0.22), y, h)]
        w = k.ribbon(f"wisp{i}", pts, [0.18, 0.11, 0.01], fire_o if i % 2 == 0 else fire_y, up=(0, 1, 0))
        w.visible_shadow = False
        k.tag(w, "fire_fx")

    # Horizontal anamorphic lens flare streak across the hero's eye/doorway axis
    flare_m = k.emission("anamorphic_m", (0.85, 0.96, 1.0), 12.0)
    fl_bar = k.plane("flare_bar", 6.5, 0.035, (-0.1, 1.6, 1.68), flare_m, rot=(90, 0, 0))
    fl_bar.visible_shadow = False
    fl_core = k.halo((-0.1, 1.6, 1.68), 0.32, (0.9, 0.97, 1.0), 10.0, face_to=(0.0, -3.5, 1.55), rings=1, rays=6, name="flare_core")
    k.tag(fl_bar, "flare")
    k.tag(fl_core, "flare")

    # 2D stylized comic speech / mantra bubbles (crisp white cards with dark ink frame & mantra bars)
    bub_w = k.emission("bub_w", (0.98, 0.98, 0.98), 2.5)
    bub_b = k.emission("bub_b", (0.02, 0.02, 0.02), 0.0)
    for bi, (bx, bz, bw, bh) in enumerate(((-1.35, 2.15, 0.95, 0.48), (1.35, 2.25, 0.85, 0.42))):
        by = 0.6
        frame = k.plane(f"bub_f{bi}", bw + 0.06, bh + 0.06, (bx, by + 0.01, bz), bub_b, rot=(90, 0, 0))
        card = k.plane(f"bub_c{bi}", bw, bh, (bx, by, bz), bub_w, rot=(90, 0, 0))
        frame.visible_shadow = card.visible_shadow = False
        k.tag(frame, "bubbles")
        k.tag(card, "bubbles")
        for li in range(3):
            bar = k.plane(f"bub_ln{bi}_{li}", bw * (0.68 - li * 0.12), 0.035,
                          (bx, by - 0.005, bz + 0.1 - li * 0.1), bub_b, rot=(90, 0, 0))
            bar.visible_shadow = False
            k.tag(bar, "bubbles")

    k.camera((0.0, -3.5, 1.55), (0.0, 6.0, 1.55), lens=34)
    k.post(mist=(12, 35, (0.05, 0.05, 0.06), 0.3), bloom=0.55, bloom_threshold=0.9, posterize=7, ink=1.0, contrast=18,
           saturation=1.05, vignette=0.25)
