"""CON-0212 Nocturnal folkloric ritual two-shot: towering palm-frond mudi headdresses amid cyan & crimson smoke."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Towering Mudi Headdresses in Neon Ritual Smoke"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two towering pitch-black robed ritual figures from torso up", src="description / lighting", tags=["figures"], min=0.06),
    dict(item="Tall ornate vertical palm-frond mudi headdresses crowning both figures", src="description / camera", tags=["headdresses"], min=0.05, where="upper_half"),
    dict(item="Split neon cyan-emerald and hot crimson-magenta smoke plumes", src="lighting_plan", tags=["smoke"], min=0.14),
    dict(item="Glowing red embers and dark temple forest ground", src="lighting_plan / style", tags=["embers"], min=0.002),
    dict(item="Slight low-angle heroic framing magnifying vertical crown height", src="camera_plan", cam=dict(lens_max=34, pitch_min=6)),
    dict(item="Neon cyan-emerald vs hot crimson-magenta volumetric-style split backlighting", src="lighting_plan", visual=True),
    dict(item="Sacred-folkloric dark-fantasy fever dream palette", src="style / palette", visual=True),
]
VISUAL = {
    5: "pass: hard split of saturated cyan-emerald plumes on the left and crimson-magenta on the right behind two pitch-black silhouettes, with pure black gaps and ember flecks; the plumes are soft-edged emissive lobes rather than true volumetric smoke and the coloured rims on the robes are faint",
    6: "partial: towering black figures with ember eyes under tall pierced palm-frond mudi crowns (gold and crimson bead rings, pale frond spokes) read as a folkloric fever dream at thumbnail size; the second figure is a primitive robe build, there is no visible temple/forest ground, and the embers are a little large and evenly scattered",
}


def _mudi_crown(k, loc, gold_m, crim_m, idx):
    parts = [
        k.cyl(f"mudi_base_{idx}", 0.18, 0.28, (0, 0, 0), gold_m, seg=14, r2=0.24),
        k.disc(f"mudi_fan_{idx}", 0.56, (0, 0.08, 0.48), crim_m, rot=(90, 0, 0), seg=24),
        k.torus(f"mudi_rim_{idx}", 0.56, 0.04, (0, 0.08, 0.48), gold_m, rot=(90, 0, 0), seg=32, minor=6),
        k.cyl(f"mudi_spire_{idx}", 0.14, 0.72, (0, 0.05, 0.65), gold_m, seg=12, r2=0.03),
    ]
    for j in range(7):
        a = math.radians(-60 + j * 20)
        parts.append(k.box(f"mudi_frond_{idx}_{j}", (0.04, 0.03, 0.48),
                           (math.sin(a) * 0.52, 0.08, 0.48 + math.cos(a) * 0.52), gold_m, rot=(0, math.degrees(a), 0)))
    c = k.join(parts, f"mudi_{idx}")
    c.location = loc
    return c


def _second_ritual_figure(k, loc, robe_m, eye_m):
    parts = [
        k.cyl("rf_robe", 0.42, 1.35, (0, 0, 0), robe_m, seg=14, r2=0.28),
        k.sphere("rf_chest", 0.34, (0, 0, 1.42), robe_m, seg=12, scale=(1.25, 0.75, 1.1)),
        k.sphere("rf_head", 0.16, (0, -0.02, 1.86), robe_m, seg=12),
        k.sphere("rf_eyeL", 0.024, (-0.05, -0.16, 1.88), eye_m, seg=8),
        k.sphere("rf_eyeR", 0.024, (0.05, -0.16, 1.88), eye_m, seg=8),
    ]
    f = k.join(parts, "ritual_fig2")
    f.location = loc
    f.rotation_euler = (0, 0, math.radians(22))
    return f


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent3
    rnd = random.Random(212)
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.004, 0.004, 0.008), horizon=(0.012, 0.008, 0.016), ground=(0.004, 0.004, 0.005), strength=0.3)
    k.ground(size=120, c1=(0.01, 0.01, 0.012), c2=(0.025, 0.02, 0.022), scale=1.5, rough=0.92, bump=0.3)

    pitch = k.emission("obsidian_robe", (0.004, 0.004, 0.006), 1.0)
    gold_m = k.mat("mudi_gold", (0.7, 0.42, 0.1), rough=0.35, metal=0.9)
    crim_m = k.mat("mudi_crim", (0.55, 0.03, 0.04), rough=0.45)
    frond_m = k.mat("mudi_frond", (0.82, 0.7, 0.38), rough=0.6, emit=(0.95, 0.78, 0.42), emit_strength=0.7)
    eye_m = k.emission("glow_eyes", (1.0, 0.12, 0.05), 18.0)

    # figure 1: rigged hero as a pitch-black silhouette with ember eyes; figure 2: primitive robed figure
    f1 = k.hero("karna", (-0.75, 1.8, 0.0), face=-14, pose_name="stand", tag_name="figures", silhouette=pitch)
    f1.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    hd = (f1.rig.matrix_world @ f1.pb["head"].matrix).translation
    for sx in (-1, 1):
        k.tag(k.sphere(f"f1_eye{sx}", 0.016, (hd.x + sx * 0.04, hd.y - 0.12, hd.z + 0.08), eye_m, seg=8), "figures")
    k.tag(_second_ritual_figure(k, (0.95, 2.1, 0.0), pitch, eye_m), "figures")

    # tall pierced palm-frond mudi crowns standing behind each head (bottom at the shoulders, face stays clear)
    for i, (cx, cy, z0, face) in enumerate([(hd.x, hd.y + 0.2, hd.z - 0.32, -14), (0.95 + 0.05, 2.1 + 0.25, 1.4, 22)]):
        c = a1.mudi_crown(k, 1.1, 1.45, gold_m, crim_m, frond_m, name=f"mudi{i}", seed=212 + i)
        c.location = (cx, cy, z0)
        c.rotation_euler = (0, 0, math.radians(face))
        k.tag(c, "headdresses")

    # split smoke: many tall overlapping plume lobes, cyan-emerald left, crimson-magenta right, dark gaps between
    cyan_sm = [k.glow_falloff(f"smoke_cyan{j}", c, st, 1.6) for j, (c, st) in
               enumerate([((0.03, 0.85, 0.6), 1.1), ((0.05, 0.6, 0.75), 0.8)])]
    mag_sm = [k.glow_falloff(f"smoke_mag{j}", c, st, 1.6) for j, (c, st) in
              enumerate([((0.95, 0.04, 0.32), 1.1), ((0.85, 0.08, 0.12), 0.8)])]
    for i in range(44):
        left = i % 2 == 0
        sx = rnd.uniform(-4.2, -0.3) if left else rnd.uniform(0.3, 4.2)
        r = rnd.uniform(0.22, 0.6)
        sp = k.sphere(f"nsmoke_{i}", r, (sx, rnd.uniform(3.6, 6.5), rnd.uniform(0.3, 3.4)),
                      rnd.choice(cyan_sm if left else mag_sm), seg=14, scale=(1.0, 0.7, rnd.uniform(1.5, 3.2)))
        sp.rotation_euler = (0, math.radians(rnd.uniform(-30, 30)), 0)
        sp.visible_shadow = False
        k.tag(sp, "smoke")

    em = k.motes((0.0, 2.6, 1.6), (2.8, 1.2, 1.4), n=130, r=(0.01, 0.024), color=(1.0, 0.38, 0.08), strength=12.0, seed=11)
    k.tag(em, "embers")

    # split neon rims on the black robes + low ember glow
    for x, col in ((-2.4, (0.1, 0.95, 0.7)), (2.4, (1.0, 0.12, 0.45))):
        L = k.light("AREA", (x, 4.0, 2.4), color=col, energy=1400, size=2.0, target=(-x * 0.3, 2.0, 1.8))
        L.visible_camera = False
    k.light("POINT", (0.1, 1.2, 0.4), color=(1.0, 0.35, 0.08), energy=60, size=0.3).visible_camera = False

    k.camera((0.1, -1.9, 0.95), (0.1, 2.0, 1.95), lens=30)
    k.post(mist=(6, 30, (0.02, 0.01, 0.03), 0.3), bloom=0.5, bloom_threshold=1.0, contrast=12, vignette=0.4, saturation=1.15)
