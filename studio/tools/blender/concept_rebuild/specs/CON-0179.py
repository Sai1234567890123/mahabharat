"""CON-0179 Tight close-up impact frame: stunned warrior face sliced across foreground by jagged gold-cyan lightning streak."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Lightning Blade-Streak Impact Frame"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Close-up stunned warrior face/jaw/collar", src="description / animation", tags=["karna"], min=0.08),
    dict(item="Jagged horizontal gold-cyan lightning blade-streak slicing foreground", src="description / vfx", tags=["lightning"], min=0.015),
    dict(item="Dark wooden dojo hall background", src="style (lighting/atmosphere)", tags=["hall"], min=0.10),
    dict(item="Electric sparks and speed-streak motes", src="vfx / style", tags=["sparks"], min=0.001),
    dict(item="Tight tilted close-up framing", src="camera", cam=dict(lens_min=45)),
    dict(item="Blazing gold-amber and electric-cyan FX core rim-lighting shadowed face", src="lighting", visual=True),
    dict(item="Ufotable-style hybrid 2D ink-and-cel anime sakuga impact", src="style", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import moves
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=-0.1)
    k.world_sky(zenith=(0.02, 0.015, 0.03), horizon=(0.05, 0.04, 0.07), ground=(0.01, 0.01, 0.015), strength=0.3)

    # Dark timber dojo interior
    wood = k.mat_noise("dojo_wood", (0.04, 0.02, 0.015), (0.09, 0.045, 0.025), scale=4.0, rough=0.7, bump=0.25)
    wall = k.mat_noise("dojo_wall", (0.025, 0.02, 0.03), (0.06, 0.04, 0.06), scale=2.0, rough=0.9, bump=0.15)
    hall = k.hall(length=20, width=10, h=5.5, spacing=4, m=wood, wall_m=wall, arches=False, back_wall=True, roof=True, name="hall")
    for o in hall:
        k.tag(o, "hall")
    k.tag(k.plane("floor", 30, 30, (0, 2, 0), wood), "hall")

    # Hero close-up: Karna recoiling in stunned shock
    kar = k.hero("karna", (0.0, 0.2, 0.0), face=12, pose_name="sword_draw")
    kar.turn("head", "X", -10)
    kar.turn("head", "Z", -8)
    kar.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Foreground jagged horizontal lightning blade-streak + obsidian slash trail
    obs = k.mat("obsidian_trail", (0.01, 0.01, 0.02), rough=0.9, spec=0.1)
    slash_bg = k.ribbon("slash_obs", [(-0.75, -0.58, 1.56), (0.0, -0.60, 1.61), (0.75, -0.58, 1.66)],
                        [0.03, 0.14, 0.04], obs, up=(0, -1, 0))
    k.tag(slash_bg, "lightning")

    gold_core = _agent3.lightning_bolt(k, (-0.7, -0.62, 1.55), (0.75, -0.62, 1.65), width=0.055, jitter=0.05,
                                       segs=14, color=(1.0, 0.92, 0.42), strength=18.0, up=(0, -1, 0), seed=11, name="bolt_gold")
    cyan_arc1 = _agent3.lightning_bolt(k, (-0.72, -0.64, 1.59), (0.72, -0.64, 1.62), width=0.032, jitter=0.09,
                                       segs=16, color=(0.2, 0.88, 1.0), strength=14.0, up=(0, -1, 0), seed=22, name="bolt_cyan1")
    cyan_arc2 = _agent3.lightning_bolt(k, (-0.55, -0.65, 1.50), (0.65, -0.65, 1.71), width=0.022, jitter=0.08,
                                       segs=12, color=(0.45, 0.95, 1.0), strength=12.0, up=(0, -1, 0), seed=33, name="bolt_cyan2")
    branch = _agent3.lightning_bolt(k, (-0.15, -0.63, 1.59), (0.28, -0.56, 1.82), width=0.018, jitter=0.06,
                                    segs=8, color=(0.3, 0.9, 1.0), strength=14.0, up=(0, -1, 0), seed=44, name="bolt_branch")
    for o in (gold_core, cyan_arc1, cyan_arc2, branch):
        k.tag(o, "lightning")

    # Speed-streak sparks and electrified motes
    sp1 = k.motes((0.0, -0.5, 1.6), (0.7, 0.35, 0.28), n=140, r=(0.004, 0.012), color=(0.35, 0.92, 1.0), strength=12.0, seed=7, name="sparks_c")
    sp2 = k.motes((0.0, -0.5, 1.6), (0.65, 0.3, 0.24), n=90, r=(0.005, 0.014), color=(1.0, 0.85, 0.35), strength=14.0, seed=9, name="sparks_g")
    k.tag(sp1, "sparks")
    k.tag(sp2, "sparks")

    # High-contrast golden-amber FX key + cyan rim
    k.light("POINT", (0.05, -0.55, 1.60), color=(1.0, 0.82, 0.4), energy=95, size=0.15)
    k.light("SPOT", (-0.9, 0.8, 2.0), color=(0.2, 0.88, 1.0), energy=650, size=0.4, target=(0.0, 0.2, 1.62), spot=38)
    k.light("SPOT", (1.2, 0.6, 1.9), color=(1.0, 0.68, 0.28), energy=480, size=0.5, target=(0.0, 0.2, 1.58), spot=40)

    k.camera((0.15, -1.65, 1.56), (0.0, 0.15, 1.62), lens=65, roll=8, dof_target=(0.0, 0.2, 1.62), fstop=2.8)
    k.post(mist=(3, 18, (0.03, 0.03, 0.05), 0.4), bloom=0.85, bloom_threshold=0.8, posterize=10, ink=0.9,
           ink_color=(0.02, 0.01, 0.03), contrast=10, vignette=0.4)
