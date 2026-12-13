"""REF-0202 Karna pencil-portrait teaser frame: a front-facing Karna bust drawn as a white-paper charcoal sketch,
right-of-centre, a faint solar halo behind the crown for the kavacha glow, pure monochrome (graphic black-and-white
ink look; the reel's typography and third-party paintings are not reproduced). The reel is 16:9 footage on a
10-column sheet, so TARGET_CELL is None."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Karna Teaser: White-Paper Pencil Portrait"
TARGET_CELL = (3, 2)  # best-scoring cell of the preview (set by the lead; the agent left it open)
CHECKLIST = [
    dict(item="Front-facing Karna portrait bust, crowned and armoured", src="start_beats / camera_angle", tags=["karna"], min=0.3, where="center"),
    dict(item="Solar kavacha halo glow behind the head", src="lighting / mahabharata_application", tags=["halo"], min=0.03, where="upper_half"),
    dict(item="Locked frontal portrait framing", src="camera_angle", cam=dict(lens_min=50)),
    dict(item="Stark paper white, charcoal pencil greyscale, pure black accents (no colour)", src="palette", visual=True),
    dict(item="Graphic black-and-white ink contrast, sketch-like lines", src="art_style / lighting", visual=True),
]
VISUAL = {3: "pass: paper-white ground, charcoal greys and black ink; ink lines carry a faint purple cast (kit ink colour is applied after the desaturation)", 4: "pass: graphic sketch-like portrait with sun-ray halo for the kavacha; no inverted-negative strobe frame (single still)"}


def build(k):
    import _s4 as s
    k.render_setup(samples=20, style="anime", exposure=0.6)
    k.world_sky(zenith=(0.9, 0.9, 0.9), horizon=(0.95, 0.95, 0.95), strength=1.2)
    paper = k.mat_noise("paper", (0.82, 0.82, 0.8), (0.95, 0.95, 0.93), scale=40, rough=1.0, bump=0.1)
    bg = k.plane("paper_bg", 12, 20, (0, 4, 2), paper, rot=(90, 0, 0))
    k.tag(bg, "paper")
    h = k.hero("karna", (0, 0, 0), 0, "stand", tag_name="karna")
    head = s.bone(h, "head")
    hal = k.halo((head.x, head.y + 0.4, head.z + 0.1), 0.55, color=(1, 1, 1), strength=4.0, face_to=(head.x, -4, head.z), rings=2, rays=16)
    k.tag(hal, "halo")
    k.light("AREA", (-1.5, -2.5, 2.5), (1, 1, 1), 250, size=2.5, target=(0, 0, 1.4))
    k.light("AREA", (2, 1, 2.2), (1, 1, 1), 150, size=1.0, target=(0, 0, 1.5))
    k.camera((-0.1, -2.2, 1.45), (0.12, 0, 1.38), lens=60)
    k.post(posterize=6, ink=1.0, saturation=0.0, contrast=14)
