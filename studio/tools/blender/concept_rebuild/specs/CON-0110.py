"""CON-0110 EP01 Arjuna vs Karna: low-angle cosmic chariot bow draw. Arjuna at full draw on his golden chariot, the
arrow tip blazing like a meteor, the wheels haloed as solar (gold) and lunar (silver) discs with fiery under-glow,
volcanic embers and radial speed lines against an obsidian cosmos of slate storm clouds and stars. Cel-shaded ink."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Cosmic Chariot: Gandiva Draw with Solar Wheels"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Ornate golden chariot at heroic scale", src="required_assets / story_purpose", tags=["chariot"], min=0.10),
    dict(item="Arjuna at full bow draw on the deck", src="animation_requirements", tags=["arjuna"], min=0.02),
    dict(item="Glowing fire arrow tip / meteor projectile", src="lighting_plan / vfx_elements", tags=["arrow_fire"], min=0.004),
    dict(item="Solar / lunar glowing chariot wheels with fiery under-glow", src="story_purpose / vfx_elements", tags=["wheel_glow"], min=0.02),
    dict(item="Volcanic embers and radial speed lines", src="vfx_requirements / vfx_elements", tags=["embers"], min=0.003),
    dict(item="Dark cosmos and slate storm clouds", src="lighting_plan / palette", tags=["cosmos"], min=0.25),
    dict(item="Low heroic angle", src="camera_plan", cam=dict(z_max=1.5, pitch_min=5)),
    dict(item="Obsidian black, molten gold rim, fiery orange, ember red; graphic cel look", src="lighting_plan palette / art_style", visual=True),
]
VISUAL = {7: "partial: obsidian cosmos, molten-gold chariot, gold/silver wheel rings, fiery ember streaks and a blazing arrow tip read as cosmic cel war; fix: camera swung to the side (still low, z 1.45) and Arjuna moved to the near rear of the deck, so he now reads at full draw under the canopy, but the frame is busy and he stays small against the chariot; red cloud mass reads more ember than slate"}


def build(k):
    import bpy
    import moves
    from bows import Bow
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.005, 0.012), horizon=(0.06, 0.03, 0.03), ground=(0.01, 0.008, 0.008), strength=1.0, stars=1.0)
    k.ground(size=300, c1=(0.03, 0.02, 0.015), c2=(0.08, 0.04, 0.025), scale=0.5, bump=0.5)
    # slate storm clouds ringing the cosmos
    cm = k.mat_noise("cloud_m", (0.04, 0.045, 0.06), (0.14, 0.15, 0.18), scale=1.5, rough=1.0)
    k.tag(A.cloud_bank((0, 70, 30), (60, 10, 16), n=22, r=(8, 16), m=cm, seed=2, name="storm", disp=3), "cosmos")
    k.tag(k.plane("cosmos_back", 400, 200, (0, 120, 60), k.emission("cosmos_m", (0.012, 0.01, 0.02), 1.0), rot=(90, 0, 0)), "cosmos")
    # chariot rolling toward +X, horses ahead
    ch = k.kit("krk_arjuna_chariot", (0, 0, 0), 90, 1.0)
    k.tag(ch, "chariot")
    team = k.kit("krk_horse_team", (0, 0, 0), 90, 1.0)
    k.tag(team, "chariot")
    # Arjuna at full draw on the deck, arrow pointing ahead (+X)
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (-0.75, -0.55, 1.07), face=0, pose_name="bow_full_draw", scale=1.2)
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, "arjuna")
    bpy.context.view_layer.update()
    grip = bow.grip_world(); sp = moves.bow_string_point(h)
    d = (grip - sp).normalized()
    tip = grip + d * 0.35
    k.tag(k.arrow(tuple(sp), tuple(tip), r=0.008, m=k.mat("shaft", (0.4, 0.28, 0.14)), head_m=k.emission("tip_m", (1, 0.7, 0.2), 30)), "arrow_fire")
    cam = (1.2, -7.0, 1.45)
    k.tag(k.halo(tuple(tip), 0.28, color=(1.0, 0.55, 0.1), strength=14, face_to=cam, rays=10, name="tip_flare"), "arrow_fire")
    for i in range(4):
        pts = [tip + Vector((-0.12 * t, 0, 0.02 * math.sin(t + i))) for t in range(7)]
        for o in A.flame_ribbon(pts, 0.12, name=f"meteor{i}", up=(0, 1, 0)):
            k.tag(o, "arrow_fire")
    k.light("POINT", tuple(tip), color=(1.0, 0.55, 0.15), energy=200, size=0.1)
    # solar / lunar wheel halos (wheels sit near the chariot's axle on both sides)
    for side, col in ((-1, (1.0, 0.7, 0.2)), (1, (0.75, 0.85, 1.0))):
        c = (1.0, side * 1.28, 0.9)
        if side > 0:
            k.tag(k.torus(f"wheel_ring{side}", 0.9, 0.05, c, k.emission(f"wr_m{side}", col, 15), rot=(90, 0, 0), seg=96, minor=8), "wheel_glow")
        k.tag(k.torus(f"wheel_glow{side}", 0.9, 0.08, c, k.glow_falloff(f"wd_m{side}", col, 2.5, 1.6), rot=(90, 0, 0), seg=96, minor=6), "wheel_glow")
    k.light("AREA", (1.0, -2.5, 0.2), color=(1.0, 0.45, 0.1), energy=600, size=2, target=(-1.4, 0, 1.5))
    # molten gold rim from behind, cool fill
    k.light("AREA", (-2, 5, 5), color=(1.0, 0.7, 0.3), energy=5000, size=3, target=(0.7, 0, 2.3))
    k.light("AREA", (5, -6, 3), color=(0.4, 0.45, 0.6), energy=600, size=4, target=(0, 0, 2))
    # embers and radial speed lines
    k.tag(A.embers((-1, 0, 2.5), (6, 4, 3), n=420, color=(1.0, 0.4, 0.08), strength=25, seed=5, streak=0.5, dirn=(-1, 0, 0.3)), "embers")
    k.tag(A.speed_lines((-8, 0, 3), n=40, spread=(5, 4), length=(3, 7), dirn=(-1, 0, 0.05), color=(1.0, 0.8, 0.5), strength=3, seed=1), "embers")
    k.light("AREA", (0, 40, 2), color=(1.0, 0.35, 0.08), energy=4e4, size=30, target=(0, 70, 30))
    k.camera(cam, (-0.2, 0, 2.3), lens=30)
    k.post(bloom=0.7, posterize=10, ink=0.9, saturation=1.2, contrast=12, vignette=0.35)
