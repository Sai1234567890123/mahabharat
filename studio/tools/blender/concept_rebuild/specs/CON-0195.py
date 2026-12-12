"""CON-0195 Dramatic sakuga character-acting: symmetrical menacing warrior bust surging with dark-crimson wrath aura."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Symmetrical Sakuga Wrath Transformation Bust"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical medium-close warrior bust in tense coiled standoff", src="description / camera", tags=["warrior"], min=0.14, where="center"),
    dict(item="Dark crimson and cyan-orange surging transformation aura", src="lighting / vfx", tags=["aura"], min=0.02),
    dict(item="Minimalist pale sage arena ground and distant dust vortex", src="style (palette/vfx)", tags=["ground"], min=0.18),
    dict(item="Straight-on symmetrical medium close-up framing", src="camera", cam=dict(lens_min=38)),
    dict(item="Bold orange and cyan rim-lighting cutting flat cool slate-blue cel shadows", src="lighting", visual=True),
    dict(item="Titmouse Western-anime sakuga draftsmanship with ominous crimson energy shift", src="style / palette", visual=True),
]
VISUAL = {4: "pending: ready for L4 render", 5: "pending: ready for L4 render"}


def build(k):
    import bpy
    import moves
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.42, 0.48, 0.54), horizon=(0.56, 0.62, 0.59), ground=(0.32, 0.36, 0.34), strength=0.75)

    # Pale sage / slate-tinted ground (keeps lower third below white-void threshold)
    k.ground(size=180, c1=(0.36, 0.41, 0.38), c2=(0.46, 0.50, 0.46), scale=1.5, rough=0.92, bump=0.2)
    k.tag(k.plane("bg_wash", 30, 14, (0, 9.0, 5.0), k.mat("sage_wash", (0.48, 0.54, 0.52), rough=0.95), rot=(90, 0, 0)), "ground")

    # Symmetrical menacing warrior bust with head bowed, eyes glaring up
    kar = k.hero("karna", (0.0, 0.3, 0.0), face=0, pose_name="braced", tag_name="warrior")
    moves.arm(kar, "L", (0.32, -0.25, -0.35), (0.36, -0.35, -0.6), (0.34, -0.4, -0.75))
    moves.arm(kar, "R", (-0.32, -0.25, -0.35), (-0.36, -0.35, -0.6), (-0.34, -0.4, -0.75))
    kar.turn("head", "X", 15)
    kar.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Dark crimson / charcoal surging transformation aura + tension vortex
    dark_aura = k.smear((0.0, 0.45, 1.48), 0.72, -30, 210, width=0.20, color=(0.55, 0.04, 0.06), strength=5.0,
                        plane_rot=(90, 0, 0), name="crimson_surge")
    vort = k.torus("wrath_ring", 0.58, 0.022, (0.0, 0.45, 1.42), k.emission("wrath_em", (0.95, 0.28, 0.08), 8.0),
                   rot=(86, 8, 0), seg=64, minor=6)
    motes = k.motes((0.0, 0.4, 1.45), (0.7, 0.35, 0.55), n=90, r=(0.005, 0.012), color=(1.0, 0.35, 0.12), strength=10.0, seed=7, name="wrath_motes")
    for o in (dark_aura, vort, motes):
        o.visible_shadow = False
        k.tag(o, "aura")

    # Bold orange & cyan rim-lit keyframe lighting
    k.light("SPOT", (-2.2, 1.6, 2.2), color=(1.0, 0.52, 0.14), energy=1100, size=0.4, target=(0.0, 0.3, 1.52), spot=45)
    k.light("SPOT", (2.2, 1.6, 2.2), color=(0.22, 0.85, 1.0), energy=950, size=0.4, target=(0.0, 0.3, 1.52), spot=45)
    k.light("AREA", (0.0, -2.8, 2.0), color=(0.68, 0.76, 0.88), energy=140, size=2.5, target=(0.0, 0.3, 1.45))

    k.camera((0.0, -2.15, 1.32), (0.0, 0.3, 1.52), lens=45)
    k.post(bloom=0.55, bloom_threshold=0.85, posterize=10, ink=0.95, ink_color=(0.06, 0.06, 0.08), contrast=10, vignette=0.25)
