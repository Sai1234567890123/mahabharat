"""CON-0344 Hastinapura Sabha royal corridor arrival and guard-lined reunion (Arcane painterly 3D style): soaring
cool slate-and-marble pillared hall, royal sapphire-blue carpet with antique gold border, symmetrical lines of
obsidian-and-gold royal guards, cool daylight shafts pouring through towering parted doors, and an intimate reunion
at center."""
import math

TITLE = "Hastinapura Sabha arrival: royal sapphire carpet, solemn guards & reunion"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Grand cool slate-and-marble pillared Hastinapura Sabha hall", src="description / palette", tags=["palace_hall"], min=0.30),
    dict(item="Royal sapphire-blue central carpet with antique gold border", src="description / palette", tags=["carpet"], min=0.08, where="bottom"),
    dict(item="Symmetrical formations of obsidian-and-gold royal guards", src="description / story", tags=["guards"], min=0.05),
    dict(item="Two brothers/leads embracing in reunion on the carpet", src="description / animation", tags=["reunion"], min=0.025, where="center"),
    dict(item="Towering parted palace doors pouring cool daylight shafts", src="lighting / vfx", tags=["doorlight"], min=0.04, where="top"),
    dict(item="Eye-level grand architectural corridor framing", src="camera", cam=dict(z_min=1.2, z_max=2.5, pitch_min=-4, pitch_max=10)),
    dict(item="Cool overcast daylight shafts and marble monumentality with warm antique-gold armor rims", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k)

    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.28, 0.36, 0.50), horizon=(0.72, 0.78, 0.86), ground=(0.14, 0.16, 0.18), strength=0.95)
    k.sun(azimuth=175, elevation=24, color=(0.82, 0.90, 1.0), strength=3.2)

    marble = k.mat_noise("sabha_marble", (0.68, 0.72, 0.76), (0.86, 0.88, 0.92), scale=1.4, rough=0.32, bump=0.15)
    slate = k.mat_noise("sabha_slate", (0.16, 0.19, 0.24), (0.28, 0.32, 0.38), scale=1.8, rough=0.65, bump=0.3)
    sapphire = k.mat_noise("royal_sapphire", (0.04, 0.08, 0.24), (0.08, 0.16, 0.42), scale=6.0, rough=0.85, bump=0.2)
    gold_trim = k.mat("antique_gold", (0.78, 0.58, 0.20), rough=0.30, metal=0.9)
    obs_armor = k.mat("obs_guard", (0.04, 0.04, 0.05), rough=0.32, metal=0.8)

    # Grand pillared Sabha hall + stark white marble floor
    for o in k.hall(length=45, width=16, h=10.5, spacing=5, m=slate, wall_m=marble, arches=True, back_wall=False, roof=True):
        k.tag(o, "palace_hall")
    floor = k.plane("marble_floor", 36.0, 60.0, (0.0, 18.0, 0.0), marble)
    k.tag(floor, "palace_hall")

    # Royal sapphire-blue central carpet with antique gold edge strips
    carpet = k.box("sapphire_carpet", (3.6, 44.0, 0.04), (0.0, 17.0, 0.02), sapphire)
    k.tag(carpet, "carpet")
    for sx in (-1, 1):
        trim = k.box(f"carpet_trim{sx}", (0.14, 44.0, 0.045), (sx * 1.75, 17.0, 0.022), gold_trim)
        k.tag(trim, "carpet")

    # Towering parted obsidian-and-gold doors at y = 39 revealing bright cool daylight + light shafts
    for sx in (-1, 1):
        door = k.box(f"parted_door{sx}", (3.4, 0.45, 10.5), (sx * 4.4, 39.0, 5.25), obs_armor, rot=(0, 0, sx * 35))
        d_band = k.box(f"door_gold{sx}", (3.2, 0.5, 0.35), (sx * 4.4, 39.0, 4.5), gold_trim, rot=(0, 0, sx * 35))
        k.tag(door, "palace_hall")
        k.tag(d_band, "palace_hall")
    daylight_card = k.plane("door_daylight", 9.0, 11.5, (0.0, 42.5, 5.8),
                            A.gradient_emit("overcast_open", (0.78, 0.86, 0.94), (0.55, 0.68, 0.85), 3.0, axis="Y", lo=-5.5, hi=5.5),
                            rot=(90, 0, 0))
    k.tag(daylight_card, "doorlight")
    for r in k.light_rays((0.0, 40.0, 9.0), (0.0, 10.0, 0.5), n=10, length=34, spread=12, width=(0.8, 2.6),
                          color=(0.82, 0.90, 1.0), strength=2.2, seed=4):
        k.tag(r, "doorlight")

    # Symmetrical rows of obsidian-and-gold royal guards along Y from y=2 to y=25
    for sx, face in ((-1, 90), (1, -90)):
        src = k.kit("krk_kaurava_soldier", (sx * 3.6, 2.0, 0.0), face, scale=1.02, m=obs_armor)
        k.tag(src, "guards")
        for yi in range(1, 7):
            inst = k.instance(src, (sx * 3.6, 2.0 + yi * 3.8, 0.0), face, scale=1.02)
            k.tag(inst, "guards")

    # Emotional reunion on the royal sapphire carpet
    ar = k.hero("arjuna", (0.38, 5.4, 0.04), 30, "embrace", tag_name="reunion")
    A.slim(ar, 1)
    youth = k.kit("krk_pandava_archer", (-0.42, 4.4, 0.04), -150, scale=0.80)
    k.tag(youth, "reunion")

    # Cool daylight from parted doors + warm antique-gold armor rims
    k.light("AREA", (0.0, 38.0, 6.5), (0.85, 0.92, 1.0), 8500, 7.0, target=(0.0, 6.0, 1.5))
    k.light("AREA", (-4.5, 2.5, 4.0), (1.0, 0.78, 0.42), 650, 3.0, target=(0.0, 5.0, 1.4))
    k.light("AREA", (4.5, 2.5, 4.0), (0.65, 0.80, 1.0), 550, 3.0, target=(0.0, 5.0, 1.4))

    k.camera((0.0, -4.5, 1.75), (0.0, 18.0, 2.8), lens=32)
    k.post(mist=(14, 58, (0.60, 0.68, 0.78), 0.35), kuwahara=4, bloom=0.4, contrast=8, saturation=1.06, vignette=0.22)
