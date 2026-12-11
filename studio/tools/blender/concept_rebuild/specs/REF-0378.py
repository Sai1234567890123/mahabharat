"""REF-0378 Karna at the Swayamvara pool under a blinding Surya glow (vertical reel, live-action drama): a high-angle
establishing view over the circular palace swayamvara arena - a sapphire-blue pool at the centre with the golden
Matsya Yantra wheel turning on its pole above, crimson drapery and golden lotus throne discs behind the seated kings
around the cool slate stone ring - as Karna stands at the pool's edge with the great bow and a blazing sun disc floods
the upper frame with orange-gold bloom."""
TITLE = "Karna at the Swayamvara pool, Matsya Yantra and solar bloom"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna at the pool edge with the bow", src="middle_beats / start_beats", tags=["karna"], min=0.01),
    dict(item="Sapphire-blue Swayamvara pool", src="blender_tasks / palette", tags=["pool"], min=0.06),
    dict(item="Golden Matsya Yantra wheel above the pool", src="blender_tasks / start_beats", tags=["yantra"], min=0.01),
    dict(item="Blazing solar disc / flare", src="vfx / end_beats", tags=["sun"], min=0.01, where="upper_half"),
    dict(item="Crimson drapery and golden lotus thrones with the royal suitors around the arena", src="palette / blender_tasks / middle_beats",
         tags=["drapery", "suitors"], min=0.02),  # merged two items (drapery 0.03 + suitors 0.01) to keep 8 items
    dict(item="High-angle establishing view of the pool", src="camera_angle", cam=dict(pitch_max=-20, z_min=6)),
    dict(item="Cool blue-grey stone daylight overwhelmed by golden-orange solar glow", src="lighting", visual=True),
    dict(item="Palette saffron gold, crimson, sapphire, slate, blinding white bloom; regal, radiant", src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: warm golden Surya glow floods the top of frame and the stone ring is cool slate, but there is no blinding white-out on Karna and the yantra wheel reads as a flat gold disc against the bloom",
          7: "partial: saffron gold, crimson drapery, sapphire pool and slate stone read regal; the sun disc is half cut by the top edge, the kings are kit soldiers (red-skinned, soldiers' spears) standing on daises rather than seated royals"}


