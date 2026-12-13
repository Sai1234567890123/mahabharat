"""CON-0367 Vrindavan monsoon jungle wildlife study: iridescent royal-blue peacock with bronze-green fanned plumage
perched on a dark mossy branch framed by dense emerald jungle foliage veiled in soft white monsoon mist."""
import math
import random

TITLE = "Vrindavan monsoon forest: iridescent peacock perched in misty emerald foliage"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Iridescent royal-blue and bronze-green fanned peacock perched on branch", src="description / palette", tags=["peacock"], min=0.04, where="center"),
    dict(item="Dark gnarled mossy tree branch supporting the peacock", src="description", tags=["moss_branch"], min=0.06),
    dict(item="Dense emerald and lime jungle foliage framing the perch", src="palette / lighting", tags=["jungle_trees"], min=0.22),
    dict(item="Soft bright white monsoon mist banks veiling the upper background", src="lighting / description", tags=["monsoon_mist"], min=0.08, where="top"),
    dict(item="Eye-level to slight low-angle wildlife telephoto framing", src="camera", cam=dict(lens_min=42, z_min=1.0, z_max=2.0, pitch_min=0, pitch_max=10)),
    dict(item="Diffused overcast monsoon light with white mist behind dark emerald foliage and iridescent plumage", src="lighting", visual=True),
]
VISUAL = {5: "partial: soft overcast light, royal-blue peacock with fanned green-bronze plumage and emerald/lime foliage read; the mist banks are solid pale-grey blobs rather than soft veils and the branch renders pale green, not dark"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.68, 0.74, 0.78), horizon=(0.82, 0.86, 0.88), ground=(0.08, 0.16, 0.08), strength=0.95)
    k.sun(azimuth=-35, elevation=55, color=(0.92, 0.96, 1.0), strength=2.6)

    moss_bark = k.mat_noise("moss_bough", (0.06, 0.10, 0.05), (0.14, 0.22, 0.08), scale=3.5, rough=0.88, bump=0.55)
    emerald = k.mat_noise("vr_emerald", (0.04, 0.18, 0.05), (0.14, 0.38, 0.10), scale=2.0, rough=0.72, bump=0.3)
    lime_leaf = k.mat_noise("vr_lime", (0.12, 0.34, 0.08), (0.28, 0.52, 0.14), scale=2.4, rough=0.68)

    k.ground(120, c1=(0.04, 0.12, 0.04), c2=(0.10, 0.24, 0.07), scale=1.5)

    # Dark gnarled mossy foreground branch across center
    bough = k.join([
        k.cyl("main_bough", 0.18, 5.2, (-2.6, 2.0, 1.35), moss_bark, seg=14, r2=0.13, rot=(4, 82, 6)),
        k.cyl("side_fork", 0.11, 2.4, (0.2, 2.2, 1.65), moss_bark, seg=10, r2=0.06, rot=(-18, 55, -20)),
        k.fern_card((-1.6, 1.8, 1.1), size=1.4, m=emerald, rot=(80, 0, -25), seed=4),
        k.fern_card((1.6, 2.1, 1.2), size=1.5, m=lime_leaf, rot=(80, 0, 20), seed=5),
    ], "moss_branch")
    k.tag(bough, "moss_branch")

    # Iridescent royal-blue & bronze-green fanned peacock perched at center
    royal_blue = k.mat("peacock_blue", (0.04, 0.16, 0.68), rough=0.22, metal=0.45)
    bronze_grn = k.mat("peacock_bronze", (0.14, 0.36, 0.12), rough=0.35, metal=0.35)
    ocelli_gold = k.mat("ocelli", (0.12, 0.72, 0.78), rough=0.25, metal=0.6)
    px, py, pz = 0.0, 2.1, 1.72
    bird = [
        k.sphere("p_body", 0.24, (px, py, pz + 0.12), royal_blue, seg=16, scale=(0.8, 1.25, 0.9)),
        k.cyl("p_neck", 0.075, 0.42, (px, py - 0.18, pz + 0.22), royal_blue, seg=12, r2=0.055, rot=(-14, 0, 0)),
        k.sphere("p_head", 0.085, (px, py - 0.26, pz + 0.64), royal_blue, seg=12, scale=(0.85, 1.15, 0.9)),
        k.cyl("p_beak", 0.025, 0.09, (px, py - 0.34, pz + 0.62), k.mat("beak_g", (0.55, 0.50, 0.42), 0.5), seg=6, r2=0.0, rot=(-90, 0, 0)),
    ]
    # Fanned bronze-green plumage tail feathers behind body
    for fi in range(13):
        ang = math.radians(-78 + fi * 13)
        fx = px + math.sin(ang) * 0.68
        fz = pz + 0.25 + math.cos(ang) * 0.68
        bird.append(k.cyl(f"quill{fi}", 0.02, 1.05, (px, py + 0.22, pz + 0.15), bronze_grn, seg=6, r2=0.08,
                          rot=(12, -math.degrees(ang), 0)))
        bird.append(k.sphere(f"eye_spot{fi}", 0.07, (fx, py + 0.38, fz), ocelli_gold, seg=10, scale=(1.0, 0.3, 1.3)))
    peacock = k.join(bird, "peacock")
    k.tag(peacock, "peacock")

    # Dense emerald & lime Vrindavan jungle trees flanking & enclosing bottom/sides
    for tx, ty, sd, lm in ((-4.5, 4.0, 1, emerald), (4.8, 4.5, 2, lime_leaf), (-6.2, 10.0, 3, emerald), (6.0, 11.0, 4, emerald)):
        tr, lf = k.tree((tx, ty, 0.0), h=9.5, trunk_r=0.45, canopy_r=4.6, bark=moss_bark, leaf=lm, seed=sd, roots=8, name=f"vr_t{sd}")
        k.tag(tr, "jungle_trees")
        k.tag(lf, "jungle_trees")

    # foliage clumps inside the telephoto frame: left/right framing bushes and a low hedge behind the bough
    for nm, c, sp, m, sd in (("fol_left", (-2.3, 3.5, 1.6), (0.5, 0.8, 1.1), emerald, 71),
                             ("fol_right", (2.4, 4.0, 1.5), (0.5, 0.8, 1.1), lime_leaf, 72),
                             ("fol_low", (0.0, 4.5, 0.35), (2.6, 0.6, 0.3), emerald, 73)):
        k.tag(A.blobs(k, nm, c, sp, 14, (0.45, 0.8), m, seed=sd), "jungle_trees")
    # Rolling monsoon white mist cards in upper background
    mist_m = k.mat("monsoon_mist_m", (0.76, 0.82, 0.84), rough=0.95)
    k.tag(A.blobs(k, "mist_upper", (0.0, 16.0, 4.5), (9.0, 3.0, 2.5), 10, (2.2, 4.2), mist_m, seed=67), "monsoon_mist")

    k.light("AREA", (0.0, -3.0, 5.0), (0.94, 0.98, 1.0), 1200, 5.0, target=(px, py, pz + 0.3))
    k.camera((0.0, -5.2, 1.35), (0.0, 2.2, 1.85), lens=55)
    k.post(mist=(10, 38, (0.74, 0.80, 0.82), 0.45), contrast=6, saturation=1.18, vignette=0.18)
