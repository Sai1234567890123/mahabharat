"""CON-0338 Multi-biome monumental lookdev benchmark: colossal grey-blue ribbed Maya Sabha cathedral cavern pierced
by volumetric top-shafts, glowing distant portal, drifting cloud banks, and a tiny human scale figure on a stone bridge."""
import math

TITLE = "Colossal grey-blue ribbed cavern with god-rays, portal & tiny hero"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal grey-blue ribbed cathedral cavern arches and rock walls", src="description / assets", tags=["cavern"], min=0.25),
    dict(item="Foreground stone bridge causeway leading toward the abyss", src="description", tags=["bridge"], min=0.08, where="bottom"),
    dict(item="Tiny lone hero scale figure on the causeway", src="shot scale / description", tags=["hero"], min=0.006),
    dict(item="Glowing distant portal doorway at the end of the cavern", src="description / lighting", tags=["portal"], min=0.02),
    dict(item="Extreme wide monumental low-angle vista", src="camera", cam=dict(lens_max=28, z_max=3.0, pitch_min=5)),
    dict(item="Cold slate cathedral top-shafts and mist contrasting with glowing golden-cyan portal", src="lighting", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.06, 0.13), horizon=(0.08, 0.17, 0.28), ground=(0.02, 0.03, 0.05), strength=0.75)

    slate = k.mat_noise("cavern_slate", (0.08, 0.11, 0.16), (0.18, 0.24, 0.33), scale=0.8, rough=0.78, bump=0.5)
    wet_rock = k.mat_noise("wet_bridge", (0.05, 0.07, 0.10), (0.12, 0.16, 0.22), scale=1.5, rough=0.35, bump=0.45)

    # Colossal ribbed stone cavern arches + cliff walls
    for i in range(8):
        y = -2.0 + i * 7.5
        for sx in (-1, 1):
            p = k.pillar((sx * 13.0, y, -4.0), h=20.0, r=1.1, m=slate, bands=4, name=f"rib_p{sx}_{i}")
            k.tag(p, "cavern")
        rib = k.arch((-13.0, y, 16.0), (13.0, y, 16.0), 12.0, 1.35, slate, name=f"rib_a{i}", pointed=1.0)
        k.tag(rib, "cavern")
    for sx in (-1, 1):
        cliff = k.mountains((sx * 24.0, 26.0, -6.0), width=65.0, height=34.0, depth=12.0, m=slate, seed=3 + sx, peaks=8, name=f"cliff{sx}")
        k.tag(cliff, "cavern")
    roof_slab = k.box("cavern_roof", (40.0, 66.0, 2.0), (0.0, 28.0, 31.0), slate)
    k.tag(roof_slab, "cavern")

    # Foreground stone bridge causeway
    bridge = k.box("bridge_deck", (4.6, 56.0, 1.2), (0.0, 20.0, -0.6), wet_rock)
    k.tag(bridge, "bridge")
    for i in range(10):
        y = -4.0 + i * 5.0
        for sx in (-1, 1):
            bol = k.box(f"bollard{sx}_{i}", (0.45, 0.45, 1.1), (sx * 2.1, y, 0.55), slate)
            k.tag(bol, "bridge")

    # Glowing portal at far end
    p_frame = k.arch((-4.5, 50.0, 0.0), (4.5, 50.0, 0.0), 11.0, 1.1, slate, name="portal_frame", pointed=1.0)
    k.tag(p_frame, "portal")
    p_glow = k.halo((0.0, 50.5, 5.5), 4.2, (0.45, 0.85, 1.0), 16.0, face_to=(0.0, -10.5, 1.8), rings=2, rays=8, name="portal_glow")
    p_core = k.plane("portal_core", 5.5, 9.5, (0.0, 51.0, 4.8), k.emission("p_core_m", (0.75, 0.95, 1.0), 8.0), rot=(90, 0, 0))
    k.tag(p_glow, "portal")
    k.tag(p_core, "portal")

    # Tiny lone hero figure on the causeway
    hero = k.hero("arjuna", (0.0, 1.0, 0.0), 180, "stand", tag_name="hero")
    A.slim(hero, 1)

    # Volumetric-style god-ray shafts and drifting mist clouds
    cloud_m = k.mat("cavern_cloud", (0.28, 0.36, 0.48), 0.95)
    k.tag(A.blobs(k, "mist_bank_l", (-9.0, 24.0, 1.5), (5.0, 10.0, 2.0), 10, (2.2, 4.2), cloud_m, seed=5), "cavern")
    k.tag(A.blobs(k, "mist_bank_r", (9.0, 26.0, 2.0), (5.0, 10.0, 2.0), 10, (2.2, 4.2), cloud_m, seed=6), "cavern")
    for r in k.light_rays((-4.0, 18.0, 30.0), (2.0, 22.0, 0.0), n=10, length=34, spread=12, width=(0.8, 2.8),
                          color=(0.65, 0.82, 1.0), strength=2.6, seed=9):
        k.tag(r, "portal")

    # Cathedral top-shaft light & portal bounce
    k.light("SPOT", (-4.0, 16.0, 28.0), (0.68, 0.85, 1.0), 35000, 3.0, target=(0.0, 16.0, 0.0), spot=55.0)
    k.light("AREA", (0.0, 48.0, 6.0), (0.45, 0.85, 1.0), 6000, 6.0, target=(0.0, 4.0, 1.5))
    k.light("AREA", (0.0, -4.0, 4.0), (0.25, 0.42, 0.65), 400, 5.0, target=(0.0, 2.0, 1.0))

    k.camera((0.0, -10.5, 1.8), (0.0, 28.0, 10.5), lens=21)
    k.post(mist=(18, 85, (0.09, 0.17, 0.28), 0.52), bloom=0.55, contrast=10, saturation=1.1, vignette=0.28)
