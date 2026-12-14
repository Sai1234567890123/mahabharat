"""CON-0075 Sunburst Banner-Forest Army Silhouette (ForestRuins). Dark foreground rows of lifted spears and saffron
standards silhouetted against a rising sun behind distant step-towers; low wide 24 mm horizon shot, haze + sun bloom.
Reel REF-0025 is a phone recording of a projection screen; TARGET_CELL (7, 6) is the army-under-mountain-sunrise frame,
mostly black around the screen, so its score is rough."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Sunburst Banner-Forest Army Silhouette"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark foreground rows of lifted spears", src="description", tags=["spears"], min=0.03),
    dict(item="Saffron standards / banner forest over the army", src="description / assets", tags=["banners"], min=0.03),
    dict(item="Army silhouette (soldiers with raised hands)", src="description / animation", tags=["army"], min=0.06, where="lower_third"),
    # sun min lowered 0.004 -> 0.002: a believable sun disc at 24 mm is small; the old big halo read as a flat pale disc
    dict(item="Rising sun on the horizon", src="description / lighting", tags=["sun"], min=0.002),
    dict(item="Distant step-towers behind the army", src="description", tags=["towers"], min=0.01),
    dict(item="Low wide 24 mm horizon camera", src="camera", cam=dict(lens_max=26, z_max=2.0)),
    dict(item="Heavy atmospheric haze + sun bloom, orange vs icy blue split", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: thick orange haze, a compact hot sun rising between the step-towers with soft bloom, and an icy-violet sheen on the ground in front of the black ranks; the icy blue is still weak and the saffron flags read as flat cards"}


def build(k):
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    cam = Vector((0, -12, 1.2))
    k.world_sky(zenith=(0.02, 0.08, 0.26), horizon=(1.0, 0.48, 0.16), ground=(0.08, 0.05, 0.04), strength=1.0,
                sun_dir=(0.02, 1.0, 0.085), sun_color=(1.0, 0.7, 0.35), sun_glow=1.2, glow_size=0.012)
    k.sun(azimuth=180, elevation=4, color=(1.0, 0.6, 0.3), strength=3.0)
    k.ground(c1=(0.06, 0.04, 0.03), c2=(0.12, 0.08, 0.05), scale=0.5)
    sil = k.silhouette_mat("sil", (0.02, 0.012, 0.01))
    saffron = k.mat("saffron", (1.0, 0.42, 0.05), 0.7, emit=(1.0, 0.4, 0.06), emit_strength=0.18)
    # distant step-towers (temple ruins) silhouetted in haze
    tm = k.mat("tower_stone", (0.25, 0.12, 0.08), 0.9)
    T = [_s5.step_tower(k, (x, y, 0), base=b, h=hh, tiers=8, m=tm, name=f"tower{i}")
         for i, (x, y, b, hh) in enumerate(((-38, 120, 16, 34), (-14, 140, 12, 26), (26, 125, 18, 40), (52, 150, 12, 22)))]
    _s5.tag_all(k, T, "towers")
    # rising sun between the towers
    sun, glow = _s5.sun_disc(k, (4, 200, 21), 8.0, cam, color=(1.0, 0.8, 0.5), strength=12, glow=1.2)
    glow.hide_render = True   # the halo sphere read as a big pale face-on disc; the sky sun_glow does the bloom
    k.tag(sun, "sun")
    # army: rows of figures with raised arms
    A = [_s5.crowd(k, -22, 22, y0, y0 + 5, n, sil, arms_up=1.0, seed=i, name=f"army{i}")
         for i, (y0, n) in enumerate(((2, 60), (9, 70), (18, 80), (30, 90)))]
    _s5.tag_all(k, A, "army")
    S = [_s5.spear_row(k, -24, 24, y, n, h=(3.0, 5.0), m=sil, lean=10, seed=10 + i, name=f"spears{i}")
         for i, (y, n) in enumerate(((1.5, 40), (6, 45), (12, 45), (22, 50)))]
    _s5.tag_all(k, S, "spears")
    B = []
    for i, (x, y) in enumerate(((-7, 3), (-3.5, 1), (2.5, 4), (6.5, 2), (-11, 7), (10, 8), (-1, 10), (14, 14), (-16, 15),
                                (4, 16), (-6, 22), (9, 24))):
        B.append(_s5.banner(k, (x, y, 0), h=6.5 + (i % 3), w=1.6, flag_h=2.2, pole_m=sil, flag_m=saffron, seed=i, name=f"ban{i}"))
    _s5.tag_all(k, B, "banners")
    k.light("AREA", (0, -20, 8), color=(0.4, 0.6, 1.0), energy=3500, size=10, target=(0, 5, 2))   # cold front fill: icy sheen on the near ranks
    k.camera(tuple(cam), (0, 40, 6.5), lens=24)
    k.post(mist=(15, 160, (1.0, 0.52, 0.22), 0.5), bloom=0.9, bloom_threshold=0.8, kuwahara=5, vignette=0.35,
           saturation=1.15, contrast=8)
