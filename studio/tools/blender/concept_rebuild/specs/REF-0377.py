"""REF-0377 Karna's moonlit solitude (vertical reel, live-action drama, quiet beat): a gentle eye-level medium shot of
Karna standing with hands folded in namaste beside a carved arched window, a translucent blush-gold gossamer veil
catching warm lamp light on one side while deep indigo moonlight and a pale moon fill the night sky through the arch,
dark garden foliage beyond."""
TITLE = "Karna in namaste by a moonlit arch and translucent veil"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna medium shot, hands folded in namaste", src="end_beats / shot_scale", tags=["karna"], min=0.08),
    dict(item="Translucent pink-gold veil", src="start_beats / blender_tasks", tags=["veil"], min=0.04),
    dict(item="Arch beside him", src="start_beats", tags=["arch"], min=0.04),
    dict(item="Moon in the indigo night sky", src="middle_beats / end_beats", tags=["moon"], min=0.002),
    dict(item="Soft foliage backdrop", src="blender_tasks / palette", tags=["foliage"], min=0.02),
    dict(item="Gentle eye-level medium shot, locked off", src="camera_angle", cam=dict(z_min=1.1, z_max=1.9, pitch_min=-8, pitch_max=8)),
    dict(item="Deep indigo moonlight vs warm golden veil glow", src="lighting", visual=True),
    dict(item="Palette amber/blush veil, lavender-blue, midnight indigo, cream shawl; tender, reverent", src="palette / atmosphere", visual=True),
]
VISUAL = {6: "pass: deep indigo night and a pale moon behind the arch, cool rim on Karna's shoulders, warm lamp glow through the blush veil; his bowed face stays too dark",
          7: "partial: blush/amber veil, lavender-indigo sky, dark foliage, tender namaste read; no cream shawl (a ribbon shawl read as a flat card, removed), the pointed arch head renders as a grey hood, and it is one beat of the four moods (no fades/collage)"}


def build(k):
    import math, random
    import bpy
    from mathutils import Vector
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses3(k)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.01, 0.04), horizon=(0.05, 0.05, 0.14), ground=(0.01, 0.01, 0.02), strength=1.0, stars=0.3)
    k.ground(c1=(0.05, 0.045, 0.05), c2=(0.09, 0.08, 0.09), scale=1.0)
    stone = k.mat_noise("sandstone_night", (0.2, 0.17, 0.15), (0.28, 0.24, 0.2), scale=3, rough=0.8)
    # back wall with an arched window opening (behind and to the right of Karna)
    k.box("wall_l", (4, 0.5, 6), (-2.0, 3.0, 3), stone)
    k.box("wall_r", (4, 0.5, 6), (4.8, 3.0, 3), stone)
    A_ = [k.arch((0.0, 2.75, 3.4), (2.8, 2.75, 3.4), 1.2, 0.35, stone, name="win_arch", pointed=1.0)]
    for s in (0.0, 2.8):
        A_.append(k.pillar((s, 2.75, 0.9), h=2.5, r=0.18, m=stone, bands=3, name=f"win_col{s}"))
    A_ += [k.box("wall_top", (2.8, 0.5, 2.2), (1.4, 3.0, 4.9), stone), k.box("sill", (3.0, 0.7, 0.9), (1.4, 3.0, 0.45), stone)]
    for o in A_:
        k.tag(o, "arch")
    # moon + garden foliage beyond the arch
    mn = k.sphere("moon", 1.6, (4.5, 60, 13), k.emission("moon_m", (0.85, 0.88, 1.0), 6.0), seg=24)
    k.tag(mn, "moon")
    k.tag(k.halo((4.5, 59, 13), 4.0, color=(0.55, 0.6, 1.0), strength=1.2, face_to=(0, -4, 1.5), rings=0, name="moon_glow"), "moon")
    leaf = k.mat_noise("night_leaf", (0.02, 0.04, 0.05), (0.05, 0.08, 0.09), scale=5, rough=0.8)
    bark = k.mat("night_bark", (0.03, 0.03, 0.035), 0.9)
    for i, (x, y, hh) in enumerate(((-1.5, 12, 7), (5.5, 16, 9), (2.0, 22, 8))):
        t, c = k.tree((x, y, 0), h=hh, trunk_r=0.3, canopy_r=3.2, bark=bark, leaf=leaf, seed=i, canopy_blobs=9)
        k.tag(t, "foliage"); k.tag(c, "foliage")
    # translucent blush-gold veil hanging to Karna's left (frame left), lit by a lamp behind it
    vm = bpy.data.materials.new("veil")
    nt = vm.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1.0, 0.62, 0.45, 1)
    b.inputs["Roughness"].default_value = 0.6
    b.inputs["Transmission Weight"].default_value = 0.6
    b.inputs["Alpha"].default_value = 0.55
    b.inputs["Emission Color"].default_value = (1.0, 0.55, 0.3, 1)
    b.inputs["Emission Strength"].default_value = 0.25
    V = [A.drape(k, f"veil{i}", 1.2, 4.6, (-1.6 + i * 0.5, 1.2 + i * 0.3, 0.0), 8 * i, vm, folds=5, depth=0.12) for i in range(3)]
    for o in V:
        o.visible_shadow = False
        k.tag(o, "veil")
    k.light("POINT", (-2.3, 2.0, 1.6), (1.0, 0.55, 0.22), 120, 0.2)        # oil lamp behind the veil
    k.cyl("lamp_stand", 0.05, 1.4, (-2.3, 2.0, 0), k.mat("brass", (0.6, 0.4, 0.15), 0.3, metal=1.0), seg=8)
    k.sphere("lamp_flame", 0.04, (-2.3, 2.0, 1.48), k.emission("flame", (1.0, 0.6, 0.2), 30), seg=8)
    # Karna in namaste, cream shawl
    ka = k.hero("karna", (0.4, 0.5, 0), face=-10, pose_name="namaste")
    A.slim(ka, 1)
    hd = A.bone_world(ka, "head")
    # moonlight: cool indigo key from the window side, warm lamp kiss from the veil side
    k.light("AREA", (2.5, 2.0, 3.5), (0.45, 0.5, 1.0), 250, 2.5, target=tuple(hd))
    k.sun(azimuth=200, elevation=30, color=(0.4, 0.45, 0.9), strength=0.6)
    k.light("AREA", (-1.2, -1.6, 2.2), (1.0, 0.68, 0.45), 90, 1.0, target=tuple(hd))
    k.camera((0.2, -3.6, 1.5), (0.6, 2, 1.35), lens=40)
    k.post(bloom=0.4, bloom_threshold=0.9, contrast=8, vignette=0.4, grain=0.03)
