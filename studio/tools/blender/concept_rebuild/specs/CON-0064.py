"""CON-0064 Arrow-Fletching Depth Lead-In: wide aerial 35 mm track framing a close-up foreground arrow tail in sharp
focus while distant warriors/chariots descend through sunlit peach sunrise clouds below. 2D Anime."""
import math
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

    # distant flying chariots with their horse teams, nose-down, descending through gaps in the cloud sea
    import bpy
    sil = k.mat("descend_sil", (0.07, 0.05, 0.07), rough=0.45, metal=0.3)   # dark but takes the sunrise rim
    for i, (cx, cy, cz, fc) in enumerate(((-6.5, 26, -4.2, 58), (3.5, 33, -5.6, -52), (10.5, 42, -3.6, 62), (-3.0, 50, -2.8, -60))):
        piv = bpy.data.objects.new(f"descent_pivot{i}", None)
        bpy.context.collection.objects.link(piv)
        ch = k.kit("krk_rank_chariot", (0, 0, 0), face=0, scale=1.0, m=sil)
        tm = k.kit("krk_horse_team", (0, -4.6, 0), face=0, scale=1.0, m=sil)
        for o in (ch, tm):
            o.parent = piv
            k.tag(o, "chariots")
        piv.location = (cx, cy, cz)
        piv.rotation_euler = (math.radians(14), 0, math.radians(fc))

    # sea of peach sunrise cumulus below: overlapping puff clusters, lavender undersides, peach-lit tops
    import random
    rnd = random.Random(64)
    peach = k.mat("peach_cloud", (0.95, 0.72, 0.6), rough=0.95, emit=(1.0, 0.66, 0.5), emit_strength=0.12)
    lav = k.mat("lavender_cloud", (0.48, 0.36, 0.5), rough=0.95, emit=(0.4, 0.26, 0.42), emit_strength=0.08)
    banks = [(-12, 18, -12.0, 8, 7), (10, 20, -12.5, 9, 8), (-1, 30, -13.5, 10, 9), (-18, 38, -11.0, 9, 7), (17, 40, -11.5, 10, 8),
             (0, 56, -12.0, 18, 11), (-30, 64, -10.0, 12, 8), (30, 66, -10.0, 12, 8), (-12, 85, -10.0, 20, 10), (20, 95, -9.0, 22, 10),
             (-40, 110, -8.0, 22, 9), (5, 125, -8.0, 30, 12)]
    for bi, (bx, by, bz, w, n) in enumerate(banks):
        for j in range(n):
            r = rnd.uniform(2.2, 4.2) * (1.0 + by / 50)
            p = (bx + rnd.uniform(-w, w), by + rnd.uniform(-2.5, 2.5), bz + rnd.uniform(-0.6, 1.2) + r * 0.3)
            c = k.sphere(f"cumulus{bi}_{j}", r, p, peach if j % 3 else lav, seg=16, scale=(1.25, 1.0, 0.72))
            c.visible_shadow = False
            k.tag(c, "clouds")
    k.sun(azimuth=200, elevation=20, color=(1.0, 0.72, 0.55), strength=1.2)    # soft peach front fill on the cloud faces

    k.camera((0.52, -2.65, 1.85), (0.0, 40.0, -4.2), lens=35, dof_target=(0.62, -1.85, 1.70), fstop=5.6)
    k.post(mist=(20, 80, (0.96, 0.74, 0.6), 0.3), bloom=0.6, bloom_threshold=0.86, posterize=9, ink=0.3, vignette=0.3)
