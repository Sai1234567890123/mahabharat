"""CON-0180 Karna hangs mid-air over Kurukshetra, struck, clutching a spear shaft at his chest, his tattered bone-white
uttariya and banner-cloth torn out behind him like ragged wings, wet gunmetal/bronze armour under an oppressive
storm ceiling; the massed army (crimson banners) stretches tiny across the plain far below. Steep low-angle crane.
Wings are rendered as torn cloth (no angel design). TARGET_CELL (9, 2): the reel's hovering-figure-over-army beat."""
import math
import random
TITLE = "Karna struck, suspended above the massed army"
TARGET_CELL = (9, 2)
CHECKLIST = [
    dict(item="Armoured warrior (Karna) suspended mid-air", src="description", tags=["karna"], min=0.03, where="upper_half"),
    dict(item="Spear shaft at his chest (the wound)", src="description / assets", tags=["spear"], min=0.002),
    dict(item="Tattered off-white wing-like cloth behind him", src="description / palette", tags=["wings"], min=0.03),
    dict(item="Vast army massed far below with crimson banners", src="description / assets", tags=["crowd"], min=0.01, where="lower_third"),
    dict(item="Oppressive storm-cloud ceiling", src="vfx", tags=["storm"], min=0.15),
    dict(item="Steep upward low-angle", src="camera", cam=dict(pitch_min=10)),
    dict(item="Overcast storm-diffused zenith light, desaturated steel-slate with bronze, bone-white and crimson", src="lighting / palette", visual=True),
    dict(item="Gritty desaturated live-action dark-fantasy grade", src="style", visual=True),
]
VISUAL = {6: "partial: desaturated slate storm ceiling, bone-white cloth wings, bronze armour and crimson banners read; the clouds are smooth cartoon masses and the light is flat rather than sculpting wet armour",
          7: "fail: Karna is still too small for a medium-full hero shot (cov 0.006), the spear reads as a held lance more than a wound, and clouds lack photoreal texture; vs_target_cell shape 0 (cell straddles frames)"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    import _agent2 as B
    rnd = random.Random(180)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.06, 0.07), horizon=(0.26, 0.29, 0.3), ground=(0.08, 0.09, 0.09), strength=1.0)
    k.sun(170, 55, (0.8, 0.86, 0.9), 1.6)
    k.ground(size=800, c1=(0.05, 0.055, 0.05), c2=(0.12, 0.12, 0.11), scale=0.2, bump=0.6)
    # storm ceiling
    for o in [B.solid_clouds((0, 110, 45), (160, 70, 8), n=45, r=(16, 30), c1=(0.06, 0.07, 0.08), c2=(0.2, 0.22, 0.23), seed=3, emit=0.9)] or []:
        for c in (o if isinstance(o, list) else [o]):
            k.tag(c, "storm")
    # Karna in the air
    P = Vector((0.0, 14.0, 6.0))
    armour = k.mat_noise("gunmetal", (0.06, 0.065, 0.07), (0.3, 0.27, 0.2), scale=10, rough=0.35, metal=0.9, bump=0.6)
    h = k.hero("karna", tuple(P), face=10, pose_name="levitate", scale=1.0)
    A.slim(h, 0)
    k.tag(h.rig, "karna")
    ch = A.bone_world(h, "chest") if "chest" in h.rig.pose.bones else P + Vector((0, 0, 1.3))
    # the spear shaft through his chest, angled from below-left
    wood = k.mat("shaft", (0.08, 0.06, 0.04), 0.6)
    tip = Vector(ch) + Vector((0.0, -0.1, 0.0))
    k.tag(k.arrow(tuple(tip + Vector((-2.2, -0.6, -2.6))), tuple(tip + Vector((0.4, 0.15, 0.45))), r=0.035, m=wood,
                  head_m=k.mat("spearhead", (0.5, 0.48, 0.45), 0.25, metal=1.0), name="spear"), "spear")
    # tattered wing-cloth: fans of torn ribbons from the shoulders
    bone = k.mat_noise("bone_cloth", (0.55, 0.52, 0.46), (0.8, 0.77, 0.7), scale=12, rough=0.9, bump=0.4)
    W = []
    sh = Vector(ch) + Vector((0, 0.25, 0.25))
    for side in (-1, 1):
        for i in range(9):
            a = math.radians(10 + 11 * i)
            L = rnd.uniform(1.6, 2.6)
            d = Vector((side * math.cos(a), 0.35, math.sin(a) * 0.8 - 0.15))
            pts = [sh + d * (L * t / 6) + Vector((0, 0.2 * math.sin(t + i), -0.12 * t)) for t in range(7)]
            W.append(k.ribbon(f"wing{side}_{i}", pts, [0.42 - 0.04 * t + rnd.uniform(-0.05, 0.05) for t in range(7)], bone, up=(0, 1, 0)))
    k.tag(k.join(W, "wings"), "wings")
    # the army far below
    crim = k.mat("crimson_banner", (0.35, 0.03, 0.03), 0.8)
    dark = k.silhouette_mat("army", (0.03, 0.03, 0.03))
    for j, yy in enumerate((60, 75, 92, 112)):
        k.soldier_line(-60, 60, yy, 70, kind="krk_kaurava_soldier", m=dark, seed=j, face=180, tag_name="crowd")
        for i in range(10):
            x = rnd.uniform(-55, 55)
            k.tag(k.cyl(f"pole{j}_{i}", 0.05, 5, (x, yy, 0), dark, seg=5), "crowd")
            k.tag(k.box(f"banner{j}_{i}", (1.4, 0.05, 1.0), (x + 0.7, yy, 4.4), crim), "crowd")
    k.light("AREA", (-4, 6, 22), (0.75, 0.8, 0.85), 3000, 10, target=tuple(P))
    k.light("AREA", (2.0, 6.0, 2.0), (0.85, 0.85, 0.82), 900, 4, target=tuple(P))
    k.camera((1.2, 7.0, 2.2), (0.0, 14.0, 4.9), lens=20)
    k.post(mist=(40, 200, (0.26, 0.29, 0.3), 0.45), bloom=0.3, contrast=12, saturation=0.65, vignette=0.4, grain=0.03)
