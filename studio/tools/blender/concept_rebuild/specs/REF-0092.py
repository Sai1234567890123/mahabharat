"""REF-0092 Aditya Hridayam at Kurukshetra dawn: the exhausted Arjuna stands alone in ashy battle smoke beside broken
chariot wheels and war banners; the sun pierces the haze above him and golden fire wraps his chest and arms
(end beats 067-100, wide pull-back). TARGET_CELL (2, 7) (landscape sheet cut in 9:16 strips: fire-wrap, standing wide and bow-draw frames
stacked), so the score is rough."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna Receives the Sun's Strength in the Battle Smoke"
TARGET_CELL = (2, 7)
CHECKLIST = [
    dict(item="Hero standing solitary, full figure, centred", src="end_beats", tags=["arjuna"], min=0.03),
    dict(item="Chariot wheels and war banners beside him", src="end_beats", tags=["wheels", "banners"], min=0.02),
    dict(item="Dense layered ashy battle smoke", src="vfx_elements", tags=["smoke"], min=0.25),
    dict(item="Piercing sun / golden sunbeam through the haze", src="middle_beats / vfx", tags=["sun"], min=0.003),
    dict(item="Golden fire-wrap aura on torso and arms", src="vfx_elements", tags=["fire_aura"], min=0.002),
    dict(item="Grounded battle wide at eye level", src="camera_angle", cam=dict(z_max=2.5, pitch_min=-10, pitch_max=12)),
    dict(item="Desaturated storm grey vs radiant solar gold and saffron; stylized 3D lookdev", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: warm grey battle smoke, red banners and broken wheels around a standing Arjuna with a gold fire-wrap and a small sun above; reel cell is a stack of close-ups and a wide (landscape sheet), so closeness stays low; the sun reads as a soft blob, smoke is flat"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=-0.2)
    cam = Vector((0, -5.2, 1.1))
    k.world_sky(zenith=(0.2, 0.17, 0.15), horizon=(0.65, 0.5, 0.35), ground=(0.2, 0.17, 0.14), strength=1.2)
    k.ground(c1=(0.12, 0.1, 0.08), c2=(0.25, 0.2, 0.15), scale=0.5)
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="stand")
    k.tag(h.rig, "arjuna")
    wood = k.mat("wheel_wood", (0.12, 0.08, 0.05), 0.8)
    W = [k.wheel((1.9, 1.6, 0.9), r=0.9, spokes=10, m=wood, face=80, name="wheelA"),
         k.wheel((2.6, 3.2, 0.9), r=0.9, spokes=10, m=wood, face=70, name="wheelB"),
         k.wheel((-2.0, 2.5, 0.6), r=0.9, spokes=10, m=wood, face=60, name="wheelC")]
    W[2].rotation_euler.x += 0.9
    _s5.tag_all(k, W, "wheels")
    pole = k.mat("pole", (0.1, 0.07, 0.05), 0.8)
    flag = k.mat("flag_red", (0.7, 0.12, 0.04), 0.8)
    B = [_s5.banner(k, (-1.6, 5, 0), h=6.0, w=1.2, flag_h=0.9, pole_m=pole, flag_m=flag, seed=1, name="banA"),
         _s5.banner(k, (2.0, 8, 0), h=7.0, w=1.3, flag_h=0.9, pole_m=pole, flag_m=flag, seed=2, name="banB")]
    _s5.tag_all(k, B, "banners")
    stone = k.mat("tower", (0.75, 0.72, 0.68), 0.7)
    k.cyl("watchtower", 0.6, 9, (-5.5, 22, 0), stone, seg=12)
    rnd = random.Random(5)
    S = []
    for i in range(26):
        x = rnd.choice((-1, 1)) * rnd.uniform(1.0, 7)
        y = rnd.uniform(1, 30)
        r = rnd.uniform(1.5, 4.0)
        S.append(k.sphere(f"smoke{i}", r, (x, y, rnd.uniform(0.2, 3.0)),
                          k.glow_falloff(f"smoke_m{i%4}", (0.45, 0.4, 0.35), 0.35 + 0.12 * (i % 4), 1.2), seg=20,
                          scale=(1.3, 1.0, 0.8)))
    for o in S:
        o.visible_shadow = False
    S.append(k.sphere("smoke_wall", 1.0, (0, 40, 6), k.glow_falloff("smoke_wall_m", (0.55, 0.48, 0.4), 0.7, 0.8), seg=24,
                      scale=(40, 6, 14)))
    _s5.tag_all(k, S, "smoke")
    sun_c = Vector((0.6, 25, 13))
    _s5.tag_all(k, _s5.sun_disc(k, sun_c, 0.4, cam, color=(1.0, 0.6, 0.2), strength=80, glow=2.0), "sun")
    fire = k.glow_falloff("fire_m", (1.0, 0.5, 0.1), 2.5, 3.0)
    F = [k.sphere("aura_chest", 0.22, (0, -0.05, 1.3), fire, seg=16, scale=(1.1, 0.7, 1.0)),
         k.sphere("aura_armL", 0.16, (0.3, -0.05, 1.15), fire, seg=12, scale=(0.8, 0.8, 1.8)),
         k.sphere("aura_armR", 0.16, (-0.3, -0.05, 1.15), fire, seg=12, scale=(0.8, 0.8, 1.8))]
    for o in F:
        o.visible_shadow = False
    _s5.tag_all(k, F, "fire_aura")
    k.motes((0, -0.1, 1.4), (0.4, 0.3, 0.5), n=40, r=(0.008, 0.015), color=(1.0, 0.6, 0.2), strength=20, seed=3, name="sparks")
    k.sun(170, 25, color=(1.0, 0.8, 0.55), strength=3.0)
    k.light("AREA", (2, -5, 3), color=(0.9, 0.85, 0.8), energy=300, size=5, target=(0, 0, 1.2))
    k.light("POINT", (0, -0.6, 1.4), color=(1.0, 0.55, 0.15), energy=60, size=0.2)
    k.camera(tuple(cam), (0, 0, 1.75), lens=36)
    k.post(mist=(6, 40, (0.5, 0.45, 0.38), 0.5), bloom=0.7, bloom_threshold=0.9, vignette=0.25, saturation=0.9, contrast=8)
