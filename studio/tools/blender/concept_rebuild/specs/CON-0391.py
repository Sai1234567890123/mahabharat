"""CON-0391 Ancient carved granite yantra altar slab (surface-detail reference): high-angle view looking down at an
elongated speckled warm-beige granite boulder carved with a deep charcoal rectangular grid, beside a terracotta-clad
explorer leaning over to tap the resonant blocks amid park greenery."""
import math

TITLE = "Carved granite yantra altar slab: deep grid grooves & terracotta explorer"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Elongated speckled warm-beige carved granite altar boulder", src="description / palette", tags=["granite_slab"], min=0.16, where="center"),
    dict(item="Deep dark charcoal rectangular grid grooves carved into the slab", src="description / required_assets", tags=["yantra_grid"], min=0.04),
    dict(item="Explorer in terracotta-orange and black leaning over the stone slab", src="description / palette", tags=["explorer"], min=0.05),
    dict(item="Weathered stone courtyard ground and muted park greenery", src="palette / description", tags=["park_foliage"], min=0.20),
    dict(item="High-angle handheld look-down onto the horizontal stone grid", src="camera", cam=dict(z_min=1.6, z_max=3.2, pitch_max=-8)),
    dict(item="Soft diffused overcast outdoor daylight revealing speckled granite grain and dark recessed grooves", src="lighting", visual=True),
]
VISUAL = {5: "partial: soft overcast light shows the speckled granite grain; the grid reads as dark inlaid bars, not recessed grooves, and the black shawl reads as a flat panel"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses2(k)

    k.render_setup(samples=20, style="photoreal", exposure=-0.6)
    k.world_sky(zenith=(0.48, 0.56, 0.64), horizon=(0.74, 0.78, 0.80), ground=(0.20, 0.24, 0.16), strength=0.9)
    k.sun(azimuth=-40, elevation=55, color=(0.98, 0.98, 1.0), strength=0.9)

    granite = k.mat_noise("speckled_granite", (0.32, 0.26, 0.19), (0.52, 0.44, 0.33), scale=18.0, rough=0.78, bump=0.55)
    groove = k.mat("charcoal_groove", (0.06, 0.06, 0.065), rough=0.92)
    park_gnd = k.mat_noise("park_flagstone", (0.12, 0.15, 0.08), (0.22, 0.24, 0.14), scale=2.5, rough=0.88, bump=0.4)
    greenery = k.mat_noise("park_leaf", (0.10, 0.22, 0.09), (0.20, 0.34, 0.14), scale=2.5, rough=0.8)

    # Courtyard ground & muted park greenery
    fl = k.plane("park_ground", 50.0, 50.0, (0.0, 4.0, 0.0), park_gnd)
    k.tag(fl, "park_foliage")
    for tx, ty, sd in ((-4.8, 5.5, 1), (5.2, 6.2, 2)):
        tr, lf = k.tree((tx, ty, 0.0), h=7.5, trunk_r=0.38, canopy_r=3.6, bark=k.mat("pb", (0.18, 0.14, 0.1), 0.9),
                        leaf=greenery, seed=sd, roots=4, name=f"pk_t{sd}")
        k.tag(tr, "park_foliage")
        k.tag(lf, "park_foliage")
    for i, (bx, by, br) in enumerate(((-3.6, 3.8, 1.3), (-1.4, 6.0, 1.6), (2.2, 5.6, 1.4), (4.2, 3.4, 1.2), (0.6, 7.2, 1.5))):
        b = k.sphere(f"hedge{i}", br, (bx, by, br * 0.55), greenery)
        b.scale = (1.3, 1.0, 0.75)
        k.tag(b, "park_foliage")

    # Elongated speckled warm-beige granite monolith slab
    slab = k.box("granite_slab", (1.65, 3.4, 0.78), (0.0, 1.4, 0.39), granite)
    plinth = k.box("slab_base", (1.95, 3.7, 0.18), (0.0, 1.4, 0.09), park_gnd)
    k.tag(slab, "granite_slab")
    k.tag(plinth, "granite_slab")

    # Deep dark charcoal rectangular yantra grid grooves carved across the top face
    for gi in range(6):
        y = 0.15 + gi * 0.50
        gx = k.box(f"yg_x{gi}", (1.52, 0.075, 0.03), (0.0, y, 0.785), groove)
        k.tag(gx, "yantra_grid")
    for gj in range(4):
        x = -0.54 + gj * 0.36
        gy = k.box(f"yg_y{gj}", (0.075, 3.15, 0.03), (x, 1.4, 0.785), groove)
        k.tag(gy, "yantra_grid")

    # Explorer in terracotta-orange & black leaning over to tap the carved granite blocks
    terra = k.mat("terra_attire", (0.82, 0.32, 0.08), rough=0.72)
    blk_trim = k.mat("blk_shawl", (0.04, 0.04, 0.045), rough=0.78)
    def tap_lean(h):
        """standing at the slab, bent forward from the chest, both palms reaching down onto the stone"""
        from moves import arm
        h.move("torso", (0, 0.1, -0.12))
        h.turn("chest", "X", 50, keep=True)
        for sd in "LR":
            arm(h, sd, (0.2, -0.6, -0.75), (0.0, -0.85, -0.5), (0.0, -0.7, -0.7))
            h.fingers(sd, 10)
        h.turn("head", "X", 18)
    k.POSES["tap_lean"] = tap_lean
    # faces -X (toward the slab) from its +X long side; -90 turns the -Y facing to -X
    exp = k.hero("arjuna", (1.3, 0.25, 0.0), -90, "tap_lean", tag_name="explorer", silhouette=terra)
    A.slim(exp, 1)
    k.tag(A.drape(k, "exp_shawl", 0.5, 0.7, (1.42, 0.25, 0.95), -90, blk_trim, folds=4, depth=0.05), "explorer")

    k.light("AREA", (-2.0, -2.0, 5.0), (0.98, 0.98, 1.0), 250, 6.0, target=(0.0, 1.4, 0.7))
    k.camera((-1.0, -2.7, 2.5), (0.5, 0.9, 0.8), lens=30)
    k.post(contrast=6, saturation=1.08, vignette=0.14)
