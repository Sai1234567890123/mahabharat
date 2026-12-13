"""REF-0280 Arjuna's lone stand (Virata / Kurukshetra): Arjuna in red dhoti and gold armour stands on the sunlit sand
raising the Gandiva skyward before endless ranks of warriors and crimson flags, blue noon sky with puffy clouds and
distant mountains (middle beats: hero raising Gandiva). Anime cel look. TARGET_CELL (4, 6)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna Raises the Gandiva before the Kaurava Host"
TARGET_CELL = (4, 6)
CHECKLIST = [
    dict(item="Arjuna raising the Gandiva skyward, full figure", src="middle_beats", tags=["arjuna"], min=0.05),
    dict(item="Endless massed army ranks behind", src="start_beats / middle_beats", tags=["army"], min=0.08),
    dict(item="Crimson battle flags", src="palette", tags=["flags"], min=0.01),
    dict(item="Warm sandy ochre ground", src="palette", tags=["ground"], min=0.15),
    dict(item="Bright blue sky with clouds and distant mountains", src="palette / lighting", tags=["sky_clouds", "mountains"], min=0.08),
    dict(item="Eye-level hero medium-wide", src="camera_angle", cam=dict(pitch_min=-8, pitch_max=10)),
    dict(item="High-noon desert sun, warm sand bounce; ochre, sky blue, crimson, gold; anime cel look", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.2)
    cam = Vector((0.4, -4.6, 1.0))
    k.world_sky(zenith=(0.08, 0.25, 0.7), horizon=(0.5, 0.7, 0.9), ground=(0.6, 0.45, 0.25), strength=1.5)
    k.tag(k.ground(c1=(0.55, 0.38, 0.2), c2=(0.72, 0.52, 0.3), scale=0.6), "ground")
    h = k.hero("arjuna", (0, 0, 0), face=-10, pose_name="stand")

    def raise_bow(hh, mv):
        mv.arm(hh, "L", (0.35, -0.1, 0.9), (0.2, -0.1, 1.0), (0.1, -0.1, 1.0))
        mv.arm(hh, "R", *mv.DOWN)
        hh.turn("head", "X", -10)
    _s5.repose(h, raise_bow)
    k.tag(h.rig, "arjuna")
    import bpy
    bpy.context.view_layer.update()
    hp = (h.rig.matrix_world @ h.pb["hand_fk.L"].matrix).translation
    k.tag(k.bow(tuple(hp), h=1.9, m=k.mat("bow_gold", (0.8, 0.55, 0.2), 0.3, metal=0.8), rot=(0, 0, -10)), "arjuna")
    am = k.mat("army_m", (0.55, 0.12, 0.06), 0.6)
    gm = k.mat("army_gold", (0.7, 0.5, 0.2), 0.4, metal=0.6)
    A = []
    for r in range(5):
        A += k.soldier_line(-12, 12, 5 + r * 2.2, 20, kind="krk_kaurava_soldier", m=am if r % 2 else gm, seed=r, face=180, tag_name="army")
    A.append(_s5.spear_row(k, -12, 12, 7, 40, h=(3, 4), m=k.mat("spear", (0.3, 0.25, 0.2), 0.5), seed=4))
    _s5.tag_all(k, A, "army")
    pole = k.mat("pole", (0.3, 0.2, 0.1), 0.6)
    flag = k.mat("flag_red", (0.8, 0.08, 0.05), 0.8)
    rnd = random.Random(3)
    F = [_s5.banner(k, (rnd.uniform(-12, 12), rnd.uniform(6, 14), 0), h=rnd.uniform(4.5, 6.5), w=1.0, flag_h=0.8, pole_m=pole, flag_m=flag,
                    seed=i, name=f"flag{i}") for i in range(18)]
    _s5.tag_all(k, F, "flags")
    k.tag(k.mountains((0, 110, 0), 300, 45, m=k.mat("mtn", (0.35, 0.4, 0.55), 0.9), seed=2), "mountains")
    cw = k.mat("cloud_w", (0.95, 0.93, 0.9), 1.0, emit=(1, 1, 1), emit_strength=0.3)
    C = []
    for i in range(9):
        cx, cy, cz = rnd.uniform(-70, 70), rnd.uniform(170, 210), rnd.uniform(25, 70)
        for j in range(7):
            C.append(k.sphere(f"cloud{i}_{j}", rnd.uniform(5, 9), (cx + rnd.uniform(-12, 12), cy + rnd.uniform(-4, 4), cz + rnd.uniform(-3, 5)),
                              cw, seg=14))
    _s5.tag_all(k, C, "sky_clouds")
    k.sun(25, 50, color=(1.0, 0.95, 0.85), strength=4.5)
    k.camera(tuple(cam), (0, 0, 1.75), lens=28)
    k.post(bloom=0.3, posterize=10, ink=0.8, vignette=0.15, saturation=1.25, contrast=10)
