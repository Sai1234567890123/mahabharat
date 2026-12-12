"""REF-0361 opening beat as a Mahabharata frame (9:16): golden-hour Indraprastha from a low hero angle. Hazy stepped
shikhara and gopuram towers stand against a molten low sun; three golden vimanas hang in the amber sky; a file of
obsidian warrior silhouettes runs along the foreground ridge, one in a crimson cloak. Dusty god-rays fan from
behind the towers."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Indraprastha at golden hour: vimanas over the towers"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hazy golden temple city of stepped towers", src="start_beats / blender_tasks", tags=["city"], min=0.08, where="center"),
    dict(item="Flying vimanas in the sky", src="start_beats / middle_beats", tags=["vimana"], min=0.008, where="upper_half"),
    dict(item="Running warrior silhouettes on the foreground ridge", src="start_beats / palette", tags=["warriors"], min=0.015),
    dict(item="Crimson cloak accent on one runner", src="palette", tags=["cloak"], min=0.001),
    dict(item="Volumetric dust god-rays from behind the towers", src="lighting / vfx_elements", tags=["rays"], min=0.02),
    dict(item="Wide low-angle hero vista", src="camera_angle / shot_scale", cam=dict(z_max=3, pitch_min=0, lens_max=40)),
    dict(item="Heavy golden-hour rim backlight; burnt amber, molten gold, obsidian silhouettes", src="lighting / palette", visual=True),
    dict(item="Monumental hazy golden grandeur", src="atmosphere", visual=True),
]
VISUAL = {6: "pass: low sun straight behind the great shikhara gives a hot amber backlight, molten-gold haze and sky, obsidian-black runner silhouettes with one crimson cloak; bottom fifth is a flat dark maroon ridge face",
          7: "partial: hazy layered temple city, god-ray shafts and three vimanas read as monumental, but the vimana keels glow like pale saucer lights and the towers are simple stepped cones without carving"}


def runner(k, loc, m, face=0.0, h=1.8, phase=0.0, name="runner"):
    """low-poly running figure seen side-on (runs along local +X): split legs, pumping arms, forward lean"""
    import math
    from mathutils import Vector
    s = h / 1.8
    P = []

    def seg(a, b, r, nm):
        a, b = Vector(a) * s, Vector(b) * s
        c = k.cyl(nm, r * s, (b - a).length, (0, 0, 0), m, seg=8, r2=r * 0.8 * s)
        c.location = a
        c.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        P.append(c)
    sw = math.sin(phase)
    hip = (0.08, 0, 0.92)
    seg(hip, (0.08 + 0.35 * sw, 0, 0.48), 0.09, name + "_th1")
    seg((0.08 + 0.35 * sw, 0, 0.48), (0.08 + 0.2 * sw - 0.25, 0, 0.05), 0.07, name + "_sh1")
    seg(hip, (0.08 - 0.35 * sw, 0, 0.5), 0.09, name + "_th2")
    seg((0.08 - 0.35 * sw, 0, 0.5), (0.08 - 0.6 * sw, 0, 0.22), 0.07, name + "_sh2")
    seg(hip, (0.25, 0, 1.45), 0.17, name + "_torso")
    P.append(k.sphere(name + "_head", 0.12 * s, (0.3 * s, 0, 1.62 * s), m, seg=10))
    seg((0.24, 0, 1.4), (0.24 + 0.3 * sw, 0, 1.1), 0.05, name + "_ua1")
    seg((0.24 + 0.3 * sw, 0, 1.1), (0.24 + 0.5 * sw + 0.15, 0, 1.25), 0.04, name + "_fa1")
    seg((0.24, 0, 1.4), (0.24 - 0.3 * sw, 0, 1.1), 0.05, name + "_ua2")
    seg((0.24 - 0.3 * sw, 0, 1.1), (0.24 - 0.5 * sw + 0.15, 0, 1.25), 0.04, name + "_fa2")
    seg((0.0, 0, 0.6), (0.7, 0, 2.1), 0.02, name + "_spear")
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def vimana(k, loc, s, m_gold, m_dark, m_glow, name="vimana", tilt=0.0):
    """flying temple-ship: tapered hull, stepped shikhara on top, glowing keel"""
    import math
    P = [k.cyl(name + "_hull", 4.0 * s, 1.6 * s, (0, 0, -1.6 * s), m_dark, seg=24, r2=5.0 * s),
         k.cyl(name + "_keel", 1.2 * s, 1.0 * s, (0, 0, -2.4 * s), m_glow, seg=16, r2=3.0 * s),
         k.torus(name + "_rim", 5.0 * s, 0.25 * s, (0, 0, 0), m_gold, seg=48, minor=8),
         k.box(name + "_deck", (6.0 * s, 6.0 * s, 0.6 * s), (0, 0, 0.3 * s), m_gold),
         k.spire((0, 0, 0.6 * s), h=9 * s, r=2.2 * s, m=m_gold, name=name + "_spire")]
    for i in range(4):
        a = math.radians(45 + 90 * i)
        P.append(k.spire((math.cos(a) * 3.3 * s, math.sin(a) * 3.3 * s, 0.6 * s), h=3.2 * s, r=0.7 * s, m=m_gold,
                         name=name + f"_mini{i}"))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (math.radians(tilt), 0, 0.3)
    return o


def build(k):
    import random
    import _agent1 as A
    rnd = random.Random(361)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.3, 0.16, 0.08), horizon=(1.0, 0.55, 0.2), ground=(0.12, 0.06, 0.02), strength=1.3,
                sun_dir=(0, 1, 0.1), sun_color=(1.0, 0.75, 0.4), sun_glow=3.0, glow_size=0.012)
    k.sun(azimuth=180, elevation=7, color=(1.0, 0.62, 0.3), strength=3.5)
    k.ground(c1=(0.18, 0.09, 0.03), c2=(0.3, 0.16, 0.06), loc=(0, 0, -0.02))

    stone = k.mat_noise("city_stone", (0.35, 0.18, 0.07), (0.55, 0.3, 0.12), scale=0.4, rough=0.7)
    dark = k.mat("city_dark", (0.06, 0.03, 0.015), 0.8)
    goldm = k.mat("vim_gold", (0.85, 0.55, 0.18), 0.3, metal=1.0)
    # city: central giant shikhara, gopurams and spires receding into haze
    k.tag(k.spire((0, 260, 0), h=120, r=26, m=stone, tiers=11, name="great_shikhara"), "city")
    k.tag(A.gopuram(k, (-75, 200, 0), w=30, d=18, h=80, m=stone, m_dark=dark, name="gop_l", seed=1), "city")
    k.tag(A.gopuram(k, (80, 220, 0), w=32, d=18, h=88, m=stone, m_dark=dark, name="gop_r", seed=2), "city")
    for i in range(10):
        x = rnd.uniform(-170, 170)
        y = rnd.uniform(240, 420)
        k.tag(k.spire((x, y, 0), h=rnd.uniform(40, 90), r=rnd.uniform(9, 16), m=stone, name=f"sp{i}"), "city")
    k.tag(k.city_blocks((0, 190), (180, 50), n=160, h=(6, 22), m=stone, seed=4), "city")
    k.tag(k.box("rampart", (420, 6, 14), (0, 150, 7), stone), "city")

    gm = k.emission("keel_glow", (1.0, 0.55, 0.2), 1.3)
    vdark = k.mat("vim_dark", (0.08, 0.04, 0.02), 0.5, metal=0.4)
    for i, (loc, s) in enumerate([((-40, 160, 110), 3.0), ((55, 230, 150), 2.4), ((-10, 120, 62), 1.4)]):
        k.tag(vimana(k, loc, s, goldm, vdark, gm, name=f"vimana{i}", tilt=rnd.uniform(-6, 6)), "vimana")

    for o in A.open_rays(k, (0, 420, 30), (0, -60, 160), n=10, length=380, spread=22, width=(3, 14),
                         color=(1.0, 0.68, 0.32), strength=0.35, seed=6):
        k.tag(o, "rays")

    # foreground ridge with running warriors
    ridge = k.mat_noise("ridge", (0.03, 0.015, 0.008), (0.06, 0.03, 0.015), scale=0.6, rough=0.95)
    r = A.boulder(k, (0, 7, -7.4), (60, 10, 8.6), ridge, seed=3, name="ridge")
    k.tag(r, "ridge")
    sil = k.silhouette_mat("warrior_sil", (0.012, 0.008, 0.006))
    xs = [-5.6, -3.9, -2.3, 0.9, 2.6, 4.3]
    for i, x in enumerate(xs):
        k.tag(runner(k, (x, 7, 1.0 + rnd.uniform(-0.05, 0.05)), sil, face=0, h=rnd.uniform(1.8, 1.95),
                     phase=rnd.uniform(-1.2, 1.2), name=f"run{i}"), "warriors")
    k.tag(runner(k, (-0.9, 4.6, 0.75), sil, face=0, h=1.95, phase=1.0, name="run_lead"), "warriors")
    crimson = k.mat("cloak_red", (0.55, 0.03, 0.02), 0.7)
    k.tag(k.ribbon("cloak", [(-0.6, 4.5, 2.1), (-1.2, 4.45, 1.75), (-1.8, 4.4, 1.4)], [0.4, 0.6, 0.75], crimson,
                   up=(0, -1, 0)), "cloak")
    k.light("SPOT", (-1, 10, 6), color=(1.0, 0.5, 0.3), energy=200, size=0.5, target=(-1.0, 4.5, 1.7), spot=8)
    k.motes((0, 60, 15), (60, 40, 15), n=400, r=(0.05, 0.15), color=(1.0, 0.75, 0.4), strength=2.0, seed=7, name="dust")
    k.camera((0, -10, 0.6), (0, 60, 23.0), lens=30)
    k.post(mist=(40, 260, (1.0, 0.6, 0.28), 0.6), bloom=0.6, bloom_threshold=1.0, vignette=0.3, saturation=1.1,
           contrast=12)
