"""CON-0384 Celestial Gandharva sky-leviathan gliding silently behind Hastinapura palace ruins: dark weathered stone
archways on the left and warm burnt-orange autumn trees in the foreground framing distant white tiered temples
and bright white cumulus clouds as a giant moss-backed pale-grey sky whale glides diagonally across the sky."""
import math
import random

TITLE = "Celestial sky-whale gliding behind weathered ruins, autumn trees & white temples"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal moss-backed pale-grey sky-whale gliding diagonally across the sky", src="description / required_assets", tags=["sky_leviathan"], min=0.09, where="top"),
    dict(item="Dark weathered stone archways framing the left foreground", src="description / palette", tags=["stone_arches"], min=0.12, where="left"),
    dict(item="Warm burnt-orange autumn trees in the foreground", src="description / palette", tags=["autumn_trees"], min=0.10),
    dict(item="Distant white tiered temples beneath the clouds", src="description / required_assets", tags=["white_temples"], min=0.03),
    dict(item="Bright sunlit cumulus clouds behind the temples and leviathan", src="lighting / palette", tags=["cumulus"], min=0.10, where="top"),
    dict(item="Wind-blown burnt-orange autumn leaf particles", src="vfx", tags=["leaf_particles"], min=0.004),
    dict(item="Locked-off slight low-angle scenic framing", src="camera", cam=dict(lens_max=34, z_max=2.4, pitch_min=1)),
    dict(item="Crisp bright daylight illuminating white clouds, warm autumn foliage, and shadowed stone arches", src="lighting", visual=True),
]
VISUAL = {7: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.42, 0.86), horizon=(0.68, 0.84, 0.96), ground=(0.24, 0.22, 0.16), strength=1.05)
    k.sun(azimuth=-55, elevation=38, color=(1.0, 0.94, 0.82), strength=4.2)

    slate_stone = k.mat_noise("ruin_slate", (0.12, 0.13, 0.15), (0.24, 0.25, 0.26), scale=2.0, rough=0.88, bump=0.55)
    moss_g = k.mat_noise("sage_moss", (0.18, 0.28, 0.16), (0.34, 0.44, 0.26), scale=1.8, rough=0.85, bump=0.45)
    white_temple = k.mat_noise("white_shikhara", (0.76, 0.75, 0.72), (0.90, 0.89, 0.85), scale=2.2, rough=0.65)
    autumn_leaf = k.mat_noise("burnt_autumn", (0.72, 0.24, 0.04), (0.95, 0.48, 0.08), scale=2.5, rough=0.65)
    bark = k.mat_noise("aut_bark", (0.14, 0.10, 0.07), (0.24, 0.17, 0.11), scale=3.5, rough=0.9)

    k.ground(220, c1=(0.20, 0.24, 0.14), c2=(0.38, 0.30, 0.16), scale=1.2)

    # Dark weathered stone archways framing the left foreground
    for i in range(3):
        y = -1.5 + i * 3.8
        p = k.pillar((-4.2, y, 0.0), h=6.2, r=0.52, m=slate_stone, name=f"arch_p{i}")
        k.tag(p, "stone_arches")
        if i > 0:
            a = k.arch((-4.2, y - 3.8, 6.6), (-4.2, y, 6.6), 1.6, 0.7, slate_stone, name=f"arch_a{i}", pointed=0.6)
            k.tag(a, "stone_arches")
    wall_l = k.box("ruin_wall_l", (1.4, 12.0, 2.2), (-5.2, 2.5, 1.1), slate_stone)
    k.tag(wall_l, "stone_arches")

    # Warm burnt-orange autumn trees in the foreground
    for tx, ty, sd in ((4.8, 1.0, 1), (-2.6, 3.2, 2), (6.5, 6.5, 3)):
        tr, lf = k.tree((tx, ty, 0.0), h=8.5, trunk_r=0.42, canopy_r=4.0, bark=bark, leaf=autumn_leaf, seed=sd, roots=6, name=f"aut_t{sd}")
        k.tag(tr, "autumn_trees")
        k.tag(lf, "autumn_trees")

    # Distant white tiered temples
    for tx, ty, th, tr_r in ((0.5, 24.0, 11.0, 2.6), (5.5, 27.0, 9.5, 2.2), (-3.8, 28.0, 8.5, 2.0)):
        sp = k.spire((tx, ty, 0.0), h=th, r=tr_r, m=white_temple, tiers=6, name=f"wtemp_{tx}")
        k.tag(sp, "white_temples")

    # Bright sunlit white cumulus clouds behind
    cld_w = k.mat("cumulus_w", (0.90, 0.92, 0.95), rough=0.92)
    k.tag(A.blobs(k, "cumulus_l", (-10.0, 42.0, 12.0), (8.0, 5.0, 4.0), 10, (3.2, 6.2), cld_w, seed=1), "cumulus")
    k.tag(A.blobs(k, "cumulus_r", (11.0, 44.0, 13.5), (8.0, 5.0, 4.0), 10, (3.2, 6.2), cld_w, seed=2), "cumulus")

    # Colossal pale-grey moss-backed sky-whale gliding diagonally overhead
    whale_grey = k.mat_noise("levi_grey", (0.58, 0.62, 0.66), (0.76, 0.80, 0.84), scale=0.8, rough=0.65)
    wx, wy, wz = 2.0, 32.0, 12.5
    whale = k.join([
        k.sphere("l_head", 3.6, (wx - 6.0, wy - 1.5, wz + 2.2), whale_grey, seg=22, scale=(1.5, 0.9, 1.0)),
        k.sphere("l_back", 3.4, (wx, wy, wz + 1.8), moss_g, seg=22, scale=(1.75, 0.85, 0.9)),
        k.sphere("l_tail", 2.1, (wx + 7.2, wy + 2.0, wz - 0.8), whale_grey, seg=16, scale=(1.8, 0.7, 0.65)),
        k.box("l_fluke", (3.0, 6.2, 0.35), (wx + 11.2, wy + 3.0, wz - 2.4), whale_grey, rot=(15, -24, 14)),
        k.box("l_fin", (2.2, 5.2, 0.35), (wx - 2.0, wy - 2.8, wz - 1.2), whale_grey, rot=(32, 22, -18)),
    ], "sky_leviathan")
    k.tag(whale, "sky_leviathan")

    # Wind-blown autumn leaf particles
    k.tag(k.motes((0.0, 3.0, 2.8), (5.5, 4.0, 2.2), 110, (0.03, 0.065), (0.98, 0.45, 0.06), 1.8, seed=84, name="aut_leaves"), "leaf_particles")

    k.camera((-0.8, -8.5, 1.6), (1.2, 22.0, 5.2), lens=28)
    k.post(mist=(22, 85, (0.72, 0.82, 0.90), 0.30), bloom=0.35, contrast=8, saturation=1.15, vignette=0.18)
