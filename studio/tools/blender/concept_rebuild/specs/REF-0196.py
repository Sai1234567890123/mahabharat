"""REF-0196 (reel: Gaea terrain + grass scatter + cloth cape + armoured hero, ending on low vertical shots of a soldier in
mist) as a Mahabharata frame: Karna at the misty edge of Kurukshetra at dawn before battle. Low camera pushing in past
tall olive grass, Karna (the one rig, armour desaturated to weathered bronze-gunmetal) stands with his uttariya
streaming in the wind, ochre boulders at his feet, eroded ridges fading into slate-grey fog behind, bright misty
horizon backlight. Grass is kit blades, terrain is _agent5.terrain, the cape is a rippled sheet (no cloth sim). 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna in the mist-shrouded grassland before battle"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Armoured hero standing in the grassland (low vertical hero shot)", src="end_beats / art_style",
         tags=["karna"], min=0.04),
    dict(item="Wind-blown cloth cape / uttariya", src="middle_beats / mahabharata_application", tags=["cape"],
         min=0.008),
    dict(item="Tall olive grass scattered across the foreground", src="middle_beats / palette", tags=["grass"],
         min=0.08),
    dict(item="Eroded mountain / canyon terrain behind", src="start_beats / blender_tasks", tags=["terrain"],
         min=0.06),
    dict(item="Warm ochre rock accents", src="palette / end_beats", tags=["rocks"], min=0.008),
    dict(item="Low-angle camera pushing in past the grass", src="camera_angle / camera_movement",
         cam=dict(z_max=1.0, pitch_min=2)),
    dict(item="Overcast diffuse light with low ground fog and a bright misty horizon backlight", src="lighting / vfx",
         visual=True),
    dict(item="Muted olive grass, slate-grey fog, weathered bronze/gunmetal armour, desaturated grit",
         src="palette / atmosphere", visual=True),
]
VISUAL = {
    6: "partial: flat overcast light and a brighter misty horizon on the right, distant ridges fade into fog; the ground fog cards barely read as separate low banks and there is no real silhouette backlight on Karna",
    7: "pass: muted olive grass, slate-grey fog and sky, desaturated bronze-gunmetal armour, ochre boulders and uttariya; ridges read smooth rather than strongly eroded",
}


def cape(k, name, root, m, length=2.0, width=0.55, drift=(1.0, 0.9, -0.9), waves=3, amp=0.12, rows=16, cols=6):
    """rippled cloth sheet hanging from a shoulder line at root and streaming along drift"""
    import bmesh
    from mathutils import Vector
    root = Vector(root)
    d = Vector(drift).normalized()
    bm = bmesh.new()
    V = []
    for j in range(rows + 1):
        t = j / rows
        row = []
        for i in range(cols + 1):
            u = i / cols - 0.5
            w = width * (1 + 0.6 * t)
            p = root + Vector((u * w, 0, 0)) + d * (length * t)
            p.z += amp * math.sin(t * waves * math.pi * 2 + u * 2.0) * t
            p.y += amp * 0.7 * math.cos(t * waves * math.pi * 2 + u * 3.0) * t
            row.append(bm.verts.new(p))
        V.append(row)
    for j in range(rows):
        for i in range(cols):
            bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    o = k.mesh_obj(name, bm, m, smooth=True)
    sol = o.modifiers.new("solid", "SOLIDIFY"); sol.thickness = 0.01
    return o


def build(k):
    import bpy
    from mathutils import Vector
    import _agent5 as A5
    rnd = random.Random(196)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    sun_dir = Vector((0.15, 1.0, 0.12)).normalized()
    k.world_sky(zenith=(0.32, 0.35, 0.38), horizon=(0.82, 0.83, 0.82), ground=(0.25, 0.25, 0.22), strength=1.0,
                sun_dir=sun_dir, sun_color=(1.0, 0.92, 0.8), sun_glow=3.0, glow_size=0.012)
    k.sun(azimuth=172, elevation=10, color=(1.0, 0.9, 0.78), strength=2.2)
    cam = Vector((0.45, -4.4, 0.9))

    # ---------------------------------------------------------------- ground, terrain, rocks
    k.ground(c1=(0.17, 0.16, 0.09), c2=(0.24, 0.22, 0.13), scale=0.5, loc=(0, 0, -0.02))
    rock_far = k.mat_noise("ridge_rock", (0.3, 0.29, 0.27), (0.42, 0.33, 0.2), scale=0.04, rough=0.9, bump=0.4)
    T = [A5.terrain(k, "ridges", (420, 260), (0, 190, -2), rock_far, res=140,
                    hills=((-70, 40, 75, 38), (10, 70, 95, 45), (95, 30, 60, 32), (-150, 60, 50, 40),
                           (160, 70, 85, 45), (40, -10, 25, 28)),
                    noise=7.0, noise_scale=0.05, seed=3)]
    for o in T:
        k.tag(o, "terrain")
    ochre = k.mat_noise("ochre_rock", (0.48, 0.32, 0.14), (0.3, 0.2, 0.1), scale=3.0, rough=0.85, bump=0.4)
    R = A5.rocks(k, (0.9, -2.1, 0.0), (0.9, 0.3), 4, r=(0.22, 0.42), m=ochre, seed=5, name="ochre")
    R += A5.rocks(k, (-2.5, 8, 0.0), (3, 3), 6, r=(0.5, 1.2), m=ochre, seed=8, name="ochre_far")
    for o in R:
        k.tag(o, "rocks")

    # ---------------------------------------------------------------- grass
    olive = k.mat("olive_grass", (0.2, 0.22, 0.08), rough=0.8, spec=0.2)
    olive2 = k.mat("olive_grass2", (0.28, 0.26, 0.11), rough=0.8, spec=0.2)
    G = [k.grass((0, 1.0), (4, 2.4), n=7000, h=(0.3, 0.8), m=olive, seed=1, name="grass_near"),
         k.grass((0, 6.0), (10, 5), n=12000, h=(0.4, 1.1), m=olive2, seed=2, name="grass_mid")]
    for o in G:
        k.tag(o, "grass")

    # ---------------------------------------------------------------- Karna, armour weathered, cape streaming
    h = k.hero("karna", (0, 0.4, 0), face=-12, pose_name="stand", scale=1.0, tag_name="karna")
    A5.tint_hero(h, (0.5, 0.5, 0.5), fac=0.55, blend="SATURATION")
    bpy.context.view_layer.update()
    neck = A5.bone_world(h, "chest", tail=True)
    cloth = k.mat("uttariya", (0.42, 0.24, 0.12), rough=0.85, spec=0.2)
    c = cape(k, "cape", (neck.x, neck.y + 0.12, neck.z - 0.05), cloth, length=2.1, width=0.55, drift=(1.0, 0.5, -0.7))
    k.tag(c, "cape")

    # ---------------------------------------------------------------- fog cards (ground-hugging) facing the camera
    fog_m = A5.mist_card_mat("fog", color=(0.78, 0.8, 0.82), alpha=0.45, strength=0.9, scale=0.05)
    for i, (y, w, hh, z) in enumerate(((5, 22, 2.0, 0.6), (12, 40, 4.0, 1.2), (25, 70, 8, 2.5), (45, 140, 18, 5),
                                       (80, 260, 35, 10))):
        f = A5.flat_panel(k, f"fog{i}", w, hh, (rnd.uniform(-1, 1), y, z), tuple(cam), fog_m)
        f.visible_shadow = False

    k.light("AREA", (0, -8, 6), color=(0.85, 0.88, 0.92), energy=500, size=10, target=(0, 0, 1))
    k.camera(tuple(cam), (0.1, 0.4, 1.4), lens=38)
    k.post(mist=(8, 120, (0.75, 0.77, 0.78), 0.6), bloom=0.25, vignette=0.2, saturation=0.85, contrast=6)
