"""REF-0129 Lakshagriha comic freeze (the reel's layered-composite method, our staging): inside the lac palace corridor a
Pandava (Arjuna's rig; no Bhima rig) drives a fist upward as the house ignites, his fist and feet breaking the black
letterbox bars. Stark B&W noir powergrade with ink outlines; only the hand-drawn fire wisps keep their orange colour;
a horizontal anamorphic flare streaks across the bright doorway at the corridor's end."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Lakshagriha: The Burning Corridor (Noir Composite)"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero in medium corridor framing, centred", src="shot_scale / end beats", tags=["arjuna"], min=0.04),
    dict(item="Blocked-out stone corridor receding to a doorway", src="start beats 011-026 / blender_tasks", tags=["corridor"], min=0.15),
    dict(item="2D fire wisps (selective colour pop)", src="vfx_elements / middle beats 044-052", tags=["fire"], min=0.01),
    dict(item="Bright doorway with horizontal anamorphic flare", src="lighting / vfx_elements", tags=["flare"], min=0.003),
    dict(item="Letterbox bars broken by the figure", src="end beats 070-087 / mahabharata_application", tags=["bars"], min=0.08),
    dict(item="Eye-level corridor framing", src="camera_angle", cam=dict(z_max=1.8, pitch_min=-5)),
    dict(item="High-contrast B&W chiaroscuro with only the orange fire in colour", src="art_style / lighting / palette", visual=True),
    dict(item="Ink outlines with hand-drawn boil feel", src="art_style / vfx_elements", visual=True),
]
VISUAL = {6: "pass: stark B&W corridor with an ink-black hero and a white doorway, only the fire wisps and their floor glow keep orange colour after the grade", 7: "partial: heavy ink outlines and posterized grey read as a comic composite, but the fire wisps are smooth petal shapes with no boil jitter, the anamorphic streak is faint, and the fist stops just under the top bar (no frame-break)"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(129)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.02, 0.02), horizon=(0.05, 0.05, 0.05), ground=(0.0, 0.0, 0.0), strength=0.3)
    k.ground(size=200, c1=(0.12, 0.1, 0.08), c2=(0.25, 0.22, 0.18), scale=1.5, bump=0.3)
    stone = k.mat_noise("stone_m", (0.3, 0.27, 0.22), (0.5, 0.46, 0.4), scale=1.5, rough=0.8, bump=0.3)
    wall = k.mat_noise("wall_m", (0.2, 0.18, 0.15), (0.35, 0.32, 0.27), scale=0.8, rough=0.9, bump=0.2)
    objs = k.hall(length=24, width=5, h=4.5, spacing=3, m=stone, wall_m=wall, arches=True, back_wall=True, roof=True, name="corridor")
    for o in objs:
        if o.name.endswith("_end"):
            bpy.data.objects.remove(o)
            continue
        k.tag(o, "corridor")
    # end wall with a bright doorway
    ey = 25
    for i, (sx, x) in enumerate(((5, -4.0), (5, 4.0))):
        k.tag(k.box(f"endwall{i}", (sx, 0.8, 12), (x, ey, 6), wall), "corridor")
    k.tag(k.box("lintel", (3.2, 0.8, 8), (0, ey, 7.5), wall), "corridor")
    k.tag(k.plane("doorway", 3.2, 3.6, (0, ey + 0.6, 1.8), k.emission("door_m", (1.0, 1.0, 1.0), 12), rot=(90, 0, 0)), "flare")
    k.light("AREA", (0, ey - 0.5, 2.0), color=(1, 1, 1), energy=2500, size=3, target=(0, 0, 1.2))
    cam = Vector((0.25, -3.2, 1.25))
    fl = k.ribbon("anamorphic", [(-14, ey - 1, 1.9), (0, ey - 1, 1.9), (14, ey - 1, 1.9)], [0.02, 0.22, 0.02],
                  k.glow_falloff("flare_m", (0.85, 0.92, 1.0), 2.5, 0.8), up=(0, 1, 0))
    fl.visible_shadow = False
    k.tag(fl, "flare")
    k.tag(k.halo((0, ey - 1.2, 1.9), 0.8, color=(1, 1, 1), strength=1.4, face_to=tuple(cam), rays=0, name="flare_core"), "flare")
    # the hero: fist driven up through the top bar
    h = k.hero("arjuna", (0.0, -0.4, 0), face=-15, pose_name="uppercut")
    # letterbox bars: black cards just behind him so he overlaps them
    bar = k.emission("bar_m", (0.0, 0.0, 0.0), 1.0)
    k.tag(k.plane("bar_top", 12, 1.8, (0, 0.4, 3.0), bar, rot=(90, 0, 0)), "bars")   # lower edge 2.1 so the raised fist crosses it
    k.tag(k.plane("bar_bot", 1.2, 0.1, (0.25, -2.6, 0.9), bar, rot=(90, 0, 0)), "bars")   # near-camera card: a bar behind him would sit under the floor
    # hand-drawn fire wisps licking up the walls and pillars (the only colour left after the grade)
    layers = ((1.0, 0.9, 0.6, 6, 0.3), (1.0, 0.55, 0.1, 3.5, 0.65), (1.0, 0.3, 0.03, 2.2, 1.0))
    for i in range(12):
        side = -1 if i % 2 else 1
        x = side * rnd.uniform(1.6, 2.4)
        y = rnd.uniform(2.5, 16)
        hh = rnd.uniform(1.5, 3.4)
        pts = [Vector((x + 0.25 * math.sin(t * 5 + i) * t, y, hh * t)) for t in [j / 14 for j in range(15)]]
        for o in A.flame_ribbon(pts, rnd.uniform(0.35, 0.6), layers=layers, name=f"fire{i}", up=(0, 1, 0)):
            k.tag(o, "fire")
        k.light("POINT", (x * 0.8, y, 1.2), color=(1.0, 0.5, 0.15), energy=120, size=0.3)
    for s in (-1, 1):   # a curl of fire close behind him on each side
        pts = [Vector((s * (0.9 + 0.3 * math.sin(t * 6)), 1.0, 0.1 + 2.0 * t)) for t in [j / 14 for j in range(15)]]
        for o in A.flame_ribbon(pts, 0.45, layers=layers, name=f"fire_near{s}", up=(0, 1, 0)):
            k.tag(o, "fire")
    k.tag(A.embers((0, 6, 2), (2.2, 6, 1.8), n=120, color=(1.0, 0.55, 0.15), strength=15, seed=4, streak=0.08), "fire")
    # hard rim from the doorway side, dim key from camera-left
    k.light("SPOT", (1.5, 3, 3.0), color=(1, 1, 1), energy=500, size=0.2, target=(0, -0.4, 1.4), spot=30)
    k.light("SPOT", (-2, -3, 2.2), color=(1, 1, 1), energy=120, size=0.4, target=(0, -0.4, 1.4), spot=35)
    k.camera(tuple(cam), (0, 10, 1.5), lens=28)
    nt = k.post(bloom=0.3, posterize=8, ink=1.0, contrast=22, vignette=0.35)
    A.ash_grade(nt, sat=0.0, lo=0.25, hi=0.55, cool=(1.0, 1.0, 1.0))
