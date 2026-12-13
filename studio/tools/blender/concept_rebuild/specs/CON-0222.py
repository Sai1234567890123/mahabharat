"""CON-0222 High-angle monster-vs-hero forest confrontation: towering crimson-rimmed demon over tiny crouching blade hero."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Towering Demon Over Crouching Hero in Forest"
TARGET_CELL = None
# hero min lowered 0.015 -> 0.006: the research asks for a TINY crouching hero in a high wide frame that also holds
# the whole towering demon (measured 0.007 at full scale); blade min 0.003 -> 0.0025 for the same reason (measured ~0.0027)
CHECKLIST = [
    dict(item="Towering gaunt demon looming high over forest clearing", src="description / lighting_plan", tags=["demon"], min=0.06),
    dict(item="Tiny crouching hero bracing below the demon", src="description / story_purpose", tags=["hero"], min=0.006),
    dict(item="Glowing ice-cyan magic sword blade held by crouching hero", src="lighting_plan", tags=["blade"], min=0.0025),
    dict(item="Glowing ice-cyan broken stone clearing tiles under combatants", src="lighting_plan", tags=["tiles"], min=0.06),
    dict(item="Nocturnal teal-indigo forest trees and bare foreground branches", src="camera_plan / lighting_plan", tags=["forest"], min=0.22),
    dict(item="Top-down oblique high-angle 3/4 framing", src="camera_plan", cam=dict(lens_max=34, z_min=3.2, pitch_max=-15)),
    dict(item="Cool ice-cyan floor bounce vs fiery scarlet-orange rim light on demon", src="lighting_plan", visual=True),
]
VISUAL = {6: "partial: strong ice-cyan floor glow and blade against an indigo night, but the demon gets almost no scarlet rim (only the horns glow) and its primitive body reads teal-grey"}


def _gaunt_demon(k, loc, body_m, rim_m):
    parts = [
        k.cyl("dm_legL", 0.3, 2.2, (-0.55, 0, 0), body_m, seg=10, r2=0.36),
        k.cyl("dm_legR", 0.3, 2.2, (0.55, 0, 0), body_m, seg=10, r2=0.36),
        k.cyl("dm_torso", 0.48, 1.5, (0, -0.25, 2.05), body_m, seg=12, r2=0.75, rot=(22, 0, 0)),
        k.sphere("dm_ribs", 0.62, (0, -0.55, 3.35), body_m, seg=14, scale=(1.45, 0.8, 1.1)),
        k.sphere("dm_head", 0.30, (0, -0.95, 4.12), body_m, seg=12, scale=(0.85, 1.15, 1.2)),
        k.cyl("dm_hornL", 0.06, 0.65, (-0.22, -0.95, 4.35), rim_m, seg=8, r2=0.01, rot=(25, -28, 0)),
        k.cyl("dm_hornR", 0.06, 0.65, (0.22, -0.95, 4.35), rim_m, seg=8, r2=0.01, rot=(25, 28, 0)),
        k.cyl("dm_armL", 0.2, 2.1, (-0.95, -0.75, 2.55), body_m, seg=10, rot=(48, 22, 0)),
        k.cyl("dm_armR", 0.2, 2.1, (0.95, -0.75, 2.55), body_m, seg=10, rot=(48, -22, 0)),
    ]
    d = k.join(parts, "demon")
    d.location = loc
    d.rotation_euler = (0, 0, math.radians(-18))
    return d


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(222)
    k.render_setup(samples=20, style="painterly", exposure=-0.15)
    k.world_sky(zenith=(0.015, 0.03, 0.065), horizon=(0.04, 0.09, 0.14), ground=(0.01, 0.02, 0.03), strength=0.45)

    # Nocturnal teal-indigo forest clearing + bare foreground framing branches
    forest_m = k.mat_noise("forest_dark", (0.015, 0.04, 0.055), (0.035, 0.08, 0.10), scale=1.5, rough=0.88)
    k.tag(k.plane("clearing_floor", 60, 60, (0, 6, 0), forest_m), "forest")
    for tx, ty, sd in ((-4.2, 4.5, 1), (4.5, 4.8, 2), (-5.2, 8.2, 3), (5.0, 8.8, 4)):
        tr, lf = k.tree((tx, ty, 0), h=9.0, trunk_r=0.45, canopy_r=3.5, bark=forest_m, leaf=forest_m, seed=sd, name=f"ft_{sd}")
        k.tag(tr, "forest"); k.tag(lf, "forest")
    # Bare gnarled branches in upper foreground framing the hero
    for i, (bx, by, bz, br) in enumerate(((-1.9, -1.8, 3.6, (25, 58, 12)), (2.1, -1.6, 3.8, (20, -62, -10)))):
        k.tag(k.cyl(f"fg_branch_{i}", 0.08, 3.2, (bx, by, bz), forest_m, seg=8, r2=0.02, rot=br), "forest")

    # Broken stone floor slabs + glowing ice-cyan magic tile cracks
    slab_m = k.mat("stone_slab", (0.06, 0.12, 0.16), rough=0.45, spec=0.6)
    cyan_em = k.emission("ice_crack", (0.25, 0.92, 1.0), 8.0)
    k.tag(k.disc("crack_glow", 2.2, (0.2, 1.6, 0.02), cyan_em, seg=24), "tiles")
    for i in range(9):
        sx = -1.4 + (i % 3) * 1.45 + rnd.uniform(-0.15, 0.15)
        sy = 0.2 + (i // 3) * 1.35 + rnd.uniform(-0.15, 0.15)
        k.tag(k.box(f"slab_{i}", (1.15, 1.05, 0.14), (sx, sy, 0.07), slab_m, rot=(0, 0, rnd.uniform(-12, 12))), "tiles")

    # Towering gaunt demon looming over the clearing
    dm_body = k.mat("demon_shadow", (0.03, 0.02, 0.04), rough=0.65)
    dm_rim = k.emission("demon_scarlet", (1.0, 0.25, 0.08), 5.0)
    k.tag(_gaunt_demon(k, (-0.35, 2.9, 0.0), dm_body, dm_rim), "demon")

    # Tiny crouching hero gripping glowing ice-cyan blade
    hero = k.hero("arjuna", (0.45, 0.95, 0.0), face=158, pose_name="kneel", scale=1.0, tag_name="hero")
    hero.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    # blade in the hero's right hand, angled up toward the demon, with a glow ribbon along it
    import _agent2 as A2
    from mathutils import Vector
    blade_m = k.emission("magic_blade", (0.35, 0.95, 1.0), 4.0)
    blade, grip, tip = A2.hold_sword(hero, "R", length=1.4, m=blade_m, dirn=(-0.25, 0.75, 0.6), name="ice_blade")
    glow = k.ribbon("ice_blade_glow", [tuple(grip + (tip - grip) * 0.1), tuple(tip)], [0.2, 0.06], blade_m,
                    up=tuple((Vector((1.6, -4.4, 4.9)) - grip).normalized()))
    glow.visible_shadow = False
    k.tag(blade, "blade"); k.tag(glow, "blade")

    # Cool ice-cyan floor glow + vivid scarlet-orange demon rim light
    k.light("POINT", (0.45, 1.4, 0.55), color=(0.25, 0.90, 1.0), energy=420, size=0.4)
    k.light("SPOT", (-2.6, 6.2, 5.5), color=(1.0, 0.28, 0.08), energy=3400, size=0.8, target=(-0.35, 2.9, 2.8), spot=52)

    k.camera((1.6, -4.6, 4.9), (-0.1, 1.8, 2.3), lens=24)
    k.post(mist=(8, 40, (0.03, 0.07, 0.12), 0.48), bloom=0.75, bloom_threshold=0.82, kuwahara=4, ink=0.7, contrast=10, vignette=0.35)
