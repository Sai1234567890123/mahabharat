"""CON-0064 Arrow-Fletching Depth Lead-In: wide aerial 35 mm track framing a close-up foreground arrow tail in sharp
focus while distant warriors/chariots descend through sunlit peach sunrise clouds below. 2D Anime."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Arrow-Fletching Depth Lead-In"
CHECKLIST = [
    dict(item="Close-up foreground arrow fletching leading into the frame", src="description / assets", tags=["arrow"], min=0.015),
    dict(item="Distant warriors & chariots descending through clouds below", src="description", tags=["chariots"], min=0.015),
    dict(item="Peach sunrise cloud banks layering depth", src="lighting / assets", tags=["clouds"], min=0.14),
    dict(item="Wide aerial 35 mm track camera with DOF rack", src="camera", cam=dict(lens_min=28, lens_max=45, dof=True)),
    dict(item="Peach sunrise cloud backlight & cel-shaded depth separation", src="lighting / style", visual=True),
]
TARGET_CELL = (0, 4)
VISUAL = {
    4: "pending: ready for L4 render",
}


def build(k):
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    sun_dir = Vector((0.1, 1.0, 0.25)).normalized()
    k.world_sky(
        zenith=(0.24, 0.34, 0.44),
        horizon=(0.98, 0.72, 0.56),
        ground=(0.28, 0.32, 0.38),
        strength=1.0,
        sun_dir=sun_dir,
        sun_color=(1.0, 0.82, 0.62),
        sun_glow=7.0,
        glow_size=0.18,
    )
    k.sun(azimuth=176, elevation=15, color=(1.0, 0.78, 0.58), strength=4.5)

    # Close-up foreground divine arrow tail in sharp focus leading diagonally down-forward
    shaft_m = k.mat("fg_arrow_wood", (0.42, 0.20, 0.10), rough=0.45)
    fletch_m = k.mat("fg_arrow_fletch", (0.78, 0.12, 0.08), rough=0.55)
    head_m = k.mat("fg_arrow_gold", (0.98, 0.74, 0.24), rough=0.22, metal=0.9)
    arr = k.arrow((0.28, -1.65, 1.72), (-0.18, 0.85, 1.25), r=0.022, m=shaft_m, head_m=head_m, name="lead_in_arrow")
    # Crisp crimson fletching vanes near the camera lens
    fl1 = k.box("fletch_v1", (0.14, 0.006, 0.24), (0.23, -1.35, 1.66), fletch_m, rot=(78, 12, 10))
    fl2 = k.box("fletch_v2", (0.006, 0.14, 0.24), (0.23, -1.35, 1.66), fletch_m, rot=(78, 12, 10))
    k.tag(k.join([arr, fl1, fl2], "hero_arrow_fg"), "arrow")

    # Distant descending chariots & warriors gliding below in the clouds
    sil = k.silhouette_mat("descend_sil", (0.08, 0.07, 0.09))
    for i, (cx, cy, cz, fc) in enumerate(((-3.2, 14, -1.2, 165), (1.8, 18, -2.0, 195), (5.5, 22, -0.5, 175))):
        ch = k.kit("krk_rank_chariot", (cx, cy, cz), face=fc, scale=0.85, m=sil)
        k.tag(ch, "chariots")
    k.soldier_line(-6.0, 6.0, 16.0, 6, kind="krk_pandava_archer", m=sil, seed=64, face=180, jitter=1.2, scale=0.95, tag_name="chariots")

    # Peach sunrise painted cloud banks
    cl_light = k.mat("peach_cloud", (0.98, 0.82, 0.72), rough=0.92, emit=(0.95, 0.72, 0.58), emit_strength=0.35)
    cl_mid = k.mat("slate_cloud", (0.34, 0.40, 0.48), rough=0.95)
    for i, (cx, cy, cz, sx, m) in enumerate((
        (-9, 18, -4.5, 9, cl_mid), (9, 20, -4.0, 10, cl_mid), (0, 28, -5.5, 16, cl_light),
        (-12, 32, 3.0, 11, cl_light), (11, 34, 4.0, 12, cl_light), (0, 40, -1.0, 20, cl_light),
    )):
        c = k.sphere(f"sunrise_cl{i}", 1.0, (cx, cy, cz), m, seg=14, scale=(sx, 4.5, 2.8))
        k.displace(c, 1.1, 2.5, seed=64 + i)
        c.visible_shadow = False
        k.tag(c, "clouds")

    k.camera((0.52, -2.65, 1.85), (-0.15, 12.0, -0.2), lens=35, dof_target=(0.18, -1.1, 1.60), fstop=2.0)
    k.post(mist=(14, 60, (0.94, 0.74, 0.62), 0.42), bloom=0.65, bloom_threshold=0.86, posterize=10, ink=0.85, vignette=0.3)
