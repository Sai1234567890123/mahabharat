"""CON-0031 Vajra vs. Agneyastra Color Duel: wide lateral 35 mm confrontation splitting frame warmth between a glowing
amber fire-astra on the left and a jagged cyan lightning arrow streaking right. 2D Anime / Cel-Shaded Sakuga."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vajra vs. Agneyastra Color Duel"
CHECKLIST = [
    dict(item="Opposing warriors confronting each other across the battlefield", src="description / assets", tags=["warriors"], min=0.03),
    dict(item="Glowing amber fire-astra raised on the left", src="description / assets", tags=["agneyastra"], min=0.02, where="left"),
    dict(item="Jagged cyan lightning Vajra arrow streaking on the right", src="description / assets", tags=["vajra"], min=0.015, where="right"),
    dict(item="Dark battlefield dust and ground framing the duel", src="lighting / set", tags=["dust"], min=0.03),
    dict(item="Wide lateral 35 mm clash framing", src="camera", cam=dict(lens_min=28, lens_max=42)),
    dict(item="Dual contrasting amber-vs-cyan emissive keys in dark dust", src="lighting / palette", visual=True),
    dict(item="Hyper-kinetic electrified anime sakuga confrontation", src="story / style / vfx", visual=True),
]
TARGET_CELL = (4, 7)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.014, 0.032), horizon=(0.03, 0.04, 0.08), ground=(0.01, 0.01, 0.02), strength=0.8)
    k.ground(c1=(0.03, 0.025, 0.035), c2=(0.06, 0.05, 0.07), scale=0.6)

    # Left warrior (Karna raising Agneyastra) & Right warrior (kit Pandava archer launching Vajra)
    k.hero("karna", (-4.2, 1.5, 0.0), face=-85, pose_name="arms_raised", tag_name="warriors")
    sil = k.silhouette_mat("archer_sil", (0.02, 0.025, 0.04))
    arj = k.kit("krk_pandava_archer", (4.2, 1.5, 0.0), face=85, scale=1.08, m=sil)
    k.tag(arj, "warriors")

    # Left: glowing amber-orange Agneyastra fireball + swirling flame ribbons
    fire_core = k.emission("agneyastra_core", (1.0, 0.52, 0.08), 28.0)
    fire_soft = k.glow_falloff("agneyastra_soft", (1.0, 0.38, 0.05), 10.0, 1.3)
    fb = k.sphere("fire_orb", 0.72, (-3.4, 1.1, 2.45), fire_core, seg=20)
    fb_halo = k.sphere("fire_halo", 1.25, (-3.4, 1.1, 2.45), fire_soft, seg=20)
    fb_arc = k.smear((-3.4, 1.1, 2.45), 1.05, -40, 220, width=0.22, color=(1.0, 0.58, 0.12), strength=14.0, plane_rot=(80, 15, 0), name="fire_swirl")
    for o in (fb, fb_halo, fb_arc):
        o.visible_shadow = False
        k.tag(o, "agneyastra")
    k.tag(a1.embers(k, (-3.2, 1.1, 2.4), (1.2, 0.6, 1.0), n=55, color=(1.0, 0.55, 0.1), strength=16.0, seed=31,
                    name="fire_sparks", dir=(0.7, 0.0, 0.4)), "agneyastra")

    # Right: jagged electric-cyan Vajra lightning arrow + streaking bolts toward center
    cyan_em = k.emission("vajra_cyan", (0.18, 0.92, 1.0), 30.0)
    cyan_soft = k.glow_falloff("vajra_soft", (0.12, 0.85, 1.0), 10.0, 1.4)
    v_arrow = k.arrow((3.4, 1.2, 1.95), (0.6, 1.2, 2.25), r=0.04, m=cyan_em, head_m=cyan_em, name="vajra_arrow")
    v_arrow.visible_shadow = False
    k.tag(v_arrow, "vajra")
    for i, (p0, p1) in enumerate((
        ((3.8, 1.2, 1.95), (0.3, 1.2, 2.3)),
        ((4.5, 1.4, 2.6), (0.8, 1.2, 2.15)),
        ((3.2, 1.0, 1.5), (0.9, 1.2, 2.45)),
    )):
        b = a1.lightning_bolt(k, p0, p1, cyan_em, segments=10, jitter=0.38, width=0.09, seed=31 + i, forks=3, name=f"vajra_bolt{i}")
        k.tag(b, "vajra")
    v_glow = k.sphere("vajra_tip_glow", 0.65, (0.65, 1.2, 2.25), cyan_soft, seg=16)
    v_glow.visible_shadow = False
    k.tag(v_glow, "vajra")

    # Dual contrasting emissive key lights
    k.light("POINT", (-3.2, 0.4, 2.4), color=(1.0, 0.48, 0.08), energy=1800, size=0.6)
    k.light("POINT", (3.0, 0.4, 2.2), color=(0.15, 0.88, 1.0), energy=1800, size=0.6)

    # Dark dust clouds in background & low ground
    dust_m = k.glow_falloff("duel_dust_m", (0.09, 0.10, 0.15), 0.7, 1.8)
    for i, (dx, dy, dz, sx) in enumerate(((-4, 5, 1.2, 4.5), (4, 5, 1.2, 4.5), (0, 7, 1.8, 6.5))):
        d = k.sphere(f"duel_dust{i}", 1.0, (dx, dy, dz), dust_m, seg=14, scale=(sx, 1.5, 1.8))
        d.visible_shadow = False
        k.tag(d, "dust")

    k.camera((0.0, -11.5, 1.85), (0.0, 1.5, 1.95), lens=35)
    k.post(mist=(12, 55, (0.04, 0.05, 0.09), 0.35), bloom=1.0, bloom_threshold=0.82, posterize=10, ink=0.85, vignette=0.35, contrast=12)
