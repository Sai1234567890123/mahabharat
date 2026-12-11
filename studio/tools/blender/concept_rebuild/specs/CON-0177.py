"""CON-0177 Karna's boss-entrance charge (STAGING): low heroic medium-full shot of Karna in dark iron-and-vermilion armour
striding forward through shattered stone ruins with twin molten-edged blades, broken monumental pillars and chariot
wreckage around him, drifting battle smoke, cool slate-blue overcast haze, distant siege fires and orange embers, cyan
parry sparks (dark-fantasy 3D look)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna's Charge Through the Shattered Ruins"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Heavily armoured warrior (Karna) advancing at centre", src="description / hero_focus", tags=["karna"], min=0.04),
    dict(item="Twin molten-edged blades", src="description / palette", tags=["blades"], min=0.003),
    dict(item="Crumbled monumental pillars of the ruin", src="vfx_requirements", tags=["pillars"], min=0.08),
    dict(item="Shattered stone ground and chariot wreckage", src="description / story_purpose", tags=["ruins"], min=0.12),
    dict(item="Distant burning siege fires", src="lighting_plan", tags=["fires"], min=0.003),
    dict(item="Low-to-eye-level camera looking slightly upward", src="camera_plan", cam=dict(z_max=1.6, pitch_min=0)),
    dict(item="Cool misty overcast slate-blue haze vs hot molten-orange weapon glow, drifting smoke, embers, cyan sparks", src="lighting / vfx", visual=True),
    dict(item="Ashen slate-blue stone and sky, dark iron/bronze armour, vermilion accents, magma-orange blades", src="palette", visual=True),
]
VISUAL = {6: "partial: cool slate-blue overcast haze against hot molten-orange blades and orange siege fires, embers drift; cyan sparks too small to read, distant smoke columns read as pale lit domes rather than drifting smoke",
          7: "partial: ashen slate stone and sky, magma-orange blades, vermilion/gold on the figure; Karna rig keeps its own red-gold costume, so no dark iron horned boss armour"}
CAM = (0.5, -2.6, 0.9)


def build(k):
    import _agent3
    rnd = random.Random(8)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.3, 0.38), horizon=(0.4, 0.45, 0.52), ground=(0.2, 0.2, 0.22), strength=1.0)
    k.sun(azimuth=200, elevation=35, color=(0.75, 0.82, 0.95), strength=1.5, angle=8)
    stone = k.mat_noise("slate_stone", (0.16, 0.17, 0.19), (0.35, 0.36, 0.38), scale=1.5, rough=0.9, bump=0.6)
    G = [k.plane("ruin_floor", 200, 200, (0, 40, 0), stone)]
    G += _agent3.rocks(k, (0, 4, 0), (6, 5), 22, r=(0.15, 0.6), m=stone, seed=2, name="rubble")
    G.append(k.kit("krk_chariot_wreck", (-4.2, 6, 0), face=50))
    G.append(k.kit("krk_chariot_wreck", (5.0, 9, 0), face=-30))
    for o in G:
        k.tag(o, "ruins")
    P = []
    for i, (x, y, h) in enumerate(((-3.2, 5, 9), (3.4, 6, 5.5), (-6.5, 12, 12), (6.5, 13, 10), (-2.0, 18, 4), (2.5, 20, 13))):
        P.append(k.pillar((x, y, 0), h=h, r=0.7, m=stone, name=f"pillar{i}"))
    P.append(k.box("toppled", (1.3, 6, 1.3), (1.5, 11, 0.6), stone, rot=(0, 0, 35)))
    for o in P:
        k.tag(o, "pillars")
    k.hero("karna", (0, 3.5, 0), face=10, pose_name="sword_draw", scale=1.25)
    _agent3.no_hero_subsurf()
    molten = k.emission("molten", (1.0, 0.35, 0.05), 25)
    B = [k.sword((-0.6, 3.3, 0.95), length=1.7, m=molten, rot=(20, -30, 0), name="blade_l"),
         k.sword((0.65, 3.3, 1.0), length=1.7, m=molten, rot=(-15, 35, 0), name="blade_r")]
    for o in B:
        k.tag(o, "blades")
    k.light("POINT", (0, 3.0, 1.0), color=(1.0, 0.4, 0.1), energy=120, size=0.3)
    fire = k.emission("siege_fire", (1.0, 0.45, 0.08), 15)
    F = [k.sphere(f"fire{i}", rnd.uniform(1.5, 2.4), (x, 30 + rnd.uniform(-3, 3), 0.8), fire, seg=10, scale=(1.5, 1, 0.8))
         for i, x in enumerate((-18, -9, 7, 15))]
    for o in F:
        k.tag(o, "fires")
    smoke = k.mat_noise("smoke", (0.12, 0.13, 0.15), (0.24, 0.25, 0.28), scale=1, rough=1.0, bump=0.2)
    for i, x in enumerate((-18, -9, 7, 15)):
        o = k.sphere(f"smoke{i}", 3.0, (x, 34, 5.0), smoke, seg=14, scale=(1.3, 1, 1.6))
        k.displace(o, 0.8, 2, i)
    k.motes((0, 6, 2), (6, 5, 3), n=120, r=(0.01, 0.025), color=(1.0, 0.45, 0.1), strength=12, seed=4, name="embers")
    k.motes((0.1, 3.2, 1.3), (0.4, 0.2, 0.4), n=25, r=(0.01, 0.025), color=(0.4, 0.95, 1.0), strength=25, seed=5, name="cyan_sparks")
    k.camera(CAM, (0.0, 6.0, 2.2), lens=32)
    k.post(mist=(12, 40, (0.42, 0.47, 0.54), 0.45), bloom=0.7, bloom_threshold=0.85, vignette=0.3, saturation=0.9,
           contrast=10, grain=0.03)
