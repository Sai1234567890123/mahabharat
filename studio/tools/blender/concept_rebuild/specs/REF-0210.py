"""REF-0210 Apparition in the alpine meadow (reel rebuild, original scene, Act 2 beat): an old sage in white linen sits in
meditation in a green Himalayan meadow at sunset; before him a soft vertical pillar of golden light has just
materialised armoured Arjuna, who stands calm with a hand on his heart. Snow peaks catch sunset gold; foreground sage
soft in rack focus. Photoreal golden-hour look. (The reel's modern elder becomes a sage; no modern props.)"""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna Materialises in a Pillar of Light before the Meditating Sage"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Armoured Arjuna standing in the apparition", src="middle_beats / end_beats", tags=["arjuna"], min=0.03),
    dict(item="Soft vertical pillar-of-light materialisation", src="vfx_elements / middle_beats", tags=["light_pillar"], min=0.02),
    dict(item="Elder meditating in white linen, foreground", src="middle_beats / palette", tags=["sage"], min=0.02),
    dict(item="Vibrant green alpine meadow", src="palette / atmosphere", tags=["meadow"], min=0.15),
    dict(item="Sunlit snow peaks behind", src="end_beats / lighting", tags=["peaks"], min=0.04),
    dict(item="Serene eye-level two-shot with rack focus (shallow DOF)", src="camera_angle / camera_movement", cam=dict(z_min=0.7, z_max=1.8, dof=True)),
    dict(item="Crisp alpine sunset rim light and ethereal apparition bloom", src="lighting", visual=True),
    dict(item="Bronze/gold armour, alpine green, crisp white linen, sunset gold", src="palette", visual=True),
]
VISUAL = {6: "partial: the soft golden pillar with thin rays, floor ring and rising motes reads as an apparition around Arjuna, but the overall light is flat pale haze, not a crisp sunset rim; peaks stay grey-white instead of catching sunset gold",
          7: "partial: Arjuna's bronze/gold armour, vivid alpine green and gold glow read; the foreground sage is a crude primitive seen from behind (brown back, little white linen showing) and the low-poly hills look toy-like"}
CAM = (-0.2, -1.4, 1.1)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2
    import _agent3
    import _agent4
    rnd = random.Random(210)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.2, 0.38, 0.75), horizon=(1.0, 0.68, 0.38), ground=(0.2, 0.3, 0.12), strength=1.3,
                sun_dir=(1.0, 0.3, 0.1), sun_color=(1.0, 0.7, 0.35), sun_glow=2.0, glow_size=0.01)
    k.sun(azimuth=105, elevation=8, color=(1.0, 0.72, 0.42), strength=4.0, angle=1.5)
    # meadow
    gm = k.mat_noise("meadow", (0.12, 0.35, 0.06), (0.25, 0.5, 0.1), scale=0.3, rough=0.9, bump=0.2)
    k.tag(k.plane("meadow_ground", 400, 400, (0, 100, -0.01), gm), "meadow")
    k.tag(k.grass((0, 9), (8, 7), n=7000, h=(0.1, 0.25), m=k.mat("grass", (0.18, 0.45, 0.08), 0.7), seed=2, name="grass"), "meadow")
    k.tag(_agent4.flower_meadow(k, (0, 7), (8, 8), 400, k.mat("flowers", (0.95, 0.9, 0.7), 0.6), r=(0.02, 0.04), seed=3), "meadow")
    # rolling green foothills then snow peaks catching the sunset
    k.tag(k.mountains((0, 95, 0), 200, 10, depth=8, m=k.mat("hills", (0.1, 0.28, 0.08), 0.9), seed=4, name="foothills", peaks=9), "meadow")
    snow = k.mat_noise("snow_rock", (0.55, 0.5, 0.5), (0.98, 0.93, 0.85), scale=0.05, rough=0.6, bump=0.3)
    k.tag(k.mountains((10, 220, 0), 360, 120, depth=15, m=snow, seed=5, name="peaks", peaks=8), "peaks")
    # Arjuna in the light, hand on heart
    h = k.hero("arjuna", (0.55, 3.4, 0.0), face=-12, pose_name="stand")
    _agent3.no_hero_subsurf()
    try:
        from moves import arm
        arm(h, "R", (0.15, -0.3, -0.9), (-0.6, -0.5, 0.6), (-0.9, -0.2, 0.3))
        h.key_all(bpy.context.scene.frame_current)
    except Exception:
        pass
    hp = _agent2.head_pos(h)
    # pillar of light: thin golden streaks plus a soft wide glow ribbon, a floor ring and rising motes
    core = k.emission("pillar_core", (1.0, 0.85, 0.55), 2.2)
    soft = k.glow_falloff("pillar_soft", (1.0, 0.78, 0.45), 0.9, 1.5)
    P = [_agent3.streak(k, "pillar_glow", [(0.55, 3.55, 0), (0.55, 3.55, 6), (0.55, 3.55, 18)], [0.9, 0.75, 0.5], soft, CAM)]
    for i in range(9):
        a = 2 * math.pi * i / 9
        x, y = 0.55 + math.cos(a) * 0.55, 3.4 + math.sin(a) * 0.4
        P.append(_agent3.streak(k, f"pillar_ray{i}", [(x, y, 0), (x, y, rnd.uniform(5, 9)), (x, y, 18)],
                                [0.008, rnd.uniform(0.012, 0.03), 0.0], core, CAM))
    P.append(k.torus("pillar_ring", 0.65, 0.025, (0.55, 3.4, 0.04), core, scale=(1, 0.75, 1)))
    P.append(k.motes((0.55, 3.4, 2.5), (0.7, 0.5, 2.5), n=90, r=(0.01, 0.025), color=(1.0, 0.85, 0.5), strength=10, seed=6,
                     name="pillar_motes"))
    for o in P:
        o.visible_shadow = False
        k.tag(o, "light_pillar")
    k.light("POINT", (0.55, 2.8, 1.2), color=(1.0, 0.8, 0.5), energy=120, size=0.4)
    # sage in white linen, seated in meditation in the foreground, facing the apparition
    sg = _agent4.sage(k, (-0.4, 1.2, 0.0), face=165, seated=True, cloth=k.mat("linen", (0.92, 0.9, 0.85), 0.75), look_up=8,
                      scale=1.0, name="sage", seed=1)
    k.tag(sg, "sage")
    # cool sky fill from the camera side
    k.light("AREA", (-3, -4, 4), color=(0.6, 0.7, 1.0), energy=200, size=5, target=(0, 3, 1))
    k.camera(CAM, (0.3, 3.4, 1.45), lens=40, dof_target=(0.55, 3.4, 1.4), fstop=1.6)
    k.post(mist=(60, 200, (1.0, 0.82, 0.6), 0.3), bloom=0.6, bloom_threshold=1.0, vignette=0.25, saturation=1.1, contrast=8)
