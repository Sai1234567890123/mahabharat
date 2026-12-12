"""REF-0381 Karna Surya-tej golden Kavach-Kundal hero reveal (9:16 vertical painterly/3D concept reveal): dark-lit
hero front reveal of crowned golden-armored Karna holding a golden spear with faint solar eye glow and crimson sash
against deep violet-black twilight shadow."""
import math

TITLE = "Karna Surya-tej reveal: golden Kavach-Kundal armor & spear in dark violet"
TARGET_CELL = (9, 7)
CHECKLIST = [
    dict(item="Crowned Karna in full-torso front hero pose", src="end_beats / shot_scale", tags=["karna"], min=0.10, where="center"),
    dict(item="Radiant metallic gold Kavach-Kundal chest armor and solar sunburst", src="blender_tasks / palette", tags=["kavach_armor"], min=0.03),
    dict(item="Ornate golden war spear held upright beside Karna", src="blender_tasks", tags=["spear"], min=0.015),
    dict(item="Deep violet-black atmospheric backdrop with warm gold rim light", src="lighting / palette", tags=["backdrop"], min=0.25),
    dict(item="Slight low-angle heroic medium-full reveal", src="camera_angle", cam=dict(z_min=0.9, z_max=1.8, pitch_min=-2, pitch_max=10)),
    dict(item="Crisp rim-lit metallic gold armor and subtle solar eye glow against deep violet-black", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k)

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.01, 0.04), horizon=(0.08, 0.04, 0.12), ground=(0.015, 0.01, 0.025), strength=0.6)

    # Deep violet-black backdrop & dark ground
    bd = k.plane("violet_bd", 14.0, 16.0, (0.0, 5.5, 2.2),
                 A.gradient_emit("v_dark", (0.03, 0.015, 0.05), (0.01, 0.006, 0.02), 0.9, axis="Y", lo=-7, hi=7),
                 rot=(90, 0, 0))
    fl = k.plane("dark_fl", 30.0, 30.0, (0.0, 2.0, 0.0), k.mat("v_fl", (0.025, 0.015, 0.035), 0.7))
    k.tag(bd, "backdrop")
    k.tag(fl, "backdrop")

    # Crowned Karna in metallic gold armor & crimson sash holding upright spear
    gold_arm = k.mat("kavach_gold", (0.92, 0.68, 0.18), rough=0.22, metal=0.94)
    crim_sash = k.mat("k_crim", (0.64, 0.05, 0.06), rough=0.58)
    ka = k.hero("karna", (0.0, 0.6, 0.0), 0, "hold_staff", tag_name="karna", silhouette=gold_arm)
    A.slim(ka, 1)
    k.tag(A.drape(k, "k_sash", 0.68, 0.95, (0.0, 0.70, 0.05), 0, crim_sash, folds=5, depth=0.05), "karna")

    # Radiant solar Kavach chest emblem & glowing Surya eyes
    sun_em = k.emission("surya_plate", (1.0, 0.76, 0.20), 6.5)
    kav = k.join([
        k.disc("kav_sun", 0.13, (0.0, 0.43, 1.38), sun_em, rot=(90, 0, 0), seg=24),
        k.torus("kav_rim", 0.18, 0.02, (0.0, 0.43, 1.38), gold_arm, rot=(90, 0, 0), seg=32, minor=6),
    ], "kavach_armor")
    k.tag(kav, "kavach_armor")

    hw = A.bone_world(ka, "head")
    eye_fire = k.emission("eye_tej", (1.0, 0.42, 0.06), 10.0)
    for ex in (-0.035, 0.035):
        ef = k.sphere(f"efire{ex}", 0.016, (hw.x + ex, hw.y - 0.11, hw.z + 0.02), eye_fire, seg=6)
        k.tag(ef, "kavach_armor")

    # Upright golden Shakti spear beside Karna
    sp = k.join([
        k.cyl("spear_shaft", 0.024, 2.25, (-0.42, 0.46, 0.05), gold_arm, seg=12),
        k.cyl("spear_tip", 0.055, 0.35, (-0.42, 0.46, 2.30), k.emission("sp_tip", (1.0, 0.84, 0.32), 6.0), seg=8, r2=0.0),
    ], "shakti_spear")
    k.tag(sp, "spear")

    # Warm golden rim + subtle violet fill
    k.light("AREA", (1.6, 1.4, 2.6), (1.0, 0.74, 0.24), 480, 1.2, target=(0.0, 0.6, 1.4))
    k.light("AREA", (-1.5, -2.0, 2.2), (1.0, 0.78, 0.38), 280, 1.8, target=(0.0, 0.6, 1.4))
    k.light("AREA", (0.0, 2.2, 2.4), (0.45, 0.25, 0.85), 220, 2.0, target=(0.0, 0.6, 1.4))

    k.camera((0.0, -3.8, 1.35), (0.0, 0.5, 1.45), lens=42)
    k.post(bloom=0.55, bloom_threshold=0.9, contrast=10, saturation=1.18, vignette=0.30)
