"""CON-0092 Radial Fire-Vortex Hand Reach POV (Kurukshetra, ChariotDuel). POV hands against a blinding fire tunnel, REF-0031."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Radial Fire-Vortex Hand Reach POV"
TARGET_CELL = (6, 1)
CHECKLIST = [
    dict(item="Dark-silhouetted foreground hands reaching into frame (POV)", src="description / assets", tags=["arjuna"], min=0.03,
         where="lower_third"),
    dict(item="Blinding radial swirling fire tunnel", src="description / assets", tags=["vortex"], min=0.3),
    dict(item="Enemy silhouette masked inside the fire tunnel", src="description", tags=["karna"], min=0.004, where="center"),
    dict(item="Subjective POV 24 mm", src="camera", cam=dict(lens_max=26)),
    dict(item="Intense radial core backlight turning everything in front to silhouette", src="lighting", visual=True),
    dict(item="Crimson / burnt orange / cream-white core / pitch-black silhouettes", src="palette", visual=True),
    dict(item="2D cel anime look with heavy additive glow", src="style", visual=True),
]
VISUAL = {4: "partial: blinding cream-white radial core with flame spirals, but heavy bloom washes the black silhouettes to olive/grey "
               "instead of pitch black",
          5: "partial: cream-white core and burnt orange edges match; crimson and pure black under-represented",
          6: "pass: posterized cel look, additive glow fire ribbons, ember streaks"}


def _reach(h):
    from moves import arm
    h.move("torso", (0, -0.05, -0.05))
    arm(h, "L", (0.25, -0.9, 0.4), (0.15, -1.0, 0.45), (0.1, -1.0, 0.5))
    arm(h, "R", (-0.2, -0.9, 0.3), (-0.1, -1.0, 0.35), (-0.05, -1.0, 0.4))
    h.fingers("L", 15, spread=18); h.fingers("R", 25, spread=12)


def _arms_out(h):
    from moves import arm
    arm(h, "L", (1.0, 0.0, 0.05), (1.0, -0.1, 0.1), (1.0, -0.1, 0.15))
    arm(h, "R", (-1.0, 0.0, 0.05), (-1.0, -0.1, 0.1), (-1.0, -0.1, 0.15))
    h.fingers("L", 10, spread=15); h.fingers("R", 10, spread=15)
    h.turn("head", "X", -10)


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent2 as A
    k.POSES["pov_reach"] = _reach
    k.POSES["arms_out"] = _arms_out
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.03, 0.02), horizon=(0.6, 0.12, 0.05), ground=(0.1, 0.02, 0.01), strength=1.0)
    k.ground(c1=(0.03, 0.01, 0.008), c2=(0.06, 0.02, 0.012), scale=1.0, bump=0.3)

    blk = k.emission("sil_m", (0.0, 0.0, 0.0), 0.0)
    pov = k.hero("arjuna", (0, 0, 0), face=180, pose_name="pov_reach", scale=1.0, silhouette=blk)
    fig = k.kit("krk_kaurava_soldier", (0, 11, 0), 0, 1.0, blk)
    k.tag(fig, "karna")

    # radial swirling fire tunnel: spiral flame arcs around the +Y axis, denser and hotter toward the core
    rnd = random.Random(3)
    parts = []
    for i in range(60):
        y = 4 + i * 0.45
        R = rnd.uniform(1.6, 4.5) * (1.0 - 0.35 * i / 60)
        a0 = rnd.uniform(0, 360)
        pts = A.arc_points((0, 0, 1.6), R, a0, a0 + rnd.uniform(70, 160), n=20, wobble=0.05, seed=i, spiral=-0.25)
        pts = [p + Vector((0, y + 0.08 * j, 0)) for j, p in enumerate(pts)]
        parts += A.flame_ribbon(pts, rnd.uniform(0.25, 0.7), name=f"vtx{i}")
    for o in parts:
        k.tag(o, "vortex")
    core = k.disc("core", 5.0, (0, 34, 1.6), k.glow_falloff("core_m", (1.0, 0.95, 0.82), 30, 0.7), rot=(90, 0, 0))
    back = k.disc("core_back", 18.0, (0, 36, 1.6), k.glow_falloff("back_m", (1.0, 0.45, 0.15), 6, 1.3), rot=(90, 0, 0))
    for o in (core, back):
        o.visible_shadow = False
        k.tag(o, "vortex")
    k.light("POINT", (0, 14, 1.8), (1.0, 0.7, 0.4), 3000, 2.0)
    em = A.embers((0, 6, 1.6), (3.0, 4.0, 2.0), n=120, strength=25, seed=2, name="embers", streak=0.25, dirn=(0.4, -1, 0.3))

    k.camera((0, 0.18, 1.62), (0, 12, 1.05), lens=24)
    k.post(bloom=0.8, posterize=10, ink=0.8, saturation=1.2, contrast=10, vignette=0.3, tint=(1.0, 0.4, 0.2, 0.15))
