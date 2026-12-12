"""REF-0017 rebuild (9:16): dark-studio look-dev turntable of a horned Rakshasa warrior (a Ghatotkacha-host soldier):
crimson-terracotta skin, oxidized bronze horned helmet with curled ram horns, bronze pauldrons, cross-chest harness
with a central sun medallion, crimson dhoti, glowing red eyes; warm key + cool rim on a dark grey seamless backdrop,
on a low turntable plinth. Body is the Karna rig re-skinned (no Rakshasa rig); armour and horns are primitives."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Rakshasa warrior bronze-armour look-dev turntable"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Full-body heavy-set Rakshasa warrior at centre", src="start_beats / shot_scale", tags=["rakshasa"], min=0.08, where="center"),
    dict(item="Curled ram horns on a bronze helmet", src="blender_tasks / art_style", tags=["horns"], min=0.004),
    dict(item="Ornate bronze shoulder and chest armour with a sun medallion", src="blender_tasks / mahabharata_application", tags=["armour"], min=0.01),
    dict(item="Crimson dhoti", src="palette", tags=["dhoti"], min=0.01),
    dict(item="Turntable plinth on a dark grey look-dev backdrop", src="atmosphere / lighting", tags=["studio"], min=0.3),
    dict(item="Eye-level studio turntable angle", src="camera_angle", cam=dict(pitch_min=-10, pitch_max=6, lens_min=35, lens_max=65)),
    dict(item="Warm directional key and cool rim on a dark grey backdrop, bronze speculars", src="lighting", visual=True),
    dict(item="Aged bronze, oxidized gold/verdigris, crimson-red skin and cloth, charcoal iron, neutral grey", src="palette", visual=True),
]
VISUAL = {6: "partial: warm key from camera left and a cool rim on the bronze pauldrons and helmet over a dark grey seamless backdrop; the rim is faint on the body and bronze speculars look slightly plastic", 7: "partial: aged bronze, verdigris helmet band, oxidized gold sun medallion, crimson skin and dhoti, charcoal plinth and grey studio match; the body is the re-skinned Karna rig (not heavy-set) and the dhoti is a plain cylinder skirt"}


def build(k):
    import bpy
    import math
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.01, 0.01, 0.012), horizon=(0.015, 0.015, 0.017), strength=1.0)
    grey = k.mat("studio_grey", (0.06, 0.06, 0.065), 0.8)
    S = [k.plane("studio_floor", 30, 30, (0, 3, 0), grey),
         k.plane("studio_back", 30, 14, (0, 5, 7), grey, rot=(90, 0, 0)),
         k.cyl("turntable", 0.95, 0.12, (0, 0, 0), k.mat("turntable_m", (0.025, 0.025, 0.028), 0.4, metal=0.3), seg=48)]
    for o in S:
        k.tag(o, "studio")

    skin = k.mat_noise("rakshasa_skin", (0.22, 0.035, 0.025), (0.38, 0.08, 0.05), scale=14, rough=0.6, bump=0.25)
    h = k.hero("karna", (0, 0, 0.12), face=-25, pose_name="stand", scale=1.12, silhouette=skin)
    k.tag(h.rig, "rakshasa")
    bpy.context.view_layer.update()
    bp = lambda n, e="head": A.bone_pt(h, [n], e)
    head, crown = bp("head"), bp("head", "tail")
    chest = bp("chest") or head - Vector((0, 0, 0.35))
    print("CON REF-0017 head", tuple(round(c, 2) for c in head), "crown", tuple(round(c, 2) for c in crown),
          "chest", tuple(round(c, 2) for c in chest))
    R = h.rig.matrix_world.to_3x3().normalized()
    fwd = (R @ Vector((0, -1, 0))).normalized()
    side = (R @ Vector((1, 0, 0))).normalized()
    hl = (crown - head).length

    bronze = k.mat_noise("aged_bronze", (0.25, 0.14, 0.05), (0.55, 0.36, 0.14), scale=12, rough=0.45, metal=1.0, bump=0.5)
    verd = k.mat_noise("verdigris", (0.08, 0.22, 0.18), (0.3, 0.42, 0.3), scale=10, rough=0.7, metal=0.3, bump=0.4)
    gold = k.mat("oxidized_gold", (0.65, 0.45, 0.15), 0.35, metal=1.0)
    horn_m = k.mat_noise("horn", (0.06, 0.05, 0.04), (0.25, 0.2, 0.14), scale=20, rough=0.5, bump=0.6)

    hc = head.lerp(crown, 0.45)
    helm = k.sphere("helmet", hl * 0.42, tuple(hc + Vector((0, 0, hl * 0.12))), bronze, seg=24, scale=(1.0, 1.08, 0.8))
    band = k.torus("helmet_band", hl * 0.41, hl * 0.05, tuple(hc + Vector((0, 0, hl * 0.02))), verd, seg=48, minor=8)
    horns = []
    for sx in (-1, 1):   # ram horn: a tapering chain of beads curling out, back, down and forward
        B = []
        for i in range(22):
            t = i / 21
            a = t * 1.5 * math.pi
            r = hl * (0.42 - 0.22 * t)
            p = hc + Vector((0, 0, hl * 0.12)) + side * sx * (hl * 0.36 + hl * 0.4 * t) + Vector((0, 0, math.sin(a) * r)) \
                - fwd * (math.cos(a) * r - hl * 0.1)
            B.append(k.sphere(f"horn{sx}_{i}", hl * (0.13 - 0.1 * t), tuple(p), horn_m, seg=10))
        horns.append(k.join(B, f"horn{sx}"))
    for o in horns + [helm, band]:
        k.tag(o, "horns")

    eyes = []
    for sx in (-1, 1):
        e = head.lerp(crown, 0.3) + side * sx * hl * 0.12 + fwd * hl * 0.36
        eyes.append(k.sphere(f"eye{sx}", hl * 0.045, tuple(e), k.emission("eye_red", (1.0, 0.08, 0.02), 12.0), seg=8))
    for o in eyes:
        k.tag(o, "eyes")

    A_ = []
    for s, sx in (("L", 1), ("R", -1)):
        sh = bp(f"upper_arm_fk.{s}") or chest + side * sx * 0.2
        p = k.sphere(f"pauldron{s}", 0.15, tuple(sh + Vector((0, 0, 0.05)) + side * sx * 0.04), bronze, seg=16, scale=(1.1, 1.0, 0.7))
        A_.append(p)
        for j in range(3):
            A_.append(k.torus(f"pauldron_rim{s}{j}", 0.13 - 0.02 * j, 0.012, tuple(sh + Vector((0, 0, 0.03 + 0.04 * j)) + side * sx * 0.05),
                              gold, seg=32, minor=6))
    med_c = chest + fwd * 0.16 + Vector((0, 0, 0.06))
    med = k.cyl("sun_medallion", 0.11, 0.03, (0, 0, 0), gold, seg=32)
    med.location = med_c
    med.rotation_euler = fwd.to_track_quat("Z", "Y").to_euler()
    A_.append(med)
    for j in range(12):
        a = 2 * math.pi * j / 12
        d = side * math.cos(a) + Vector((0, 0, math.sin(a)))
        A_.append(k.ribbon(f"sun_ray{j}", [med_c + d * 0.1, med_c + d * 0.17], [0.035, 0.0], gold, up=tuple(fwd)))
    for sx in (-1, 1):   # cross straps shoulder to opposite hip
        a = chest + side * sx * 0.2 + Vector((0, 0, 0.2)) + fwd * 0.12
        b = chest - side * sx * 0.18 - Vector((0, 0, 0.42)) + fwd * 0.12
        A_.append(k.ribbon(f"strap{sx}", [a, med_c, b], [0.06, 0.06, 0.06], bronze, up=tuple(fwd)))
    belt_c = chest - Vector((0, 0, 0.47))
    A_.append(k.torus("belt", 0.2, 0.035, tuple(belt_c), bronze, seg=40, minor=8, scale=(1.1, 0.85, 1)))
    for o in A_:
        k.tag(o, "armour")
    dh = k.cyl("dhoti", 0.24, 0.55, tuple(belt_c - Vector((0, 0, 0.56))), k.mat_noise("crimson_cloth", (0.3, 0.02, 0.02),
               (0.5, 0.05, 0.04), scale=30, rough=0.85, bump=0.2), seg=24, r2=0.21)
    dh.scale = (1.1, 0.85, 1)
    sash = k.ribbon("sash", [belt_c + fwd * 0.18, belt_c + fwd * 0.22 - Vector((0, 0, 0.5))], [0.12, 0.09],
                    k.mat("sash_gold", (0.6, 0.35, 0.08), 0.5, metal=0.4), up=tuple(fwd))
    k.tag(dh, "dhoti"); k.tag(sash, "dhoti")

    k.light("AREA", (-2.8, -2.6, 3.4), color=(1.0, 0.78, 0.55), energy=650, size=1.5, target=tuple(chest))   # warm key
    k.light("AREA", (2.4, 2.2, 2.6), color=(0.55, 0.7, 1.0), energy=500, size=1.0, target=tuple(chest))    # cool rim
    k.light("AREA", (2.8, -2.4, 1.2), color=(0.6, 0.7, 0.9), energy=60, size=2.0, target=tuple(chest))    # faint fill
    k.tag(k.motes((0, 0.5, 1.2), (1.5, 1.0, 1.2), n=50, r=(0.002, 0.005), color=(0.8, 0.75, 0.7), strength=0.6, seed=3), "dust")

    k.camera((0.5, -4.6, 1.15), (0, 0, 1.08), lens=50)
    k.post(bloom=0.4, bloom_threshold=1.2, vignette=0.35, saturation=1.0, contrast=10)
