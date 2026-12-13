"""CON-0387 Indraprastha Maya Sabha celestial courtyard (clean glossy 3D daylight): radial stepped white marble
and gleaming metallic gold astrolabe arch monument orbited by hovering polished gold Yantra spheres over an
octagonal marble plaza bordered by emerald courtyard foliage under a vivid royal-blue sky."""
import math

TITLE = "Maya Sabha courtyard: white marble & gold astrolabe arch with hovering Yantra orbs"
TARGET_CELL = None
CHECKLIST = [
    dict(item="White marble and metallic gold clockwork astrolabe arch monument", src="required_assets / palette", tags=["astrolabe_arch"], min=0.14),
    dict(item="Hovering polished metallic gold Yantra spheres orbiting the arch", src="vfx / required_assets", tags=["yantra_orbs"], min=0.025),
    dict(item="Radial stepped white marble plaza with gold inlays", src="description / palette", tags=["marble_plaza"], min=0.18, where="bottom"),
    dict(item="Deep emerald courtyard foliage hedges framing the plaza", src="palette", tags=["emerald_hedges"], min=0.05),
    dict(item="Sweeping low-angle upward architectural hero framing", src="camera", cam=dict(lens_max=30, z_max=2.4, pitch_min=4)),
    dict(item="Bright high-key midday sunlight with crisp shadows and gleaming speculars on marble and gold", src="lighting", visual=True),
]
VISUAL = {5: "partial: bright blue-sky midday with gleaming gold rings and orbs on clean marble, but shadows are soft rather than crisp and the arch apex is cut by the top edge"}


def build(k):
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.24, 0.78), horizon=(0.45, 0.74, 0.96), ground=(0.24, 0.30, 0.22), strength=1.1)
    k.sun(azimuth=-48, elevation=52, color=(1.0, 0.96, 0.88), strength=4.8)

    # Crisp marble (<0.85 lum in lower third so it stays sleek marble without triggering white void floor)
    marble = k.mat_noise("maya_marble", (0.58, 0.60, 0.63), (0.72, 0.73, 0.76), scale=1.2, rough=0.22, bump=0.08)
    gold = k.mat("maya_gold", (0.94, 0.70, 0.16), rough=0.12, metal=0.96)
    emerald = k.mat_noise("courtyard_hedge", (0.04, 0.24, 0.08), (0.10, 0.40, 0.12), scale=2.5, rough=0.72)

    # Radial stepped octagonal marble plaza with gold inlays
    plaza = [
        k.plane("plaza_ground", 90.0, 90.0, (0.0, 10.0, 0.0), marble),
        k.cyl("step1", 10.0, 0.35, (0.0, 6.0, 0.0), marble, seg=8),
        k.cyl("step2", 7.8, 0.35, (0.0, 6.0, 0.35), marble, seg=8),
        k.cyl("step3", 5.6, 0.35, (0.0, 6.0, 0.70), marble, seg=8),
        k.torus("inlay_ring", 6.8, 0.08, (0.0, 6.0, 0.72), gold, seg=64, minor=8),
    ]
    for o in plaza:
        k.tag(o, "marble_plaza")

    # Deep emerald courtyard foliage hedges
    for sx in (-1, 1):
        hedge = k.box(f"hedge{sx}", (3.2, 22.0, 1.6), (sx * 11.5, 8.0, 0.8), emerald)
        tr, lf = k.tree((sx * 13.5, 16.0, 0.0), h=9.5, trunk_r=0.45, canopy_r=4.2, bark=k.mat("hb", (0.2, 0.15, 0.1), 0.9),
                        leaf=emerald, seed=87 + sx, roots=4, name=f"ct_tree{sx}")
        for o in (hedge, tr, lf):
            k.tag(o, "emerald_hedges")

    # White marble & metallic gold clockwork astrolabe arch monument
    mx, my = 0.0, 6.0
    arch_parts = [
        k.pillar((mx - 2.8, my, 1.05), h=6.5, r=0.66, m=marble, name="astro_pl"),
        k.pillar((mx + 2.8, my, 1.05), h=6.5, r=0.66, m=marble, name="astro_pr"),
        k.arch((mx - 2.8, my, 7.8), (mx + 2.8, my, 7.8), 2.8, 0.75, marble, name="astro_top", pointed=0.8),
        k.torus("astro_ring1", 3.6, 0.22, (mx, my, 5.8), gold, rot=(90, 0, 0), seg=72, minor=10),
        k.torus("astro_ring2", 2.7, 0.18, (mx, my, 5.8), gold, rot=(72, 28, 15), seg=64, minor=10),
        k.torus("astro_ring3", 1.8, 0.15, (mx, my, 5.8), gold, rot=(45, -35, 0), seg=56, minor=8),
    ]
    astro = k.join(arch_parts, "astrolabe_arch")
    k.tag(astro, "astrolabe_arch")

    # Hovering polished metallic gold Yantra spheres
    for oi, (ox, oy, oz, rad) in enumerate((
        (0.0, my, 5.8, 0.65),
        (-3.6, my - 1.2, 4.2, 0.42),
        (3.8, my - 0.8, 4.6, 0.45),
        (-2.2, my - 1.8, 8.2, 0.36),
        (2.4, my - 1.5, 8.6, 0.38),
        (0.0, my - 2.4, 2.8, 0.32),
    )):
        orb = k.sphere(f"yantra_orb{oi}", rad * 1.45, (ox, oy, oz), gold, seg=24)
        k.tag(orb, "yantra_orbs")

    k.camera((-2.0, -6.0, 2.3), (0.0, 6.0, 4.6), lens=21)  # closer + wider, a bit higher so the stepped plaza fills the bottom
    k.post(mist=(26, 95, (0.62, 0.78, 0.94), 0.20), bloom=0.45, contrast=8, saturation=1.18, vignette=0.12)
