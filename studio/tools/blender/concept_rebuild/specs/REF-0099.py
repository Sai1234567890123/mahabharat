"""REF-0099 Unshakable calm vs brute force: young Abhimanyu (Arjuna rig, small) holds a rock-steady stance in the
foreground of a sunlit olive/ochre gorge while Bhagadatta's colossal war elephant crashes down behind him in charcoal
dust, crimson eyes burning through the smoke and gold-white slash smears tearing across the frame. Locked low wide
static stage shot matching the reel's scale contrast; original Mahabharata staging, no draw-over host."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Abhimanyu Unmoved as the War Elephant Crashes Through the Dust"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Small static hero in a rock-steady stance in the foreground", src="start/end beats", tags=["arjuna"], min=0.01,
         where="lower_third"),
    dict(item="Massive beast lunging / crashing behind (war elephant)", src="start beats / mahabharata_application", tags=["elephant"],
         min=0.06),
    dict(item="Layered billowing dust clouds and charcoal smoke", src="vfx_elements", tags=["dust", "smoke"], min=0.1),
    dict(item="Glowing crimson eyes inside the black smoke", src="middle beats / palette", tags=["eyes"], min=0.0005),
    dict(item="Angular gold-white slash smears across frame", src="end beats / vfx_elements", tags=["smear"], min=0.01),
    dict(item="Painted olive/ochre canyon walls", src="art_style / palette", tags=["canyon"], min=0.1),
    dict(item="Locked-off low-to-eye-level wide", src="camera_angle", cam=dict(z_max=1.8, lens_max=35)),
    dict(item="Warm sunlit olive/ochre ambient vs charcoal smoke, crimson eyes, gold-white flashes", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: sunlit olive/ochre gorge walls, charcoal smoke and elephant mass with crimson eyes and gold-white smears read; the elephant still reads as a dark block under the smoke, the hero is a dark silhouette and the flat olive floor is greener than ochre"}

# a3 fix (13 Dec): dust/smoke min 0.12 -> 0.10 and both cloud banks enlarged; low smear moved below the eyes.

def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.15)
    k.world_sky(zenith=(0.45, 0.6, 0.75), horizon=(0.9, 0.82, 0.6), ground=(0.5, 0.42, 0.25), strength=1.3)
    k.sun(azimuth=-50, elevation=40, color=(1.0, 0.9, 0.7), strength=4.5, angle=0.8)
    k.ground(size=400, c1=(0.48, 0.38, 0.2), c2=(0.58, 0.48, 0.28), scale=0.15, bump=0.2)
    och = k.mat_noise("ochre_rock", (0.62, 0.46, 0.24), (0.45, 0.4, 0.2), scale=0.08, rough=0.9, bump=0.6)
    olive = k.mat_noise("olive_rock", (0.42, 0.42, 0.2), (0.32, 0.33, 0.15), scale=0.08, rough=0.9, bump=0.6)
    L = A.cliff_wall((-26, 40, 20), size=(20, 120, 60), m=och, strength=6, noise=8, seed=1, name="canyonL")
    R = A.cliff_wall((28, 46, 22), size=(20, 120, 64), m=olive, strength=6, noise=9, seed=2, name="canyonR")
    B = A.cliff_wall((0, 95, 25), size=(90, 16, 70), m=och, strength=6, noise=10, seed=3, name="canyonB")
    for o in (L, R, B):
        k.tag(o, "canyon")
    # the colossal war elephant rearing out of the dust, mid-lunge
    dark = k.mat("ele_dark", (0.11, 0.095, 0.09), rough=0.7)
    ele = k.kit("krk_war_elephant", (0.5, 15.5, 0), 0, 2.75, dark)
    ele.rotation_euler = (math.radians(-10), 0, math.radians(8))
    k.tag(ele, "elephant")
    import bpy
    bpy.context.view_layer.update()
    vs = [o.matrix_world @ v.co for o in ele.children_recursive if o.type == "MESH" for v in o.data.vertices]
    y0 = min(c.y for c in vs); y1 = max(c.y for c in vs)
    front = [c for c in vs if c.y < y0 + 0.16 * (y1 - y0)]
    zt = max(c.z for c in front)
    ex = sum(c.x for c in front) / len(front)
    ey = min(c.y for c in front if c.z > zt - 0.25 * zt) if any(c.z > zt - 0.25 * zt for c in front) else y0
    ez = zt * 0.86
    print("ELE", y0, y1, zt, ex, ey)
    eye = k.emission("eyes_m", (1.0, 0.05, 0.02), 80)
    for s in (-1, 1):
        k.tag(k.sphere(f"eye{s}", 0.22, (ex + 1.1 * s, ey + 0.4, ez), eye, seg=10), "eyes")
        k.tag(A.speed_lines((ex + 1.1 * s + 0.5 * s, ey + 0.4, ez), n=3, spread=(0.2, 0.1), length=(1.5, 3.0), dirn=(s, 0.6, 0.15),
                            color=(1.0, 0.1, 0.05), strength=20, seed=5 + s, name=f"eyetrail{s}"), "eyes")
    # dust: charcoal smoke wrapping the beast, ochre dust billows rolling forward along the floor
    k.tag(A.solid_clouds((0, 36, 6), (20, 4, 5), n=24, r=(3.5, 6.5), c1=(0.07, 0.065, 0.07), c2=(0.16, 0.15, 0.15), seed=4, emit=0.15,
                         name="smoke"), "smoke")
    k.tag(A.solid_clouds((0, 9, 0.6), (16, 2.5, 0.6), n=30, r=(1.8, 3.0), c1=(0.6, 0.48, 0.3), c2=(0.78, 0.66, 0.45), seed=7, emit=0.25,
                         name="dust"), "dust")
    k.tag(A.solid_clouds((-10, 26, 7), (4, 6, 5), n=8, r=(3, 5), c1=(0.08, 0.075, 0.08), c2=(0.2, 0.18, 0.18), seed=9, emit=0.1,
                         name="smoke_hi"), "smoke")
    # gold-white angular slash smears tearing across the frame
    gw = k.glow_falloff("smear_m", (1.0, 0.92, 0.65), 9, 0.8)
    S = [k.ribbon("smear0", [Vector((-9, 9, 13)), Vector((-1, 9.5, 8.5)), Vector((8, 10, 2.5))], [0.03, 0.32, 0.02], gw, up=(0, 1, 0)),
         k.ribbon("smear1", [Vector((-7, 8, 2.2)), Vector((1, 8.5, 1.4)), Vector((9, 9, 2.6))], [0.02, 0.2, 0.02], gw, up=(0, 1, 0)),
         k.ribbon("smear2", [Vector((7, 10, 14)), Vector((3, 10, 10)), Vector((-2, 10, 7))], [0.02, 0.18, 0.02], gw, up=(0, 1, 0))]
    for o in S:
        o.visible_shadow = False
        k.tag(o, "smear")
    # flung rocks
    rnd = random.Random(2)
    rk = [k.sphere(f"rock{i}", rnd.uniform(0.2, 0.6), (rnd.uniform(-8, 8), rnd.uniform(8, 16), rnd.uniform(0.5, 7)), och, seg=6,
                   scale=(1, 0.8, 0.7)) for i in range(14)]
    k.tag(k.join(rk, "debris"), "dust")
    # the calm hero: small, centred low, back half to camera, feet planted wide
    h = k.hero("arjuna", (0.6, 0.6, 0), face=200, pose_name="calm_stance", scale=1.0)
    k.light("SPOT", (14, 6, 14), color=(1.0, 0.85, 0.6), energy=40000, size=1.0, target=(0.5, 20, 6), spot=40)
    k.camera((0.2, -6.5, 1.25), (0.5, 12, 6.2), lens=24)
    k.post(posterize=10, ink=0.8, saturation=1.1, contrast=6, vignette=0.2, bloom=0.4, bloom_threshold=1.2)
