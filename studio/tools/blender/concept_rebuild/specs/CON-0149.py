"""CON-0149 Value-grouping & silhouette readability study for Devas/Asuras or Kurukshetra warlord armor concepts.
Minimalist painterly monochrome concept-art breakdown (broad impasto brushwork & Richard Anderson ink-wash study):
diagonal group of charcoal-armored warlords carved by crisp stark-white ribbon/armor planes and misty fog."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Monochrome Value-Grouping and Silhouette Warlord Study"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Three-quarter diagonal group of armored mythic warlords in deep charcoal", src="original_shot_description / lighting_plan", tags=["warlords"], min=0.08),
    dict(item="Crisp stark-white impasto ribbons and highlighted armor planes", src="lighting_plan", tags=["ribbons"], min=0.015),
    dict(item="Moody mid-grey atmospheric mist separating foreground from backdrop", src="style atmosphere / vfx_elements", tags=["fog"], min=0.06),
    dict(item="Expressive graphic black ink splatter and stroke accents", src="style vfx_elements", tags=["ink"], min=0.005),
    dict(item="Dynamic diagonal three-quarter medium-full group framing", src="camera_plan / original_shot_description", cam=dict(lens_min=30, z_min=0.9, z_max=1.8)),
    dict(item="Pure grayscale monochrome high-contrast value grouping: charcoal black, mid-grey, stark white", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: 'partial: strictly grayscale with white ribbons and black ink strokes, but the frame sits mostly in mid-grey (fog and clouds); warlords are mid-dark grey rather than deep charcoal, so the three-value grouping is soft',
}


def build(k):
    import random
    import _agent2 as A

    k.render_setup(samples=20, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.24, 0.24, 0.25), horizon=(0.74, 0.74, 0.75), ground=(0.06, 0.06, 0.065), strength=1.05,
                sun_dir=(-0.6, 0.6, 0.5), sun_color=(1.0, 1.0, 1.0), sun_glow=1.4, glow_size=0.2)
    k.sun(azimuth=-55, elevation=38, color=(1.0, 1.0, 1.0), strength=4.5, angle=2.0)

    k.ground(size=250, c1=(0.05, 0.05, 0.055), c2=(0.18, 0.18, 0.19), scale=0.45, rough=0.88, bump=0.45)

    # Diagonal group of monochrome charcoal-armored warlords
    charcoal = k.mat("charcoal_val", (0.035, 0.035, 0.04), rough=0.55, spec=0.4)
    mid_grey = k.mat("mid_grey_val", (0.16, 0.16, 0.17), rough=0.5, spec=0.5)
    h = k.hero("karna", (-0.2, -0.2, 0.0), face=20, pose_name="calm_stance", scale=1.05, silhouette=charcoal, tag_name="warlords")
    w_l = k.kit("krk_kaurava_soldier", (-1.55, 1.1, 0.0), face=-10, scale=1.0, m=mid_grey)
    w_r = k.kit("krk_pandava_archer", (1.45, 1.45, 0.0), face=28, scale=1.02, m=charcoal)
    for o in (w_l, w_r):
        k.tag(o, "warlords")

    # Stark-white impasto ribbon/cloak planes catching harsh value highlight
    white_imp = k.mat("stark_white_imp", (0.96, 0.96, 0.96), rough=0.4, emit=(0.95, 0.95, 0.95), emit_strength=0.6)
    RB = [
        k.ribbon("rib_center", [(-0.45, -0.35, 1.48), (-0.1, -0.4, 1.25), (0.35, -0.3, 0.88), (0.85, -0.1, 0.45)],
                 [0.14, 0.22, 0.26, 0.12], white_imp, up=(0, 1, 0)),
        k.ribbon("rib_left", [(-1.75, 0.95, 1.52), (-1.45, 0.85, 1.15), (-1.15, 0.9, 0.65)],
                 [0.12, 0.18, 0.08], white_imp, up=(0, 1, 0)),
        k.ribbon("rib_right", [(1.25, 1.25, 1.55), (1.65, 1.2, 1.22), (2.15, 1.35, 0.72)],
                 [0.12, 0.16, 0.06], white_imp, up=(0, 1, 0)),
    ]
    for o in RB:
        k.tag(o, "ribbons")

    # Mid-grey atmospheric fog clouds separating planes
    fg = A.solid_clouds((0.0, 7.5, 2.2), (6.5, 2.5, 1.5), n=12, r=(1.4, 3.0), c1=(0.24, 0.24, 0.25),
                        c2=(0.58, 0.58, 0.6), seed=149, emit=0.5, name="mono_fog")
    k.tag(fg, "fog")

    # Expressive black ink-wash splatter strokes
    ink_m = k.emission("ink_stroke", (0.01, 0.01, 0.01), 0.0)
    rnd = random.Random(149)
    IK = []
    for i in range(18):
        p0 = (rnd.uniform(-2.6, 2.6), rnd.uniform(-0.5, 2.5), rnd.uniform(0.3, 2.4))
        p1 = (p0[0] + rnd.uniform(0.3, 1.1), p0[1], p0[2] + rnd.uniform(-0.3, 0.5))
        IK.append(k.ribbon(f"ink_{i}", [p0, p1], [rnd.uniform(0.03, 0.09), 0.0], ink_m, up=(0, 1, 0)))
    ikj = k.join(IK, "ink")
    ikj.visible_shadow = False
    k.tag(ikj, "ink")

    k.light("AREA", (-2.8, -3.2, 2.6), color=(1.0, 1.0, 1.0), energy=280, size=2.2, target=(0.0, 0.5, 1.35))
    k.camera((-0.6, -4.6, 1.25), (0.1, 0.6, 1.35), lens=38)
    k.post(mist=(8, 60, (0.46, 0.46, 0.48), 0.45), bloom=0.35, kuwahara=6, saturation=0.0, contrast=16, vignette=0.25)