def build(k):
    import math, random
    import bpy
    from mathutils import Vector
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="photoreal", exposure=-0.2)
    sd = Vector((0.0, 0.85, 0.5)).normalized()
    k.world_sky(zenith=(0.25, 0.35, 0.55), horizon=(1.0, 0.7, 0.4), ground=(0.3, 0.3, 0.32), strength=1.2,
                sun_dir=sd, sun_color=(1.0, 0.6, 0.2), sun_glow=6.0, glow_size=0.2)
    k.sun(azimuth=180, elevation=30, color=(1.0, 0.7, 0.4), strength=4.5, angle=2.0)
    slate = k.mat_noise("slate_stone", (0.3, 0.32, 0.36), (0.42, 0.44, 0.48), scale=2, rough=0.7)
    k.ground(c1=(0.28, 0.29, 0.32), c2=(0.38, 0.39, 0.42), scale=0.8)
    # circular arena floor + pool
    k.cyl("arena", 16, 0.3, (0, 0, 0), slate, seg=64)
    k.cyl("pool_rim", 5.6, 0.5, (0, 0, 0), k.mat("gold_rim", (0.9, 0.65, 0.25), 0.3, metal=1.0), seg=64)
    water = bpy.data.materials.new("pool_water")
    b = water.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.02, 0.12, 0.45, 1); b.inputs["Roughness"].default_value = 0.05
    b.inputs["Emission Color"].default_value = (0.05, 0.25, 0.8, 1); b.inputs["Emission Strength"].default_value = 0.4
    pool = k.cyl("pool", 5.2, 0.52, (0, 0, 0.01), water, seg=64)
    k.tag(pool, "pool")
    # Matsya Yantra: pole, rotating golden wheel, fish on top
    gold = k.mat("yantra_gold", (1.0, 0.72, 0.25), 0.25, metal=1.0)
    Y = [k.cyl("yantra_pole", 0.12, 9, (0, 0, 0.5), gold, seg=12)]
    w = k.wheel((0, 0, 7.5), r=2.2, spokes=16, m=gold, rim_m=gold, face=0)
    w.rotation_euler = (0, math.radians(90), math.radians(20))      # lies flat, turning horizontally over the pool
    Y.append(w)
    Y.append(k.sphere("matsya", 0.35, (0, 0, 9.7), gold, seg=16, scale=(2.2, 0.6, 0.8)))
    Y.append(k.cyl("matsya_tail", 0.3, 0.35, (0.85, 0, 9.7), gold, seg=3, r2=0.0, rot=(0, 90, 0)))
    for o in Y:
        k.tag(o, "yantra")
    # ring of royal seats: crimson drapery, golden lotus discs behind each throne, seated kings (kit soldiers)
    crimson = A.stripe_mat("crimson_drape", (0.6, 0.03, 0.04), (0.8, 0.1, 0.08), n=3)
    lotus = k.mat("lotus_gold", (1.0, 0.7, 0.25), 0.3, metal=1.0, emit=(1.0, 0.6, 0.2), emit_strength=0.4)
    kings = k.mat("royal_cloth", (0.75, 0.2, 0.08), 0.6)
    D, S = [], []
    for i in range(14):
        a = math.radians(-40 + i * (260 / 13) + 180)
        x, y = 13 * math.sin(a), 13 * math.cos(a)
        face = math.degrees(math.atan2(x, -y))
        if y < -6:
            continue
        S.append(k.box(f"dais{i}", (2.2, 2.2, 0.8), (x, y, 0.4), slate, rot=(0, 0, face)))
        D.append(A.drape(k, f"drape{i}", 2.6, 4.5, (x * 1.15, y * 1.15, 0.3), face + 180, crimson, folds=4, depth=0.1))
        dl = k.disc(f"lotus{i}", 1.0, (x * 1.09, y * 1.09, 2.6), lotus, rot=(90, 0, face + 180))
        D.append(dl)
        kg = k.kit("krk_kaurava_soldier" if i % 2 else "krk_pandava_archer", (x, y, 0.8), face + 180, m=kings)
        k.tag(kg, "suitors")
    for o in D:
        k.tag(o, "drapery")
    # Karna at the near pool edge, great bow in hand
    ka = k.hero("karna", (0.6, -7.6, 0.3), face=195, pose_name="arms_raised")
    k.tag(ka.rig, "karna")
    bw = k.kit("krk_great_bow", (1.2, -7.4, 1.4), 0)
    k.tag(bw, "karna")
    # blazing Surya disc + warm sunbeams washing over Karna
    sun = k.halo((0, 90, 15), 9.0, color=(1.0, 0.65, 0.2), strength=25, face_to=(0, -22, 18), rings=2, rays=16, name="surya")
    k.tag(sun, "sun")
    core = k.sphere("surya_core", 4.0, (0, 71, 40), k.emission("surya_core_m", (1.0, 0.9, 0.7), 40), seg=24)
    k.tag(core, "sun")
    for o in k.light_rays((0, 90, 15), (0.6, -7.6, 0), n=10, length=80, spread=6, width=(0.6, 3.5), color=(1.0, 0.7, 0.3),
                          strength=1.2, seed=4, name="surya_rays"):
        k.tag(o, "sun")
    # palace ring wall and sunset hills beyond
    for i in range(36):
        a = math.radians(i * 10)
        k.box(f"ringwall{i}", (3.8, 1.0, 7), (20 * math.sin(a), 20 * math.cos(a), 3.5), slate, rot=(0, 0, -i * 10))
    k.mountains((0, 160, 0), 400, 30, depth=40, m=k.mat("hill_m", (0.35, 0.25, 0.25), 0.9), seed=3)
    # two near suitors seated at the frame edges (foreground royals)
    for sx in (-1, 1):
        k.box(f"near_dais{sx}", (2.0, 2.0, 0.7), (sx * 2.3, -10.2, 0.35), slate)
        nk = k.kit("krk_kaurava_soldier_b", (sx * 2.3, -10.2, 0.7), sx * 50, m=kings)
        k.tag(nk, "suitors")
        k.tag(A.drape(k, f"near_drape{sx}", 2.4, 4.0, (sx * 3.4, -10.8, 0.3), 180 + sx * 50, crimson, folds=4, depth=0.1), "drapery")
    k.camera((0, -14, 6.8), (0, 0.5, 0.3), lens=28)
    k.post(bloom=0.9, bloom_threshold=0.9, contrast=10, saturation=1.15, vignette=0.25)
