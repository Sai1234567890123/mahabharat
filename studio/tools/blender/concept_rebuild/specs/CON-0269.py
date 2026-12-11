"""CON-0269 Shanti Doot / Vishwaroopa inside Duryodhana's Hastinapura Sabha: wide one-point symmetrical royal hall
shot down a mirror-polished ivory marble floor reflecting levitating Krishna, his electric-cyan spectral arms,
and golden Sudarshana & Panchajanya emblems, lit by diagonal sunbeams and warm brass oil lamps."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Hastinapura Sabha: Mirror-Marble Hall Reflecting Krishna's Cosmic Arms"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Levitating Krishna with electric-cyan spectral arms and golden emblems centered down the aisle", src="original_shot_description / lighting_plan", tags=["krishna", "emblems"], min=0.015, where="center"),
    dict(item="Symmetrical pillared royal hall with crimson banners and brass lamps", src="original_shot_description / lighting_plan", tags=["hall"], min=0.22),
    dict(item="Mirror-polished ivory marble floor reflecting Krishna and his emblems", src="original_shot_description", tags=["floor"], min=0.18, where="bottom"),
    dict(item="Seated courtiers flanking the central aisle", src="camera_plan", tags=["courtiers"], min=0.03),
    dict(item="Diagonal cathedral sunbeams cutting across the hall", src="lighting_plan", tags=["rays"], min=0.01),
    dict(item="Strict one-point central axial perspective", src="camera_plan", cam=dict(lens_max=28)),
    dict(item="Polished ivory marble, crimson banners, brass-gold lamps, saffron pitambara, and electric cyan-blue arcs", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    k.render_setup(samples=24, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.12, 0.16, 0.25), horizon=(0.75, 0.58, 0.42), ground=(0.2, 0.18, 0.16), strength=1.0)
    # mirror-polished ivory marble floor (low roughness for clear reflection of Krishna & emblems)
    marble_floor = k.mat("mirror_ivory", (0.76, 0.72, 0.66), rough=0.04, spec=0.95)
    k.tag(k.plane("sabha_floor", 24, 52, (0, 20, 0), marble_floor), "floor")
    # symmetrical Hastinapura sabha hall
    ivory_col = k.mat_noise("ivory_pillar", (0.68, 0.63, 0.56), (0.82, 0.77, 0.69), scale=1.5, rough=0.35, bump=0.2)
    wall_m = k.mat_noise("sabha_wall", (0.42, 0.32, 0.24), (0.58, 0.46, 0.35), scale=0.8, rough=0.65, bump=0.3)
    hall_objs = k.hall(length=42, width=14, h=10, spacing=6, m=ivory_col, wall_m=wall_m, arches=True, back_wall=True, roof=True, name="sabha")
    # crimson royal banners & warm brass oil lamps along the colonnade
    crim_m = k.mat("royal_crimson", (0.52, 0.03, 0.04), rough=0.6)
    brass_m = k.mat("lamp_brass", (0.85, 0.6, 0.2), rough=0.25, metal=0.9)
    flame_m = k.emission("lamp_flame", (1.0, 0.62, 0.15), 14.0)
    for y in (4, 10, 16, 22, 28):
        for sx in (-1, 1):
            hall_objs.append(a4.drape(k, sx * 6.4 - 0.5, sx * 6.4 + 0.5, 9.2, 5.2, y, crim_m, folds=4, depth=0.05, name=f"ban_{sx}_{y}"))
            hall_objs.append(k.cyl(f"lamp_{sx}_{y}", 0.14, 1.35, (sx * 5.2, y + 2.0, 0), brass_m, seg=12, r2=0.08))
            hall_objs.append(k.sphere(f"flame_{sx}_{y}", 0.1, (sx * 5.2, y + 2.0, 1.45), flame_m, seg=10))
            k.light("POINT", (sx * 5.2, y + 2.0, 1.65), color=(1.0, 0.65, 0.22), energy=180, size=0.25)
    for o in hall_objs:
        k.tag(o, "hall")
    # seated courtiers flanking both sides of the central aisle
    court_skin = k.mat("court_skin", (0.45, 0.22, 0.12), rough=0.5)
    court_robe = k.mat("court_robe", (0.55, 0.42, 0.24), rough=0.75)
    court_dark = k.mat("court_crimson", (0.35, 0.06, 0.06), rough=0.75)
    courtiers = []
    for i, y in enumerate((3.5, 6.5, 9.5, 12.5, 15.5, 18.5)):
        for sx in (-1, 1):
            courtiers.append(a4.sage(k, (sx * 3.6, y, 0.0), face=sx * 80, seated=True, skin=court_skin,
                                     cloth=court_robe if i % 2 == 0 else court_dark, beard=(i % 3 == 0),
                                     look_up=15, palms=False, scale=1.0, name=f"courtier_{sx}_{i}", seed=i + sx + 10))
    for o in courtiers:
        k.tag(o, "courtiers")
    # Krishna levitating at center of the sabha aisle
    k_pos = (0.0, 14.5, 0.45)
    k.hero("krishna", k_pos, 0, "levitate", scale=1.08, tag_name="krishna")
    # electric-cyan spectral arms + golden Sudarshana Chakra & Panchajanya conch emblems
    cam = Vector((0.0, -2.5, 1.85))
    cy_m = k.glow_falloff("sabha_cyan", (0.1, 0.85, 1.0), 7.5, 1.4)
    gold_m = k.emission("emblem_gold", (1.0, 0.76, 0.22), 10.0)
    embs = [
        a4.chakra(k, (-1.85, 14.8, 2.35), 0.72, cam, color=(1.0, 0.75, 0.2), strength=12.0, teeth=14, name="sudarshana_emb"),
        k.cyl("conch_body", 0.32, 0.75, (1.85, 14.8, 2.05), gold_m, seg=14, r2=0.04, rot=(35, 25, 0)),
        k.halo((0.0, 15.2, 2.05), 1.9, color=(0.15, 0.88, 1.0), strength=6.5, face_to=cam, rings=3, rays=12, name="kr_halo"),
    ]
    for side in (-1, 1):
        for i in range(3):
            ang = math.radians(-20 + i * 32)
            sh = Vector((side * 0.35, 14.7, 1.7 + i * 0.12))
            el = sh + Vector((side * math.cos(ang) * 0.9, -0.1, math.sin(ang) * 0.8 + 0.15))
            hd = el + Vector((side * math.cos(ang + 0.2) * 0.95, -0.2, math.sin(ang + 0.2) * 0.9 + 0.25))
            embs.append(a4.tube(k, [sh, el, hd], 0.1, 0.055, cy_m, name=f"sp_arm_{side}_{i}", seg=8))
            embs.append(k.sphere(f"sp_hand_{side}_{i}", 0.08, hd, cy_m, seg=10))
    for o in embs:
        o.visible_shadow = False
        k.tag(o, "emblems")
    # diagonal cathedral sunbeams cutting from upper right across Krishna
    rays = k.light_rays((6.5, 11.0, 10.2), (-2.0, 15.5, 0.2), n=8, length=16, spread=12, width=(0.45, 1.4),
                        color=(1.0, 0.9, 0.68), strength=1.5, seed=269)
    for o in rays:
        k.tag(o, "rays")
    k.light("SPOT", (6.5, 11.0, 9.8), color=(1.0, 0.9, 0.72), energy=3500, size=1.0, target=(0, 14.5, 1.6), spot=38)
    k.light("POINT", (0.0, 13.8, 2.0), color=(0.2, 0.88, 1.0), energy=450, size=0.6)
    k.camera(tuple(cam), (0.0, 16.0, 2.2), lens=24)
    k.post(posterize=10, ink=0.6, bloom=0.6, bloom_threshold=1.1, vignette=0.28, contrast=10, saturation=1.15)
