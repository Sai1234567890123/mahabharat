"""CON-0305 Warm-foreground vs. cool-haze introspection (uncrowned Karna in forest): eye-level close-up head-and-shoulders
portrait with warm peach-amber skin key light contrasting sharply against a bright cool ice-cyan misty forest
background and subtle warm foliage bokeh."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Introspective Exiled Youth: Warm Portrait vs. Cool Cyan Forest Mist"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Head-and-shoulders close-up portrait in warm peach-amber key light", src="original_shot_description / lighting_plan", tags=["hero"], min=0.18, where="center"),
    dict(item="Misty forest trunks and soft-focus woodland silhouettes behind", src="story_purpose / required_assets", tags=["forest"], min=0.18),
    dict(item="Bright cool ice-cyan and silver mist separating hero from background", src="lighting_plan", tags=["mist_glow"], min=0.04),
    dict(item="Eye-level close-up portrait lens with shallow depth of field", src="camera_plan / style", cam=dict(lens_min=55, dof=True)),
    dict(item="Warm skin peach-amber vs. cool desaturated ice-cyan/silver forest mist and subtle warm bokeh flecks", src="lighting_plan / style", visual=True),
]
VISUAL = {4: "partial: warm peach skin key against cool slate-cyan haze with warm orange bokeh reads well; forest trunks blur to near-flat haze, and the arjuna rig wears a silver crown although the text asks for an uncrowned youth"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(305)
    k.render_setup(samples=24, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.24, 0.44, 0.56), horizon=(0.5, 0.7, 0.78), ground=(0.08, 0.16, 0.2), strength=0.75)
    k.sun(azimuth=155, elevation=25, color=(0.7, 0.92, 1.0), strength=1.6, angle=30)
    # misty cool-cyan woodland trees & warm distant foliage bokeh
    bark_m = k.mat_noise("cool_bark", (0.08, 0.14, 0.18), (0.16, 0.26, 0.32), scale=2.0, rough=0.9)
    leaf_m = k.mat("mist_leaf", (0.14, 0.28, 0.32), rough=0.8)
    forest = [k.ground(size=100, c1=(0.08, 0.16, 0.2), c2=(0.14, 0.24, 0.28), scale=0.8)]
    for i, (tx, ty) in enumerate([(-2.2, 4.2), (2.4, 4.6), (-0.8, 7.2), (1.4, 7.8), (-3.8, 6.5), (3.8, 6.8)]):
        tr, ca = k.tree((tx, ty, 0), h=9.0, trunk_r=0.45, canopy_r=4.0, bark=bark_m, leaf=leaf_m, seed=305 + i, roots=0, name=f"cm_t{i}")
        forest += [tr, ca]
    for o in forest:
        k.tag(o, "forest")
    # bright cool ice-cyan mist planes + subtle warm amber out-of-focus bokeh dots
    mist_m = k.glow_falloff("ice_cyan_mist", (0.5, 0.78, 0.88), 0.9, 1.4)
    mg = [
        k.disc("mist_wall_1", 6.5, (0.0, 4.5, 1.6), mist_m, rot=(90, 0, 0), seg=28),
        k.motes((0.0, 3.8, 1.6), (2.4, 1.5, 1.2), n=70, r=(0.025, 0.06), color=(1.0, 0.55, 0.2), strength=6.0, seed=305),
    ]
    for o in mg:
        o.visible_shadow = False
        k.tag(o, "mist_glow")
    # uncrowned hero close-up facing slightly camera-left
    h = k.hero("arjuna", (0.0, 0.0, 0.0), -18, "stand", scale=1.0, tag_name="hero")
    face = a4.head_point(h, 0.48)
    # soft warm peach-amber frontal key light on face
    k.light("AREA", (-0.75, -1.25, face.z + 0.15), color=(1.0, 0.78, 0.58), energy=85, size=1.0, target=face)
    k.light("AREA", (0.85, 0.8, face.z + 0.25), color=(0.55, 0.88, 1.0), energy=110, size=1.4, target=face)
    k.camera((0.15, -2.0, face.z - 0.08), (0.0, 0.0, face.z - 0.12), lens=65, dof_target=face, fstop=2.2)
    k.post(mist=(3.0, 14.0, (0.5, 0.72, 0.8), 0.5), bloom=0.45, bloom_threshold=1.1, vignette=0.3, contrast=6, saturation=1.08)
