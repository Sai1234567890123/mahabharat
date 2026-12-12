"""REF-0182 (reel: blockout-to-final timelapse of a dark crimson-lit arched hall) as a Mahabharata frame: the final
lighting-lock pass of Duryodhana's hall in Hastinapura. Eye-level, symmetrical one-point view down a raised central
aisle between modular pointed-arch colonnades, a crimson canopy of hanging banners and red foliage overhead, red haze,
and a lone backlit silhouette (Duryodhana, Karna rig as stand-in, black) in the far archway's glow. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Duryodhana's hall: crimson lighting lock down the central aisle"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Modular arched stone pillars along both side colonnades", src="blender_tasks / middle_beats",
         tags=["colonnade"], min=0.12),
    dict(item="Raised central aisle walkway leading to the far arch", src="blender_tasks / middle_beats",
         tags=["aisle"], min=0.04, where="bottom"),
    dict(item="Red overhead canopy / foliage silhouette", src="middle_beats / blender_tasks", tags=["canopy"],
         min=0.04),
    dict(item="Backlit central silhouette standing in the archway", src="end_beats / atmosphere", tags=["figure"],
         min=0.003),
    dict(item="Eye-level symmetrical one-point perspective down the aisle", src="camera_angle",
         cam=dict(z_min=1.2, z_max=2.2, pitch_min=-6, pitch_max=8)),
    dict(item="High-contrast crimson rim light against cool dark stone shadows", src="lighting", visual=True),
    dict(item="Charcoal, obsidian black, crimson red and muted blush highlights", src="palette", visual=True),
    dict(item="Red atmospheric haze with soft archway bloom", src="atmosphere / vfx_elements", visual=True),
]
VISUAL = {
    5: "partial: strong crimson rims on the pillar shafts and a hard backlit silhouette, high contrast; the cool blue stone shadows are swallowed by the red mist, shadows read black-red not cool",
    6: "pass: obsidian black floor and walls, charcoal colonnades, crimson canopy and haze, blush-pink glow in the archway",
    7: "pass: dense red haze down the aisle, the far archway blooms around the lone silhouette; the opening is rectangular, not a pointed arch",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent5 as A5
    rnd = random.Random(182)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.005, 0.006), horizon=(0.03, 0.01, 0.012), ground=(0.01, 0.005, 0.005), strength=0.3)
    cam = Vector((0, -5.0, 1.7))

    stone = k.mat_noise("hall_stone", (0.18, 0.17, 0.18), (0.08, 0.08, 0.09), scale=3.0, rough=0.7, bump=0.25)
    dark = k.mat("obsidian", (0.012, 0.012, 0.014), rough=0.35, spec=0.6)
    floor_m = k.mat_noise("hall_floor", (0.05, 0.05, 0.055), (0.02, 0.02, 0.025), scale=1.5, rough=0.3, bump=0.1)
    aisle_m = k.mat_noise("aisle_stone", (0.16, 0.12, 0.12), (0.08, 0.06, 0.06), scale=2.0, rough=0.7, bump=0.1)

    # ---------------------------------------------------------------- floor, raised aisle, side colonnades
    k.box("hall_floor", (16, 50, 0.2), (0, 18, -0.15), floor_m)
    aisle = [k.box("aisle", (2.6, 44, 0.35), (0, 18, 0.175), aisle_m)]
    for sx in (-1, 1):
        aisle.append(k.box(f"aisle_edge{sx}", (0.12, 44, 0.4), (sx * 1.36, 18, 0.2), dark))
    for o in aisle:
        k.tag(o, "aisle")
    C = []
    for i in range(5):
        y = 1.0 + i * 4.2
        for sx in (-1, 1):
            C.append(k.pillar((sx * 3.4, y, 0), h=7.5, r=0.42, m=stone, bands=4, name=f"col{sx}_{i}"))
            if i < 4:
                C.append(k.arch((sx * 3.4, y, 7.5), (sx * 3.4, y + 4.2, 7.5), 1.6, 0.5, m=stone, name=f"arc{sx}_{i}",
                                pointed=0.5))
        C.append(k.arch((-3.4, y, 7.5), (3.4, y, 7.5), 2.6, 0.45, m=stone, name=f"nave_arc{i}", pointed=0.5))
    for sx in (-1, 1):                                          # outer dark walls behind the colonnades
        C.append(k.box(f"side_wall{sx}", (0.4, 44, 12), (sx * 6.6, 18, 6), dark))
    for o in C:
        k.tag(o[0] if isinstance(o, (list, tuple)) else o, "colonnade")
        if isinstance(o, (list, tuple)):
            for oo in o:
                k.tag(oo, "colonnade")
    k.box("ceiling", (16, 50, 0.4), (0, 18, 11.5), dark)

    # ---------------------------------------------------------------- far archway: glowing opening + backlit figure
    k.box("end_wall_l", (5.0, 0.6, 12), (-4.1, 19.4, 6), stone)
    k.box("end_wall_r", (5.0, 0.6, 12), (4.1, 19.4, 6), stone)
    k.box("end_wall_top", (3.4, 0.6, 5), (0, 19.4, 9.5), stone)
    k.tag(k.arch((-1.6, 19.1, 6.5), (1.6, 19.1, 6.5), 1.6, 0.5, m=stone, name="end_arch", pointed=0.6), "colonnade")
    glow = k.emission("arch_glow", (1.0, 0.16, 0.08), 6.0)
    k.box("arch_light", (3.4, 0.2, 8.5), (0, 21.0, 4.0), glow)
    h = k.hero("karna", (0, 18.3, 0.35), face=0, pose_name="stand", scale=1.3, tag_name="figure",
               silhouette=k.emission("sil_black", (0.0, 0.0, 0.0), 1.0))

    # ---------------------------------------------------------------- crimson canopy: banners + hanging red foliage
    red = k.mat("canopy_red", (0.5, 0.02, 0.03), rough=0.6, emit=(0.6, 0.02, 0.03), emit_strength=0.25)
    red2 = k.mat("canopy_red2", (0.3, 0.01, 0.02), rough=0.7)
    CA = []
    for i in range(4):
        y = 3.0 + i * 4.2
        CA.append(A5.drape(k, f"banner{i}", 6.4, 1.6, (0, y, 8.6), 0, red if i % 2 else red2, folds=7, depth=0.15))
    for i in range(70):
        x = rnd.uniform(-3.2, 3.2)
        y = rnd.uniform(0.0, 18)
        CA.append(k.sphere(f"leaf{i}", rnd.uniform(0.35, 0.7), (x, y, rnd.uniform(9.0, 10.3)), red if i % 3 else red2,
                           seg=10, scale=(1.0, 1.0, 0.6)))
    for i in range(24):                                     # hanging vines of red leaves
        x = rnd.choice((-1, 1)) * rnd.uniform(2.2, 3.1)
        y = rnd.uniform(0.5, 17)
        CA.append(k.cyl(f"vine{i}", 0.12, rnd.uniform(1.0, 2.2), (x, y, 7.2), red, seg=6, r2=0.03, rot=(180, 0, 0)))
    for o in CA:
        k.tag(o, "canopy")

    # ---------------------------------------------------------------- lights: crimson rims down the colonnades
    for i in range(3):
        y = 1.0 + i * 6.0
        for sx in (-1, 1):
            k.light("SPOT", (sx * 5.6, y, 9.0), color=(1.0, 0.12, 0.08), energy=2600, size=0.3,
                    target=(sx * 2.8, y + 2, 0.5), spot=55)
    k.light("SPOT", (0, 20.4, 6.0), color=(1.0, 0.2, 0.12), energy=2500, size=1.0, target=(0, 8, 0.5), spot=60)
    pl = k.light("POINT", (0, 17.0, 2.5), color=(1.0, 0.18, 0.1), energy=1200, size=1.0)
    pl.visible_camera = False
    pl.visible_glossy = False
    k.light("AREA", (0, -2, 6), color=(0.35, 0.45, 0.75), energy=450, size=6, target=(0, 12, 2))    # cool stone fill
    k.motes((0, 9, 3.5), (3.0, 9, 3.0), n=80, r=(0.008, 0.018), color=(1.0, 0.35, 0.3), strength=2.0, seed=2)

    k.camera(tuple(cam), (0, 18, 2.4), lens=35)
    k.post(mist=(4, 22, (0.45, 0.04, 0.05), 0.55), bloom=0.6, vignette=0.35, contrast=12, saturation=1.1)
