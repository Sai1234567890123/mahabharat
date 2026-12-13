"""REF-0410 Outro montage motif: a temple gopuram rises as a dark silhouette against a huge red setting sun in a
twilight-indigo sky, diya embers drifting, palm fronds at the edge (middle beats: red-sun backlit temple tower). For a
Pandava-exile memory interlude. The reel is a lyric video with a small inset picture between black borders, so the frame
is a band between black mattes. No text. TARGET_CELL (6, 4)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Red Sun behind the Temple Gopuram (Exile Memory Motif)"
TARGET_CELL = (6, 4)
CHECKLIST = [
    dict(item="Temple gopuram tower silhouette", src="middle_beats", tags=["gopuram"], min=0.04),
    dict(item="Huge red sun behind it", src="middle_beats / vfx", tags=["sun"], min=0.01),
    dict(item="Twilight indigo sky", src="palette", tags=["sky_band"], min=0.05),
    dict(item="Floating diya embers / dust", src="vfx_elements", tags=["embers"], min=0.0005),
    dict(item="Palm fronds framing the edge", src="start_beats", tags=["palms"], min=0.01),
    dict(item="Low-angle gopuram tilt", src="camera_angle", cam=dict(pitch_min=5)),
    dict(item="Sunset silhouette glow, crimson / saffron / indigo, film grain; inset band like the reel", src="lighting / palette", visual=True),
]
VISUAL = {6: "pass: inset band with a black gopuram silhouette against a huge red setting sun, indigo-magenta twilight, palm silhouettes and drifting embers; grainy painterly finish"}


def build(k):
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    cam = Vector((0, -80, 2.0))
    k.world_sky(zenith=(0.04, 0.03, 0.1), horizon=(0.5, 0.12, 0.08), ground=(0.03, 0.02, 0.03), strength=1.0)
    k.tag(k.box("sky_band", (300, 1, 120), (0, 200, 40), k.mat("sky_grad", (0.12, 0.05, 0.12), 1.0, emit=(0.18, 0.06, 0.12), emit_strength=1.0)), "sky_band")
    k.ground(c1=(0.02, 0.015, 0.02), c2=(0.05, 0.03, 0.03), scale=0.5)
    sil = k.silhouette_mat("temple_sil", (0.02, 0.012, 0.015))
    g = [_s5.step_tower(k, (0, 0, 0), base=12, h=28, tiers=9, m=sil, name="gopuram"), k.box("gate", (14, 6, 6), (0, -1, 3), sil)]
    _s5.tag_all(k, g, "gopuram")
    sun_c = Vector((0, 120, 30))
    _s5.tag_all(k, _s5.sun_disc(k, sun_c, 16, cam, color=(1.0, 0.25, 0.08), strength=12, glow=1.8), "sun")
    leaf = k.silhouette_mat("palm_sil", (0.01, 0.01, 0.012))
    P = [_s5.palm(k, (-16, -10, 0), h=22, trunk_m=leaf, leaf_m=leaf, lean=(0.08, 0), seed=1, name="palmL"),
         _s5.palm(k, (17, -6, 0), h=18, trunk_m=leaf, leaf_m=leaf, lean=(-0.1, 0), seed=2, name="palmR")]
    _s5.tag_all(k, P, "palms")
    k.tag(k.motes((0, -40, 9), (10, 6, 6), n=150, r=(0.04, 0.09), color=(1.0, 0.55, 0.2), strength=15, seed=5, name="embers"), "embers")
    camo = k.camera(tuple(cam), (0, 0, 16), lens=35)
    _s5.letterbox(k, camo, band=0.41)
    k.post(bloom=0.6, bloom_threshold=0.85, kuwahara=4, vignette=0.35, saturation=1.1, contrast=12, grain=0.05)
