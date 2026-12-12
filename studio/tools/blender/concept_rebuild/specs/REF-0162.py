"""REF-0162 Indraprastha ascent (slide 1 of the reel's colour-script): three Pandavas climb colossal stepped
temple-palace stairs between towering shikharas and crowds, a golden Garuda vimana flies over billowing clouds,
dark foreground onlooker silhouettes (warm sepia-gold / olive-teal matte painting look). The reel is a 3x2 grid of
square slides, not a frame grid, so TARGET_CELL is None and the build follows slide 1 by eye."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Indraprastha Ascent: Pandavas on the Colossal Stairs"
TARGET_CELL = (4, 4)  # best-scoring cell of the preview (set by the lead; the agent left it open)
CHECKLIST = [
    dict(item="Three figures ascending the stairs", src="start_beats", tags=["heroes"], min=0.02, where="center"),
    dict(item="Colossal stepped temple-palace stairs", src="start_beats", tags=["stairs"], min=0.12, where="lower_third"),
    dict(item="Towering temple-palace shikharas", src="start_beats / mahabharata_application", tags=["temples"], min=0.1),
    dict(item="Giant flying golden Garuda vimana", src="start_beats / vfx", tags=["vimana"], min=0.015, where="upper_half"),
    dict(item="Billowing monumental clouds", src="vfx", tags=["clouds"], min=0.04, where="upper_half"),
    dict(item="Monumental low-angle stair approach", src="camera_angle", cam=dict(pitch_min=0, z_max=4.5)),
    dict(item="Warm hazy golden sunlight, sepia-gold vs olive-teal grade", src="lighting / palette", visual=True),
    dict(item="Mythic, solemn devotional grandeur at scale", src="atmosphere", visual=True),
]
VISUAL = {6: "partial: warm hazy sepia-gold light and side-lit risers; almost no olive-teal in the shadows, frame reads monotone beige", 7: "partial: scale reads (stairs, giant shikharas, vimana over clouds) but the vimana is cropped top-left, crowds and foreground onlookers barely show, figures are toy-like"}


def build(k):
    import _s4 as s
    rnd = random.Random(162)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.32, 0.36, 0.3), horizon=(0.85, 0.72, 0.5), ground=(0.3, 0.25, 0.18), strength=1.0)
    k.ground(size=600, c1=(0.3, 0.24, 0.16), c2=(0.45, 0.36, 0.24), scale=0.2)
    sand = k.mat_noise("sandstone", (0.3, 0.24, 0.16), (0.62, 0.48, 0.3), scale=0.7, rough=0.85, bump=0.3)
    # stairs: 30 wide steps rising away from camera
    ST = [k.box(f"step{i}", (14, 0.8, 0.35 * (i + 1)), (0, 2 + i * 0.8, 0.175 * (i + 1)), sand) for i in range(30)]
    st = k.join(ST, "stairs")
    k.tag(st, "stairs")
    top = k.box("terrace", (60, 40, 10.5), (0, 46, 5.25), sand)
    k.tag(top, "temples")
    # temples flanking the stairs and behind
    T = []
    for i, (x, y, h) in enumerate([(-16, 30, 38), (16, 34, 44), (-30, 55, 52), (26, 60, 48), (-4, 80, 70), (40, 45, 30), (-42, 38, 30)]):
        T.append(k.spire((x, y, 10.5 if abs(x) < 30 else 0), h=h, r=h / 5, m=sand, name=f"temple{i}"))
    for o in T:
        k.tag(o, "temples")
    # three ascending figures: Yudhishthira (rigged) between two primitive brothers
    h = k.hero("arjuna", (0, 12.4, 0.35 * 13), 180, "stand", tag_name="heroes")
    cloth = k.mat("ochre", (0.55, 0.3, 0.1), rough=0.8)
    skin = k.mat("skin", (0.35, 0.2, 0.12), rough=0.6)
    for i, x in enumerate((-1.6, 1.4)):
        yy = 13.2 + i * 0.8
        f = s.figure(k, (x, yy, 0.35 * (int((yy - 2) / 0.8) + 1)), skin, h=1.8, face=180, arms="down", cloth=cloth, name=f"brother{i}")
        k.tag(f, "heroes")
    # crowds lining the steps (silhouettes)
    crowd_m = k.mat("crowd", (0.12, 0.09, 0.07), rough=1.0)
    for side in (-1, 1):
        for j in range(3):
            for o in k.soldier_line(side * 8.5, side * 13, 4 + j * 6, 6, m=crowd_m, seed=j + side, face=180 - side * 60, tag_name="crowd"):
                o.location.z = 0.35 * (int((o.location.y - 2) / 0.8) + 1) if o.location.y > 2 else 0
    # foreground onlookers (dark heads and shoulders)
    dark = k.silhouette_mat("fg_m", (0.03, 0.025, 0.02))
    for i, x in enumerate((-2.6, 2.4, 3.6)):
        k.tag(s.figure(k, (x, 6.2 - i * 0.3, 0.35 * 6), dark, h=1.8, face=180, name=f"fg{i}"), "crowd")
    # Garuda vimana: golden bird-hull with wings and a small shrine on its back
    gold = k.mat("vimana_gold", (0.85, 0.6, 0.25), rough=0.3, metal=0.9)
    V = [k.sphere("v_body", 1.0, (0, 0, 0), gold, seg=24, scale=(4.5, 1.8, 1.6))]
    for sgn in (-1, 1):
        V.append(k.ribbon(f"v_wing{sgn}", [(sgn * 1.0, 0, 0.5), (sgn * 6, 0.5, 3.0), (sgn * 11, 1.5, 4.5)], [3.0, 2.2, 0.4], gold, up=(0, 0, 1)))
    V.append(k.spire((0, 0, 1.0), h=5, r=1.2, m=gold, name="v_shrine"))
    V.append(k.sphere("v_head", 0.9, (-4.8, 0, 0.8), gold, seg=16))
    vim = k.join(V, "vimana")
    vim.location = (-9, 38, 30)
    vim.scale = (1.4, 1.4, 1.4)
    vim.rotation_euler = (0.1, 0.0, -0.35)
    k.tag(vim, "vimana")
    # monumental clouds: lit opaque blobs behind the temples
    cm = k.mat("cloud", (0.95, 0.85, 0.7), rough=1.0)
    for i, (c, sp) in enumerate([((22, 95, 40), (22, 8, 22)), ((-30, 100, 35), (20, 8, 18)), ((8, 120, 75), (30, 8, 18)), ((40, 80, 20), (14, 6, 12))]):
        cl = s.blobs(k, f"cloud{i}", c, sp, 26, (6, 12), cm, seed=i + 3, squash=(1.2, 1.0, 1.0))
        cl.visible_shadow = False
        k.tag(cl, "clouds")
    k.sun(azimuth=125, elevation=24, color=(1.0, 0.78, 0.5), strength=4.0)
    k.camera((0.8, 3.6, 3.6), (0, 24, 8.5), lens=28)
    k.post(mist=(25, 160, (0.7, 0.62, 0.45), 0.55), bloom=0.3, kuwahara=4, vignette=0.3, tint=(1.0, 0.85, 0.65, 0.2), saturation=0.85,
           contrast=6)
