"""REF-0221 Hastinapura Sabha homecoming: high wide look down an enormous guard-lined marble hall, sapphire carpet and
banners with antique-gold trim, the great doors at the far end parted to cool daylight shafts; Krishna and Arjuna meet in
an embrace midway down the carpet (original Mahabharata scene; reel's framing / light / palette only)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Homecoming in the Hastinapura Sabha: the Guard-Lined Hall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two leads meeting in an embrace on the carpet", src="middle_beats", tags=["krishna", "arjuna"], min=0.0015),
    dict(item="Guard formation lining the hall", src="start/middle beats", tags=["guards"], min=0.02),
    dict(item="Grand pillared marble hall with banner array", src="blender_tasks / art_style", tags=["hall", "banners"], min=0.04),
    dict(item="Royal sapphire carpet down the nave", src="middle_beats / palette", tags=["carpet"], min=0.02),
    dict(item="Massive doors parted to light with volumetric shafts", src="start_beats / vfx", tags=["doors", "rays"], min=0.005),
    dict(item="Wide high establishing angle", src="camera_angle", cam=dict(z_min=4, pitch_max=-5)),
    dict(item="Cool daylight shafts through doors + warm gold rims; slate/sapphire/marble/gold palette", src="lighting / palette", visual=True),
    dict(item="Painterly 3D (Arcane-like) monumentality", src="art_style", visual=True),
]
VISUAL = {6: "partial: cool daylight pours through the parted doors with shafts down a slate/marble nave and sapphire carpet with gold trim; guards keep their kit orange livery (off-palette) and the sapphire banners are lost in shadow behind the pillars",
          7: "partial: monumental symmetric vista reads; painterly only via kuwahara, no hand-painted texture"}


def build(k):
    import _agent3
    k.render_setup(samples=20, style="painterly", exposure=-1.3)
    k.world_sky(zenith=(0.35, 0.42, 0.55), horizon=(0.7, 0.75, 0.82), strength=0.25)
    marble = k.mat_noise("marble", (0.45, 0.47, 0.5), (0.68, 0.69, 0.72), scale=2.0, rough=0.25, bump=0.05)
    slate = k.mat_noise("slate_wall", (0.16, 0.18, 0.22), (0.28, 0.3, 0.34), scale=1.5, rough=0.8, bump=0.2)
    H = k.hall(length=40, width=16, h=10, spacing=5, m=marble, wall_m=slate, arches=True, back_wall=True, roof=True, name="hall")
    for o in H:
        if o.name.startswith("hall_end"):
            o.scale.x = 0.0001             # replaced by the door wall below
        k.tag(o, "hall")
    fl = k.plane("floor", 80, 120, (0, 20, 0), k.mat_noise("floor_marble", (0.3, 0.32, 0.36), (0.5, 0.52, 0.56), scale=0.8,
                                                         rough=0.15, bump=0.02))
    k.tag(fl, "hall")
    # door wall with the great doors parted on cool daylight
    W = [k.box("doorwall_l", (9, 1.2, 24), (-8.5, 41, 12), slate), k.box("doorwall_r", (9, 1.2, 24), (8.5, 41, 12), slate),
         k.box("doorwall_top", (8, 1.2, 9), (0, 41, 19.5), slate)]
    for o in W:
        k.tag(o, "hall")
    day = k.plane("door_light", 8, 15, (0, 41.7, 7.5), k.emission("daylight", (0.85, 0.92, 1.0), 14), rot=(90, 0, 0))
    obs = k.mat("door_obsidian", (0.02, 0.02, 0.025), 0.35, metal=0.3)
    D = [day, k.box("door_leaf_l", (0.4, 4.2, 15), (-4.2, 39.3, 7.5), obs, rot=(0, 0, 25)),
         k.box("door_leaf_r", (0.4, 4.2, 15), (4.2, 39.3, 7.5), obs, rot=(0, 0, -25))]
    for o in D:
        k.tag(o, "doors")
    k.light("AREA", (0, 40, 7.5), color=(0.8, 0.88, 1.0), energy=25000, size=8, target=(0, 8, 0))
    for o in k.light_rays((0, 41, 12), (0, 8, 0), n=9, length=34, spread=10, width=(0.6, 2.4), color=(0.8, 0.88, 1.0),
                          strength=0.25, seed=3, name="rays"):
        k.tag(o, "rays")
    # high clerestory windows
    for i, y in enumerate(range(4, 36, 8)):
        for sx in (-1, 1):
            k.tag(k.plane(f"win{i}{sx}", 2, 5, (sx * 10.65, y, 14), k.emission("win_m", (0.75, 0.85, 1.0), 6), rot=(0, 90, 0)), "hall")
    # sapphire carpet with gold border
    gold = k.mat("antique_gold", (0.79, 0.6, 0.3), 0.3, metal=1.0)
    C = [k.plane("carpet", 3.4, 42, (0, 19, 0.01), k.mat_noise("sapphire", (0.07, 0.12, 0.35), (0.12, 0.18, 0.45), scale=6,
                                                               rough=0.9, bump=0.1)),
         k.plane("carpet_trim_l", 0.18, 42, (-1.8, 19, 0.012), gold), k.plane("carpet_trim_r", 0.18, 42, (1.8, 19, 0.012), gold)]
    for o in C:
        k.tag(o, "carpet")
    # sapphire banners with gold hems hanging between pillars
    blue = k.mat("banner_sapphire", (0.08, 0.14, 0.42), 0.8)
    for i in range(7):
        y = 2.5 + i * 5
        for sx in (-1, 1):
            k.tag(k.plane(f"banner{i}{sx}", 1.8, 6.5, (sx * 7.4, y, 7.6), blue, rot=(90, 0, 90)), "banners")
            k.tag(k.plane(f"hem{i}{sx}", 1.8, 0.3, (sx * 7.38, y, 4.25), gold, rot=(90, 0, 90)), "banners")
    # guards lining the carpet, facing inward
    src = k.kit("krk_pandava_archer", (-2.7, 4, 0), face=90)
    G = [src]
    for sx, f in ((-1, 90), (1, -90)):
        for j, y in enumerate(range(4, 38, 3)):
            if (sx, y) != (-1, 4):
                G.append(k.instance(src, (sx * 2.7, y, 0), face=f))
            G.append(k.instance(src, (sx * 4.3, y + 1.5, 0), face=f))
    for o in G:
        k.tag(o, "guards")
    # the meeting: two leads embracing mid-carpet
    ar = k.hero("arjuna", (-0.32, 11.0, 0), face=90, pose_name="arms_raised")
    kr = k.hero("krishna", (0.32, 11.0, 0), face=-90, pose_name="arms_raised")
    _agent3.no_hero_subsurf()
    k.light("AREA", (6, 6, 5), color=(1.0, 0.75, 0.4), energy=1500, size=3, target=(0, 11, 1.4))   # warm gold rim
    k.camera((0, 0.5, 5.2), (0, 20.0, 2.6), lens=22)
    k.post(mist=(15, 70, (0.4, 0.46, 0.56), 0.3), bloom=0.7, bloom_threshold=0.9, kuwahara=4, vignette=0.3, saturation=1.0,
           contrast=8)
