"""REF-0162 colour-script / scale-blocking carousel as a Mahabharata frame (9:16): its slide 1 beat, retold as the
three elder Pandavas climbing the colossal stepped approach to the Indraprastha temple-palace. Monumental low angle up
the stairs, towering sunlit clouds behind the spires, and a winged golden Garuda vimana gliding overhead. Warm hazy
golden backlight, sepia-gold stone, dusty olive-teal shadows; painted matte look."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "The Pandavas climb the stairs of Indraprastha under a Garuda vimana"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Three small figures ascending the stairs (scale contrast)", src="start_beats / shot_scale", tags=["pandavas"], min=0.003),
    dict(item="Colossal stepped temple-palace stairs", src="start_beats / blender_tasks", tags=["stairs"], min=0.15),
    dict(item="Temple-palace citadel with spires at the top", src="mahabharata_application / blender_tasks", tags=["palace"], min=0.05),
    dict(item="Giant flying golden Garuda vimana", src="start_beats / blender_tasks", tags=["vimana"], min=0.01),
    dict(item="Towering billowing clouds", src="start_beats / vfx_elements", tags=["clouds"], min=0.06),
    dict(item="Monumental low-angle wide stair approach", src="camera_angle / shot_scale", cam=dict(lens_max=35, z_max=2.5, pitch_min=8)),
    dict(item="Warm hazy golden sunlight with glowing haze", src="lighting", visual=True),
    dict(item="Sepia gold, dusty olive-teal, burnt amber; painterly matte, solemn monumental grandeur", src="palette / art_style / atmosphere", visual=True),
]
VISUAL = {6: "partial: warm golden backlight and haze soften the citadel and clouds, but the sky is a flat pale khaki and there is no visible sun glow or light shafts", 7: "partial: sepia gold stone, burnt amber vimana, olive shadows in the bastions and painterly smoothing read; olive-teal is almost absent and the huge stair tread is a flat ochre mass with faint step lines"}


def build(k):
    import math
    import random
    import _s2
    import _agent4 as S
    from mathutils import Vector
    rnd = random.Random(162)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.5, 0.48, 0.36), horizon=(1.0, 0.7, 0.36), ground=(0.2, 0.15, 0.08), strength=1.1,
                sun_dir=(0.15, 1.0, 0.45), sun_color=(1.0, 0.75, 0.4), sun_glow=2.0, glow_size=0.012)
    k.sun(azimuth=170, elevation=28, color=(1.0, 0.76, 0.45), strength=3.5)
    stone = k.mat_noise("sandstone", (0.5, 0.36, 0.2), (0.68, 0.52, 0.3), scale=2, rough=0.85)
    dark = k.mat_noise("olive_stone", (0.16, 0.17, 0.12), (0.28, 0.26, 0.18), scale=3, rough=0.85)
    gold = k.mat("vimana_gold", (0.9, 0.62, 0.22), 0.3, metal=1.0)
    # colossal stairs climbing along +Y
    N, rise, run, y0 = 24, 0.7, 1.0, 3.0
    steps = [k.box(f"step{i}", (16, run, rise * (i + 1)), (0, y0 + run * i + run / 2, rise * (i + 1) / 2), stone) for i in range(N)]
    st = k.join(steps, "stairs")
    k.tag(st, "stairs")
    ztop, ytop = rise * N, y0 + run * N
    # stepped side bastions with lamp pillars
    bas = []
    for sx in (-1, 1):
        for i in range(0, N, 4):
            hgt = rise * (i + 4) + 2.0
            bas.append(k.box(f"bast{sx}_{i}", (3.0, 4.0, hgt), (sx * 9.5, y0 + run * i + 2.0, hgt / 2), dark))
            bas.append(k.box(f"bcap{sx}_{i}", (3.4, 4.2, 0.4), (sx * 9.5, y0 + run * i + 2.0, hgt + 0.2), stone))
    k.tag(k.join(bas, "bastions"), "stairs")
    # temple-palace on the summit platform
    pal = [k.box("platform", (40, 30, 2.0), (0, ytop + 15, ztop - 1.0), stone)]
    for j, x in enumerate((-12, -6, 0, 6, 12)):
        for yy in (ytop + 3, ytop + 9):
            pal.append(k.pillar((x, yy, ztop), h=9.0, r=0.8, m=stone, name=f"ppil{j}_{yy}"))
    pal.append(k.box("entablature", (28, 9, 1.6), (0, ytop + 6, ztop + 9.8), stone))
    pal.append(k.box("hall_back", (28, 1.0, 9), (0, ytop + 11, ztop + 4.5), dark))
    pal.append(k.spire((0, ytop + 18, ztop), h=46, r=7.0, m=stone, tiers=11, name="main_spire"))
    for sx in (-1, 1):
        pal.append(k.spire((sx * 14, ytop + 16, ztop), h=26, r=3.8, m=stone, tiers=8, name=f"side_spire{sx}"))
        pal.append(k.spire((sx * 24, ytop + 22, ztop - 6), h=26, r=4.0, m=dark, tiers=9, name=f"far_spire{sx}"))
    k.tag(k.join(pal, "palace"), "palace")
    # towering sunlit clouds behind the citadel
    cl = _s2.solid_clouds(k, (0, ytop + 55, ztop + 42), (55, 8, 24), n=22, r=(12, 20), c1=(0.75, 0.55, 0.36), c2=(1.0, 0.86, 0.66),
                          seed=162, name="clouds", emit=0.55, squash=(1.2, 0.7, 1.0))
    _s2.tag_all(k, cl if isinstance(cl, list) else [cl], "clouds")
    # golden Garuda vimana: hull, swept wings, tail fan and a small shikhara on top
    vc = Vector((6.0, ytop - 6, ztop + 22))
    V = [k.sphere("v_hull", 2.2, (0, 0, 0), gold, seg=24, scale=(1.0, 2.6, 0.75)),
         k.sphere("v_head", 0.9, (0, -5.4, 0.6), gold, seg=16, scale=(0.9, 1.4, 0.9)),
         k.cyl("v_beak", 0.4, 1.4, (0, -6.6, 0.6), gold, r2=0.02, rot=(90, 0, 0)),
         k.spire((0, 0.5, 1.2), h=4.5, r=0.9, m=gold, tiers=6, name="v_shikhara")]
    for sx in (-1, 1):
        for f in range(5):     # feathered wing slats, swept back and tilted up
            L = 9.0 - f * 1.1
            w = k.box(f"v_wing{sx}_{f}", (L, 1.1, 0.18), (sx * (1.6 + L / 2), 0.3 + f * 0.9, 0.3 + f * 0.05), gold)
            w.rotation_euler = (0, math.radians(-sx * 10), math.radians(sx * (12 + f * 6)))
            V.append(w)
    for f in range(5):
        t = k.box(f"v_tail{f}", (0.8, 4.0, 0.12), (0, 0, 0), gold)
        t.location = (math.sin(math.radians((f - 2) * 18)) * 2.0, 6.2, 0.2)
        t.rotation_euler = (0, 0, math.radians((f - 2) * 18))
        V.append(t)
    vim = k.join(V, "vimana")
    vim.location = vc
    vim.rotation_euler = (math.radians(8), math.radians(-12), math.radians(-25))
    k.tag(vim, "vimana")
    # three Pandavas climbing, seen from behind (primitive figures: no rig at this tiny scale)
    skin = k.mat("skin_dusk", (0.4, 0.24, 0.14), 0.6)
    cloths = [k.mat("cloth_saffron", (0.8, 0.38, 0.08), 0.7), k.mat("cloth_white", (0.85, 0.8, 0.7), 0.7),
              k.mat("cloth_teal", (0.15, 0.32, 0.3), 0.7)]
    figs = []
    for j, (x, i) in enumerate(((-1.4, 7), (0.2, 8), (1.6, 7))):
        y = y0 + run * i + run / 2
        z = rise * (i + 1)
        J = dict(pelvis=(0, 0, 1.0), chest=(0, 0.02, 1.42), head=(0, 0.03, 1.7), sL=(-0.22, 0, 1.45), eL=(-0.27, 0.05, 1.18),
                 hL=(-0.28, 0.1, 0.95), sR=(0.22, 0, 1.45), eR=(0.27, -0.05, 1.18), hR=(0.28, -0.08, 0.95),
                 pL=(-0.1, 0, 0.98), kL=(-0.11, 0.3, 0.62), fL=(-0.11, 0.55, 0.38), pR=(0.1, 0, 0.98), kR=(0.11, -0.05, 0.5),
                 fR=(0.11, -0.12, 0.05))
        f = S.figure(k, J, skin, cloth=cloths[j], name=f"pandava{j}")
        f.location = (x, y, z)
        figs.append(f)
        figs.append(k.box(f"shawl{j}", (0.5, 0.12, 0.6), (x, y - 0.05, z + 1.2), cloths[j]))
    _s2.tag_all(k, figs, "pandavas")
    k.camera((0.6, -3.0, 1.6), (0.0, 18.0, 15.5), lens=24)
    k.post(mist=(25, 90, (1.0, 0.76, 0.45), 0.35), bloom=0.5, bloom_threshold=1.0, kuwahara=6, vignette=0.3, contrast=8,
           saturation=1.05, tint=(1.0, 0.85, 0.6, 0.08))
