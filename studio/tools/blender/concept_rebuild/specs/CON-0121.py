"""CON-0121 Dyuta Sabha to Kurukshetra transition: inside the torch-lit Hastinapur sabha, the dice board lies abandoned
on the sandstone floor while a lone figure walks toward the great doorway; through it the sunset battlefield of
Kurukshetra waits, ranks of silhouetted soldiers and chariots in golden hoof-dust. One frame holds both ends of the montage."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "From the Dice Hall to the Battlefield"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hastinapur royal court: carved sandstone pillared sabha", src="original_shot_description / palette", tags=["hall"], min=0.12),
    dict(item="The dice game: chaupar board and dice on the court floor", src="animation_requirements", tags=["dice"], min=0.01),
    dict(item="Kurukshetra battlefield army seen through the doorway", src="original_shot_description / shot_scale", tags=["army"], min=0.004),
    dict(item="Hoof-dust and battle smoke over the field", src="vfx_elements", tags=["dust"], min=0.01),
    dict(item="Figure crossing from court toward war (scale, narrative)", src="story_purpose", tags=["arjuna"], min=0.004, where="center"),
    dict(item="Eye-level widescreen framing", src="camera_angle", cam=dict(z_max=2.0, lens_min=24)),
    dict(item="Warm torch-lit palace interior transitioning to golden dusty battlefield contrast", src="lighting_plan", visual=True),
    dict(item="Warm sandstone, royal gold, ochre and dark battle-earth palette; photoreal epic grade", src="palette / art_style", visual=True),
]
VISUAL = {6: "pass: torch-lit amber sandstone sabha with brass flame bowls frames a bright doorway onto the golden, dusty sunset field; the contrast reads as court-to-war, though the interior is evenly orange rather than deep chiaroscuro",
          7: "partial: warm sandstone, gold and ochre dominate and the army reads as dark silhouettes, but the battlefield beyond is a pale washed haze with little dark battle-earth, and there is no letterbox; one frame stands in for a montage"}


def build(k):
    import bpy
    rnd = random.Random(121)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.2, 0.2), horizon=(1.0, 0.55, 0.2), ground=(0.25, 0.15, 0.08), strength=1.6,
                sun_dir=(0.0, 1.0, 0.06), sun_color=(1.0, 0.65, 0.3), sun_glow=2.0, glow_size=0.012)
    k.sun(azimuth=180, elevation=5, color=(1.0, 0.6, 0.28), strength=5.0, angle=1.5)
    k.ground(size=800, c1=(0.32, 0.2, 0.1), c2=(0.45, 0.3, 0.15), scale=0.3, bump=0.3, loc=(0, 0, -0.02))
    stone = k.mat_noise("sand_m", (0.62, 0.42, 0.24), (0.48, 0.3, 0.16), scale=1.5, rough=0.7, bump=0.3)
    gold = k.mat("gold_m", (0.9, 0.62, 0.25), 0.3, metal=1.0)
    # sabha: pillared hall, side walls, roof; floor top at z=0.05; end wall with a great doorway
    L, W, H = 18, 12, 7
    H_ = k.hall(length=L, width=W, h=H, spacing=4.5, m=stone, wall_m=stone, arches=True, back_wall=True, roof=True, name="sabha")
    for o in H_:
        if o.name == "sabha_end":
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        k.tag(o, "hall")
    ye = 4 * 4.5 + 1
    for sx in (-1, 1):
        k.tag(k.box(f"end{sx}", (8, 0.8, 18), (sx * 8.5, ye, 9), stone), "hall")
    k.tag(k.box("lintel", (9.2, 0.9, 9), (0, ye, 8.5 + 4.5), stone), "hall")
    k.tag(k.box("lintel_gold", (9.4, 1.0, 0.25), (0, ye - 0.05, 8.55), gold), "hall")
    floor = k.mat_noise("floor_m", (0.55, 0.36, 0.2), (0.4, 0.25, 0.13), scale=3.0, rough=0.35, bump=0.1)
    k.tag(k.box("floor", (W + 6, L + 8, 0.1), (0, L / 2 - 2, 0.0), floor), "hall")
    # dice game: cross-shaped chaupar cloth on a low dais, ivory dice, gold cups, a scattered cushion
    dais = k.box("dais", (3.2, 3.2, 0.25), (0, 2.2, 0.175), k.mat("dais_m", (0.35, 0.1, 0.06), 0.6))
    cloth = k.mat("chaupar_m", (0.6, 0.08, 0.05), 0.8)
    D = [k.box("chaupar_a", (2.6, 0.7, 0.02), (0, 2.2, 0.31), cloth), k.box("chaupar_b", (0.7, 2.6, 0.02), (0, 2.2, 0.31), cloth)]
    ivory = k.mat("ivory_m", (0.9, 0.84, 0.7), 0.3)
    for i in range(4):
        D.append(k.box(f"die{i}", (0.34, 0.09, 0.09), (rnd.uniform(-0.6, 0.6), 2.2 + rnd.uniform(-0.5, 0.2), 0.37), ivory,
                       rot=(0, 0, rnd.uniform(0, 180))))
    for i in range(6):
        D.append(k.cyl(f"piece{i}", 0.06, 0.16, (rnd.uniform(-1.1, 1.1), 2.2 + rnd.uniform(-0.25, 0.25), 0.32), gold, seg=10, r2=0.02))
    for o in [dais] + D:
        k.tag(o, "dice")
    # torches: brass bowls with flame on the pillars, warm point lights
    fl = k.emission("flame_m", (1.0, 0.55, 0.15), 30)
    for side in (-1, 1):
        for i in range(4):
            y = i * 4.5 + 0.8
            x = side * (W / 2 - 0.9)
            k.tag(k.cyl(f"bowl{side}{i}", 0.25, 0.25, (x, y, 2.4), gold, seg=12, r2=0.12), "torch")
            k.tag(k.sphere(f"flame{side}{i}", 0.16, (x, y, 2.78), fl, seg=10, scale=(1, 1, 1.8)), "torch")
            k.light("POINT", (x, y, 3.1), color=(1.0, 0.5, 0.18), energy=120, size=0.3)
    # the figure walking toward the doorway (seen from behind)
    k.hero("arjuna", (0.4, 6.0, 0.05), face=180, pose_name="stand")
    # Kurukshetra beyond the door: ranks of silhouetted soldiers, chariots, banners in golden dust
    sil = k.silhouette_mat("army_sil", (0.03, 0.015, 0.01))
    for j, y in enumerate((45, 58, 75)):
        k.soldier_line(-22, 22, y, 20 - j * 4, kind="krk_kaurava_soldier", m=sil, seed=j, face=0, jitter=1.0, scale=1.0, tag_name="army")
    for x in (-8, 4, 14):
        k.tag(k.kit("krk_rank_chariot", (x, 62, 0), 0, 1.0, m=sil), "army")
    for i in range(10):
        x = rnd.uniform(-25, 25)
        k.tag(k.cyl(f"pole{i}", 0.06, 9, (x, 50 + rnd.uniform(0, 25), 0), sil, seg=6), "army")
        k.tag(k.box(f"flag{i}", (1.6, 0.05, 1.0), (x + 0.8, 50 + rnd.uniform(0, 25), 8.3), k.mat("crimson_m", (0.45, 0.04, 0.03), 0.7)), "army")
    dm = k.glow_falloff("dust_m", (1.0, 0.55, 0.22), 1.0, 1.8)
    Ds = [k.sphere(f"dust{i}", rnd.uniform(4, 9), (rnd.uniform(-35, 35), rnd.uniform(70, 110), rnd.uniform(-1, 1)), dm, seg=16,
                   scale=(2.0, 1.0, 0.35)) for i in range(10)]
    d = k.join(Ds, "dust"); d.visible_shadow = False
    k.tag(d, "dust")
    k.tag(k.motes((0, 30, 2.5), (8, 10, 2.5), n=250, r=(0.02, 0.05), color=(1.0, 0.7, 0.35), strength=6, seed=3, name="motes"), "dust")
    # sunlight spilling in through the door across the floor
    k.light("SPOT", (0, ye + 6, 6), color=(1.0, 0.62, 0.3), energy=6000, size=1.5, target=(0, 6, 0), spot=40)
    k.camera((0, -5.5, 1.65), (0, 20, 2.3), lens=28)
    k.post(mist=(40, 300, (1.0, 0.58, 0.25), 0.3), bloom=0.5, vignette=0.35, saturation=1.1, contrast=10)
