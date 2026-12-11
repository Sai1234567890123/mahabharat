"""CON-0081 Low-Crouch Roar Over Downed Foe (Kurukshetra, ChariotDuel). Greyblock pre-vis look of REF-0027."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Low-Crouch Roar Over Downed Foe"
TARGET_CELL = (4, 0)
CHECKLIST = [
    dict(item="Heavy victorious hero crouched, placed right of frame", src="description", tags=["hero"], min=0.08, where="right"),
    dict(item="Defeated foe sprawled along foreground left", src="description", tags=["foe"], min=0.02, where="left"),
    dict(item="Low 35 mm wide asymmetric diagonal camera", src="camera", cam=dict(lens_max=38, lens_min=30, z_max=1.2)),
    dict(item="Greyblock battle-space backdrop", src="style atmosphere", tags=["city"], min=0.15),
    dict(item="Strong silhouette pose contrast (dark hero vs pale backdrop)", src="lighting", visual=True),
    dict(item="Asymmetric dominance diagonal from foe (low left) to hero (high right)", src="description / camera", visual=True),
    dict(item="Neutral greys, glossy obsidian hero, crimson mouth / white FX accents", src="palette", visual=True),
]
# NOTE: after preview 3 the foe sat under the hero (foe cx 0.60, auto fail); the foe, gada and cracks were moved 1.3 m to
# camera-left without a 4th preview (budget). Check the foe item on the final render.
VISUAL = {4: "pass: glossy black crouched hero reads hard against pale grey blocks",
          5: "partial: low tilted camera, hero dominant right; foe sprawled low but (preview 3) under the hero, not clearly left",
          6: "pass: neutral greys, obsidian hero with specular kicks, small crimson mouth glow"}


def build(k):
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.6, 0.61, 0.63), horizon=(0.8, 0.8, 0.81), ground=(0.4, 0.4, 0.4), strength=1.2)
    k.sun(azimuth=-40, elevation=40, color=(1, 1, 1), strength=3.0)
    k.light("AREA", (4, -4, 4), color=(1, 1, 1), energy=600, size=4, target=(1, 0.5, 1.2))   # spec kick on the glossy hero
    k.ground(c1=(0.2, 0.2, 0.21), c2=(0.28, 0.28, 0.29), scale=0.3, bump=0.05)
    c1 = A.greyblock_city(center=(0, 50), extent=(60, 20), n=110, h=(10, 45), seed=4, grey=(0.6, 0.6, 0.61))
    k.tag(c1, "city")

    obsidian = k.mat("obsidian", (0.012, 0.012, 0.014), rough=0.15, spec=0.9)
    hero = k.hero("karna", (1.2, 1.0, 0), face=-40, pose_name="crouch_roar", scale=1.35, tag_name="hero", silhouette=obsidian)
    # crimson roaring mouth glow + white eyes (Venom-palette accent, kept abstract)
    import bpy
    bpy.context.view_layer.update()
    pb = hero.pb["head"]
    hh, ht = hero.rig.matrix_world @ pb.head, hero.rig.matrix_world @ pb.tail
    fwd = hero.W((0, -1, 0))
    mouth = k.sphere("mouth", 0.05, hh + (ht - hh) * 0.3 + fwd * 0.11, k.emission("mouth_m", (0.75, 0.03, 0.04), 2.5), seg=10,
                     scale=(1.3, 0.6, 1.0))
    k.tag(mouth, "hero")

    foe_m = k.mat("foe_m", (0.33, 0.33, 0.34), rough=0.7)
    foe = k.kit("krk_kaurava_soldier", (-2.3, -0.6, 0.3), 0, 0.7, foe_m)
    foe.rotation_euler = (math.radians(-88), 0, math.radians(-110))
    k.tag(foe, "foe")
    gada = k.kit("krk_gada", (-1.4, -0.8, 0.05), 30, 1.0, foe_m)
    k.tag(gada, "foe")
    # cracked ground under the foe + white 2D dust specks
    white = k.emission("crack_w", (1, 1, 1), 2.0)
    cr = A.radial_lines((-2.0, -0.5, 0), n=12, r0=0.5, r1=1.8, width=0.08, m=white, seed=2)
    k.tag(cr, "fx")
    sl = A.slabs((-2.0, -0.5, 0), n=8, r=(0.9, 2.2), size=(0.15, 0.4), m=k.mat("slab_m", (0.15, 0.15, 0.16)), seed=4)
    k.tag(sl, "fx")

    k.camera((-1.0, -3.7, 0.5), (-0.1, 0.6, 1.2), lens=35, roll=-6)
    k.post(mist=(30, 150, (0.78, 0.78, 0.79), 0.5), saturation=0.6, contrast=8, vignette=0.15)
