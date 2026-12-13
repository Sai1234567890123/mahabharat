"""CON-0065 Luminous Tripundra / Tilak Bloom: 85 mm locked close-up applying a warm emissive bloom across sacred
ash markings and brow lines against cool slate-blue skin tones. 2D Anime / Cel-Shaded Sakuga."""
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
TARGET_CELL = (3, 7)
VISUAL = {
    4: 'partial: twilight-blue ambient reads at the frame edges, but the bloom is a pale cream-white wash over mukuta and face, not a warm Tripundra glow; strong colour fringing/banding',
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.015, 0.04, 0.09), horizon=(0.04, 0.11, 0.22), ground=(0.01, 0.025, 0.055), strength=0.85)
    k.ground(c1=(0.02, 0.04, 0.08), c2=(0.04, 0.08, 0.14), scale=0.5)

    # Cool blue-slate hero face close-up
    k.hero("krishna", (0.0, 0.0, 0.0), face=4, pose_name="stand", tag_name="hero")

    # Luminous sacred Tripundra (3 curved horizontal brow ash lines + central bindu)
    ash_em = k.emission("tripundra_ash", (0.98, 0.94, 0.78), 10.0)
    bindu_em = k.emission("bindu_gold", (1.0, 0.62, 0.18), 16.0)
    trip_parts = []
    for i, dz in enumerate((1.660, 1.674, 1.688)):
        pts = [(-0.042, -0.098, dz), (-0.012, -0.108, dz + 0.002), (0.020, -0.105, dz)]
        trip_parts.append(k.ribbon(f"trip_line{i}", pts, [0.006, 0.008, 0.006], ash_em, up=(0, -1, 0)))
    trip_parts.append(k.sphere("trip_bindu", 0.008, (-0.010, -0.111, 1.674), bindu_em, seg=10))
    for o in trip_parts:
        o.visible_shadow = False
    k.tag(k.join(trip_parts, "luminous_tripundra"), "tripundra")

    # Crown & crescent ornament
    gold_m = k.mat("shiva_crown_gold", (0.85, 0.68, 0.24), rough=0.25, metal=0.9)
    gem_m = k.mat("shiva_gem", (0.20, 0.85, 0.95), rough=0.2)
    k.tag(a1.kiritamukuta_crown(k, (0.0, -0.01, 1.71), gold_m, gem_m, scale=0.96, name="brow_crown"), "crown")

    # Twilight blue ambient key + cyan rim + warm brow glow
    k.light("AREA", (-1.1, -1.4, 1.8), color=(0.35, 0.68, 1.0), energy=180, size=1.8, target=(0.0, 0.0, 1.62))
    k.light("AREA", (1.2, 1.1, 1.9), color=(0.25, 0.78, 1.0), energy=420, size=1.0, target=(0.0, 0.0, 1.62))
    k.light("POINT", (-0.01, -0.20, 1.67), color=(1.0, 0.85, 0.55), energy=8.0, size=0.04)

    k.camera((0.06, -1.28, 1.63), (0.0, 0.0, 1.63), lens=85)
    k.post(bloom=1.0, bloom_threshold=0.80, posterize=10, ink=0.85, vignette=0.35, contrast=10)
