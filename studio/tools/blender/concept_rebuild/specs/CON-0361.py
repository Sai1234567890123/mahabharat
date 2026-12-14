"""CON-0361 Spiritual mentor counsel & storm sea awakening (2D cel-shaded Avatar-style anime): glowing spectral
cyan-white Krishna spirit floating centered in pulsing cyan aura rays and deep abyssal indigo swirls above dark
churning storm ocean waves and a warm ochre glider/skiff."""
import math
import random

TITLE = "Spiritual mentor aura: glowing cyan Krishna spirit above dark storm ocean"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Glowing spectral cyan-white mentor spirit floating centered", src="description / lighting", tags=["spirit_hero"], min=0.03, where="center"),
    dict(item="Pulsing cyan spirit aura rays and deep abyssal indigo swirls", src="vfx / palette", tags=["spirit_aura"], min=0.08),
    dict(item="Dark churning 2D stylized storm ocean waves and sea-foam", src="description / vfx", tags=["storm_sea"], min=0.16, where="bottom"),
    dict(item="Warm ochre glider/skiff slicing across the storm waves", src="palette / description", tags=["ochre_skiff"], min=0.025),
    dict(item="Symmetrical medium-wide spiritual and storm framing", src="camera", cam=dict(z_min=1.2, z_max=2.6, pitch_min=-4, pitch_max=12)),
    dict(item="Self-illuminated spectral cyan-white spirit aura contrasting with dark abyssal indigo and storm slate", src="lighting", visual=True),
]
VISUAL = {5: "partial: cyan-white spirit glows centred against a deep indigo void with blue swirl rings; the halo disc behind him washes to a pale flat plate and the foam crests read as flat pale discs rather than churning storm sea"}
# a2 fix pass (13 Dec): spirit brought to y 2.8 at 2.2x scale (0.004 -> 0.033), halo and rings moved with him and dimmed.
# Preview: auto 5/5, gate pass.


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.015, 0.03, 0.10), horizon=(0.04, 0.12, 0.22), ground=(0.01, 0.02, 0.04), strength=0.7)

    # Dark churning storm ocean waves below + white 2D sea-foam crests
    sea_m = k.mat_noise("storm_ocean", (0.02, 0.04, 0.08), (0.06, 0.14, 0.22), scale=0.8, rough=0.35, bump=0.6)
    sea = k.plane("storm_sea", 90.0, 90.0, (0.0, 22.0, 0.0), sea_m)
    k.tag(sea, "storm_sea")
    foam_m = k.mat("storm_foam", (0.62, 0.84, 0.92), rough=0.7, emit=(0.35, 0.78, 0.92), emit_strength=0.6)
    for wi in range(5):
        wy = 1.5 + wi * 3.5
        crest = A.blobs(k, f"wave{wi}", (0.0, wy, 0.2), (6.5, 0.6, 0.3), 10, (0.35, 0.85), foam_m, seed=wi + 61, squash=(2.2, 0.8, 0.45))
        k.tag(crest, "storm_sea")

    # Warm ochre glider / skiff riding the dark storm waves in lower foreground
    ochre_m = k.mat("warm_ochre", (0.86, 0.48, 0.12), rough=0.45)
    skiff = k.join([
        k.box("skiff_hull", (0.7, 2.4, 0.25), (0.0, 1.2, 0.45), ochre_m, rot=(8, 12, -18)),
        k.box("skiff_wing_l", (2.6, 0.7, 0.06), (-1.1, 1.2, 0.65), ochre_m, rot=(12, 16, -24)),
        k.box("skiff_wing_r", (2.6, 0.7, 0.06), (1.1, 1.2, 0.55), ochre_m, rot=(12, 8, -12)),
    ], "ochre_skiff")
    k.tag(skiff, "ochre_skiff")

    # Spectral cyan-white mentor spirit (Krishna) levitating centered above
    spirit_m = k.mat("spectral_cyan", (0.35, 0.88, 1.0), rough=0.3, emit=(0.45, 0.94, 1.0), emit_strength=2.8)
    kr = k.hero("krishna", (0.0, 2.8, 0.9), 0, "levitate", scale=2.2, tag_name="spirit_hero", silhouette=spirit_m)   # a2: was 1x at y 5.2 (0.004 cover)
    A.slim(kr, 1)

    # Pulsing cyan spirit aura rays + deep indigo concentric spirit rings
    aura_halo = k.halo((0.0, 3.3, 3.1), 3.0, (0.38, 0.94, 1.0), 4.0, face_to=(0.0, -7.0, 1.8), rings=2, rays=16, name="spirit_rays")
    k.tag(aura_halo, "spirit_aura")
    for ri, (rad, col) in enumerate(((2.2, (0.55, 0.98, 1.0)), (3.4, (0.12, 0.48, 0.92)), (4.5, (0.08, 0.24, 0.65)))):
        rg = k.torus(f"spirit_swirl{ri}", rad, 0.06, (0.0, 3.5 + ri * 0.2, 3.1), k.emission(f"sp_rg{ri}", col, 6.0 - ri),
                     rot=(90, 0, 0), seg=72, minor=6)
        rg.visible_shadow = False
        k.tag(rg, "spirit_aura")
    k.tag(k.motes((0.0, 3.2, 3.1), (3.8, 1.5, 2.6), 90, (0.025, 0.06), (0.5, 0.96, 1.0), 10.0, seed=61, name="spirit_motes"), "spirit_aura")

    k.light("POINT", (0.0, 1.6, 3.1), (0.38, 0.92, 1.0), 1200, 1.2)
    k.light("AREA", (-4.0, -3.0, 4.0), (0.95, 0.65, 0.30), 450, 3.0, target=(0.0, 1.2, 0.5))

    k.camera((0.0, -7.0, 1.8), (0.0, 6.0, 3.0), lens=28)
    k.post(mist=(14, 52, (0.03, 0.08, 0.18), 0.35), bloom=0.70, bloom_threshold=0.9, posterize=9, ink=0.8, contrast=10,
           saturation=1.15, vignette=0.25)
