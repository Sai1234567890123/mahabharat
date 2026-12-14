"""CON-0049 Alambusha / Rakshasa Commander Armor Kit: studio turntable + nocturnal firelight check of oxidized-bronze
cross-chest harness with central medallion, asymmetric pauldron, horned helm, and crimson waist sash. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Alambusha / Rakshasa Commander Armor Kit"
# commander min 0.05: a full-body standing figure with horns and plinth in 16:9 covers ~5-6 %
CHECKLIST = [
    dict(item="Rakshasa commander figure, crimson skin and dhoti, full body", src="description / palette", tags=["commander"], min=0.05, where="center"),
    dict(item="Oxidized-bronze cross-chest harness, medallion, pauldron, horned helm", src="description / assets", tags=["armor"], min=0.012, where="center"),
    dict(item="Crimson waist sash", src="description", tags=["sash"], min=0.002),
    dict(item="Dark studio turntable plinth grounding the figure", src="camera / set", tags=["plinth"], min=0.015),
    dict(item="Eye-level / slightly low studio turntable camera", src="camera", cam=dict(lens_min=35, lens_max=60)),
    dict(item="Warm key + cool rim and brazier firelight on rough verdigris bronze over a dark grey backdrop", src="lighting / style", visual=True),
    dict(item="Fearsome earthy physical weight, anti-plastic realism, glowing red eyes", src="story / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "pass: dark grey lookdev backdrop with a soft light pool, warm key from front-left and a brazier whose layered flame tongues read as fire; the hammered bronze shows teal verdigris in its recesses and catches warm edges, with a cool rim on the right shoulder (the cool rim is still subtle)",
    6: "partial: crimson-skinned, horned commander in a fitted cross-chest harness, carved medallion and spiked pauldron reads as solid, weighty armour at thumbnail size, full figure framed with headroom; the red eyes are too small to glow at this size and the pose is the neutral fitting check, not a snarl",
}


def build(k):
    import math
    import bpy
    import _agent1 as a1
    from moves import arm
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.022, 0.026), horizon=(0.03, 0.032, 0.036), ground=(0.015, 0.015, 0.017), strength=0.5)

    # commander first: the armour helper ray-casts the posed body
    h = k.hero("karna", (0.0, 0.0, 0.0), face=0, pose_name="stand", scale=1.0, tag_name="commander")
    arm(h, "L", (0.42, -0.05, -0.9), (0.3, -0.45, -0.85), (0.25, -0.5, -0.8))
    arm(h, "R", (0.42, -0.05, -0.9), (0.3, -0.45, -0.85), (0.25, -0.5, -0.8))
    h.fingers("L", 85); h.fingers("R", 85)
    h.turn("head", "X", -6, keep=True)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    a1.tint_hero(h, (0.55, 0.04, 0.03), fac=0.8, blend="COLOR")

    bronze_m = a1.bronze_verdigris("rak_bronze", bronze=(0.42, 0.25, 0.10), verd=(0.13, 0.36, 0.30), amount=0.62,
                                   rough=(0.38, 0.9), hammer=26.0)
    sash_m = k.mat_noise("rak_sash", (0.36, 0.02, 0.03), (0.58, 0.05, 0.05), scale=30.0, rough=0.85, bump=0.5)
    horn_m = k.mat_noise("rak_horn", (0.16, 0.12, 0.09), (0.42, 0.34, 0.25), scale=14.0, rough=0.5, bump=0.5)
    eye_m = k.emission("rak_eye", (1.0, 0.08, 0.02), 30.0)
    parts, eyes = a1.fitted_rakshasa_kit(k, h, bronze_m, sash_m, horn_m, eye_m, name="alambusha")
    for o in parts:
        k.tag(o, "sash" if ("_sash" in o.name or "_tail" in o.name) else "armor")
    for e in eyes:
        k.tag(e, "armor")

    # studio: dark grey floor, cyclorama wall with a soft light pool, turntable
    floor_m = k.mat_noise("studio_floor", (0.05, 0.05, 0.055), (0.08, 0.08, 0.085), scale=3.0, rough=0.7, bump=0.1)
    k.plane("studio_floor", 40, 40, (0, 0, -0.001), floor_m)
    wall_m = k.mat_noise("studio_wall", (0.07, 0.07, 0.075), (0.1, 0.1, 0.105), scale=2.0, rough=0.95, bump=0.05)
    k.plane("cyc_wall", 30, 12, (0, 4.0, 6.0), wall_m, rot=(90, 0, 0))
    tt_m = k.mat("turntable", (0.03, 0.03, 0.032), rough=0.45, spec=0.4)
    rim_m = k.mat("turntable_rim", (0.35, 0.22, 0.1), rough=0.35, metal=0.9)
    k.tag(k.cyl("turntable", 0.85, 0.12, (0, 0, -0.12), tt_m, seg=64), "plinth")
    k.tag(k.torus("turntable_rim", 0.85, 0.012, (0, 0, 0.0), rim_m, seg=96, minor=6), "plinth")
    k.tag(k.cyl("turntable_foot", 0.95, 0.06, (0, 0, -0.06), tt_m, seg=64), "plinth")
    for o in bpy.data.objects:
        if o.name.startswith("turntable"):
            o.location.z += 0.12
    h.rig.location.z += 0.12
    for o in parts + eyes:
        o.location.z += 0.12

    # brazier (night firelight practical), screen left
    iron_m = k.mat("brazier_iron", (0.05, 0.045, 0.04), rough=0.6, metal=0.7)
    bx, by = -1.55, 0.7
    for i in range(3):
        a = 2.1 * i
        k.cyl(f"brazier_leg{i}", 0.02, 0.95, (bx + 0.22 * math.cos(a), by + 0.22 * math.sin(a), 0), iron_m, seg=8)
    k.cyl("brazier_bowl", 0.3, 0.16, (bx, by, 0.88), iron_m, seg=24, r2=0.18)
    coal_m = k.emission("coals", (1.0, 0.22, 0.04), 3.0)
    k.cyl("brazier_coals", 0.27, 0.02, (bx, by, 1.02), coal_m, seg=24)
    # flame: layered tapered emissive tongues (not glow blobs), hot core low, deep orange tips
    tongue_c = [k.glow_falloff("flame_tip", (1.0, 0.3, 0.04), 1.5, 1.3), k.glow_falloff("flame_mid", (1.0, 0.52, 0.12), 1.6, 1.5),
                k.glow_falloff("flame_core", (1.0, 0.8, 0.45), 1.6, 1.6)]
    import random as _r
    fr = _r.Random(49)
    for i in range(16):
        layer = 0 if i < 8 else (1 if i < 13 else 2)
        rr = (0.14, 0.1, 0.07)[layer] * fr.uniform(0.7, 1.2)
        hh = (0.55, 0.38, 0.2)[layer] * fr.uniform(0.7, 1.15)
        a = fr.uniform(0, 6.283)
        d = fr.uniform(0.0, 0.16 if layer == 0 else 0.08)
        t = k.cyl(f"flame{i}", rr, hh, (bx + d * math.cos(a), by + d * math.sin(a), 1.02), tongue_c[layer], r2=0.0,
                  rot=(fr.uniform(-18, 18), fr.uniform(-18, 18), 0), seg=16)
        t.visible_shadow = False
    a1.embers(k, (bx, by, 1.75), (0.3, 0.3, 0.35), n=9, strength=2.5, length=(0.03, 0.06), width=(0.006, 0.012))
    fire = k.light("POINT", (bx, by, 1.35), color=(1.0, 0.45, 0.12), energy=260, size=0.25)
    fire.visible_camera = False

    # lookdev lights: warm key front-left, cool rim back-right, firelight rim back-left, light pool on the wall
    k.light("AREA", (-2.2, -2.6, 2.7), color=(1.0, 0.82, 0.62), energy=380, size=1.6, target=(0.0, 0.0, 1.3))
    k.light("AREA", (2.0, 1.6, 2.3), color=(0.45, 0.65, 1.0), energy=1200, size=1.0, target=(0.0, 0.0, 1.4))
    k.light("AREA", (-1.4, 1.5, 1.6), color=(1.0, 0.42, 0.1), energy=420, size=0.8, target=(0.0, 0.0, 1.4))
    k.light("SPOT", (0.4, 1.2, 3.8), color=(0.75, 0.78, 0.85), energy=900, size=0.5, target=(0.2, 4.0, 1.6), spot=60, blend=0.9)

    k.camera((0.25, -4.55, 0.82), (0.0, 0.0, 1.2), lens=40)
    k.post(bloom=0.35, bloom_threshold=1.0, vignette=0.35, contrast=12, grain=0.02)
