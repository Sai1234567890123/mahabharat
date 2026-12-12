"""REF-0079 Single-take knock-past and mace charge (reel 9:16, 2D cel sakuga): in a dark smoky stone arena lit by an
amber doorway on the left, a Kaurava warrior is knocked tumbling past the lens through brown dust while Bhima (Arjuna rig
as proxy, crimson cape) leaps in behind with his gada raised amid cyan astra lightning, white strike flash and vertical
speed lines. Dutch low angle. Original Mahabharata staging."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Bhima's Mace Charge Past a Tumbling Foe"
CHECKLIST = [
    dict(item="Armoured foe tumbling past the foreground lens", src="start_beats / shot_scale", tags=["foe"], min=0.06),
    dict(item="Crimson-caped hero charging with raised mace", src="start_beats / mahabharata_application",
         tags=["hero"], min=0.015),
    dict(item="Raised gada (mace) in the strike", src="vfx_elements / mahabharata_application", tags=["mace"], min=0.003),
    dict(item="Rolling brown impact dust cloud", src="vfx_elements / atmosphere", tags=["dust"], min=0.08),
    dict(item="Jagged cyan lightning arcs", src="vfx_elements", tags=["lightning"], min=0.008),
    dict(item="Warm amber doorway glow on the left", src="lighting", tags=["doorway"], min=0.01, where="left"),
    dict(item="Vertical white speed-lines and strike flash", src="vfx_elements", tags=["speedlines"], min=0.006),
    dict(item="Dutch low angle up at the action", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Dark smoky arena, amber left glow, cyan-white bursts; charcoal/brown/olive/crimson/cyan palette",
         src="lighting / palette", visual=True),
]
TARGET_CELL = (0, 7)
VISUAL = {
    8: "partial: preview 2 read too bright (cyan point light washed the floor, flash and speed lines too big); lights, "
       "flash and lines cut after it, not re-rendered. Amber left door, brown dust band, cyan bolts and crimson cape "
       "are there; Bhima is an Arjuna-rig proxy (no Bhima rig)",
}


def build(k):
    import math
    import _s2
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.03, 0.035), horizon=(0.07, 0.06, 0.055), ground=(0.03, 0.03, 0.03), strength=0.3)
    k.ground(size=120, c1=(0.06, 0.055, 0.05), c2=(0.11, 0.09, 0.07), scale=0.4)
    stone = k.mat_noise("stone_m", (0.07, 0.07, 0.075), (0.14, 0.13, 0.12), scale=0.3)
    # back wall of the arena with an amber doorway on the left
    k.box("wall", (40, 2, 18), (0, 22, 9), stone)
    for x in (-8, 4, 12):
        k.pillar((x, 18, 0), h=16, r=0.9, m=stone, name=f"pillar{x}")
    door = _s2.card(k, "doorway", (-6.5, 20.8, 3.5), (3.2, 7.0), (1.0, 0.55, 0.15), strength=12.0)
    k.tag(door, "doorway")
    k.light("AREA", (-6.5, 19.5, 3.5), color=(1.0, 0.55, 0.18), energy=2500, size=4, target=(0, 0, 1))
    # brown dust cloud rolling through the upper frame and around the impact
    dust = _s2.solid_clouds(k, (0, 15, 12.5), (9, 2, 2.5), n=16, r=(2, 3.5), c1=(0.22, 0.14, 0.08), c2=(0.45, 0.3, 0.17),
                            seed=3, name="dust_hi", emit=0.2)
    dust2 = _s2.solid_clouds(k, (3.2, 5, 0.4), (2.5, 1, 0.4), n=9, r=(0.8, 1.4), c1=(0.25, 0.16, 0.09),
                             c2=(0.5, 0.33, 0.18), seed=5, name="dust_lo", emit=0.35)
    _s2.tag_all(k, [dust, dust2], "dust")
    # Bhima (Arjuna rig as proxy) leaping in with the gada raised high
    h = k.hero("arjuna", (0.4, 3.0, 0.9), face=-10, pose_name="sword_draw", tag_name="hero")
    hp = _s2.hand(h, "R")
    gold = k.mat("gada_m", (0.75, 0.55, 0.2), 0.3, metal=1.0)
    top = hp + Vector((-0.6, 0.2, 1.4))
    sh = _s2.beam(k, "gada_shaft", hp - (top - hp) * 0.15, top, 0.05, 0.05, gold)
    hd = k.sphere("gada_head", 0.38, tuple(top), gold, seg=20, scale=(1, 1, 1.25))
    _s2.tag_all(k, [sh, hd], "mace")
    cape_m = k.mat("cape_m", (0.6, 0.03, 0.04), 0.7)
    cp = k.ribbon("cape", [(0.4, 3.25, 2.6), (1.1, 3.8, 2.1), (2.0, 4.4, 1.3)], [0.55, 0.85, 1.1], cape_m, up=(1, 0, 0))
    k.tag(cp, "hero")
    # Kaurava foe knocked tumbling past the lens (kit soldier, olive armour)
    olive = k.mat("olive_m", (0.32, 0.33, 0.2), 0.45, metal=0.5)
    foe = k.kit("krk_kaurava_soldier", (-1.4, -2.2, 0.6), face=20, scale=0.9, m=olive)
    foe.rotation_euler = (math.radians(15), math.radians(62), math.radians(30))
    k.tag(foe, "foe")
    # cyan astra lightning arcing off the impact, white strike flash and speed lines
    cy = k.emission("cyan_m", (0.35, 0.95, 1.0), 25.0)
    L = _s2.bolt(k, (2.8, 4.5, 6.5), (0.6, 3.2, 0.1), 10, 0.5, cy, 1, "bolt_a", w=0.22, branches=3)
    L += _s2.bolt(k, (-3, 4, 0.2), (3.5, 4.5, 0.5), 12, 0.6, cy, 2, "bolt_b", w=0.18, branches=2)
    _s2.tag_all(k, L, "lightning")
    k.light("POINT", (1.0, 1.5, 1.5), color=(0.5, 0.95, 1.0), energy=250, size=0.5)
    fl = k.sphere("strike_flash", 0.45, tuple(top + Vector((0, -0.3, 0))), k.glow_falloff("flash_m", (1, 1, 1), 12, 1.5))
    k.tag(fl, "flash")
    sp = _s2.streaks(k, (0.6, 2.6, 3.8), (1.6, 0.3, 2.0), 18, (0, 0, -1), 4.0, (1, 1, 1), 8.0, seed=7,
                     name="speedlines", width=(0.02, 0.05))
    k.tag(sp, "speedlines")
    k.motes((0.5, 3, 2), (4, 2, 3), n=50, r=(0.03, 0.07), color=(1.0, 0.65, 0.25), strength=10, seed=2, name="sparks")
    k.camera((0.6, -5.5, 1.0), (0.2, 3, 2.6), lens=28, roll=-12)
    k.post(bloom=0.5, bloom_threshold=1.0, posterize=9, ink=0.9, vignette=0.35, contrast=8)
