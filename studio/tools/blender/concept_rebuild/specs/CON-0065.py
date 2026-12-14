"""CON-0065 Luminous Tripundra / Tilak Bloom: locked 85 mm close-up of a teal-blue divine face under twilight-blue
ambient, three warm-gold emissive ash lines and a bindu glowing across the brow, a gold crescent diadem above, the
dusk sea blurred behind. 2D Anime / Cel-Shaded."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Luminous Tripundra / Tilak Bloom"
CHECKLIST = [
    dict(item="Close-up face in cool slate-blue twilight lighting", src="description / lighting", tags=["hero"], min=0.18, where="center"),
    dict(item="Luminous Tripundra three-line ash brow markings & bindu tilak", src="description / assets", tags=["tripundra"], min=0.003, where="upper_half"),
    dict(item="Sculpted crown / crescent ornament above the brow", src="assets", tags=["crown"], min=0.01, where="top"),
    dict(item="Locked 85 mm close-up portrait camera", src="camera", cam=dict(lens_min=75, lens_max=95)),
    dict(item="Twilight blue ambient with warm emissive Tripundra bloom", src="lighting / vfx", visual=True),
    dict(item="Teal-blue skin, burnished gold and dusk amber palette", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {
    4: "pass: cool twilight-blue key and cyan rim on the face, three warm amber-gold Tripundra lines and a vermilion bindu glow across the brow with a soft warm spill, no blow-out",
    5: "partial: teal-blue skin (whole rig texture hue-shifted, so hair ornaments turn blue too), burnished gold diadem with teal jewel and pale crescent; the dusk backdrop posterizes to near-black, so the sunset-amber and slate-ocean notes are missing",
}


def build(k):
    import _agent2 as a2
    import _agent5 as a5
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.05, 0.12), horizon=(0.22, 0.20, 0.24), ground=(0.02, 0.04, 0.07), strength=0.9)

    # dusk sea and amber horizon band far behind (blurred by distance + posterize)
    # dusk backdrop: indigo-teal sky grading to a faint amber horizon glow low behind the shoulders
    k.plane("dusk_backdrop", 6, 4, (0, 3.0, 1.5), a5.gradient_emit("dusk_grad", (0.14, 0.08, 0.07), (0.02, 0.06, 0.12), 1.0,
                                                                   axis="Y", lo=-0.7, hi=0.3, noise=0.25, noise_scale=2.5), rot=(90, 0, 0))

    h = k.hero("krishna", (0.0, 0.0, 0.0), face=0, pose_name="stand", tag_name="hero")
    a5.tint_hero(h, (0.12, 0.42, 0.62), fac=0.75, blend="COLOR")
    hp = a2.head_pos(h)

    # find the forehead surface by ray casts on the deformed rig
    def front(x, z):
        r = a5.surface_hit((x, -1.0, z), (0, 1, 0))
        return r[0] if r else Vector((x, -0.1, z))
    probe = [(round(z, 3), round(front(0.0, z).y, 4)) for z in [hp.z - 0.05 + 0.01 * i for i in range(0, 36)]]
    # nose tip = most forward point in the lower face; the Tripundra sits ~6 cm above it
    nz = min((p for p in probe if p[0] < hp.z + 0.2), key=lambda p: p[1])[0]
    zb = nz + 0.072
    ash_em = k.emission("tripundra_ash", (1.0, 0.55, 0.16), 2.0)
    bindu_em = k.emission("bindu_vermilion", (1.0, 0.30, 0.10), 2.8)
    parts = []
    for i, dz in enumerate((0.0, 0.011, 0.022)):
        pts, ws = [], []
        for j in range(9):
            x = -0.046 + j * 0.0115
            z = zb + dz + 0.004 * (1 - (x / 0.046) ** 2)
            p = front(x, z) + Vector((0, -0.0025, 0))
            pts.append(tuple(p)); ws.append(0.0055 * (1 - 0.5 * abs(x) / 0.046))
        parts.append(k.ribbon(f"trip_line{i}", pts, ws, ash_em, up=(0, -1, 0)))
    bp = front(0.0, zb - 0.012) + Vector((0, -0.003, 0))
    parts.append(k.sphere("trip_bindu", 0.0045, tuple(bp), bindu_em, seg=12, scale=(1, 0.5, 1.3)))
    for o in parts:
        o.visible_shadow = False
    k.tag(k.join(parts, "luminous_tripundra"), "tripundra")

    # gold diadem band over the hairline with a crescent moon and a central jewel
    gold_m = k.mat("diadem_gold", (0.85, 0.60, 0.20), rough=0.3, metal=0.9)
    gem_m = k.mat("diadem_gem", (0.05, 0.6, 0.55), rough=0.15)
    zt = zb + 0.055
    band_pts = [tuple(front(x, zt + 0.006 * (x / 0.08) ** 2) + Vector((0, -0.006, 0))) for x in [-0.08 + i * 0.02 for i in range(9)]]
    crown = [k.ribbon("diadem_band", band_pts, [0.012] * 9, gold_m, up=(0, -1, 0))]
    c0 = Vector(band_pts[4])
    crown.append(k.sphere("diadem_jewel", 0.009, tuple(c0 + Vector((0, -0.004, 0.003))), gem_m, seg=16, scale=(1, 0.6, 1.2)))
    arc = []
    for i in range(11):
        a = math.radians(200 + i * 14)
        arc.append((c0.x + 0.028 * math.cos(a), c0.y - 0.008, c0.z + 0.034 - 0.028 * math.sin(a)))
    crown.append(k.ribbon("crescent_moon", arc, [0.002, 0.006, 0.009, 0.011, 0.012, 0.012, 0.012, 0.011, 0.009, 0.006, 0.002],
                          k.emission("crescent_m", (0.95, 0.92, 0.80), 1.6), up=(0, -1, 0)))
    for o in crown:
        k.tag(o, "crown")

    # twilight blue ambient key, cyan rim, warm glow spill from the brow
    key = k.light("AREA", (-0.9, -1.3, 1.75), color=(0.45, 0.65, 1.0), energy=60, size=1.5, target=tuple(hp))
    rim = k.light("AREA", (0.9, 0.9, 1.9), color=(0.3, 0.8, 1.0), energy=160, size=0.8, target=tuple(hp))
    warm = k.light("POINT", (0.0, -0.18, zb + 0.01), color=(1.0, 0.72, 0.38), energy=1.2, size=0.03)
    for L in (key, rim, warm):
        L.visible_camera = False

    tgt = Vector((0.0, 0.0, zb - 0.01))
    k.camera((0.04, -1.2, tgt.z + 0.01), tuple(tgt), lens=85)
    k.post(bloom=0.35, bloom_threshold=0.9, posterize=10, ink=0.8, vignette=0.35, contrast=8)
