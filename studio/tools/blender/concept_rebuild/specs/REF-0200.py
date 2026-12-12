"""REF-0200 Commander before the dhvajas at dusk (reel 9:16, UE5-style real-time 3D): low angle behind Karna's
shoulders, a crested commander in a heavy charcoal cloak faces a forest of tall war banners and spear tips against a cool
twilight-blue sky; ranks of Kaurava soldiers stand in silhouette, warm orange torches and sparks flicker along the line,
bronze rims catch the sky. Original Mahabharata staging."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna Before the War Banners at Dusk"
CHECKLIST = [
    dict(item="Crested commander silhouette from behind, centre foreground", src="start_beats / camera_angle",
         tags=["commander"], min=0.12, where="center"),
    dict(item="Tall war banners (dhvajas) against the sky", src="start_beats / mahabharata_application",
         tags=["banners"], min=0.03),
    dict(item="Flickering orange torches and sparks", src="lighting / vfx_elements", tags=["torches"], min=0.002),
    dict(item="Ranks of soldiers in silhouette", src="shot_scale", tags=["army"], min=0.05),
    dict(item="Cool twilight-blue sky", src="lighting / palette", tags=["sky"], min=0.25),
    dict(item="Low angle behind the shoulder", src="camera_angle", cam=dict(pitch_min=2, z_max=1.8)),
    dict(item="Cool blue backlight silhouettes, warm torch accents, metallic rim on bronze", src="lighting", visual=True),
    dict(item="Palette twilight slate-blue, dark bronze, antique gold, charcoal cloaks, ember orange", src="palette",
         visual=True),
]
TARGET_CELL = (0, 3)
VISUAL = {
    6: "partial: blue dusk backlight silhouettes the cloaked commander, banners and ranks, warm torches and sparks "
       "dot the line; the sky reads greyer and paler than the cell's saturated twilight blue",
    7: "partial: slate-blue, charcoal cloak, ember orange and gold neck/crest read; little bronze rim on the armour "
       "(the cloak hides most of it)",
}


def build(k):
    import random
    import _s2
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.25, 0.6), horizon=(0.45, 0.6, 0.85), ground=(0.04, 0.04, 0.05), strength=1.2)
    k.sun(azimuth=180, elevation=4, color=(0.6, 0.7, 1.0), strength=1.0)
    k.ground(size=300, c1=(0.04, 0.035, 0.03), c2=(0.08, 0.06, 0.05), scale=0.4)
    sky = _s2.grad_card(k, "sky", (0, 160, 60), (500, 200), (0.4, 0.55, 0.85), (0.04, 0.12, 0.45), strength=1.0)
    k.tag(sky, "sky")
    # Karna from behind under a heavy charcoal cloak with a bronze crest
    k.hero("karna", (0, 0, 0), face=180, pose_name="stand", tag_name="commander")
    cloak = k.mat("cloak_m", (0.035, 0.03, 0.035), 0.85)
    ck = k.cyl("cloak", 0.32, 1.45, (0, 0.05, 0.05), cloak, seg=24, r2=0.24)
    ck.scale = (1.35, 0.8, 1.0)
    bronze = k.mat("bronze_m", (0.45, 0.28, 0.12), 0.3, metal=1.0)
    crest = k.cyl("crest", 0.05, 0.4, (0, 0.02, 1.7), bronze, seg=12, r2=0.09)
    plume = k.sphere("plume", 0.12, (0, 0.05, 2.12), k.mat("plume_m", (0.08, 0.06, 0.05), 0.9), seg=12,
                     scale=(0.6, 1.5, 1.2))
    _s2.tag_all(k, [ck, crest, plume], "commander")
    # army ranks in silhouette
    sil = k.silhouette_mat("army_sil", (0.03, 0.03, 0.04))
    A = []
    for row, (y, n) in enumerate([(6, 14), (9, 18), (13, 24), (19, 30)]):
        A += k.soldier_line(-14, 14, y, n, kind="krk_kaurava_soldier", m=sil, seed=row, face=180, jitter=0.6,
                            tag_name="army")
    # war banners on tall poles
    rnd = random.Random(3)
    pole_m = k.mat("pole_m", (0.05, 0.04, 0.03), 0.8)
    cloth = [k.mat("ban_a", (0.12, 0.05, 0.05), 0.8), k.mat("ban_b", (0.06, 0.05, 0.06), 0.8)]
    B = []
    for i, (x, y) in enumerate([(-4.5, 9), (-1.8, 14), (2.2, 11), (5.0, 15), (-7, 18), (8, 20), (0.6, 22)]):
        hgt = rnd.uniform(8, 11)
        B.append(k.cyl(f"pole{i}", 0.06, hgt, (x, y, 0), pole_m, seg=8))
        B.append(k.cyl(f"tip{i}", 0.08, 0.5, (x, y, hgt), bronze, seg=8, r2=0.0))
        B.append(_s2.banner(k, (x + 0.05, y, hgt - 0.3), 1.0, 2.4, cloth[i % 2], face=rnd.uniform(-20, 20),
                            name=f"banner{i}"))
    _s2.tag_all(k, B, "banners")
    # torches along the line
    T = []
    for i, x in enumerate([-6, -3.2, 2.8, 6.5, -1, 4.2]):
        y = 8 + (i % 3) * 3
        T.append(k.cyl(f"torch_pole{i}", 0.04, 2.6, (x, y, 0), pole_m, seg=6))
        T.append(k.sphere(f"torch_fire{i}", 0.14, (x, y, 2.75), k.emission(f"fire_m{i}", (1.0, 0.45, 0.1), 40), seg=10,
                          scale=(1, 1, 1.6)))
        k.light("POINT", (x, y - 0.3, 2.8), color=(1.0, 0.5, 0.15), energy=250, size=0.2)
    _s2.tag_all(k, T, "torches")
    k.motes((0, 10, 3.5), (8, 4, 1.5), n=70, r=(0.015, 0.035), color=(1.0, 0.55, 0.15), strength=15, seed=4,
            name="sparks")
    k.light("AREA", (0, 8, 6), color=(0.55, 0.7, 1.0), energy=1200, size=8, target=(0, 0, 1.5))   # sky rim
    k.camera((0.15, -2.6, 1.15), (0, 12, 3.4), lens=32)
    k.post(mist=(10, 80, (0.25, 0.38, 0.65), 0.15), bloom=0.4, vignette=0.3, contrast=6)
