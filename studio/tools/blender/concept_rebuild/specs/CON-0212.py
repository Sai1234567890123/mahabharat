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
    5: "pass: the frame splits into neon cyan-emerald plumes behind the left figure and hot crimson-magenta behind the right, rim-lighting both pitch-black silhouettes",
    6: "partial: obsidian figures under crimson-gold mudi crowns with red eyes and drifting embers give the ritual fever-dream mood, but the smoke is soft glowing blobs rather than real volumetric plumes and there is no temple set",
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
    import _agent3
    rnd = random.Random(212)
    k.render_setup(samples=20, style="3d", exposure=-0.15)
    k.world_sky(zenith=(0.01, 0.01, 0.02), horizon=(0.04, 0.02, 0.05), ground=(0.008, 0.008, 0.01), strength=0.35)
    k.ground(size=120, c1=(0.015, 0.015, 0.02), c2=(0.04, 0.03, 0.035), scale=1.5, rough=0.92, bump=0.3)

    pitch = k.silhouette_mat("obsidian_robe", (0.012, 0.012, 0.015))
    gold_m = k.mat("mudi_gold", (0.65, 0.42, 0.10), rough=0.3, metal=0.9)
    crim_m = k.mat("mudi_crim", (0.48, 0.04, 0.06), rough=0.45, metal=0.4)
    eye_m = k.emission("glow_eyes", (1.0, 0.15, 0.08), 14.0)

    # Figure 1 (Karna in dark obsidian robes + glowing crimson eyes) + towering mudi crown
    f1 = k.hero("karna", (-0.95, 1.8, 0.0), face=-16, pose_name="stand", tag_name="figures", silhouette=pitch)
    f1.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    k.tag(_second_ritual_figure(k, (1.05, 2.2, 0.0), pitch, eye_m), "figures")
    k.tag(_mudi_crown(k, (-0.95, 1.82, 1.82), gold_m, crim_m, 1), "headdresses")
    k.tag(_mudi_crown(k, (1.05, 2.22, 1.98), gold_m, crim_m, 2), "headdresses")

    # Split neon cyan-emerald (left) & crimson-magenta (right) backlit smoke plumes
    cyan_sm = k.glow_falloff("smoke_cyan", (0.02, 0.85, 0.55), 0.8, 1.6)
    mag_sm = k.glow_falloff("smoke_mag", (0.95, 0.03, 0.35), 0.8, 1.6)
    for i in range(36):
        left = i < 18
        sx = rnd.uniform(-4.5, -0.1) if left else rnd.uniform(0.1, 4.5)
        m = cyan_sm if left else mag_sm
        sp = k.sphere(f"nsmoke_{i}", rnd.uniform(0.6, 1.3), (sx, rnd.uniform(3.6, 7.0), rnd.uniform(0.3, 4.6)),
                      m, seg=12, scale=(1.1, 0.6, 1.3))
        sp.visible_shadow = False
        k.tag(sp, "smoke")

    em = k.motes((0.0, 1.6, 1.6), (2.8, 1.5, 1.5), n=140, r=(0.008, 0.022), color=(1.0, 0.38, 0.08), strength=14.0, seed=11)
    k.tag(em, "embers")

    # Split neon backlight + warm chest ember glow
    k.light("AREA", (-2.6, 4.5, 2.5), color=(0.15, 0.95, 0.75), energy=2600, size=3.0, target=(-0.8, 1.8, 1.8))
    k.light("AREA", (2.6, 4.5, 2.5), color=(1.0, 0.16, 0.48), energy=2600, size=3.0, target=(0.8, 2.0, 1.8))
    k.light("POINT", (0.0, 0.6, 1.1), color=(1.0, 0.35, 0.08), energy=180, size=0.4)

    k.camera((0.2, -3.6, 1.15), (0.05, 2.0, 1.95), lens=28)
    k.post(mist=(6, 30, (0.03, 0.015, 0.04), 0.4), bloom=0.6, bloom_threshold=0.85, contrast=14, vignette=0.42)
