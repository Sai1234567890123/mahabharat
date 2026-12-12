"""REF-0386 Karna before the Surya-chakra (reel rebuild, original scene, 9:16 anime / cel-shaded): a low symmetrical wide
of a golden sandstone temple courtyard; a giant carved Surya sun-wheel monument stands on a plinth at the back and
erupts in a blinding yellow-orange solar burst whose shockwave rays throw a barrage of arrows raining down across the
courtyard; Karna stands braced at the centre in his golden kavach, a specular star-flare flashing on his chest plate;
fiery orange-red rim light against a crisp cerulean sky."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna before the blazing Surya sun-wheel"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna in golden kavach at the centre", src="middle_beats / end_beats", tags=["karna"], min=0.02),
    dict(item="Giant carved Surya sun-wheel monument behind him", src="middle_beats / blender_tasks", tags=["sunwheel"], min=0.06),
    dict(item="Golden sandstone temple courtyard, symmetrical", src="middle_beats / camera_angle", tags=["courtyard"], min=0.12),
    dict(item="Blinding solar burst shockwave from the wheel", src="end_beats / vfx_elements", tags=["burst"], min=0.02),
    dict(item="Barrage of arrows raining down", src="end_beats / vfx_elements", tags=["arrows"], min=0.003),
    dict(item="Chest-armour specular star-flare", src="vfx_elements", tags=["flare"], min=0.0008),
    dict(item="Low symmetrical wide", src="camera_angle", cam=dict(z_max=2.5, pitch_min=0)),
    dict(item="Fiery orange-red rim and blinding solar yellow against sandy sepia, sandstone gold and cerulean sky; blazing resolve",
         src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {7: "partial: blinding yellow-white burst on a gold sun-wheel, sandstone-gold courtyard, cerulean sky and Karna's gold kavach under an orange rim read as blazing solar power; but the chest star-flare lands at his waist as a pale disc, the raining arrows read as stubby pins, and the empty pale paving fills the lower third"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(9)
    k.render_setup(samples=20, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.05, 0.3, 0.75), horizon=(0.55, 0.75, 0.9), ground=(0.4, 0.3, 0.2), strength=1.0)
    k.sun(azimuth=200, elevation=30, color=(1.0, 0.8, 0.55), strength=3.5)
    sand = k.mat_noise("sandstone", (0.62, 0.42, 0.2), (0.8, 0.6, 0.32), scale=3.0, rough=0.7, bump=0.2)
    C = [k.box("court_floor", (30, 40, 0.2), (0, 12, -0.1), k.mat_noise("court_paving", (0.55, 0.4, 0.22), (0.7, 0.52, 0.3),
                                                                        scale=1.5, rough=0.8, bump=0.3))]
    for sx in (-1, 1):
        C.append(k.box(f"side_wall{sx}", (1.5, 30, 6), (sx * 9.5, 12, 3), sand))
        for j in range(6):
            p = k.pillar((sx * 7.8, 2 + j * 3.6, 0), h=6.5, r=0.42, m=sand, name=f"pil{sx}{j}")
            C.extend(p if isinstance(p, (list, tuple)) else [p])
        C.append(k.box(f"cornice{sx}", (3.0, 30, 0.6), (sx * 8.6, 12, 6.6), sand))
    C.append(k.box("back_wall", (20, 1.5, 7), (0, 26, 3.5), sand))
    C.append(k.box("plinth", (9, 4, 1.6), (0, 20, 0.8), sand))
    for o in C:
        k.tag(o, "courtyard")
    # Surya sun-wheel (konark-style chakra), gold, upright and facing the camera
    gold = k.mat("chakra_gold", (0.95, 0.65, 0.2), 0.3, metal=1.0)
    rim = k.mat("chakra_rim", (0.75, 0.45, 0.12), 0.35, metal=1.0)
    wc = (0, 20, 7.6)
    W = k.wheel(wc, r=5.8, spokes=24, m=gold, rim_m=rim, face=90, name="sunwheel")
    for o in (W if isinstance(W, (list, tuple)) else [W]):
        k.tag(o, "sunwheel")
    k.tag(k.torus("chakra_outer", 6.3, 0.25, wc, rim, rot=(90, 0, 0), seg=96, minor=8), "sunwheel")
    # solar burst behind/around the hub, facing the camera
    cam = (0, -4.0, 1.0)
    hb = k.halo((0, 20.6, 7.6), 8.0, color=(1.0, 0.6, 0.15), strength=2.2, face_to=cam, rings=2, name="burst", rays=16)
    k.tag(hb, "burst")
    k.tag(k.sphere("burst_core", 1.4, (0, 19.6, 7.6), k.emission("burst_core_m", (1.0, 0.9, 0.55), 6.0), seg=20), "burst")
    k.light("POINT", (0, 18, 8), color=(1.0, 0.55, 0.15), energy=60000, size=2)
    # arrows raining down across the courtyard
    shaft = k.mat("arrow_shaft", (0.25, 0.12, 0.05), 0.6)
    head = k.emission("arrow_head", (1.0, 0.7, 0.3), 3.0)
    AR = []
    for i in range(46):
        x = rnd.uniform(-7, 7); y = rnd.uniform(4, 22); z = rnd.uniform(2.5, 16)
        d = Vector((rnd.uniform(-0.25, 0.25), -0.45, -1)).normalized()
        p0 = Vector((x, y, z)); p1 = p0 + d * 1.8
        a = k.arrow(tuple(p0), tuple(p1), r=0.035, m=shaft, head_m=head, name=f"arrow{i}")
        AR.extend(a if isinstance(a, (list, tuple)) else [a])
    for o in AR:
        k.tag(o, "arrows")
    # Karna braced at the centre
    h = k.hero("karna", (0, 1.0, 0.0), face=0, pose_name="braced", tag_name="karna")
    A.no_hero_subsurf()
    chest = A.bone_world(h, "chest", tail=True)
    fl = k.halo(tuple(chest + Vector((0.12, -0.4, -0.05))), 0.22, color=(1.0, 0.95, 0.75), strength=4.0, face_to=cam, rings=1,
                name="flare", rays=8)
    k.tag(fl, "flare")
    k.light("POINT", (0, 5, 3), color=(1.0, 0.35, 0.1), energy=2500, size=0.5)       # fiery orange-red rim from the wheel side
    k.light("AREA", (1.5, -2.5, 3), color=(1.0, 0.85, 0.6), energy=500, size=2, target=(0, 1, 1.4))
    k.camera(cam, (0, 12, 5.0), lens=26)
    k.post(bloom=0.45, bloom_threshold=1.2, posterize=10, ink=0.8, vignette=0.25, saturation=1.15, contrast=10)
