"""REF-0335 Pashupatastra activation from above: a top-down look straight down on Arjuna in a crimson cape standing in
ash-brown stone ruins, a blazing golden trishul in his hand, as electric-blue shockwave rings erupt outward across the
ground around him (start beats 019-024). TARGET_CELL (2, 0) is the spiral of blue rings (the reel is shot sideways)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Pashupatastra Wakes: Blue Shockwave Rings around Arjuna, from Above"
TARGET_CELL = (2, 0)
CHECKLIST = [
    dict(item="Warrior at the centre seen from above (crimson cape)", src="start_beats", tags=["arjuna"], min=0.004),
    dict(item="Expanding electric-blue shockwave rings", src="start_beats / vfx", tags=["shock"], min=0.06),
    dict(item="Incandescent golden trishul", src="palette / start_beats", tags=["trishul"], min=0.0008),
    dict(item="Ash-brown stone ruins / rubble", src="start_beats / palette", tags=["ruins"], min=0.05),
    dict(item="Dusty brown ground", src="palette", tags=["ground"], min=0.3),
    dict(item="Top-down 90-degree aerial", src="camera_angle", cam=dict(pitch_max=-75)),
    dict(item="Electric cyan-blue energy light on ash brown, midnight-slate shadows, gold accent", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending"}


def build(k):
    import math
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    cam = Vector((0, -0.4, 10))
    k.world_sky(zenith=(0.05, 0.06, 0.09), horizon=(0.1, 0.1, 0.12), strength=0.6)
    k.tag(k.ground(c1=(0.12, 0.08, 0.05), c2=(0.22, 0.15, 0.1), scale=1.2, bump=0.8), "ground")
    h = k.hero("arjuna", (0, 0, 0), face=30, pose_name="arms_raised")
    k.tag(h.rig, "arjuna")
    cape = k.mat("cape_red", (0.55, 0.04, 0.03), 0.6)
    k.tag(k.cyl("cape", 0.45, 1.3, (0, 0.18, 0.2), cape, seg=12, r2=0.22), "arjuna")
    gold = k.emission("trishul_m", (1.0, 0.7, 0.25), 15)
    T = [k.cyl("tri_shaft", 0.03, 2.2, (0.55, -0.2, 0.3), gold, seg=8)]
    for dx in (-0.15, 0, 0.15):
        T.append(k.cyl(f"tri_prong{dx}", 0.025, 0.4 if dx == 0 else 0.3, (0.55 + dx, -0.2, 2.5), gold, seg=6, r2=0.0))
    T.append(k.box("tri_bar", (0.34, 0.05, 0.05), (0.55, -0.2, 2.5), gold))
    _s5.tag_all(k, T, "trishul")
    k.light("POINT", (0.55, -0.4, 2.6), color=(1.0, 0.7, 0.3), energy=150, size=0.3)
    stone = k.mat_noise("ruin_stone", (0.15, 0.12, 0.1), (0.3, 0.25, 0.2), scale=4)
    rnd = random.Random(3)
    R = []
    for i in range(12):
        a = 2 * math.pi * i / 12 + rnd.uniform(-0.2, 0.2)
        rr = rnd.uniform(5.5, 8)
        R.append(k.box(f"wall{i}", (rnd.uniform(1.5, 3.5), 0.5, rnd.uniform(0.5, 1.5)), (math.cos(a) * rr, math.sin(a) * rr, 0.4), stone,
                       rot=(0, 0, math.degrees(a) + 90)))
    R.append(_s5.rocks(k, (0, 0, 0.1), (8, 8), 60, r=(0.15, 0.45), m=stone, seed=5, name="rubble"))
    _s5.tag_all(k, R, "ruins")
    S = k.shock_rings((0, 0, 0.15), [1.6, 2.6, 3.5, 4.3], color=(0.3, 0.7, 1.0), strength=10, thick=0.06)
    S.append(k.motes((0, 0, 0.3), (5, 5, 0.3), n=300, r=(0.02, 0.05), color=(0.5, 0.85, 1.0), strength=10, seed=2, name="shock_sparks"))
    _s5.tag_all(k, S, "shock")
    k.light("POINT", (0, 0, 1.0), color=(0.3, 0.65, 1.0), energy=250, size=2)
    k.sun(200, 35, color=(1.0, 0.6, 0.35), strength=1.5)
    k.camera(tuple(cam), (0, 0, 0), lens=30, roll=0)
    k.post(bloom=0.9, bloom_threshold=0.8, vignette=0.4, saturation=1.15, contrast=12)
