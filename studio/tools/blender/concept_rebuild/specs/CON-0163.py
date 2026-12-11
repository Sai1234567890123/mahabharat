"""CON-0163 Warrior introduction: neon-rimmed Arjuna drawing Gandiva straight at camera on pitch black.
The reel is a split-screen with a talking-head narrator in the lower half; we stage only the art half (no narrator)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Neon-Rimmed Arjuna Draws Gandiva (Warrior Introduction Card)"
TARGET_CELL = (9, 6)
CHECKLIST = [
    dict(item="Arjuna at full draw, arrow aimed toward camera, centred", src="description / camera", tags=["arjuna"], min=0.12, where="center"),
    dict(item="Gandiva bow and nocked arrow visible", src="assets (gandiva_bow_asset)", tags=["bow", "arrow"], min=0.002),
    dict(item="Golden spark trails and rising embers", src="style vfx", tags=["sparks"], min=0.004),
    dict(item="Pitch-black background", src="lighting", tags=["backdrop"], min=0.3),
    dict(item="Eye-level frontal portrait camera", src="camera", cam=dict(z_min=1.2, z_max=1.9, lens_min=45)),
    dict(item="Neon rim lights: gold, electric cyan, crimson", src="lighting / palette", visual=True),
    dict(item="Saturated painterly portrait finish", src="style", visual=True),
]
VISUAL = {5: "partial: gold key, cyan and crimson rims all present; at preview 3 cyan (1500 W) washed the torso white, lowered to 700 W after it (not re-previewed)",
          6: "partial: saturated, bloom + kuwahara give a soft painted feel; no glowing eyes, no split-screen narrator (left out on purpose)"}


def build(k):
    import bpy
    import moves
    from bows import Bow, make_arrow, place_arrow
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0.002, 0.002, 0.004), strength=0.0)
    back = k.plane("backdrop", 40, 30, (0, 8, 6), k.mat("black", (0.004, 0.004, 0.006), 0.9), rot=(90, 0, 0))
    k.tag(back, "backdrop")
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (0, 0, 0), face=-90, pose_name="stand")
    h.reset(); moves.bow_draw(h, 1.6); h.key_all(f)
    bow = Bow.gandiva(); bow.attach(h); sp = moves.bow_string_point(h); bow.draw_to(sp, f)
    k.tag(bow.obj, "bow")
    try:
        a = make_arrow("gold"); grip = bow.grip_world()
        place_arrow(a, sp, grip + (grip - sp).normalized() * 0.5, f)
        k.tag(a, "arrow")
    except Exception as e:   # arrow helper signature differs: plain kit arrow along the draw line
        print("arrow fallback", e)
        grip = bow.grip_world()
        a = k.arrow(sp, grip + (grip - sp).normalized() * 0.15, m=k.mat("shaft", (0.6, 0.45, 0.2), 0.5),
                    head_m=k.emission("tip", (1, 0.8, 0.4), 8))
        k.tag(a, "arrow")
    # neon rims: cyan back-left, crimson back-right, gold top key
    k.light("AREA", (-0.9, 1.4, 2.0), color=(0.1, 0.8, 1.0), energy=700, size=0.8, target=(0, 0, 1.4))
    k.light("AREA", (1.8, 0.9, 1.5), color=(1.0, 0.08, 0.06), energy=1300, size=0.8, target=(0, 0, 1.3))
    k.light("SPOT", (-1.6, -2.0, 3.4), color=(1.0, 0.72, 0.3), energy=380, size=0.4, target=(0, 0, 1.5), spot=35)
    k.light("AREA", (0, -3, 1.2), color=(0.9, 0.4, 0.15), energy=40, size=2, target=(0, 0, 1.4))
    # sparks: rising embers and a few streaking gold spark trails
    rnd = random.Random(11)
    S = [k.motes((0, 0.3, 1.3), (1.6, 1.0, 1.2), n=140, r=(0.003, 0.008), color=(1.0, 0.7, 0.25), strength=30, seed=2, name="embers")]
    gm = k.glow_falloff("spark_m", (1.0, 0.75, 0.3), 25, 0.8)
    for i in range(26):
        p0 = Vector((rnd.uniform(-1.4, 1.4), rnd.uniform(-0.3, 0.8), rnd.uniform(0.3, 2.4)))
        d = Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.1, 0.1), rnd.uniform(0.2, 0.6)))
        S.append(k.ribbon(f"spark{i}", [p0, p0 + d * 0.5, p0 + d], [0.0, 0.01, 0.0], gm, up=(0, 1, 0)))
    for o in S:
        o.visible_shadow = False
        k.tag(o, "sparks")
    import _agent3; _agent3.no_hero_subsurf()
    k.camera((-1.25, -2.0, 1.6), (0.05, 0, 1.38), lens=50)
    k.post(bloom=0.9, bloom_threshold=0.7, kuwahara=4, vignette=0.4, saturation=1.25, contrast=10)
