"""REF-0200 (reel: slow dark-epic UE5 staging, opening on a low-angle silhouette behind a crested commander facing tall
war banners and flickering torches against a blue dusk sky, then marching columns in blue haze) as a Mahabharata frame:
Karna as Kaurava commander on the eve of his first day, seen from low behind his shoulder. Crested helmet, charcoal
cloak with gold clasps, facing tall dhvaja banners and mashal torches, the Akshauhini ranks (kit soldiers in silhouette)
stretching into the blue haze below the dusk sky. Karna is the one rig. 9:16."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Karna before the war banners at dusk"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crested commander seen from behind (silhouette opening)", src="start_beats / camera_angle", tags=["karna"],
         min=0.05),
    dict(item="Helmet crest and charcoal cloak with gold clasps", src="middle_beats / palette", tags=["cloak"], min=0.01),
    dict(item="Tall war banners (dhvajas)", src="start_beats / mahabharata_application", tags=["banners"], min=0.03),
    dict(item="Flickering torches with warm sparks", src="start_beats / vfx_elements", tags=["torches"], min=0.002),
    dict(item="Marching army ranks in blue haze", src="middle_beats / shot_scale", tags=["army"], min=0.015),
    dict(item="Low-angle behind-the-shoulder camera", src="camera_angle", cam=dict(z_max=1.4, pitch_min=2)),
    dict(item="Cool twilight-blue backlight silhouetting the figures, warm torch pinpricks, sharp metallic rim on bronze, "
              "drifting dust", src="lighting / vfx_elements", visual=True),
    dict(item="Twilight slate-blue, burnished dark bronze, antique gold, charcoal cloak, ember orange",
         src="palette / atmosphere", visual=True),
]
VISUAL = {
    6: "pass: cool slate-blue dusk sky backlights Karna, the banners and the ranks into silhouettes, a bright metallic "
       "rim runs down his bronze shoulders and arms, torch flames and drifting warm sparks dot the haze",
    7: "partial: slate-blue sky, burnished bronze body, charcoal cloak and ember-orange torches match; the gold clasps "
       "are too small to read, the banners go near-black rather than red/saffron and the crest catches the rim as a "
       "pale chevron",
}


def cape(k, name, root, m, length=1.4, width=0.6, drift=(0.0, -0.25, -1.0), waves=2, amp=0.06, rows=14, cols=6):
    """rippled cloth sheet hanging from a shoulder line (same shape as REF-0196's cape)"""
    import bmesh
    from mathutils import Vector
    root = Vector(root)
    d = Vector(drift).normalized()
    bm = bmesh.new()
    V = []
    for j in range(rows + 1):
        t = j / rows
        row = []
        for i in range(cols + 1):
            u = i / cols - 0.5
            w = width * (1 + 0.25 * t)
            p = root + Vector((u * w, 0, 0)) + d * (length * t)
            p.y -= amp * math.cos(t * waves * math.pi * 2 + u * 5.0) * (0.3 + t)
            row.append(bm.verts.new(p))
        V.append(row)
    for j in range(rows):
        for i in range(cols):
            bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    o = k.mesh_obj(name, bm, m, smooth=True)
    sol = o.modifiers.new("solid", "SOLIDIFY"); sol.thickness = 0.012
    return o


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent2 as a2
    import _agent5 as a5
    rnd = random.Random(200)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    sun_dir = Vector((0.1, 1.0, 0.04)).normalized()
    k.world_sky(zenith=(0.03, 0.06, 0.16), horizon=(0.3, 0.4, 0.55), ground=(0.04, 0.05, 0.07), strength=1.0,
                sun_dir=sun_dir, sun_color=(0.75, 0.82, 1.0), sun_glow=0.6, glow_size=0.01)
    k.sun(azimuth=178, elevation=6, color=(0.6, 0.72, 1.0), strength=1.4)
    cam = (0.7, -2.25, 0.95)

    # ---------------------------------------------------------------- ground
    k.ground(c1=(0.06, 0.055, 0.05), c2=(0.1, 0.09, 0.075), scale=0.5, loc=(0, 0, 0))

    # ---------------------------------------------------------------- army ranks in blue haze
    sil = k.silhouette_mat("army_m", (0.02, 0.025, 0.035))
    A = []
    for i, y in enumerate((22, 30, 40, 52, 66, 84)):
        n = 14 + i * 4
        A += k.soldier_line(-14 - i * 4, 16 + i * 4, y, n, kind="krk_kaurava_soldier", m=sil, seed=i, face=180,
                            jitter=0.6, tag_name="army")
    spear_m = sil
    SP = []
    for i in range(70):
        x, y = rnd.uniform(-18, 22), rnd.uniform(22, 70)
        SP.append(k.cyl(f"spear{i}", 0.02, 3.2, (x, y, 0), spear_m, seg=4))
    sp = k.join(SP, "spears")
    k.tag(sp, "army")
    haze_m = a5.mist_card_mat("haze_m", color=(0.4, 0.5, 0.68), alpha=0.5, strength=0.9, scale=0.04)
    for i, (y, w, hh, z) in enumerate(((26, 60, 4, 1.5), (45, 100, 7, 2.5), (75, 180, 14, 4), (130, 320, 30, 8))):
        f = a5.flat_panel(k, f"haze{i}", w, hh, (rnd.uniform(-3, 3), y, z), cam, haze_m)
        f.visible_shadow = False
        k.tag(f, "haze")

    # ---------------------------------------------------------------- tall dhvaja banners
    pole_m = k.mat("pole_m", (0.08, 0.05, 0.03), rough=0.7)
    cloths = [k.mat("banner_red", (0.35, 0.05, 0.03), rough=0.85), k.mat("banner_saffron", (0.55, 0.22, 0.04), rough=0.85),
              k.mat("banner_dark", (0.12, 0.08, 0.06), rough=0.85)]
    gold = k.mat("gold", (0.75, 0.5, 0.18), rough=0.3, metal=1.0)
    B = []
    for i, (x, y, hgt, w) in enumerate(((-3.2, 8, 10.5, 1.4), (1.8, 11, 12.0, 1.6), (5.5, 9, 9.0, 1.2), (-7.5, 14, 11.0, 1.4),
                                        (9.0, 15, 10.0, 1.2))):
        B.append(k.cyl(f"dhvaja{i}", 0.08, hgt, (x, y, 0), pole_m, seg=8))
        B.append(k.cyl(f"dhvaja_tip{i}", 0.12, 0.6, (x, y, hgt), gold, seg=8, r2=0.0))
        B.append(a1.hanging_banner(k, (x + w * 0.6, y, hgt - 0.4), w, hgt * 0.55, cloths[i % 3], face=180, sway=0.4,
                                   seed=i, name=f"banner{i}", n=10, m_pole=pole_m))
    for o in B:
        k.tag(o, "banners")

    # ---------------------------------------------------------------- mashal torches with sparks
    flame_m = k.emission("torch_flame", (1.0, 0.5, 0.12), 14)
    T = []
    for i, (x, y) in enumerate(((-2.2, 7.5), (2.8, 10.5), (6.4, 8.5), (-6.5, 13), (0.0, 18), (10, 16))):
        pole, flame = a1.mashal(k, (x, y, 2.3), pole_m, flame_m, h=2.3, name=f"torch{i}", energy=90,
                                color=(1.0, 0.5, 0.15))
        T += [pole, flame]
    for i in range(30):
        x, y = rnd.uniform(-16, 18), rnd.uniform(24, 60)
        T.append(k.sphere(f"rank_torch{i}", 0.12, (x, y, 2.3), flame_m, seg=8))
    T.append(a2.embers((1.5, 10.5, 3.5), (5, 3, 1.5), n=70, color=(1.0, 0.55, 0.15), strength=18, seed=4, name="sparks",
                       streak=0.25, dirn=(0.3, 0, 1)))
    for o in T:
        k.tag(o, "torches")

    # ---------------------------------------------------------------- Karna from behind: crest, cloak, clasps
    h = k.hero("karna", (0, 0, 0), face=180, pose_name="stand", tag_name="karna")
    a1.tint_hero(h, (0.42, 0.26, 0.12), fac=0.35, blend="COLOR")
    bpy.context.view_layer.update()
    head = a5.bone_world(h, "head", tail=True)
    chest = a5.bone_world(h, "chest", tail=True)
    cloak_m = k.mat("cloak_m", (0.035, 0.033, 0.035), rough=0.85)
    crest_m = k.mat("crest_m", (0.18, 0.03, 0.02), rough=0.7)
    C = [cape(k, "cloak", (chest.x, chest.y - 0.16, chest.z - 0.02), cloak_m, length=0.75, width=0.4,
              drift=(0.0, -0.1, -1.0))]
    C.append(k.ribbon("crest", [(head.x, head.y + 0.12, head.z + 0.05), (head.x, head.y - 0.05, head.z + 0.22),
                                (head.x, head.y - 0.25, head.z + 0.12), (head.x, head.y - 0.42, head.z - 0.15)],
                      [0.05, 0.08, 0.07, 0.03], crest_m, up=(1, 0, 0)))
    for sx in (-1, 1):
        C.append(k.sphere(f"clasp{sx}", 0.03, (chest.x + sx * 0.2, chest.y - 0.1, chest.z + 0.03), gold, seg=12))
    for o in C:
        k.tag(o, "cloak")

    # cool rim behind the commander, warm low kicker from the torches
    rim = k.light("SPOT", (0.9, 4.0, 3.6), color=(0.65, 0.78, 1.0), energy=5000, size=0.6, target=(0, 0, 1.4), spot=30)
    rim.visible_camera = False
    k.motes((0.5, 4, 2.0), (4, 4, 2), n=80, r=(0.003, 0.008), color=(0.8, 0.85, 1.0), strength=1.5, seed=3, name="dust")

    k.camera(cam, (-1.3, 12, 3.2), lens=28)
    k.post(mist=(15, 140, (0.3, 0.38, 0.52), 0.4), bloom=0.4, vignette=0.35, saturation=0.9, contrast=10)
