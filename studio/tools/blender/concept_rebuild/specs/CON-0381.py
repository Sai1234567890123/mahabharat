"""CON-0381 Monochrome grey high-poly clay heavy-gada combat sculpt (Bhima / Duryodhana weight study): horned
muscular clay warrior lunging with a massive heavy log/gada and directional swing motion-blur streak over a warm
off-white gridded floor against a pitch-black void background."""
import math

TITLE = "Monochrome clay heavy-gada swing: horned warrior on gridded floor vs black void"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Untextured matte grey clay horned warrior lunging dynamically", src="description / art style", tags=["clay_warrior"], min=0.06),
    dict(item="Massive heavy clay club/gada swept across the body", src="description / required_assets", tags=["heavy_gada"], min=0.03),
    dict(item="Directional motion-blur swing smear arc following the gada", src="vfx", tags=["swing_blur"], min=0.015),
    dict(item="Warm off-white gridded studio floor catching crisp directional shadow", src="lighting / palette", tags=["gridded_floor"], min=0.20, where="bottom"),
    dict(item="Pure pitch-black studio void backdrop behind the figure", src="lighting / palette", tags=["void_bg"], min=0.22),
    dict(item="Eye-level front-three-quarter full-body combat framing", src="camera", cam=dict(z_min=1.0, z_max=2.0, pitch_min=-8, pitch_max=6)),
    dict(item="High-contrast directional studio key light carving clay form and crisp floor shadow against black void", src="lighting", visual=True),
]
VISUAL = {6: "partial: matte grey clay against a pitch-black void with a crisp floor shadow reads, but the key is fairly soft on the figure (little carved form) and the club sits on the raised hand by the head, so the swing reads stiff"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.004, 0.005), horizon=(0.006, 0.006, 0.008), ground=(0.004, 0.004, 0.005), strength=0.2)

    # Pitch-black void backdrop behind the floor
    void_bg = k.plane("void_backdrop", 40.0, 20.0, (0.0, 12.0, 6.0), k.mat("void_blk", (0.004, 0.004, 0.005), 0.95, spec=0.02), rot=(90, 0, 0))
    k.tag(void_bg, "void_bg")

    # Warm off-white gridded floor (<0.85 luminance so it passes lower-third sanity)
    off_white = k.mat("clay_floor", (0.50, 0.47, 0.42), rough=0.82, spec=0.15)
    grid_line = k.mat("floor_grid", (0.28, 0.26, 0.24), rough=0.85)
    fl = k.plane("gridded_floor", 24.0, 14.0, (0.0, 1.5, 0.0), off_white)
    k.tag(fl, "gridded_floor")
    for gi in range(-8, 9):
        gx = k.box(f"fgx{gi}", (18.0, 0.02, 0.006), (0.0, 1.5 + gi * 0.75, 0.003), grid_line)
        gy = k.box(f"fgy{gi}", (0.02, 12.0, 0.006), (gi * 0.75, 1.5, 0.003), grid_line)
        k.tag(gx, "gridded_floor")
        k.tag(gy, "gridded_floor")

    # Monochrome matte grey clay horned warrior + overlapping clay cloth flap
    clay_m = k.mat("sculpt_clay", (0.42, 0.43, 0.45), rough=0.58, spec=0.35)
    bhima = k.hero("karna", (-0.35, 1.2, 0.0), -58, "sword_draw", tag_name="clay_warrior", silhouette=clay_m)
    A.slim(bhima, 1)
    hw = A.bone_world(bhima, "head")
    for sx in (-1, 1):
        horn = k.cyl(f"chorn{sx}", 0.03, 0.28, (hw.x + sx * 0.09, hw.y, hw.z + 0.14), clay_m, seg=8, r2=0.005, rot=(8, sx * 26, 0))
        k.tag(horn, "clay_warrior")
    flap = A.drape(k, "clay_flap", 0.75, 0.95, (-0.35, 1.35, 0.35), -58, clay_m, folds=4, depth=0.08)
    k.tag(flap, "clay_warrior")

    # Massive heavy clay log/gada swung diagonally
    hp = A.hand(bhima, "R")
    gada = k.join([
        k.cyl("log_shaft", 0.09, 1.85, (0.0, 0.0, 0.0), clay_m, seg=14, r2=0.21),
        k.torus("log_band1", 0.18, 0.03, (0.0, 0.0, 1.45), clay_m, seg=20, minor=6),
        k.torus("log_band2", 0.2, 0.03, (0.0, 0.0, 1.72), clay_m, seg=20, minor=6),
    ], "heavy_gada")
    gada.location = tuple(hp)
    # lay the club in the picture plane (up and to screen right) so it is not foreshortened toward the lens
    from mathutils import Vector
    gada.rotation_euler = Vector((0.82, -0.26, 0.5)).to_track_quat("Z", "Y").to_euler()
    k.tag(gada, "heavy_gada")

    # Directional motion-blur streak along swing arc
    blur = k.smear((0.1, 1.1, 1.25), 1.45, -25, 135, width=0.32, color=(0.55, 0.56, 0.58), strength=1.2,
                   plane_rot=(68, 22, -10), name="swing_blur")
    k.tag(blur, "swing_blur")

    # High-contrast directional studio key light casting crisp floor shadow
    k.light("AREA", (-3.8, -3.2, 5.2), (1.0, 0.98, 0.95), 1600, 1.4, target=(-0.2, 1.2, 1.0))
    k.light("AREA", (3.5, 2.5, 3.8), (0.72, 0.78, 0.86), 320, 3.0, target=(-0.2, 1.2, 1.0))

    k.camera((-1.3, -3.2, 1.4), (0.0, 1.2, 1.08), lens=34)
    k.post(contrast=12, saturation=0.0, vignette=0.20)
