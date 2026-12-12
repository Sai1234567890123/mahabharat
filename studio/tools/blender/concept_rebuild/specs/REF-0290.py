"""REF-0290 Astra speed-dash aura: Arjuna lands in a low stance in a long polished-wood palace corridor (cream paper
panels, mahogany floor) as a blazing amber-gold flame aura with rainbow-tinged rim smears bursts around him, glowing on
the floor (end beats 067-100: stacked flame smears + light burst). Our hero, no reel character design. TARGET_CELL (8, 4)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna's Astra Aura Bursts in the Wooden Corridor"
TARGET_CELL = (8, 4)
CHECKLIST = [
    dict(item="Hero in a low action stance", src="end_beats / camera_angle", tags=["arjuna"], min=0.03),
    dict(item="Blazing amber-gold flame aura / light burst around him", src="end_beats / vfx", tags=["aura"], min=0.08),
    dict(item="Flame / rainbow smear ribbons", src="vfx_elements", tags=["smears"], min=0.01),
    dict(item="Wooden corridor with cream paper panels", src="palette / camera_angle", tags=["corridor"], min=0.25),
    dict(item="Polished mahogany floor catching the glow", src="vfx_elements", tags=["floor"], min=0.08),
    dict(item="Low eye-level three-quarter action angle", src="camera_angle", cam=dict(z_max=1.4)),
    dict(item="Warm corridor ambience vs additive yellow-orange rim glow; anime compositing look", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending"}


def build(k):
    import math
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    cam = Vector((1.4, -3.6, 0.9))
    k.world_sky(zenith=(0.02, 0.01, 0.005), horizon=(0.05, 0.03, 0.01), strength=0.2)
    floor = k.mat("mahogany", (0.22, 0.08, 0.03), 0.15, spec=0.8)
    k.tag(k.box("floor", (6, 40, 0.2), (0, 15, -0.1), floor), "floor")
    wood = k.mat_noise("dark_wood", (0.1, 0.04, 0.015), (0.2, 0.09, 0.03), scale=6)
    paper = k.mat("shoji", (0.55, 0.42, 0.25), 0.9, emit=(1.0, 0.75, 0.4), emit_strength=0.08)
    Cr = [k.box("ceiling", (6, 40, 0.2), (0, 15, 3.2), wood)]
    for side in (-1, 1):
        Cr.append(k.box(f"wall{side}", (0.1, 40, 3.2), (side * 2.6, 15, 1.6), paper))
        for i in range(16):
            y = -3 + i * 2.5
            Cr.append(k.box(f"post{side}_{i}", (0.15, 0.15, 3.2), (side * 2.5, y, 1.6), wood))
        Cr.append(k.box(f"rail{side}", (0.12, 40, 0.12), (side * 2.5, 15, 2.4), wood))
    _s5.tag_all(k, Cr, "corridor")
    h = k.hero("arjuna", (0, 0, 0), face=-30, pose_name="sword_draw")
    k.tag(h.rig, "arjuna")
    au = [k.sphere("aura_core", 1.0, (0, 0.1, 1.0), k.glow_falloff("aura_m", (1.0, 0.7, 0.15), 2.5, 2.0), seg=24, scale=(1.1, 0.9, 1.2)),
          k.sphere("aura_outer", 1.0, (0, 0.2, 1.1), k.glow_falloff("aura_out_m", (1.0, 0.35, 0.05), 1.2, 2.0), seg=24, scale=(1.8, 1.4, 1.6))]
    for o in au:
        o.visible_shadow = False
    _s5.tag_all(k, au, "aura")
    rnd = random.Random(7)
    cols = [(1.0, 0.85, 0.2), (1.0, 0.45, 0.05), (1.0, 0.2, 0.1), (0.4, 1.0, 0.4), (0.3, 0.6, 1.0), (0.9, 0.3, 1.0)]
    S = []
    for i in range(14):
        a0 = rnd.uniform(0, 360)
        S.append(k.smear((rnd.uniform(-0.3, 0.3), 0.1, rnd.uniform(0.5, 1.6)), rnd.uniform(0.6, 1.3), a0, a0 + rnd.uniform(120, 260),
                         width=rnd.uniform(0.2, 0.4), color=cols[i % len(cols)], strength=14,
                         plane_rot=(rnd.uniform(60, 120), rnd.uniform(-30, 30), rnd.uniform(0, 180)), name=f"smear{i}"))
    _s5.tag_all(k, S, "smears")
    k.motes((0, 0.2, 1.0), (1.5, 1.0, 1.0), n=120, r=(0.01, 0.03), color=(1.0, 0.8, 0.3), strength=25, seed=2, name="sparks")
    k.light("POINT", (0, -0.6, 1.0), color=(1.0, 0.6, 0.2), energy=400, size=0.5)
    for i in range(6):
        k.light("POINT", (0, 4 + i * 5, 2.9), color=(1.0, 0.7, 0.4), energy=60, size=0.2)
    k.camera(tuple(cam), (-0.2, 3, 1.1), lens=24)
    k.post(bloom=0.7, bloom_threshold=0.9, posterize=10, ink=0.6, vignette=0.3, saturation=1.2, contrast=10)
