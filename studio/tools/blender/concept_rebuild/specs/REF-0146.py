"""REF-0146 Maya-Sabha night ritual pond (reel rebuild, original Mahabharata scene): low water-skimming view across a
wet lotus pond at night to a mossy Kerala stone shrine washed in magenta; three fierce divine manifestations
(Theyyam-style Bhairava forms, primitives) stand on the stone ghat with ornate circular mudi halos, chest fire and
glowing eyes; prismatic cyan / magenta / red / green beams erupt behind them; red glowing mushrooms on the banks;
neon mist; everything mirrored in the pond."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Maya-Sabha Ritual Pond: Three Haloed Forms"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Three glowing-eyed Theyyam-style deity figures (imposing trio)", src="end_beats / blender_tasks", tags=["deities"], min=0.03),
    dict(item="Ornate circular halo crowns behind each figure", src="end_beats / blender_tasks", tags=["halos"], min=0.02),
    dict(item="Prismatic rainbow / cyan / red beams erupting behind them", src="vfx_elements / end_beats", tags=["beams"], min=0.03),
    dict(item="Wet lotus pond with reflections in the foreground", src="blender_tasks / mahabharata_application", tags=["pond"], min=0.12, where="lower_third"),
    dict(item="Magenta-lit mossy stone temple behind", src="start_beats / palette", tags=["temple"], min=0.06),
    dict(item="Red mushroom scatter and chest-fire embers", src="blender_tasks / vfx_elements", tags=["mushrooms", "fire"], min=0.002),
    dict(item="Low water-skimming camera looking up at the trio", src="camera_angle", cam=dict(z_max=1.2, pitch_min=0)),
    dict(item="Neon night: magenta, crimson, emerald and cyan fog over mossy grey stone", src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {7: "pass: neon night reads strongly (magenta temple wash, crimson figures, cyan/green/magenta beams, red glowing mushrooms, mirrored halos in the black pond); the mossy grey stone is mostly lost under the magenta wash and the chest-fire tongues glare over the faces"}
CAM = (0.0, -8.5, 0.6)


def build(k):
    import bpy
    import _agent2 as A2, _agent3 as A3, _agent1
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.01, 0.05), horizon=(0.12, 0.03, 0.14), ground=(0.01, 0.01, 0.02), strength=0.6, stars=0.4)
    # pond: dark glossy water with bump ripples
    water = k.mat("pond_water", (0.01, 0.02, 0.025), 0.06)
    k.tag(k.plane("pond", 40, 30, (0, -6, 0.0), water), "pond")
    pads = k.mat("pad_m", (0.05, 0.22, 0.08), 0.5)
    import random
    rnd = random.Random(4)
    for i in range(26):
        x, y = rnd.uniform(-6, 6), rnd.uniform(-10, -2.5)
        if abs(x) < 1.0 and y < -6:
            continue
        k.tag(k.disc(f"pad{i}", rnd.uniform(0.25, 0.55), (x, y, 0.01), pads, seg=20), "pond")
    for i, (x, y) in enumerate([(-2.5, -6.5), (2.2, -5.0), (-1.4, -3.6), (3.4, -8.0)]):
        lo = _agent1.lotus(k, (x, y, 0.02), r=0.28, name=f"lotus{i}")
        k.tag(lo, "pond")
    # stone ghat and temple (mossy grey stone, magenta wash)
    stone = k.mat_noise("moss_stone", (0.18, 0.2, 0.16), (0.36, 0.37, 0.33), scale=1.5, rough=0.9, bump=0.4)
    roof = k.mat_noise("roof_tile", (0.12, 0.05, 0.04), (0.22, 0.1, 0.07), scale=3, rough=0.8, bump=0.3)
    for i in range(4):
        k.tag(k.box(f"ghat{i}", (10 - i * 0.8, 0.8, 0.3), (0, -0.8 + i * 0.8, 0.15 + i * 0.3), stone), "temple")
    k.tag(k.box("plinth", (9, 5, 1.2), (0, 4.0, 0.6), stone), "temple")
    k.tag(_agent1.hip_roof(k, (0, 5.0, 1.2), 6.5, 4.0, 3.2, 3.4, stone, roof, name="shrine"), "temple")
    for x in (-3.6, 3.6, -2.2, 2.2):
        k.tag(k.pillar((x, 2.2, 1.2), h=3.2, r=0.22, m=stone, bands=3, name=f"pil{x}"), "temple")
    # side banks with mushrooms
    for sx in (-1, 1):
        k.tag(k.box(f"bank{sx}", (4, 14, 0.5), (sx * 7.5, -5, 0.2), stone), "temple")
    cap = k.emission("shroom_cap", (1.0, 0.05, 0.03), 3.0)
    stem = k.mat("shroom_stem", (0.85, 0.8, 0.7), 0.6)
    for sx in (-1, 1):
        for o in A3.rocks(k, (sx * 1.7, -4.6, 0.0), (0.5, 0.8), 3, r=(0.35, 0.6), m=stone, seed=5 + sx, name=f"isle{sx}"):
            k.tag(o, "temple")
    for i in range(12):
        sx = -1 if i % 2 else 1
        x, y = sx * rnd.uniform(1.25, 2.1), rnd.uniform(-5.4, -3.8)
        for o in A3.mushroom(k, (x, y, 0.25), s=rnd.uniform(0.6, 1.1), cap=cap, stem=stem, name=f"sh{i}"):
            k.tag(o, "mushrooms")
    # trio of fierce forms on the ghat
    skin = k.mat("th_skin", (0.55, 0.06, 0.03), 0.5)
    skirt = k.mat("th_skirt", (0.75, 0.05, 0.03), 0.6)
    gold = k.mat("th_gold", (1.0, 0.65, 0.2), 0.3, metal=1.0)
    halo_m = k.emission("th_halo", (1.0, 0.55, 0.15), 6.0)
    eye_m = k.emission("th_eye", (0.2, 1.0, 0.9), 30)
    fire_m = k.emission("th_fire", (1.0, 0.4, 0.05), 12)
    for i, (x, y, z, s, arms) in enumerate([(-1.75, 1.2, 1.2, 1.1, "wide"), (0, 1.5, 1.2, 1.25, "up"), (1.75, 1.2, 1.2, 1.1, "wide")]):
        t = A3.theyyam(k, (x, y, z), skin, skirt, gold, halo_m=halo_m, eye_m=eye_m, fire_m=fire_m, s=s, arms=arms,
                       cam=CAM, name=f"th{i}", fire_scale=1.8)
        for o in t["body"] + t["eyes"]:
            k.tag(o, "deities")
        for o in t["halo"]:
            k.tag(o, "halos")
        for o in t["fire"]:
            k.tag(o, "fire")
        k.light("POINT", (x, y - 0.6, z + 1.2), color=(1.0, 0.4, 0.1), energy=60, size=0.2)
    # prismatic beams behind the trio
    for j, col in enumerate([(0.1, 1.0, 1.0), (1.0, 0.1, 0.7), (1.0, 0.1, 0.05), (0.2, 1.0, 0.3), (0.6, 0.3, 1.0)]):
        for o in A3.open_rays(k, (0, 2.6, 3.4), (-14 + 7 * j, 6.0, 20), n=2, length=24, spread=3, width=(0.06, 0.6),
                              color=col, strength=1.1, seed=j, name=f"beam{j}"):
            k.tag(o, "beams")
    # neon mist cards
    k.tag(A2.haze_card("mist_m", (0, -1.5, 0.6), (16, 1.6), color=(0.9, 0.2, 0.8), alpha=0.18, rot=(90, 0, 0), strength=0.8), "mist")
    k.tag(A2.haze_card("mist_g", (0, -4.5, 0.25), (16, 0.8), color=(0.1, 1.0, 0.5), alpha=0.12, rot=(90, 0, 0), strength=0.6), "mist")
    # lights: magenta wash on the temple, cyan rim, crimson under
    k.light("SPOT", (-6, -4, 6), color=(1.0, 0.1, 0.8), energy=6000, target=(0, 3, 3), spot=50)
    k.light("SPOT", (6, -3, 5), color=(0.1, 0.9, 1.0), energy=1500, target=(0, 2, 2.5), spot=45)
    k.light("SPOT", (0, 9, 6), color=(1.0, 0.1, 0.1), energy=2500, target=(0, 1.5, 2), spot=60)
    k.camera(CAM, (0, 2, 3.0), lens=24)
    k.post(bloom=0.8, vignette=0.35, saturation=1.25, contrast=12)
