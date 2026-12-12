"""REF-0375 Rangabhoomi arena confrontation (9:16 vertical high-key sunlit arena look): striding Karna in bright
terracotta-orange dhoti and silver chest armor carrying his crescent Vijaya bow across a pale sunlit limestone
arena floor backed by cool slate-blue shadowed stadium colonnades and foliage."""
import math

TITLE = "Rangabhoomi arena defiance: striding Karna in sunlit limestone stadium"
TARGET_CELL = (6, 7)
CHECKLIST = [
    dict(item="Striding Karna in terracotta-orange dhoti and silver armor", src="middle_beats / palette", tags=["karna"], min=0.07, where="center"),
    dict(item="Crescent Vijaya bow held in Karna's hand", src="description / assets", tags=["vijaya_bow"], min=0.004),
    dict(item="Bright sunlit pale limestone arena floor", src="lighting / palette", tags=["arena_floor"], min=0.20, where="bottom"),
    dict(item="Tiered stadium colonnade and cool slate-blue foliage in background", src="end_beats / lighting", tags=["stadium_wall"], min=0.18),
    dict(item="Eye-level to slight low-angle medium-full arena framing", src="camera_angle", cam=dict(z_min=1.0, z_max=2.0, pitch_min=-6, pitch_max=6)),
    dict(item="Crisp high-key outdoor daylight on pale limestone contrasted with cool slate-blue foliage shadow", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k)

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.54, 0.78), horizon=(0.74, 0.80, 0.86), ground=(0.45, 0.42, 0.36), strength=1.0)
    k.sun(azimuth=-42, elevation=54, color=(1.0, 0.96, 0.88), strength=4.2)

    # Pale sunlit limestone arena floor (<0.85 lum for sanity check)
    limestone = k.mat_noise("ranga_lime", (0.52, 0.48, 0.42), (0.66, 0.62, 0.54), scale=1.6, rough=0.82, bump=0.25)
    sand_wall = k.mat_noise("ranga_wall", (0.48, 0.42, 0.34), (0.64, 0.56, 0.46), scale=2.0, rough=0.8)
    blue_fol = k.mat_noise("slate_foliage", (0.14, 0.24, 0.34), (0.24, 0.36, 0.48), scale=2.5, rough=0.82)

    fl = k.plane("arena_floor", 80.0, 80.0, (0.0, 12.0, 0.0), limestone)
    k.tag(fl, "arena_floor")

    # Stadium colonnade wall, saffron/terracotta flags, and cool slate-blue foliage behind
    terr_flag = k.mat("ranga_terr", (0.86, 0.30, 0.08), rough=0.65)
    stad_objs = [
        k.box("stad_tier1", (28.0, 3.0, 2.6), (0.0, 14.0, 1.3), sand_wall),
        k.box("stad_tier2", (28.0, 3.0, 4.8), (0.0, 17.5, 2.4), sand_wall),
    ]
    for sx in (-1, 1):
        stad_objs.append(k.pillar((sx * 2.6, 11.5, 0.0), h=4.8, r=0.38, m=sand_wall, name=f"sp_{sx}"))
        stad_objs.append(k.box(f"rflag_{sx}", (0.65, 0.06, 1.8), (sx * 1.8, 12.5, 3.8), terr_flag))
        tr, lf = k.tree((sx * 4.2, 13.0, 0.0), h=7.5, trunk_r=0.35, canopy_r=3.6, bark=sand_wall, leaf=blue_fol, seed=75 + sx, roots=2, name=f"st_tr{sx}")
        stad_objs.extend([tr, lf])
    for o in stad_objs:
        k.tag(o, "stadium_wall")

    # Striding Karna in terracotta-orange dhoti & silver chest armor holding crescent bow
    silver_arm = k.mat("karna_silver", (0.68, 0.72, 0.76), rough=0.28, metal=0.88)
    ka = k.hero("karna", (0.0, 1.0, 0.0), -22, "bowed_bow", tag_name="karna", silhouette=silver_arm)
    A.slim(ka, 1)
    k.tag(A.drape(k, "terr_dhoti", 0.78, 0.95, (0.0, 1.08, 0.05), -22, terr_flag, folds=5, depth=0.06), "karna")

    bow = k.bow((-0.35, 0.75, 1.15), h=1.55, m=silver_arm, rot=(0, 0, -22),
                string_m=k.mat("bstr_w", (0.9, 0.9, 0.92), 0.5), name="vijaya_bow")
    k.tag(bow, "vijaya_bow")

    k.camera((0.0, -5.0, 1.35), (0.0, 1.0, 1.25), lens=38)
    k.post(mist=(18, 65, (0.64, 0.72, 0.80), 0.22), contrast=6, saturation=1.12, vignette=0.14)
