"""CON-0070 Card-Based Astra & Ember Layering: multi-depth 2D angled emissive alpha planes replacing heavy particle
sims for crackling lightning strikes and drifting spark/ash cards around an action hero. 3D Lookdev."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Card-Based Astra & Ember Layering"
CHECKLIST = [
    dict(item="Hero crouched inside the layered 2D FX card field", src="description", tags=["hero"], min=0.05, where="center"),
    dict(item="Multi-depth angled 2D emissive lightning & energy FX cards", src="description / assets", tags=["fxcards"], min=0.04),
    dict(item="Drifting 2D spark & ember cards across foreground and background", src="animation / vfx", tags=["sparks"], min=0.01),
    dict(item="Dark stone courtyard grounding the FX layers", src="description", tags=["courtyard"], min=0.20),
    dict(item="Multi-depth medium-wide camera revealing plane layering", src="camera", cam=dict(lens_min=24, lens_max=42)),
    dict(item="Electric emerald-green emissive cards casting bounce light in dark scene", src="lighting / style", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: emerald bolts, spark cards and green bounce light on the crouched hero read; but the whole frame is a bright mint-green wash instead of a dark night lit by the cards, and the aura cards show as flat green panels",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.025, 0.02), horizon=(0.025, 0.07, 0.05), ground=(0.01, 0.018, 0.015), strength=0.7)

    # Dark stone courtyard floor & ruined pillars
    stone = k.mat_noise("fx_courtyard_stone", (0.04, 0.05, 0.055), (0.09, 0.11, 0.11), scale=3.0, rough=0.55, bump=0.5)
    k.tag(k.plane("courtyard_floor", 40, 40, (0, 8, 0), stone), "courtyard")
    for px, py in ((-4.2, 5.5), (4.2, 5.5), (-5.5, 10.5), (5.5, 10.5)):
        k.tag(k.pillar((px, py, 0), h=6.5, r=0.48, m=stone, bands=4, name=f"fx_pil_{px}"), "courtyard")
    k.tag(k.box("courtyard_back", (22, 0.8, 7), (0, 14, 3.5), stone), "courtyard")

    # Hero crouched in action amidst the FX cards
    k.hero("arjuna", (0.0, 2.5, 0.0), face=12, pose_name="sword_draw", tag_name="hero")

    # Multi-depth 2D angled emissive lightning & blast cards (sim-free 2D FX card workflow)
    em_green = k.emission("fx_card_green", (0.20, 1.0, 0.45), 24.0)
    em_pale = k.emission("fx_card_core", (0.82, 1.0, 0.88), 28.0)
    card_glow = k.glow_falloff("fx_card_glow", (0.18, 0.96, 0.42), 0.6, 2.0)  # 5.0 turned the cards into white walls

    cards = []
    # Foreground, midground, and background depth cards
    for i, (cx, cy, cz, rx, rz, p0, p1) in enumerate((
        (-1.6, 0.8, 1.8, 0, 18, (-2.2, 0.8, 0.4), (-1.1, 0.8, 2.8)),
        (1.5, 1.2, 1.9, 0, -22, (2.3, 1.2, 0.5), (1.0, 1.2, 3.1)),
        (-0.8, 3.8, 2.4, 0, 10, (-1.8, 3.8, 0.3), (-0.2, 3.8, 4.0)),
        (1.0, 4.4, 2.5, 0, -14, (2.0, 4.4, 0.4), (0.3, 4.4, 4.2)),
        (0.0, 6.5, 3.0, 0, 0, (-1.2, 6.5, 0.5), (1.2, 6.5, 4.8)),
    )):
        c_plane = k.plane(f"fx_aura_card{i}", 1.8, 2.8, (cx, cy, cz), card_glow, rot=(90 + rx, 0, rz))
        c_plane.visible_shadow = False
        cards.append(c_plane)
        cards.append(a1.lightning_bolt(k, p0, p1, em_green if i % 2 == 0 else em_pale, segments=10, jitter=0.35, width=0.075, seed=70 + i, forks=3, name=f"card_bolt{i}"))
    for o in cards:
        k.tag(o, "fxcards")

    # Drifting 2D ember/spark cards across depth layers
    rnd = random.Random(70)
    sparks = []
    for i in range(80):
        sx, sy, sz = rnd.uniform(-3.2, 3.2), rnd.uniform(0.2, 7.5), rnd.uniform(0.2, 3.6)
        p = k.ribbon(f"spark_card{i}", [(sx, sy, sz), (sx + rnd.uniform(-0.15, 0.15), sy, sz + rnd.uniform(0.1, 0.25))],
                     [0.08, 0.02], em_green if i % 3 else em_pale, up=(0, -1, 0))
        p.visible_shadow = False
        sparks.append(p)
    k.tag(k.join(sparks, "ember_cards"), "sparks")

    # Electric green lights matching the FX card layers
    k.light("POINT", (-1.4, 1.0, 1.8), color=(0.20, 1.0, 0.45), energy=900, size=0.5)
    k.light("POINT", (1.4, 1.4, 2.0), color=(0.25, 1.0, 0.50), energy=900, size=0.5)
    k.light("POINT", (0.0, 5.5, 3.2), color=(0.18, 0.95, 0.42), energy=1800, size=1.2)

    k.camera((0.4, -1.9, 0.9), (0.0, 2.5, 1.15), lens=32)
    k.post(mist=(8, 36, (0.03, 0.14, 0.08), 0.42), bloom=1.0, bloom_threshold=0.80, vignette=0.4, contrast=12)
