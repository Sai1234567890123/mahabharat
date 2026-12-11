"""CON-0091 Bare-Foot Scorched Gravel Ember Step (Kurukshetra). Ground-level foot step on ash, embers drifting, REF-0031."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Bare-Foot Scorched Gravel Ember Step"
TARGET_CELL = (5, 1)
CHECKLIST = [
    dict(item="Bare feet / lower legs of the hero stepping in close-up", src="description / assets", tags=["arjuna"], min=0.08),
    dict(item="Dark ash ground with scorched stones", src="description", tags=["ground"], min=0.15, where="lower_third"),
    dict(item="Orange ember sparks drifting past the lens", src="description / assets", tags=["embers"], min=0.002),
    dict(item="Low ground-skimming 50 mm macro, shallow DOF", src="camera", cam=dict(lens_min=45, lens_max=60, z_max=0.4, dof=True)),
    dict(item="Burning inferno glow beyond the ash ridge", src="atmosphere / lighting", tags=["fire"], min=0.1),
    dict(item="Warm floor ember bounce + backlit dark silhouette, crimson/orange/black palette", src="lighting / palette", visual=True),
    dict(item="2D cel anime look with heavy additive glow", src="style", visual=True),
]
VISUAL = {5: "pass: backlit dark leg silhouette with orange rim against a blazing orange sky, dark ash slope diagonal, ember sparks",
          6: "partial: posterized cel look with ink and bloom; Arjuna's rig has red-soled footwear, so the foot reads shod rather than bare"}


def _step(h):
    from moves import arm, DOWN
    h.move("torso", (0, -0.12, -0.06))
    h.move("foot_ik.L", (0.0, -0.42, 0.0))
    h.move("foot_ik.R", (0.0, 0.32, 0.06))
    h.turn("foot_ik.R", "X", -25)
    arm(h, "L", *DOWN); arm(h, "R", *DOWN)


def build(k):
    import math
    from mathutils import Vector
    import _agent2 as A
    k.POSES["ash_step"] = _step
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.05, 0.02), horizon=(1.0, 0.45, 0.15), ground=(0.05, 0.01, 0.005), strength=1.6)
    g = k.ground(c1=(0.025, 0.012, 0.01), c2=(0.07, 0.03, 0.02), scale=2.5, bump=0.6)
    stone = k.mat("stone_m", (0.04, 0.02, 0.015), rough=0.8)
    st = A.rubble((0.0, -0.2, 0.0), (1.6, 1.2, 0.0), n=60, size=(0.02, 0.07), m=stone, seed=4, name="stones")
    k.tag(st, "ground")
    # ash ridge rising behind the feet, catching the fire glow on its crest
    ridge = A.rubble((0.0, 2.2, -0.2), (3.0, 0.5, 0.05), n=18, size=(0.3, 0.6), m=stone, seed=7, name="ridge")
    k.tag(ridge, "ground")

    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="ash_step", scale=1.0)

    # fire wall glow beyond the ridge
    fire = k.plane("fire_wall", 40, 12, (0, 14, 5), k.emission("fire_m", (1.0, 0.45, 0.12), 4), rot=(90, 0, 0))
    if fire is not None:
        fire.visible_shadow = False
        k.tag(fire, "fire")
    k.light("AREA", (0, 5, 1.2), (1.0, 0.4, 0.1), 600, 4.0, target=(0, 0, 0.3))
    k.light("AREA", (0.6, -0.6, 0.02), (1.0, 0.35, 0.08), 25, 0.6, target=(0, 0, 0.15))   # ember floor bounce
    em = k.motes((0.6, -0.6, 0.35), (0.8, 0.6, 0.35), n=70, r=(0.002, 0.006), color=(1, 0.55, 0.12), strength=30, seed=2,
                 name="embers")
    em2 = k.motes((1.1, -0.9, 0.2), (0.15, 0.15, 0.12), n=5, r=(0.004, 0.008), color=(1, 0.6, 0.15), strength=25, seed=9,
                  name="embers_near")
    for o in (em, em2):
        k.tag(o, "embers")

    cam = (2.1, -1.7, 0.16)
    k.camera(cam, (0.0, -0.1, 0.32), lens=50, roll=-18, dof_target=(0.0, -0.3, 0.1), fstop=2.0)
    k.post(mist=(3, 20, (0.9, 0.3, 0.1), 0.35), bloom=0.7, posterize=10, ink=0.8, saturation=1.25, contrast=10,
           vignette=0.3, tint=(1.0, 0.35, 0.15, 0.2))
