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
    5: 'partial: a clean three-value study: near-black warlords in a diagonal recession against a pale white cloud bank over a mid-grey ground, with black ink strokes swept across the foreground and grey aerial fade on the far figures; the white sashes sit low and read as pale ground streaks, and the white armour planes are only faint rims',
}

# a3 redo (14 Dec): rebuilt as a real three-value study: bright pale-white cloud backdrop, warlords in a diagonal
# recession (hero front-left, kit warriors stepping back right, far silhouettes) as near-black masses carved by a hard
# white backlight rim, stark white sashes streaming from their shoulders in the wind (no more slashes across bodies),
# black ink brush strokes laid on the mid-grey ground instead of floating spikes.


def build(k):
    import random
    import _agent2 as A

    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.55, 0.55, 0.56), horizon=(0.92, 0.92, 0.92), ground=(0.2, 0.2, 0.2), strength=1.0)
    k.sun(azimuth=115, elevation=30, color=(1.0, 1.0, 1.0), strength=7.0, angle=1.0)  # hard side-back light: white armour planes

    k.ground(size=250, c1=(0.05, 0.05, 0.05), c2=(0.11, 0.11, 0.11), scale=0.45, rough=0.9, bump=0.45)

    # diagonal group of warlords: near-black armour with glossy planes that catch the rim as crisp white
    charcoal = k.mat("charcoal_val", (0.035, 0.035, 0.037), rough=0.2, spec=1.0)
    h = k.hero("karna", (-1.4, -0.2, 0.0), face=25, pose_name="calm_stance", scale=1.05, silhouette=charcoal, tag_name="warlords")
    W = [k.kit("krk_kaurava_soldier", (1.0, 1.9, 0.0), face=15, scale=1.0, m=charcoal),
         k.kit("krk_pandava_archer", (3.1, 4.1, 0.0), face=20, scale=1.0, m=charcoal),
         k.kit("krk_kaurava_soldier", (5.0, 6.6, 0.0), face=10, scale=1.0, m=charcoal),
         k.kit("krk_kaurava_soldier", (6.8, 9.4, 0.0), face=25, scale=1.0, m=charcoal)]
    for o in W:
        k.tag(o, "warlords")

    # stark white sashes streaming from each warlord's shoulders, blown to screen left
    white = k.emission("stark_white_sash", (1.0, 1.0, 1.0), 1.1)
    RB = []
    for j, (x, y, z, L) in enumerate(((-1.25, -0.05, 1.05, 2.4), (1.1, 2.0, 1.0, 2.0), (3.2, 4.2, 1.0, 1.7), (5.1, 6.7, 1.0, 1.5))):
        pts = [(x, y, z), (x - L * 0.3, y + 0.1, z + 0.18), (x - L * 0.62, y + 0.05, z - 0.02), (x - L, y + 0.15, z + 0.16)]
        RB.append(k.ribbon(f"sash{j}", pts, [0.14, 0.3, 0.26, 0.05], white, up=(0, 1, 0)))
        RB.append(k.ribbon(f"sash{j}b", [(x, y + 0.02, z - 0.15), (x - L * 0.3, y + 0.1, z - 0.42), (x - L * 0.6, y + 0.2, z - 0.36)],
                           [0.1, 0.18, 0.02], white, up=(0, 1, 0)))
    for o in RB:
        o.visible_shadow = False
        k.tag(o, "ribbons")

    # pale mist banks behind the group (the white value mass)
    fg = A.solid_clouds((0.0, 16.0, 2.6), (12.0, 3.0, 2.0), n=14, r=(2.0, 4.0), c1=(0.62, 0.62, 0.63),
                        c2=(0.92, 0.92, 0.92), seed=149, emit=0.8, name="mono_fog")
    k.tag(fg, "fog")

    # black ink brush strokes swept across the ground in front of the group
    ink_m = k.emission("ink_stroke", (0.005, 0.005, 0.005), 0.0)
    rnd = random.Random(149)
    IK = []
    for i in range(9):
        x0 = rnd.uniform(-3.5, 1.5)
        y0 = rnd.uniform(-1.6, 1.0)
        L = rnd.uniform(1.2, 3.2)
        pts = [(x0, y0, 0.012), (x0 + L * 0.5, y0 + rnd.uniform(-0.2, 0.3), 0.012), (x0 + L, y0 + rnd.uniform(0.0, 0.6), 0.012)]
        IK.append(k.ribbon(f"ink_{i}", pts, [rnd.uniform(0.05, 0.16), rnd.uniform(0.08, 0.2), 0.0], ink_m, up=(0, 0, 1)))
    ikj = k.join(IK, "ink")
    ikj.visible_shadow = False
    k.tag(ikj, "ink")

    k.camera((-2.6, -4.4, 1.25), (0.6, 2.0, 1.45), lens=34)
    k.post(mist=(10, 30, (0.86, 0.86, 0.86), 0.5), bloom=0.2, kuwahara=6, saturation=0.0, contrast=22, vignette=0.2)
