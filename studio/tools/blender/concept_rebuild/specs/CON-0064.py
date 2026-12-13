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
TARGET_CELL = None
VISUAL = {
    4: "partial: soft peach-grey sunrise haze with a low sun behind the cloud layer and dark chariot silhouettes separated by DOF; the cloud banks read as flat ink-outlined discs and the sky is washed pale, so the peach backlight is weak",
}
# a2 fix pass (13 Dec): arrow re-placed to enter from the lower-right 0.6 m from the lens with three crimson vanes (it was
# out of frame), chariots pushed back to read as distant, slate clouds lightened, smaller sun glow. Preview 3: auto 4/4,
# gate pass.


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
        sun_glow=3.0,
        glow_size=0.012,   # a2: 0.18 washed the whole sky white
    )
    k.sun(azimuth=176, elevation=15, color=(1.0, 0.78, 0.58), strength=4.5)

    # Close-up foreground divine arrow tail in sharp focus leading diagonally down-forward
    shaft_m = k.mat("fg_arrow_wood", (0.42, 0.20, 0.10), rough=0.45)
    fletch_m = k.mat("fg_arrow_fletch", (0.78, 0.12, 0.08), rough=0.55)
    head_m = k.mat("fg_arrow_gold", (0.98, 0.74, 0.24), rough=0.22, metal=0.9)
    # a2: arrow re-placed so it enters from the lower-right corner ~0.6 m from the lens (it was out of frame)
    from mathutils import Vector as V
    tail, tip = V((0.70, -2.08, 1.72)), V((0.42, -0.55, 1.58))
    arr = k.arrow(tuple(tail), tuple(tip), r=0.018, m=shaft_m, head_m=head_m, name="lead_in_arrow")
    d = (tip - tail).normalized()
    fl = []
    for a in (0, 120, 240):
        v = k.box(f"fletch_v{a}", (0.005, 0.13, 0.03), (0, 0, 0), fletch_m)
        v.rotation_mode = "QUATERNION"
        import mathutils, math
        q = d.to_track_quat("Y", "Z") @ mathutils.Quaternion((0, 1, 0), math.radians(a))
        v.rotation_quaternion = q
        v.location = tail + d * 0.09 + (q @ V((0.0, 0.0, 0.02)))
        fl.append(v)
    fl1, fl2 = fl[0], k.join(fl[1:], "fletch_rest")
    k.tag(k.join([arr, fl1, fl2], "hero_arrow_fg"), "arrow")

    # Distant descending chariots & warriors gliding below in the clouds
    sil = k.silhouette_mat("descend_sil", (0.08, 0.07, 0.09))
    for i, (cx, cy, cz, fc) in enumerate(((-4.5, 24, -3.0, 165), (1.0, 28, -4.0, 195), (6.0, 32, -2.5, 175), (-1.5, 36, -1.5, 185))):
        ch = k.kit("krk_rank_chariot", (cx, cy, cz), face=fc, scale=1.0, m=sil)
        k.tag(ch, "chariots")
    k.soldier_line(-6.0, 6.0, 26.0, 6, kind="krk_pandava_archer", m=sil, seed=64, face=180, jitter=1.2, scale=0.95, tag_name="chariots")

    # Peach sunrise painted cloud banks
    cl_light = k.mat("peach_cloud", (0.98, 0.82, 0.72), rough=0.92, emit=(0.95, 0.72, 0.58), emit_strength=0.35)
    cl_mid = k.mat("slate_cloud", (0.62, 0.52, 0.58), rough=0.95)   # a2: was slate blue (read as flat blue discs)
    for i, (cx, cy, cz, sx, m) in enumerate((
        (-9, 18, -4.5, 9, cl_mid), (9, 20, -4.0, 10, cl_mid), (0, 28, -5.5, 16, cl_light),
        (-12, 32, -0.5, 11, cl_light), (11, 34, 0.0, 12, cl_light), (0, 40, -1.0, 20, cl_light),
    )):
        c = k.sphere(f"sunrise_cl{i}", 1.0, (cx, cy, cz), m, seg=14, scale=(sx, 4.5, 2.8))
        k.displace(c, 1.1, 2.5, seed=64 + i)
        c.visible_shadow = False
        k.tag(c, "clouds")

    k.camera((0.52, -2.65, 1.85), (0.0, 20.0, 0.3), lens=35, dof_target=(0.62, -1.85, 1.70), fstop=2.8)
    k.post(mist=(14, 60, (0.94, 0.74, 0.62), 0.2), bloom=0.65, bloom_threshold=0.86, posterize=10, ink=0.85, vignette=0.3)
