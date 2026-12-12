"""REF-0420 Exile pilgrimage, the great falls: a lone Arjuna stands on a dark boulder, arms open, before a towering
white waterfall plunging down a mossy brown canyon wall, mist boiling at its foot, green jungle clinging to the cliffs
(middle beats: lone figure facing the huge waterfall). The reel is landscape (4:3 sheet); TARGET_CELL (2, 2) is a 9:16
strip that also holds a jungle frame and a volcanic-sand frame, so its score is rough."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna before the Great Waterfall (Vanavasa Pilgrimage)"
TARGET_CELL = (2, 2)
CHECKLIST = [
    dict(item="Lone figure facing the waterfall", src="middle_beats", tags=["arjuna"], min=0.004),
    dict(item="Towering white waterfall", src="middle_beats", tags=["waterfall"], min=0.04),
    dict(item="Brown canyon cliff walls with moss", src="palette", tags=["cliffs"], min=0.3),
    dict(item="Waterfall mist plume", src="vfx_elements", tags=["mist"], min=0.03),
    dict(item="Emerald jungle on the cliffs", src="palette", tags=["jungle"], min=0.03),
    dict(item="Low-angle upward framing", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Diffuse misty daylight, deep emerald / volcanic brown / cyan-white water", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.6)
    cam = Vector((0, -9, 0.8))
    k.world_sky(zenith=(0.5, 0.6, 0.65), horizon=(0.75, 0.8, 0.8), strength=1.2)
    rock = k.mat_noise("canyon_rock", (0.15, 0.11, 0.07), (0.35, 0.26, 0.16), scale=2, rough=0.8, bump=0.7)
    C = []
    for side in (-1, 1):
        c = k.box(f"cliff{side}", (8, 30, 50), (side * 10.5, 18, 20), rock)
        sub = c.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 4; sub.subdivision_type = "SIMPLE"
        k.displace(c, strength=2.0, size=3.0, seed=side + 5)
        c.modifiers.move(1, 0)
        C.append(c)
    back = k.box("cliff_back", (20, 6, 50), (0, 28, 20), rock)
    sub = back.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 4; sub.subdivision_type = "SIMPLE"
    k.displace(back, strength=1.5, size=3.0, seed=9)
    back.modifiers.move(1, 0)
    C.append(back)
    C.append(k.ground(c1=(0.05, 0.05, 0.04), c2=(0.12, 0.1, 0.07), scale=0.5))
    _s5.tag_all(k, C, "cliffs")
    wm = k.mat_noise("falls", (0.7, 0.78, 0.8), (0.95, 0.97, 1.0), scale=12, rough=0.3, bump=0.2)
    k.tag(k.box("waterfall", (4.0, 0.6, 46), (0, 24.6, 21), wm), "waterfall")
    mist = [k.sphere(f"mist{i}", 1.0, (0, 22 - i * 3, 1.5 + i * 0.5), k.glow_falloff(f"mist_m{i}", (0.85, 0.9, 0.9), 1.0, 1.0), seg=20,
                     scale=(6 + i, 3, 3)) for i in range(3)]
    for o in mist:
        o.visible_shadow = False
    _s5.tag_all(k, mist, "mist")
    leaf = k.mat_noise("moss_leaf", (0.03, 0.12, 0.03), (0.1, 0.3, 0.06), scale=5)
    rnd = random.Random(4)
    J = [k.sphere(f"bush{i}", rnd.uniform(1.0, 2.5), (rnd.choice((-1, 1)) * rnd.uniform(6.0, 7.5), rnd.uniform(6, 26), rnd.uniform(0, 30)), leaf,
                  seg=10, smooth=False) for i in range(70)]
    _s5.tag_all(k, J, "jungle")
    k.box("boulder", (2.0, 1.6, 1.2), (0, 4.5, 0.6), rock)
    h = k.hero("arjuna", (0, 4.5, 1.2), face=180, pose_name="levitate", scale=1.1)
    k.tag(h.rig, "arjuna")
    k.sun(170, 70, color=(1.0, 0.97, 0.9), strength=4.0)
    k.light("AREA", (0, -4, 8), color=(0.9, 0.95, 1.0), energy=1500, size=10, target=(0, 10, 5))
    k.camera(tuple(cam), (0, 20, 14), lens=24)
    k.post(mist=(8, 60, (0.7, 0.75, 0.75), 0.3), bloom=0.3, vignette=0.3, saturation=1.05, contrast=12)
