"""CON-0064 Arrow-Fletching Depth Lead-In: wide aerial 35 mm track above a sunrise cloud sea; a crimson-fletched
divine arrow tail fills the near lower-right in sharp focus while distant celestial chariots with their horse teams
descend nose-down through peach backlit cloud banks, gold contrails behind them. 2D Anime."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Arrow-Fletching Depth Lead-In"
CHECKLIST = [
    dict(item="Close-up foreground arrow fletching leading into the frame", src="description / assets", tags=["arrow"], min=0.02),
    dict(item="Distant warriors & chariots descending through clouds below", src="description", tags=["chariots"], min=0.01),
    dict(item="Peach sunrise cloud banks layering depth", src="lighting / assets", tags=["clouds"], min=0.2),
    dict(item="Wide aerial 35 mm track camera with DOF rack", src="camera", cam=dict(lens_min=28, lens_max=45, dof=True)),
    dict(item="Peach sunrise cloud backlight & cel-shaded depth separation", src="lighting / style", visual=True),
    dict(item="Sunset amber, slate cloud shadow, gold and crimson fletching palette", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {
    4: "pass: low sunrise behind the cloud sea backlights peach-amber cloud tops over slate-lilac shadow banks, the near arrow is sharp and the flying chariots read as small dark silhouettes against the bright band; cel posterize + ink; a soft pale sun glow sits top-right",
    5: "partial: amber horizon, slate cloud shadows, crimson fletching and gold nock/bindings all read, but the three fletching vanes merge into one crimson paddle, the cloud puffs are big ink-outlined balls and the gold contrails behind the chariots are hidden by the banks",
}


def cumulus(k, name, center, size, m, n=7, seed=0):
    """cloud bank: a cluster of displaced puffs, flat-ish base, rounded tops"""
    import random
    rnd = random.Random(seed)
    P = []
    sx, sy, sz = size
    for i in range(n):
        t = (i / max(1, n - 1)) - 0.5
        r = sz * rnd.uniform(0.55, 1.0) * (1.0 - 0.6 * abs(t))
        c = (center[0] + t * sx + rnd.uniform(-0.1, 0.1) * sx, center[1] + rnd.uniform(-0.5, 0.5) * sy, center[2] + r * 0.35)
        s = k.sphere(f"{name}_p{i}", 1.0, c, m, seg=20, scale=(r * 1.4, r, r))
        P.append(s)
    o = k.join(P, name)
    k.displace(o, sz * 0.28, sz * 0.3, seed=seed)
    o.visible_shadow = False
    return o


def build(k):
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    sun_dir = Vector((0.15, 1.0, 0.07)).normalized()
    k.world_sky(zenith=(0.10, 0.22, 0.40), horizon=(1.0, 0.50, 0.26), ground=(0.30, 0.24, 0.30), strength=1.0,
                sun_dir=sun_dir, sun_color=(1.0, 0.75, 0.45), sun_glow=0.35, glow_size=0.005)
    k.sun(azimuth=172, elevation=8, color=(1.0, 0.72, 0.48), strength=3.0)

    # --- cloud sea: slate-lilac shadow sides, peach backlit tops; near banks below the camera, far banks on the horizon
    cl_near = k.mat("cloud_slate", (0.36, 0.30, 0.42), rough=1.0, emit=(0.34, 0.26, 0.40), emit_strength=0.15)
    cl_far = k.mat("cloud_peach", (1.0, 0.62, 0.44), rough=1.0, emit=(1.0, 0.58, 0.38), emit_strength=0.55)
    banks = [(-10, 14, -7.0, (16, 5, 3.6), cl_near, 7), (10, 16, -7.5, (18, 5, 3.8), cl_near, 8),
             (-3, 30, -6.0, (22, 6, 4.2), cl_far, 9), (16, 40, -5.0, (20, 6, 4.0), cl_far, 7),
             (-22, 42, -4.5, (24, 6, 4.4), cl_far, 8), (0, 70, -3.5, (60, 8, 5.0), cl_far, 12)]
    for i, (x, y, z, size, m, n) in enumerate(banks):
        k.tag(cumulus(k, f"cloud_bank{i}", (x, y, z), size, m, n=n, seed=64 + i), "clouds")
    floor_m = k.mat("cloud_floor", (0.62, 0.48, 0.56), rough=1.0, emit=(0.6, 0.45, 0.5), emit_strength=0.3)
    k.tag(k.plane("cloud_floor", 400, 400, (0, 60, -7.0), floor_m), "clouds")

    # --- distant celestial chariots + horse teams descending nose-down above the cloud tops, gold contrails behind
    sil = k.silhouette_mat("descend_sil", (0.05, 0.045, 0.07))
    trail_m = k.emission("contrail_gold", (1.0, 0.70, 0.30), 1.4)
    for i, (cx, cy, cz, fc, s) in enumerate(((-6.0, 40, 0.4, 160, 1.0), (2.0, 48, -0.6, 190, 1.0), (9.0, 56, 1.2, 200, 1.0))):
        ch = k.kit("krk_rank_chariot", (cx, cy, cz), face=fc, scale=s, m=sil)
        ch.rotation_mode = "XYZ"
        ch.rotation_euler.x = math.radians(10)            # local pitch: front (-Y) dips -> nose-down descent
        fx, fy = math.sin(math.radians(fc)), -math.cos(math.radians(fc))
        hs = k.kit("krk_horse_team", (cx + 4.5 * fx, cy + 4.5 * fy, cz - 0.8), face=fc, scale=s, m=sil)
        hs.rotation_mode = "XYZ"
        hs.rotation_euler.x = math.radians(10)
        for o in (ch, hs):
            k.tag(o, "chariots")
        tr = k.ribbon(f"contrail{i}", [(cx - 1.0, cy - 4.0, cz + 6.0), (cx - 0.4, cy - 2.0, cz + 3.2), (cx, cy - 0.5, cz + 1.4)],
                      [0.03, 0.2, 0.35], trail_m, up=(0, 1, 0))
        tr.visible_shadow = False

    # --- foreground divine arrow: shaft from lower-right toward the chariots, three crimson feather vanes, gold nock
    shaft_m = k.mat("fg_arrow_wood", (0.36, 0.18, 0.08), rough=0.5)
    fletch_m = k.mat("fg_arrow_fletch", (0.85, 0.10, 0.06), rough=0.6)
    gold_m = k.mat("fg_arrow_gold", (0.95, 0.68, 0.22), rough=0.3, metal=0.9)
    tail, tip = Vector((0.66, -2.12, 1.70)), Vector((0.30, -0.4, 1.52))
    d = (tip - tail).normalized()
    parts = [k.arrow(tuple(tail), tuple(tip), r=0.008, m=shaft_m, head_m=gold_m, name="lead_in_arrow")]
    ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    r0 = d.cross(ref).normalized()
    for vi, a in enumerate((30, 150, 270)):
        r = (r0 @ __import__("mathutils").Matrix.Rotation(math.radians(a), 3, d)).normalized()
        prof = [0.003, 0.022, 0.030, 0.030, 0.024, 0.004]
        pts = [tuple(tail + d * (0.03 + 0.05 * j) + r * (0.008 + prof[j] / 2)) for j in range(6)]
        parts.append(k.ribbon(f"fletch_vane{vi}", pts, prof, fletch_m, up=tuple(r.cross(d))))
    parts.append(k.cyl("arrow_nock", 0.009, 0.016, tuple(tail - d * 0.005), gold_m, seg=12))
    parts[-1].rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for j in range(2):
        b = k.torus(f"arrow_binding{j}", 0.0095, 0.0025, (0, 0, 0), gold_m, seg=16, minor=6)
        b.location = tail + d * (0.02 + 0.30 * j)
        b.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        parts.append(b)
    k.tag(k.join(parts, "hero_arrow_fg"), "arrow")

    k.camera((0.52, -2.65, 1.85), (0.0, 20.0, -1.0), lens=35, dof_target=tuple(tail + d * 0.12), fstop=9.0)
    k.post(mist=(18, 90, (1.0, 0.70, 0.55), 0.25), bloom=0.3, bloom_threshold=0.92, posterize=10, ink=0.8, vignette=0.3)
