"""REF-0413 rebuilt as an original divine-astra duel freeze-frame (9:16, 2D cel anime): Arjuna and Karna locked
blade to blade, dead-centre and symmetric, in a pitch-black void. Arjuna's astra blade burns electric cyan, Karna's
crimson; where they cross, an orange-to-cyan starburst impact frame explodes behind them, sparks shower and stark
white cel dust streaks radiate across the black floor. The only light is the blades. Arjuna is the rig; Karna is a
mirrored, re-skinned bake of the same posed rig (one-rig rule), so his build matches Arjuna's."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Astra blade-lock: Arjuna and Karna clash in the black void"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna lunging into the blade lock (cyan side)", src="mahabharata_application / end_beats", tags=["arjuna"], min=0.025),
    dict(item="Karna mirrored opposite him (crimson side)", src="mahabharata_application / end_beats", tags=["karna"], min=0.025),
    dict(item="Two self-emissive blades crossed in an X", src="vfx_elements / camera_angle", tags=["blades"], min=0.004),
    dict(item="Radial orange-to-cyan starburst impact frame behind the clash", src="vfx_elements / middle_beats", tags=["starburst"],
         min=0.05),
    dict(item="Stark white cel dust streaks radiating on the floor", src="vfx_elements / end_beats", tags=["dust"], min=0.008),
    dict(item="Dead-centre symmetric low clash shot", src="camera_angle", cam=dict(z_max=1.3, pitch_min=2, lens_max=50)),
    dict(item="Pitch-black void lit only by cyan-blue vs crimson blade rim light", src="lighting / atmosphere", visual=True),
    dict(item="Pitch black, electric cyan, crimson, white flash, ivory skin, steel-blue robes in hard cel anime", src="palette / art_style",
         visual=True),
]
VISUAL = {
    6: "partial: cyan and crimson blade-coloured light carves both figures out of black, but the starburst fills about a quarter "
       "of the frame so the void is not pitch black, and off-screen point lights in blade colours help the rim",
    7: "pass: black, electric cyan, crimson, orange spikes and a white core flash under a posterized ink cel look; Arjuna has a "
       "steel-blue tint; skin reads pale grey more than warm ivory",
}


def _lock(h):
    """two-handed blade lock: lunging, chest pitched forward, both hands gripping one hilt before the chest"""
    from moves import arm
    h.move("torso", (0, -0.1, -0.16))
    h.move("foot_ik.L", (0.05, -0.45, 0.0)); h.move("foot_ik.R", (-0.05, 0.5, 0.0))
    h.turn("chest", "X", 12, keep=True)
    for s in "LR":
        arm(h, s, (0.25, -0.65, -0.7), (-0.35, -0.85, 0.4), (-0.25, -0.7, 0.65))
        h.fingers(s, 80)
    h.turn("head", "X", -10)


def build(k):
    from mathutils import Vector
    import _agent5 as a5
    rnd = random.Random(413)
    k.POSES["lock_413"] = _lock
    k.render_setup(samples=16, style="anime", exposure=0.0)
    cam = (0.0, -5.4, 0.8)
    k.world_sky(zenith=(0, 0, 0), horizon=(0.002, 0.003, 0.006), ground=(0, 0, 0), strength=0.2)
    floor = k.mat("void_floor", (0.006, 0.007, 0.009), 0.85, spec=0.2)
    k.plane("floor", 80, 80, (0, 0, -0.01), floor)
    # Arjuna: facing +X from the left; steel-blue tint on the costume
    h = k.hero("arjuna", (-0.78, 0, 0), face=90, pose_name="lock_413", tag_name="arjuna")
    a5.tint_hero(h, (0.15, 0.3, 0.6), fac=0.35)
    pR, pL = a5.hand(h, "R"), a5.hand(h, "L")
    grip = (pR + pL) / 2
    # Karna: the same posed rig baked, mirrored across x = 0, re-skinned dark crimson steel
    kar = k.mat("karna_crimson", (0.16, 0.03, 0.03), 0.4, spec=0.6)
    meshes = a5.bake_hero(h)
    k.tag(a5.place_baked(meshes, (0.78, 0, 0), name="karna", scale=(-1, 1, 1), m=kar), "karna")
    gk = Vector((-grip.x, grip.y, grip.z))
    C = Vector((0, grip.y - 0.05, grip.z + 0.75))
    # blades: hot cores and soft glow sleeves, crossing at C
    cyan_c = k.emission("blade_cyan", (0.35, 0.95, 1.0), 2.8)
    red_c = k.emission("blade_red", (1.0, 0.18, 0.12), 2.8)
    B = []
    for nm, g, mc, col in (("cy", grip, cyan_c, (0.2, 0.8, 1.0)), ("rd", gk, red_c, (1.0, 0.15, 0.1))):
        tip = g + (C - g) * 1.9
        B.append(a5.beam(k, f"blade_{nm}", g, tip, 0.03, 0.018, mc, seg=10))
        B.append(a5.beam(k, f"blade_{nm}_glow", g, tip, 0.09, 0.06, k.glow_falloff(f"bg_{nm}", col, 1.4, 1.5), seg=12))
        B.append(a5.beam(k, f"hilt_{nm}", g - (C - g).normalized() * 0.18, g, 0.035, 0.035, k.mat(f"hilt_{nm}", (0.6, 0.5, 0.3), 0.3,
                                                                                                 metal=0.9), seg=8))
    for o in B:
        k.tag(o, "blades")
    # blade light: the only key and rim light in the void
    k.light("POINT", tuple(grip + Vector((0.1, -0.7, 0.3))), color=(0.25, 0.85, 1.0), energy=450, size=0.3)
    k.light("POINT", tuple(gk + Vector((-0.1, -0.7, 0.3))), color=(1.0, 0.15, 0.1), energy=450, size=0.3)
    k.light("POINT", (-2.2, 0.8, 1.6), color=(0.25, 0.85, 1.0), energy=300, size=0.3)
    k.light("POINT", (2.2, 0.8, 1.6), color=(1.0, 0.15, 0.1), energy=300, size=0.3)
    k.light("POINT", tuple(C + Vector((0, 0.6, 0))), color=(1.0, 0.85, 0.7), energy=120, size=0.2)
    # starburst impact frame behind the clash: long orange spikes, shorter cyan spikes, white core
    sb = [a5.starburst(k, "burst_or", C + Vector((0, 2.5, 0)), cam, 30, 0.25, 5.0, 0.22, k.emission("burst_or_m", (1.0, 0.5, 0.15), 1.8), seed=1),
          a5.starburst(k, "burst_cy", C + Vector((0, 2.3, 0)), cam, 22, 0.2, 3.0, 0.16, k.emission("burst_cy_m", (0.3, 0.9, 1.0), 2.0), seed=2),
          k.sphere("burst_core", 0.35, tuple(C + Vector((0, 2.2, 0))), k.emission("burst_core_m", (1.0, 0.95, 0.85), 2.8), seg=16)]
    for o in sb:
        o.visible_shadow = False
        k.tag(o, "starburst")
    # stark white cel dust streaks radiating along the floor from under the duelists
    dm = k.emission("dust_white", (0.95, 0.95, 0.92), 1.6)
    D = []
    for i in range(26):
        a = math.radians(rnd.uniform(-170, -10)) if i % 3 else math.radians(rnd.uniform(10, 170))
        r0 = rnd.uniform(0.5, 1.0)
        r1 = r0 + rnd.uniform(1.0, 3.2)
        D.append(k.ribbon(f"dust{i}", [(math.cos(a) * r0, math.sin(a) * r0 * 0.7, 0.01), (math.cos(a) * r1, math.sin(a) * r1 * 0.7, 0.01)],
                          [rnd.uniform(0.06, 0.16), 0.005], dm))
    for o in D:
        o.visible_shadow = False
        k.tag(o, "dust")
    # spark shower off the lock
    k.motes(tuple(C), (1.4, 0.6, 1.0), n=140, r=(0.008, 0.02), color=(1.0, 0.8, 0.5), strength=2.5, seed=4, name="sparks")
    k.camera(cam, (0, 0, 1.25), lens=40, roll=3)
    k.post(bloom=0.35, bloom_threshold=1.0, posterize=10, ink=0.9, vignette=0.3, contrast=12, saturation=1.15)
