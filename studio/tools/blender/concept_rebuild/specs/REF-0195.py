"""REF-0195 Deva descent past a monsoon cloud tower (reel 9:16, photoreal epic aerial): a high, steep view down the
sunlit flank of a towering cumulonimbus over Bharatavarsha; golden-hour light grazes the cauliflower crowns while the
rift below falls into cool slate-blue shadow, a sliver of cobalt sky at the top corner, and a tiny dark divine diver
(primitive figure, arms spread like a descending deva) drops past the crown. Original Mahabharata staging."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Deva Descent Past the Monsoon Cloud Tower"
CHECKLIST = [
    dict(item="Towering sunlit cumulonimbus filling the frame", src="start_beats", tags=["cloud"], min=0.5),
    dict(item="Tiny dark diver near the cloud crown (scale)", src="start_beats / shot_scale", tags=["diver"], min=0.0002),
    dict(item="Deep cobalt sky sliver", src="palette", tags=["sky"], min=0.02),
    dict(item="Patchwork plains far below", src="palette / mahabharata_application", tags=["plains"], min=0.01),
    dict(item="High angle looking down past the diver", src="camera_angle", cam=dict(pitch_max=-15)),
    dict(item="Golden-hour light on the crowns, cool slate-blue shadow in the rift", src="lighting", visual=True),
    dict(item="Palette cobalt sky, amber-gold highlights, slate-blue shadows, emerald/ochre ground", src="palette",
         visual=True),
]
TARGET_CELL = (2, 3)
VISUAL = {
    5: "partial: warm golden sun on the upper billows, slate-blue shadowed masses lower down, cobalt sky band; but the "
       "billows are lumpy opaque spheres (no volume wisps, kept cheap), and the far plains showed too much brown "
       "(cloud deck widened after preview 2, unrendered)",
    6: "pass: amber-gold, slate-blue, cobalt sky and a dark ground match the cell; the diver is a sub-pixel speck at "
       "preview size (reads only at full size)",
}


def build(k):
    import _s2
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.08, 0.35), horizon=(0.25, 0.4, 0.65), ground=(0.1, 0.12, 0.08), strength=1.0)
    k.sun(azimuth=-70, elevation=10, color=(1.0, 0.68, 0.38), strength=5.0)
    pl = k.ground(size=4000, c1=(0.1, 0.18, 0.06), c2=(0.35, 0.3, 0.14), scale=0.02, loc=(0, 0, -400))
    k.tag(pl, "plains")
    # the cloud tower: stacked billows, wide anvil crown, darker rift lower down
    C = [_s2.solid_clouds(k, (0, 250, 120), (110, 50, 30), n=45, r=(14, 26), c1=(0.7, 0.45, 0.28),
                          c2=(1.0, 0.65, 0.32), seed=1, name="crown", emit=0.06, squash=(1.2, 1.0, 0.85)),
         _s2.solid_clouds(k, (-10, 230, 30), (100, 45, 60), n=40, r=(14, 26), c1=(0.4, 0.32, 0.3),
                          c2=(0.85, 0.55, 0.35), seed=2, name="flank", emit=0.04, squash=(1.0, 1.0, 1.1)),
         _s2.solid_clouds(k, (0, 240, -40), (260, 140, 20), n=55, r=(20, 40), c1=(0.12, 0.15, 0.22),
                          c2=(0.3, 0.34, 0.42), seed=3, name="deck", emit=0.03, squash=(1.4, 1.2, 0.6))]
    _s2.tag_all(k, C, "cloud")
    sky = _s2.grad_card(k, "sky", (-120, 420, 220), (900, 320), (0.2, 0.35, 0.65), (0.01, 0.05, 0.3), strength=1.0,
                        face_to=(0, 0, 150))
    k.tag(sky, "sky")
    dark = k.mat("diver_m", (0.02, 0.02, 0.025), 0.7)
    d = _s2.figure(k, (3, 28, 194), dark, face=20, h=1.8, pose="arms_up", name="diver")
    d.rotation_euler = (1.2, 0, 0.3)
    k.tag(d, "diver")
    k.camera((0, 0, 210), (0, 230, 60), lens=26)
    k.post(bloom=0.2, bloom_threshold=1.5, vignette=0.2, contrast=6, saturation=1.05)
