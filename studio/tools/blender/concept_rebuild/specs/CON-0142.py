"""CON-0142 Heavyweight physicality & foreshortening reference for Bhima or Ghatotkacha grappling in Lakshagriha
fire. Classic hand-drawn 2D action silhouette composited with intense crimson-orange inferno backlight: lunging
heavyweight warrior hauling against collapsing lac-palace timber beams amidst scarlet fire and embers."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Lakshagriha Inferno Heavyweight Grapple and Dutch Foreshortening"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Heavyweight warrior lunging forward in strained foreshortened silhouette", src="original_shot_description / animation_requirements", tags=["hero"], min=0.05),
    dict(item="Collapsing charred Lakshagriha palace timber beams", src="story_purpose", tags=["beams"], min=0.05),
    dict(item="Intense scarlet-orange inferno flames, smoke, and sparks behind", src="lighting_plan / vfx_elements", tags=["fire"], min=0.06),
    dict(item="Dramatic tilted Dutch low-angle action framing", src="camera_plan / style", cam=dict(lens_max=34, z_max=1.3, pitch_min=2)),
    dict(item="Fiery scarlet-orange volumetric backlight silhouetting dark foreground shapes with fiery rim edges", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    4: "partial: strong scarlet-orange backlight with fiery rim edges on the beams, but the foreground figure is lit cream instead of a dark silhouette, the burning beams blow out white, and only one grappler reads",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.05)
    k.world_sky(zenith=(0.14, 0.02, 0.01), horizon=(0.95, 0.24, 0.04), ground=(0.04, 0.01, 0.01), strength=1.1,
                sun_dir=(0.1, 1.0, 0.12), sun_color=(1.0, 0.35, 0.08), sun_glow=3.6, glow_size=0.2)
    k.sun(azimuth=175, elevation=10, color=(1.0, 0.38, 0.08), strength=6.0, angle=2.5)

    k.ground(size=250, c1=(0.04, 0.015, 0.01), c2=(0.12, 0.03, 0.015), scale=0.45, rough=0.85, bump=0.4)

    # Heavyweight warrior lunging/straining forward in near-black silhouette
    sil = k.mat("heavy_sil", (0.03, 0.014, 0.012), rough=0.42, spec=0.65)
    k.hero("karna", (-0.15, -0.3, 0.0), face=35, pose_name="crouch_roar", scale=1.22, silhouette=sil, tag_name="hero")

    # Collapsing charred lac-palace timber beams
    char = k.mat("charred_beam", (0.045, 0.022, 0.015), rough=0.75)
    BM = [
        k.box("beam1", (0.45, 0.45, 6.5), (-1.9, 1.5, 2.2), char, rot=(18, -28, 12)),
        k.box("beam2", (0.42, 0.42, 6.5), (2.1, 1.8, 2.4), char, rot=(-14, 24, -15)),
        k.box("beam3", (7.5, 0.4, 0.45), (0.0, 2.4, 3.6), char, rot=(0, 10, 8)),
    ]
    for o in BM:
        k.tag(o, "beams")

    # Intense scarlet-orange inferno flames, red nebula smoke, and flying sparks
    FR = []
    for i, (fx, fy, fw, fh) in enumerate([(-2.2, 3.2, 1.1, 3.4), (-0.4, 3.6, 1.4, 3.8), (1.8, 3.0, 1.2, 3.2), (0.6, 4.5, 1.6, 4.0)]):
        FR += A.flame_ribbon([(fx, fy, 0.0), (fx + 0.2, fy, fh * 0.45), (fx - 0.15, fy, fh * 0.8), (fx + 0.1, fy, fh)],
                              fw, name=f"inf_{i}", up=(0, 1, 0))
    FR.append(A.solid_clouds((0.0, 7.5, 2.2), (5.5, 2.0, 1.5), n=10, r=(1.2, 2.4), c1=(0.45, 0.04, 0.02),
                             c2=(0.88, 0.2, 0.05), seed=142, emit=0.6, name="scarlet_smoke"))
    FR.append(A.embers((0.0, 1.2, 1.4), (3.5, 2.5, 1.6), n=220, color=(1.0, 0.48, 0.08), strength=24, seed=142, streak=0.22))
    for o in FR:
        k.tag(o, "fire")

    k.light("POINT", (0.0, 2.5, 1.8), color=(1.0, 0.35, 0.06), energy=950, size=0.6)
    k.light("AREA", (-1.5, -2.5, 1.2), color=(0.85, 0.25, 0.08), energy=75, size=2.0, target=(-0.1, -0.2, 1.1))

    k.camera((-0.8, -3.7, 0.85), (0.1, 0.8, 1.25), lens=28, roll=14)
    k.post(mist=(8, 55, (0.75, 0.18, 0.04), 0.45), bloom=0.8, posterize=8, ink=0.9, contrast=14, saturation=1.18, vignette=0.3)
