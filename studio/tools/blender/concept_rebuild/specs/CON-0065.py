"""CON-0065 Luminous Tripundra / Tilak Bloom: 85 mm locked close-up applying a warm emissive bloom across sacred
ash markings and brow lines against cool slate-blue skin tones. 2D Anime / Cel-Shaded Sakuga."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Luminous Tripundra / Tilak Bloom"
CHECKLIST = [
    dict(item="Close-up face in cool slate-blue twilight lighting", src="description / lighting", tags=["hero"], min=0.18, where="center"),
    dict(item="Luminous Tripundra three-line ash brow markings & bindu tilak", src="description / assets", tags=["tripundra"], min=0.002, where="upper_half"),
    dict(item="Sculpted crown / crescent ornament above the brow", src="assets", tags=["crown"], min=0.015, where="top"),
    dict(item="Locked 85 mm close-up portrait camera", src="camera", cam=dict(lens_min=75, lens_max=95)),
    dict(item="Twilight blue ambient with warm emissive Tripundra bloom", src="lighting / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {
    4: "pending",
}


def build(k):
    import bpy
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.015, 0.04, 0.09), horizon=(0.05, 0.12, 0.24), ground=(0.01, 0.025, 0.055), strength=0.8)
    k.ground(c1=(0.02, 0.04, 0.08), c2=(0.04, 0.08, 0.14), scale=0.5)

    # close-up face, re-tinted to the cool teal-slate skin the palette asks for (rig skin and costume share one texture)
    h = k.hero("krishna", (0.0, 0.0, 0.0), face=4, pose_name="stand", tag_name="hero")
    a1.tint_hero(h, (0.22, 0.42, 0.62), fac=0.55, skip=())
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    sc = bpy.context.scene

    def surf(x, z, back=0.004):
        """front surface of the face at (x, z): ray from in front along +Y; returns a point just proud of the skin"""
        hit, loc, *_ = sc.ray_cast(dg, Vector((x, -1.0, z)), Vector((0, 1, 0)))
        y = loc.y if hit else -0.1
        return (x, y - back, z)

    # luminous Tripundra: three horizontal ash lines following the forehead curve + a gold-red bindu
    ash_em = k.emission("tripundra_ash", (1.0, 0.93, 0.75), 4.0)
    bindu_em = k.emission("bindu_gold", (1.0, 0.45, 0.12), 6.0)
    trip = []
    for i, z in enumerate((1.598, 1.609, 1.620)):
        pts = [surf(x, z) for x in (-0.036, -0.018, 0.0, 0.018, 0.036)]
        trip.append(k.ribbon(f"trip_line{i}", pts, [0.003, 0.0055, 0.006, 0.0055, 0.003], ash_em, up=(0, -1, 0)))
    bx, by, bz = surf(0.0, 1.609, back=0.007)
    trip.append(k.sphere("trip_bindu", 0.0065, (bx, by, bz), bindu_em, seg=12))
    for o in trip:
        o.visible_shadow = False
    k.tag(k.join(trip, "luminous_tripundra"), "tripundra")

    # small silver-gold crescent ornament set on the front of his crown above the brow
    cres_m = k.mat("crescent_gold", (0.95, 0.85, 0.6), rough=0.25, metal=0.9, emit=(1.0, 0.85, 0.55), emit_strength=0.6)
    cy = surf(0.0, 1.69, back=0.012)[1]
    pts, wd = [], []
    for j in range(9):
        a = math.radians(200 + j * 140 / 8)
        pts.append((0.045 * math.cos(a), cy, 1.71 + 0.045 * math.sin(a)))
        wd.append(0.002 + 0.014 * math.sin(math.pi * j / 8))
    cres = k.ribbon("crescent", pts, wd, cres_m, up=(0, -1, 0))
    # sculpted gold brow band (mukuta front) seated on the lower rim of his crown, under the crescent
    band_m = k.mat("brow_band_gold", (0.9, 0.66, 0.24), rough=0.3, metal=0.95)
    band = k.ribbon("brow_band", [surf(x, 1.652, back=0.006) for x in (-0.078, -0.052, -0.026, 0.0, 0.026, 0.052, 0.078)],
                    [0.016, 0.022, 0.024, 0.026, 0.024, 0.022, 0.016], band_m, up=(0, -1, 0))
    gems = [k.sphere(f"band_gem{j}", 0.0055, surf(x, 1.652, back=0.009), k.mat(f"band_gem_m{j}", (0.1, 0.7, 0.8), 0.2), seg=10)
            for j, x in enumerate((-0.045, 0.0, 0.045))]
    for o in [cres, band] + gems:
        o.visible_shadow = False
        k.tag(o, "crown")

    # twilight blue ambient key, cyan rim, tiny warm bounce from the glowing ash
    k.light("AREA", (-1.1, -1.4, 1.8), color=(0.4, 0.65, 1.0), energy=150, size=1.8, target=(0.0, 0.0, 1.6))
    k.light("AREA", (1.2, 1.1, 1.9), color=(0.25, 0.78, 1.0), energy=380, size=1.0, target=(0.0, 0.0, 1.6))
    pl = k.light("POINT", (0.0, -0.16, 1.61), color=(1.0, 0.8, 0.5), energy=2.0, size=0.03)
    pl.visible_camera = False

    k.camera((0.05, -1.35, 1.6), (0.0, 0.0, 1.6), lens=85)
    k.post(bloom=0.9, bloom_threshold=0.8, posterize=10, ink=0.8, vignette=0.35, contrast=10)
