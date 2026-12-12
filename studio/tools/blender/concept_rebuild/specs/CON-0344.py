"""CON-0344 Hastinapura Sabha arrival (3D lookdev, painterly): eye-level 16:9 view down a guard-lined slate-and-marble
pillared throne hall; the great obsidian doors at the far end stand parted on cool daylight that pours in as volumetric
shafts along a sapphire carpet with antique-gold trim; Arjuna, home from exile, walks in toward camera, rim-lit gold,
between two files of royal guards under sapphire banners."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arrival in the Hastinapura Sabha: doors parted on daylight"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Returning hero walking in down the carpet", src="story_purpose / description", tags=["arjuna"], min=0.006),
    dict(item="Solemn royal guard formation lining the hall", src="description / story_purpose", tags=["guards"], min=0.03),
    dict(item="Grand pillared throne hall with banner array", src="required_assets", tags=["hall", "banners"], min=0.03),
    dict(item="Sapphire carpet with antique-gold trim", src="description / palette", tags=["carpet"], min=0.03, where="lower_third"),
    dict(item="Massive dark doors parted to light, volumetric sunbeams", src="description / vfx", tags=["doors", "rays"], min=0.004),
    dict(item="Eye-level symmetrical hall view", src="camera_plan", cam=dict(z_min=1.2, z_max=2.4, pitch_min=-6, pitch_max=10)),
    dict(item="Cool daylight shafts through tall doors + warm golden armor rims", src="lighting", visual=True),
    dict(item="Slate grey, sapphire, marble white, obsidian, antique gold; solemn homecoming", src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: cool daylight floods through the far doorway with faint shafts down the nave and a gold rim on Arjuna; the doorway blows out to white and the parted obsidian door leaves are lost in the glare",
          7: "pass: slate/marble hall, sapphire carpet with gold trim, sapphire banners and steel-blue guards; solemn symmetric arrival (painterly via kuwahara only)"}


def build(k):
    k.render_setup(samples=20, style="painterly", exposure=-1.1)
    k.world_sky(zenith=(0.35, 0.42, 0.55), horizon=(0.7, 0.75, 0.82), strength=0.2)
    marble = k.mat_noise("marble", (0.5, 0.52, 0.55), (0.75, 0.76, 0.78), scale=2.0, rough=0.25, bump=0.05)
    slate = k.mat_noise("slate_wall", (0.14, 0.16, 0.2), (0.26, 0.28, 0.32), scale=1.5, rough=0.8, bump=0.2)
    H = k.hall(length=44, width=14, h=11, spacing=5.5, m=marble, wall_m=slate, arches=True, back_wall=False, roof=True, name="hall")
    for o in H:
        k.tag(o, "hall")
    k.tag(k.plane("floor", 60, 120, (0, 20, 0), k.mat_noise("floor_marble", (0.28, 0.3, 0.34), (0.5, 0.52, 0.56), scale=0.8,
                                                           rough=0.12, bump=0.02)), "hall")
    for s in (-1, 1):
        k.tag(k.box(f"sidewall{s}", (0.6, 60, 22), (s * 10.5, 20, 11), slate), "hall")
    W = [k.box("doorwall_l", (9, 1.2, 26), (-8, 45, 13), slate), k.box("doorwall_r", (9, 1.2, 26), (8, 45, 13), slate),
         k.box("doorwall_top", (8, 1.2, 10), (0, 45, 21), slate)]
    for o in W:
        k.tag(o, "hall")
    day = k.plane("door_light", 8, 16, (0, 46, 8), k.emission("daylight", (0.82, 0.9, 1.0), 6), rot=(90, 0, 0))
    obs = k.mat("door_obsidian", (0.02, 0.02, 0.025), 0.35, metal=0.3)
    gold = k.mat("antique_gold", (0.79, 0.6, 0.3), 0.3, metal=1.0)
    D = [day, k.box("door_leaf_l", (0.5, 3.6, 16), (-4.3, 43.6, 8), obs, rot=(0, 0, 55)),
         k.box("door_leaf_r", (0.5, 3.6, 16), (4.3, 43.6, 8), obs, rot=(0, 0, -55))]
    for o in D:
        k.tag(o, "doors")
    k.light("AREA", (0, 44, 8), color=(0.8, 0.88, 1.0), energy=20000, size=8, target=(0, 10, 0))
    for o in k.light_rays((0, 45, 13), (0, 6, 0), n=9, length=38, spread=9, width=(0.6, 2.4), color=(0.8, 0.88, 1.0),
                          strength=0.22, seed=3, name="rays"):
        k.tag(o, "rays")
    for i, y in enumerate(range(4, 42, 8)):
        for sx in (-1, 1):
            k.plane(f"win{i}{sx}", 2, 5, (sx * 10.15, y, 15), k.emission("win_m", (0.75, 0.85, 1.0), 5), rot=(0, 90, 0))
    C = [k.plane("carpet", 3.4, 46, (0, 21, 0.01), k.mat_noise("sapphire", (0.06, 0.1, 0.32), (0.12, 0.18, 0.46), scale=6,
                                                               rough=0.9, bump=0.1)),
         k.plane("carpet_trim_l", 0.2, 46, (-1.8, 21, 0.012), gold), k.plane("carpet_trim_r", 0.2, 46, (1.8, 21, 0.012), gold)]
    for o in C:
        k.tag(o, "carpet")
    blue = k.mat("banner_sapphire", (0.08, 0.14, 0.42), 0.8)
    for i in range(8):
        y = 3 + i * 5.5
        for sx in (-1, 1):
            k.tag(k.plane(f"banner{i}{sx}", 1.3, 5.0, (sx * 5.0, y, 8.5), blue, rot=(90, 0, 0)), "banners")
            k.tag(k.plane(f"hem{i}{sx}", 1.3, 0.3, (sx * 5.0, y - 0.01, 5.95), gold, rot=(90, 0, 0)), "banners")
    src = k.kit("krk_pandava_archer", (-2.7, 3, 0), face=90,
                m=k.mat("guard_steel", (0.1, 0.13, 0.25), 0.35, metal=0.6))
    G = [src]
    for sx, f in ((-1, 90), (1, -90)):
        for y in range(3, 42, 3):
            if (sx, y) != (-1, 3):
                G.append(k.instance(src, (sx * 2.7, y, 0), face=f))
    for o in G:
        k.tag(o, "guards")
    ar = k.hero("arjuna", (0, 9.0, 0), face=0, pose_name="stand")
    k.light("AREA", (4, 7, 4), color=(1.0, 0.72, 0.35), energy=1800, size=2, target=(0, 9, 1.4))
    k.light("AREA", (-4, 7, 4), color=(1.0, 0.72, 0.35), energy=1200, size=2, target=(0, 9, 1.4))
    k.camera((0, -2.5, 1.7), (0, 30, 3.2), lens=30)
    k.post(mist=(12, 60, (0.42, 0.48, 0.58), 0.3), bloom=0.6, bloom_threshold=0.9, kuwahara=4, vignette=0.3, saturation=1.0,
           contrast=8)
