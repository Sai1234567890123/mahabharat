"""CON-0192 Medium-close dynamic action: fighter lunging forward through nocturnal hall while crimson energy ring streaks above."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Nocturnal Hall Action Lunge & Overhead Streak"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Young fighter lunging/recoiling forward in dynamic medium-close", src="description / animation", tags=["fighter"], min=0.06),
    dict(item="Glowing crimson energy ring and projectile streak passing overhead", src="description / vfx", tags=["projectile"], min=0.015, where="upper_half"),
    dict(item="Dimly lit nocturnal hall interior receding behind", src="description / lighting", tags=["hall"], min=0.22),
    dict(item="Warm festive amber overhead lantern lights in deep shadow", src="style (lighting/palette)", tags=["lanterns"], min=0.002),
    dict(item="Tight eye-level slightly tilted Dutch action framing", src="camera", cam=dict(lens_min=28, lens_max=45)),
    dict(item="Moody crimson-lit nocturnal darkness with burnt coral-peach rim on fighter", src="lighting", visual=True),
    dict(item="Modern Chinese donghua hybrid pipeline contrast and stylized impact weight", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import moves
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=-0.15)
    k.world_sky(zenith=(0.02, 0.006, 0.01), horizon=(0.05, 0.015, 0.025), ground=(0.01, 0.004, 0.008), strength=0.3)

    # Dimly lit nocturnal hall
    char_m = k.mat_noise("hall_char", (0.035, 0.025, 0.03), (0.07, 0.045, 0.05), scale=2.0, rough=0.82, bump=0.2)
    burg_m = k.mat_noise("hall_burg", (0.04, 0.015, 0.02), (0.08, 0.025, 0.035), scale=1.5, rough=0.88, bump=0.15)
    hall = k.hall(length=28, width=9.0, h=6.0, spacing=4.5, m=char_m, wall_m=burg_m, arches=True, back_wall=True, roof=True, name="hall")
    for o in hall:
        k.tag(o, "hall")
    k.tag(k.plane("hall_floor", 16, 36, (0, 10, 0), char_m), "hall")

    # Warm overhead amber lantern orbs in deep nocturnal background
    lan_m = k.emission("amber_lantern", (1.0, 0.62, 0.18), 10.0)
    for side in (-1, 1):
        for i, y in enumerate((5.0, 9.5, 14.0, 18.5)):
            lan = k.sphere(f"lantern_{side}_{i}", 0.18, (side * 2.4, y, 4.1), lan_m, seg=12)
            lan.visible_shadow = False
            k.tag(lan, "lanterns")

    # Young fighter lunging/recoiling forward
    arj = k.hero("arjuna", (0.15, 0.2, 0.0), face=-14, pose_name="sword_draw", tag_name="fighter")
    arj.turn("chest", "X", 16, keep=True)
    arj.turn("head", "X", -12)
    moves.arm(arj, "L", (0.28, -0.5, -0.35), (0.12, -0.75, -0.05), (0.0, -0.9, 0.15))
    arj.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Glowing crimson/coral energy ring & projectile streak passing overhead
    crim_m = k.emission("crimson_ring", (1.0, 0.15, 0.18), 14.0)
    ring = k.torus("energy_ring", 0.55, 0.035, (-0.15, 0.65, 2.28), crim_m, rot=(68, 18, -12), seg=64, minor=8)
    streak = k.smear((0.0, 0.55, 2.22), 1.45, 15, 155, width=0.22, color=(1.0, 0.25, 0.22), strength=12.0,
                     plane_rot=(82, -16, 10), name="proj_streak")
    sparks = k.motes((0.0, 0.6, 2.2), (1.4, 0.8, 0.35), n=80, r=(0.008, 0.022), color=(1.0, 0.42, 0.22), strength=12.0, seed=9, name="proj_sparks")
    for o in (ring, streak, sparks):
        o.visible_shadow = False
        k.tag(o, "projectile")

    # Crimson overhead rim + burnt coral-peach key light
    k.light("SPOT", (-1.4, 1.5, 3.2), color=(1.0, 0.24, 0.18), energy=1400, size=0.5, target=(0.15, 0.2, 1.55), spot=45)
    k.light("AREA", (1.8, -1.6, 1.7), color=(1.0, 0.56, 0.38), energy=260, size=1.8, target=(0.15, 0.2, 1.45))

    k.camera((-0.35, -2.45, 1.32), (0.1, 0.5, 1.48), lens=35, roll=-10)
    k.post(mist=(4, 24, (0.07, 0.02, 0.03), 0.5), bloom=0.75, bloom_threshold=0.8, posterize=12, ink=0.9,
           ink_color=(0.02, 0.01, 0.015), contrast=12, vignette=0.45)
