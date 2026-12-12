"""CON-0072 Multi-Depth VFX Card Sandwich (Kurukshetra, ChariotDuel): Arjuna rising from a crouch on a night-time,
ash-snow-dusted field beside a wrecked chariot, a neon-green astra discharge crackling from his hand; snow/ember
streak cards staggered at three depths (fg / mg / bg) for parallax, harsh green emissive light and heavy bloom."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Multi-Depth VFX Card Sandwich"
CHECKLIST = [
    dict(item="Hero crouching / rising, centred, medium full shot", src="style.shot_scale / camera_angle", tags=["hero"], min=0.04, where="center"),
    dict(item="Jagged neon-green lightning bolts (2D card loop)", src="animation / vfx", tags=["lightning"], min=0.01),
    dict(item="Snow / spark cards staggered fg, mg and bg in Z", src="description / required_assets", tags=["cards"], min=0.01),
    dict(item="Wrecked chariot / battlefield set behind (ChariotDuel)", src="hero_focus / description", tags=["set"], min=0.05),
    dict(item="Low-angle camera on the crouching hero", src="style.camera_angle", cam=dict(z_max=1.0, pitch_min=0)),
    dict(item="Dark cool night lit almost entirely by neon-green emissive light + bloom", src="lighting", visual=True),
    dict(item="Palette charcoal, slate grey, snow white, radioactive green", src="palette", visual=True),
]
TARGET_CELL = (1, 6)
VISUAL = {5: "pass: black night, frame lit almost only by the green discharge, heavy bloom", 6: "partial: charcoal/green/snow-white read; slate street grey replaced by ash field, green blooms over everything (16:9 vs 9:16 cell, score rough)"}


def build(k):
    import _s2
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.012, 0.02), horizon=(0.05, 0.06, 0.07), ground=(0.02, 0.02, 0.025), strength=0.6)
    k.ground(c1=(0.18, 0.19, 0.2), c2=(0.55, 0.57, 0.6), scale=1.5, bump=0.5)          # ash-snow dusted earth
    h = k.hero("arjuna", (0, 0, 0), face=-15, pose_name="kneel", tag_name="hero")
    hp = _s2.hand(h, "R")
    green = (0.25, 1.0, 0.3)
    lm = k.emission("bolt_m", green, 30.0)
    B = _s2.bolt(k, hp, hp + Vector((0.8, 2.0, 4.5)), 14, 0.35, lm, 1, "bolt_a", w=0.1, branches=3)
    B += _s2.bolt(k, hp, hp + Vector((-2.5, 3.0, 3.0)), 12, 0.3, lm, 2, "bolt_b", w=0.08, branches=2)
    B += _s2.bolt(k, (3.5, 6, 6), (2.0, 5, 0.5), 10, 0.5, lm, 3, "bolt_c", w=0.1, branches=2)
    B += _s2.bolt(k, (-4, 7, 5.5), (-2.8, 6, 0.3), 10, 0.5, lm, 4, "bolt_d", w=0.09, branches=1)
    _s2.tag_all(k, B, "lightning")
    glow = k.sphere("hand_glow", 0.18, tuple(hp), k.glow_falloff("hand_glow_m", green, 25.0, 1.5))
    k.tag(glow, "lightning")
    k.light("POINT", tuple(hp + Vector((0, -0.4, 0.2))), color=green, energy=900, size=0.3)
    k.light("POINT", (2.5, 4, 3), color=green, energy=2500, size=1.0)
    k.light("AREA", (-3, -2, 4), color=(0.35, 0.45, 0.6), energy=120, size=4, target=(0, 0, 1))      # cool fill
    # set: wrecked chariot and a broken wheel behind, a dark ridge of tents
    wreck = k.kit("krk_chariot_wreck", (2.2, 5.5, 0), face=40, m=k.mat("wreck_m", (0.06, 0.06, 0.065), 0.7))
    whl = k.wheel((-2.0, 4.5, 1.2), r=1.3, m=k.mat("wheel_m", (0.08, 0.07, 0.06), 0.6), face=70)
    whl.rotation_euler[1] = 0.4
    tents = [k.kit("krk_war_tent", (x, 22, 0), face=10 * i, m=k.silhouette_mat("tent_sil", (0.02, 0.022, 0.026)))
             for i, x in enumerate((-10, -3, 6, 13))]
    for o in [wreck, whl] + tents:
        k.tag(o, "set")
    # z-staggered snow / spark cards (fg, mg, bg)
    C = [_s2.streaks(k, (0, -2.2, 1.4), (1.6, 0.3, 1.2), 120, (0.3, 0, -1), 0.12, (0.9, 0.95, 1.0), 4.0, 1, "snow_fg", (0.008, 0.016)),
         _s2.streaks(k, (0, 2.5, 2.5), (5, 0.5, 2.5), 260, (0.3, 0, -1), 0.1, (0.85, 0.9, 1.0), 3.0, 2, "snow_mg"),
         _s2.streaks(k, (0, 10, 4), (12, 1, 4), 500, (0.3, 0, -1), 0.15, (0.8, 0.85, 0.95), 2.5, 3, "snow_bg", (0.015, 0.03)),
         k.motes(tuple(hp + Vector((0.3, 1, 1.0))), (1.2, 0.8, 1.2), n=80, color=green, strength=40, seed=5, name="sparks")]
    _s2.tag_all(k, C, "cards")
    k.camera((0.7, -3.3, 0.45), (0.1, 0, 1.2), lens=28)
    k.post(mist=(8, 40, (0.03, 0.06, 0.04), 0.35), bloom=1.0, bloom_threshold=0.6, vignette=0.35, contrast=8, saturation=1.1)
