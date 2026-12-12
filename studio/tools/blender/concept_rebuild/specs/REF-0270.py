"""REF-0270 EP01 Karna title card: eye-level frontal medium bust of Karna (rigged hero, warm ochre-gold tint) with both
arms outstretched toward camera, palms glowing gold with spark flares, strong warm rim backlight. Behind him a
desaturated charcoal/sepia 2.5D card montage of battle art: armored warrior silhouettes with raised spears, a great
bow, smoke swirls and drifting smoke mattes; crimson title text KARNA across the top. Cel/comic look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna Title Card: Warm Hero over Monochrome War"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warm-tinted Karna medium-close heroic bust, centred", src="start_beats / shot_scale", tags=["karna"], min=0.15,
         where="center"),
    dict(item="Outstretched hands with golden spark / energy flare", src="middle_beats / vfx_elements", tags=["palm_fire"],
         min=0.006),
    dict(item="Monochrome battle-art cards behind: armored warriors, spears, bows", src="middle_beats / end_beats",
         tags=["battle_cards"], min=0.08),
    dict(item="Smoke swirl / cloud matte flashes", src="middle_beats / vfx_elements", tags=["smoke"], min=0.03),
    dict(item="Crimson title text", src="end_beats / palette", tags=["title_text"], min=0.01, where="top"),
    dict(item="Eye-level frontal framing", src="camera_angle", cam=dict(pitch_min=-8, pitch_max=8)),
    dict(item="Strong rim backlight and warm palm glow against a dark desaturated background", src="lighting", visual=True),
    dict(item="Charcoal greyscale, muted sepia-gold skin/armor, crimson accent text", src="palette / art_style", visual=True),
]
VISUAL = {
    6: "pass: warm rim and key light make Karna glow gold against a near-black background, white-gold spark flares burst from both palms",
    7: "partial: charcoal grey warriors and spears behind a sepia-gold Karna with crimson KARNA text match; the smoke swirls are faint and the frame is waist-up rather than a tight bust",
}


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent1 as A1
    import _agent4 as A4
    rnd = random.Random(270)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.02, 0.02), horizon=(0.05, 0.045, 0.04), ground=(0.02, 0.02, 0.02), strength=0.5)
    cam = Vector((0.0, -2.05, 1.5))
    # Karna: arms outstretched toward camera, palms open
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="stand", tag_name="karna")
    for s in "LR":
        arm(h, s, (0.55, -0.7, -0.35), (0.35, -0.92, 0.1), (0.3, -0.9, 0.3))
        h.fingers(s, 5)
    h.turn("head", "X", -4)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A4.no_hero_subsurf()
    A1.tint_hero(h, (0.85, 0.55, 0.2), fac=0.45)
    # golden palm fire: soft discs + spark points + a few flare streaks
    gm = A4.soft_glow("palm_glow_m", (1.0, 0.72, 0.25), strength=2.2, power=1.8)
    fm = k.emission("palm_spark", (1.0, 0.85, 0.5), 8.0)
    P, S = [], []
    for s in "LR":
        hp = (h.rig.matrix_world @ h.pb[f"hand_fk.{s}"].matrix).translation + Vector((0, -0.06, 0))
        d = k.disc(f"palm_glow{s}", 0.2, tuple(hp), gm)
        d.rotation_euler = (cam - hp).to_track_quat("Z", "Y").to_euler()
        P.append(d)
        for i in range(14):
            q = hp + Vector((rnd.gauss(0, 0.12), rnd.gauss(0, 0.06), rnd.gauss(0, 0.12)))
            S.append(q)
        for i in range(5):
            a = rnd.uniform(0, 2 * math.pi)
            q0 = hp + Vector((math.cos(a) * 0.06, 0, math.sin(a) * 0.06))
            P.append(A4.line_bar(k, q0, q0 + Vector((math.cos(a) * 0.18, 0, math.sin(a) * 0.18)), 0.008, fm, f"flare{s}{i}"))
    P.append(A4.point_glows(k, S, r=(0.006, 0.014), color=(1.0, 0.8, 0.4), strength=10, seed=1, name="palm_sparks"))
    pf = k.join(P, "palm_fire"); pf.visible_shadow = False
    k.tag(pf, "palm_fire")
    # backdrop: dark sepia-grey wall card
    k.plane("backdrop", 30, 20, (0, 7.5, 3), k.mat("backdrop_m", (0.06, 0.055, 0.05), 0.9), rot=(90, 0, 0))
    # monochrome battle-art cards: grey warrior silhouettes with spears + a great bow, staggered in depth (2.5D)
    greys = [k.mat(f"grey{i}", (g, g * 0.97, g * 0.92), 0.85) for i, g in enumerate((0.14, 0.26, 0.42))]
    C = []
    for i in range(9):
        x = -3.2 + i * 0.8 + rnd.uniform(-0.2, 0.2)
        y = rnd.choice((3.0, 4.2, 5.4))
        m = greys[{3.0: 2, 4.2: 1, 5.4: 0}[y]]
        sc = rnd.uniform(1.0, 1.25)
        so = k.kit(rnd.choice(("krk_kaurava_soldier", "krk_pandava_archer", "krk_kaurava_soldier_b")), (x, y, -0.2),
                   rnd.uniform(-25, 25), sc, m)
        C.append(so)
        sp = A4.line_bar(k, (x + 0.25, y - 0.1, 0.0), (x + 0.25 + rnd.uniform(-0.6, 0.6), y - 0.1, 3.4 * sc), 0.035, m,
                         f"spear{i}")
        C.append(sp)
        C.append(k.cyl(f"spearhead{i}", 0.07, 0.25, tuple(sp.location + (sp.matrix_world.to_3x3() @ Vector((0, 0, 0)))), m,
                       seg=4, r2=0.0))
    bow = k.bow((1.6, 2.5, 1.0), h=3.2, m=greys[2], rot=(0, -12, 90), name="war_bow")
    C.append(bow)
    for o in C:
        k.tag(o, "battle_cards")
    # smoke swirls: grey spiral ribbons + soft smoke mattes
    sm = k.mat("smoke_m", (0.32, 0.3, 0.28), 0.9, emit=(0.2, 0.19, 0.18), emit_strength=0.5)
    W = []
    for j, (cx, cz) in enumerate(((-1.9, 2.6), (2.0, 3.1), (-2.4, 0.9), (2.3, 1.2))):
        pts, ws = [], []
        for i in range(22):
            a = i * 0.45 + j
            r = 0.08 + i * 0.022
            pts.append((cx + math.cos(a) * r, 2.2 + 0.01 * i, cz + math.sin(a) * r * 0.8))
            ws.append(0.02 + i * 0.006)
        W.append(k.ribbon(f"swirl{j}", pts, ws, sm, up=(0, 1, 0)))
    smk = A4.soft_glow("smoke_matte", (0.35, 0.32, 0.29), strength=0.5, power=1.2, noise=0.8)
    for i in range(7):
        p = Vector((rnd.uniform(-2.6, 2.6), 2.4, rnd.uniform(0.2, 3.4)))
        d = k.disc(f"smoke_matte{i}", rnd.uniform(0.6, 1.1), tuple(p), smk, rot=(90, 0, 0))
        W.append(d)
    sw = k.join(W, "smoke"); sw.visible_shadow = False
    k.tag(sw, "smoke")
    # crimson title text
    red = k.emission("title_red", (0.75, 0.04, 0.04), 2.0)
    k.tag(A4.text_mesh(k, "KARNA", (0, 1.0, 2.3), 0.3, red, "title_text", font=A4.FONT_SERIF_BOLD), "title_text")
    # light: strong warm rim from behind both sides, warm key from front, palm glow points
    k.light("SPOT", (-1.8, 1.8, 2.6), color=(1.0, 0.7, 0.35), energy=900, size=0.3, target=(0, 0, 1.4), spot=35)
    k.light("SPOT", (1.8, 1.8, 2.6), color=(1.0, 0.7, 0.35), energy=900, size=0.3, target=(0, 0, 1.4), spot=35)
    k.light("AREA", (0.6, -2.5, 2.2), color=(1.0, 0.8, 0.55), energy=120, size=1.5, target=(0, 0, 1.4))
    k.light("AREA", (0, 0.5, 4.5), color=(0.8, 0.8, 0.8), energy=900, size=6, target=(0, 4, 1))
    for s in "LR":
        hp = (h.rig.matrix_world @ h.pb[f"hand_fk.{s}"].matrix).translation
        k.light("POINT", tuple(hp + Vector((0, -0.1, 0))), color=(1.0, 0.7, 0.3), energy=8, size=0.05)
    k.camera(tuple(cam), (0, 0, 1.42), lens=34)
    k.post(posterize=10, ink=0.8, bloom=0.3, bloom_threshold=1.0, contrast=10, saturation=1.0, vignette=0.35)
# title text is our own (KARNA), not the reel's watermark; the background is one frame of the montage, not rapid cuts
