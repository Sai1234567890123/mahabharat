"""CON-0100 EP01 Arjuna vs Karna: gallop-and-release study. Medium-wide lateral tracking shot of a war-chariot and its
team at full gallop, the horses caught with all four hooves off the ground at the instant Arjuna looses, hoof dust
pluming behind in crisp late-afternoon sun with long ground shadows; steppe ochre, sand, leather brown, pale sky blue."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Gallop and Release: All Four Hooves Off the Ground"
TARGET_CELL = None
CHECKLIST = [
    dict(item="War-chariot in side profile", src="original_shot_description / required_assets", tags=["chariot"], min=0.05),
    dict(item="Horse team at full gallop, suspended off the ground", src="story_purpose", tags=["horses"], min=0.04),
    dict(item="Archer at the bow release on the chariot", src="story_purpose", tags=["arjuna"], min=0.006),
    dict(item="Gandiva bow in his hand", src="required_assets", tags=["bow"], min=0.001),
    dict(item="Dusty hoof plumes", src="vfx_requirements / battlefield_dust_sim", tags=["dust"], min=0.04),
    dict(item="Lateral eye-level tracking, medium-wide", src="camera_plan", cam=dict(z_max=3.2, lens_min=28, lens_max=50)),
    dict(item="Crisp late-afternoon sun with long ground shadows; ochre, sand, leather brown, pale sky blue", src="lighting_plan / palette",
         visual=True),
    dict(item="Kinetic suspended-animation release beat", src="vfx_requirements", visual=True),
]
VISUAL = {6: "partial: crisp low sun, sand-ochre ground, pale blue sky and ridge, leather-brown dust bank behind the car; shadows read but are short and soft, not long raking ones", 7: "partial: chariot and white team at full gallop with the team lifted off the ground reads kinetic and the drawn Gandiva shows as a pale arc at the rear of the car, but Arjuna is small and half hidden by the canopy post, and the kit chariot's own driver figures also stand in the car"}


def build(k):
    import bpy
    import moves
    from bows import Bow
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.55, 0.85), horizon=(0.8, 0.82, 0.85), ground=(0.5, 0.4, 0.25), strength=1.2)
    k.sun(azimuth=250, elevation=17, color=(1.0, 0.84, 0.62), strength=5.0, angle=1.0)
    k.ground(size=600, c1=(0.55, 0.42, 0.24), c2=(0.7, 0.56, 0.34), scale=0.35, bump=0.3)
    # chariot and team running toward +X, team lifted: all four hooves off the ground
    ch = k.kit("krk_rank_chariot", (0, 0, 0), 90, 1.0)
    k.tag(ch, "chariot")
    tm = k.kit("krk_horse_team", (0, 0, 0.4), 90, 1.0)
    tm.rotation_euler.y = math.radians(-4)
    k.tag(tm, "horses")
    # Arjuna on the deck at the release, aiming forward and a little toward the lens
    h = k.hero("arjuna", (-1.4, -0.95, 1.3), face=-30, pose_name="bow_full_draw", scale=1.0)   # fires along +X (direction of travel): bow broadside to the lens
    f = bpy.context.scene.frame_current
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, "bow")
    # the arrow just loosed
    grip, d = A.hand_pos(h, "L")
    k.arrow(tuple(grip + Vector((1.2, -0.3, 0.05))), tuple(grip + Vector((2.2, -0.55, 0.1))), r=0.015)
    # hoof dust pluming back from the team and the wheels
    k.tag(A.solid_clouds((-1.0, 0.6, 0.6), (4.0, 1.0, 0.3), n=16, r=(0.7, 1.4), c1=(0.3, 0.22, 0.13), c2=(0.45, 0.34, 0.21), seed=3,
                         emit=0.08, name="dust"), "dust")
    k.tag(A.solid_clouds((-8.0, 1.5, 1.0), (4.0, 1.5, 0.6), n=12, r=(1.2, 2.2), c1=(0.33, 0.25, 0.15), c2=(0.48, 0.37, 0.24), seed=5,
                         emit=0.1, name="dust_trail"), "dust")
    k.tag(k.motes((0, -0.5, 0.4), (6, 1.5, 0.4), n=120, r=(0.01, 0.03), color=(0.7, 0.58, 0.4), strength=0.5, seed=2, name="grit"), "dust")
    # far steppe ridge and a distant enemy line
    k.mountains((0, 160, 0), 500, 18, m=k.mat("ridge", (0.45, 0.5, 0.6), rough=1.0), seed=3)
    k.soldier_line(-40, 40, 55, 24, kind="krk_kaurava_cavalry", m=k.silhouette_mat(color=(0.2, 0.17, 0.14)), seed=6)
    k.camera((1.5, -13.0, 2.3), (1.5, 0, 1.8), lens=45)
    k.post(mist=(30, 200, (0.75, 0.75, 0.75), 0.25), saturation=1.05, contrast=8, vignette=0.2)
