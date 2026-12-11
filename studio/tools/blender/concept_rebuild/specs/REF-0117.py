"""REF-0117 reel rebuild (framing/light/palette only): handheld aerial bank alongside Garuda's sweeping wing over the
brown ridges, winding river and green villages of the Kuru plain, toward the spired citadel of Hastinapur in crisp
high-altitude daylight with soft blue haze. The reel's clay-viewport and desk-BTS strips are not rebuilt."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Garuda's Wing over Hastinapur"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Banking bird wing (Garuda) in the near frame", src="middle_beats / shot_scale", tags=["wing"], min=0.04),
    dict(item="Towering multi-spired citadel (Hastinapur)", src="end_beats / mahabharata_application", tags=["citadel"], min=0.008),
    dict(item="Green villages and fields with a winding river", src="middle_beats / palette", tags=["valley"], min=0.15),
    dict(item="Earthy brown ridges and canyons", src="middle_beats / palette", tags=["ridges"], min=0.04),
    dict(item="Elevated aerial angle with banking roll", src="camera_angle / camera_movement", cam=dict(z_min=40, pitch_max=-10)),
    dict(item="Crisp sunlit daylight, warm ridge highlights, pale hazy sky blue", src="lighting / palette", visual=True),
    dict(item="Expansive epic aerial with distance haze layers", src="atmosphere / vfx_elements", visual=True),
]
VISUAL = {5: "partial: crisp daylight, green patchwork valley, blue river, limestone citadel and pale hazy sky match; ridges read as grey-blue low-poly cones more than earthy brown canyons", 6: "partial: wide aerial with distance haze and a banking roll past Garuda's feathered wing; the reel's clay-viewport and desk-BTS strips are deliberately not rebuilt, and the wing is a fan of flat feather cards"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(7)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.45, 0.8), horizon=(0.75, 0.82, 0.9), ground=(0.3, 0.3, 0.25), strength=1.0,
                sun_dir=(0.6, 0.3, 0.45), sun_color=(1.0, 0.9, 0.7), sun_glow=0.3)
    k.sun(azimuth=120, elevation=40, color=(1.0, 0.92, 0.78), strength=4.0)
    k.ground(size=3000, c1=(0.25, 0.35, 0.12), c2=(0.38, 0.42, 0.18), scale=0.02, bump=0.2)
    for o in A.patch_fields((0, 150), (420, 330), cell=(25, 55), seed=3, avoid_r=0):
        k.tag(o, "valley")
    # winding river
    rpts = [(math.sin(t * 0.9) * 60 + t * 8, -150 + t * 40, 0.4) for t in range(14)]
    k.tag(k.ribbon("river", rpts, [14] * len(rpts), k.mat("river_m", (0.25, 0.42, 0.5), 0.08, spec=0.8)), "valley")
    # village clusters
    vm = k.mat_noise("village_m", (0.6, 0.48, 0.34), (0.78, 0.66, 0.5), scale=0.5)
    for i, c in enumerate(((-90, -20), (110, 40), (-40, 160), (160, -60))):
        k.tag(k.city_blocks(c, (20, 20), n=40, h=(3, 6), m=vm, seed=i, name=f"village{i}"), "valley")
    # brown ridges / canyons both sides and the far range
    rm = k.mat_noise("ridge_m", (0.3, 0.17, 0.08), (0.5, 0.33, 0.18), scale=0.05, bump=0.6)
    k.tag(k.mountains((-260, 120), 260, 90, depth=80, m=rm, seed=2, name="ridgeL"), "ridges")
    k.tag(k.mountains((270, 160), 260, 110, depth=80, m=rm, seed=5, name="ridgeR"), "ridges")
    k.tag(k.mountains((0, 520), 900, 160, depth=60, m=k.mat("far_m", (0.42, 0.42, 0.45), 0.9), seed=8, name="far"), "ridges")
    # Hastinapur citadel on a rise: ring wall, palace mass and tall shikhara spires
    sm = k.mat_noise("stone_m", (0.82, 0.76, 0.62), (0.95, 0.9, 0.78), scale=0.3, bump=0.2)
    hill = k.sphere("citadel_hill", 60, (20, 250, -30), rm, seg=32, scale=(1.3, 1.0, 0.75))
    C = [A.ring_wall((20, 250), R=48, h=10, thick=4, m=sm, towers=14, name="hwall")]
    for o in C:
        o.location.z = 14
    C.append(k.box("palace", (40, 30, 18), (20, 250, 22), sm))
    for i, (x, y, hh) in enumerate(((20, 250, 75), (5, 240, 52), (35, 240, 52), (8, 262, 45), (32, 262, 45), (20, 228, 40))):
        C.append(k.spire((x, y, 30), h=hh, r=hh * 0.16, m=sm, tiers=9, name=f"spire{i}"))
    for o in C:
        k.tag(o, "citadel")
    # Garuda's wing: fanned golden-brown flight feathers sweeping into the lower-left of frame
    cam = Vector((-30, -170, 120))
    look = Vector((10, 200, 10))
    fwd = (look - cam).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(fwd).normalized()
    fm = [k.mat_noise(f"feather_m{j}", c, tuple(min(1, x * 1.3) for x in c), scale=8, rough=0.6, bump=0.3)
          for j, c in enumerate(((0.45, 0.25, 0.08), (0.62, 0.4, 0.12), (0.3, 0.15, 0.06)))]
    e0 = cam + fwd * 22 - right * 13 + up * 2.0          # wing root, off frame left
    e1 = cam + fwd * 25 - right * 1.5 - up * 2.5         # wrist / tip toward frame centre
    back = (-up * 0.85 - fwd * 0.2 + right * 0.35).normalized()
    W = [k.ribbon("wing_coverts", [e0.lerp(e1, t) + back * 1.2 for t in (0, 0.35, 0.7, 1.0)], [3.2, 3.0, 2.4, 1.2], fm[1], up=tuple(fwd))]
    for i in range(22):
        t = i / 21
        p0 = e0.lerp(e1, t) + back * 0.8
        d = (back + right * 0.25 * t).normalized()
        L = 4.5 + 4.0 * t + rnd.uniform(-0.4, 0.4)
        pts = [p0 + d * L * u - fwd * (0.4 * math.sin(math.pi * u)) for u in (0, 0.3, 0.6, 0.85, 1.0)]
        W.append(k.ribbon(f"feather{i}", pts, [0.9, 1.0, 0.9, 0.6, 0.04], fm[i % 3], up=tuple(fwd)))
    wing = k.join(W, "garuda_wing")
    k.tag(wing, "wing")
    k.camera(tuple(cam), tuple(look), lens=26, roll=-12)
    k.post(mist=(120, 900, (0.7, 0.8, 0.92), 0.5), bloom=0.3, saturation=1.15, contrast=10)
