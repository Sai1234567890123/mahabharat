"""CON-0097 Forest arrow flight (Vanavas). Eye-level tracking beat: Arjuna's arrow streaks in clean profile across the
frame between ancient trunks, Arjuna small behind at the release, sun-dappled canopy throwing crisp god rays and dust motes."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Forest Arrow-Follow Through the Trunks"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arrow in flight with a horizontal speed streak (tracked)", src="description / vfx", tags=["arrow"], min=0.003),
    dict(item="Archer at the release, drawn bow (medium-distant)", src="description", tags=["arjuna"], min=0.004),
    dict(item="Ancient forest: tree trunks and canopy", src="required_assets / camera_plan", tags=["forest"], min=0.25),
    dict(item="Crisp volumetric god rays through the canopy", src="lighting_plan", tags=["rays"], min=0.02),
    dict(item="Dust motes glinting in the sunbeams", src="vfx_requirements", tags=["motes"], min=0.0005),
    dict(item="Eye-level tracking camera", src="camera_plan", cam=dict(z_min=1.1, z_max=2.2, pitch_max=12, pitch_min=-12)),
    dict(item="Lush emerald green, warm sunlit gold, earthy bark brown; sun-dappled", src="lighting_plan / palette", visual=True),
    dict(item="Sacred, serene yet immensely powerful", src="vfx_requirements", visual=True),
]
VISUAL = {6: "partial: warm god rays, emerald canopy and brown trunks read, but the lower half falls to a near-black forest floor and the rays are heavy cones", 7: "partial: arrow in clean profile with its streak reads and the scale of the trunks is right, but the archer at the release is hard to make out in the dark floor band (passes its share only after the checker fix)"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(21)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.3, 0.5, 0.35), horizon=(0.75, 0.8, 0.55), ground=(0.1, 0.15, 0.06), strength=0.8)
    k.sun(azimuth=125, elevation=50, color=(1.0, 0.85, 0.55), strength=4.0, angle=1.5)
    floor = k.mat_noise("forest_floor", (0.08, 0.14, 0.04), (0.2, 0.22, 0.08), scale=1.0, rough=0.95, bump=0.4)
    k.tag(k.plane("ground", 300, 300, (0, 60, 0), floor), "forest")
    bark = k.mat_noise("bark", (0.16, 0.1, 0.06), (0.26, 0.17, 0.1), scale=4, rough=0.9, bump=0.7)
    leaf = k.mat_noise("canopy", (0.06, 0.24, 0.07), (0.16, 0.38, 0.1), scale=0.8, rough=0.85, bump=0.3)
    T = []
    for i in range(34):
        x = rnd.uniform(-22, 22); y = rnd.uniform(2.5, 40)
        if (abs(y - 6) < 1.4 and abs(x) < 10) or (-7.5 < x < 1.5 and 2.5 < y < 15):   # keep the arrow lane and archer clear
            continue
        r = rnd.uniform(0.35, 0.9)
        T.append(k.cyl(f"trunk{i}", r, 22, (x, y, 0), bark, seg=14, r2=r * 0.7, rot=(rnd.uniform(-3, 3), rnd.uniform(-3, 3), 0)))
    for x in (-3.4, 4.6):   # two big foreground trunks framing the shot
        T.append(k.cyl(f"fgtrunk{x}", 1.1, 22, (x, 0.6, 0), bark, seg=18, r2=0.85))
    k.tag(k.join(T, "trunks"), "forest")
    C = [k.sphere(f"crown{i}", rnd.uniform(5, 9), (rnd.uniform(-26, 26), rnd.uniform(0, 44), rnd.uniform(14, 19)), leaf, seg=12,
                  scale=(1.2, 1.2, 0.5)) for i in range(30)]
    cr = k.join(C, "canopy"); k.displace(cr, 1.2, 2.0, 3)
    k.tag(cr, "forest")
    # ferns on the floor
    fm = k.mat("fern_m", (0.08, 0.3, 0.06), rough=0.8)
    F = [k.fern_card((rnd.uniform(-10, 10), rnd.uniform(1, 18), 0), size=rnd.uniform(0.8, 1.6), m=fm, rot=(0, 0, rnd.uniform(0, 360)),
                     seed=i, name=f"fern{i}") for i in range(26)]
    for f in F:
        k.tag(f, "forest")
    # Arjuna at the release, small behind-left, in profile
    h = k.hero("arjuna", (-3.0, 10.0, 0), face=90, pose_name="bow_full_draw", scale=1.0)
    # the arrow mid-flight in profile across the lane, with a horizontal speed streak
    shaft = k.mat("arrow_shaft", (0.45, 0.32, 0.18), rough=0.5)
    head = k.mat("arrow_head", (0.8, 0.75, 0.6), rough=0.2, metal=1.0)
    ap0, ap1 = Vector((-0.6, 6.0, 1.75)), Vector((0.5, 6.0, 1.72))
    A_ = [k.arrow(tuple(ap0), tuple(ap1), r=0.012, m=shaft, head_m=head)]
    st = k.glow_falloff("streak_m", (1.0, 0.95, 0.8), 3.0, 1.2)
    for i, dz in enumerate((0.0, 0.05, -0.05)):
        s = k.ribbon(f"streak{i}", [ap0 + Vector((-5.5 + i, 0, dz)), ap0 + Vector((0, 0, dz * 0.3))], [0.0, 0.07 - 0.015 * i], st,
                     up=(0, 1, 0))
        s.visible_shadow = False
        A_.append(s)
    k.tag(k.join(A_, "arrow"), "arrow")
    # god rays through the canopy and motes inside them
    for o in k.light_rays((6, 16, 20), (-2, 4, 0), n=7, length=24, spread=8, width=(0.12, 0.45), color=(1.0, 0.85, 0.5), strength=0.3,
                          seed=5, name="rays"):
        k.tag(o, "rays")
    k.tag(k.motes((0, 6, 2.5), (5, 4, 2.0), n=300, r=(0.006, 0.014), color=(1.0, 0.9, 0.6), strength=8, seed=3, name="motes"), "motes")
    k.camera((0.0, 2.2, 1.65), (-0.6, 9, 1.8), lens=30, dof_target=tuple(ap1), fstop=5.6)
    k.post(mist=(10, 50, (0.6, 0.7, 0.45), 0.45), bloom=0.5, saturation=1.15, contrast=8, vignette=0.3)
