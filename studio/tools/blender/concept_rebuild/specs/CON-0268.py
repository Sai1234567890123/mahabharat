"""CON-0268 Patron-deity spectral avatar manifestation (Bhima-Vayu / Arjuna-Shiva / Draupadi-Kali): full-body
dark-skinned foreground warrior holding a blazing golden trishul centered between distant temple shikharas, backed
by a towering translucent ten-armed electric-cyan spectral avatar against a fiery sunset horizon."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Hero with Golden Trishul Backed by Ten-Armed Spectral Avatar"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Foreground dark-skinned hero in crimson silk centered in frame", src="original_shot_description / lighting_plan", tags=["warrior"], min=0.05, where="center"),
    dict(item="Glowing golden trishul held by the foreground hero", src="lighting_plan", tags=["trishul"], min=0.004),
    dict(item="Towering translucent ten-armed electric-cyan spectral avatar behind him", src="original_shot_description / lighting_plan", tags=["avatar"], min=0.10, where="upper_half"),
    dict(item="Distant temple shikharas flanking the hero and avatar", src="original_shot_description", tags=["temples"], min=0.04),
    dict(item="Stone temple courtyard ground with electric-cyan shockwave ring", src="vfx_elements", tags=["ground"], min=0.08),
    dict(item="Symmetrical low-angle hero framing", src="camera_plan", cam=dict(z_max=1.3, pitch_min=10)),
    dict(item="Electric-cyan bioluminescent astral stand + glowing golden trishul + crimson silk against fiery sunset orange embers", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(268)
    k.render_setup(samples=18, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.025, 0.035, 0.08), horizon=(0.88, 0.34, 0.08), ground=(0.04, 0.02, 0.02), strength=1.25,
                sun_dir=(0, 0.95, 0.15), sun_color=(1.0, 0.45, 0.12), sun_glow=1.4, glow_size=0.45)
    k.sun(azimuth=180, elevation=10, color=(1.0, 0.48, 0.14), strength=3.0, angle=6)
    k.ground(size=250, c1=(0.04, 0.035, 0.04), c2=(0.12, 0.08, 0.06), scale=0.5, bump=0.5)
    # flanking distant Nagara temple shikharas
    stone_m = k.mat_noise("ruin_stone", (0.12, 0.08, 0.06), (0.24, 0.15, 0.1), scale=0.8, rough=0.85, bump=0.5)
    tmps = [
        k.spire((-9.5, 24.0, 0), h=20.0, r=3.6, m=stone_m, tiers=9, name="shikhara_l"),
        k.spire((9.5, 24.0, 0), h=20.0, r=3.6, m=stone_m, tiers=9, name="shikhara_r"),
        k.box("courtyard_steps", (14.0, 3.0, 0.5), (0, 6.5, 0.25), stone_m),
    ]
    for o in tmps:
        k.tag(o, "temples")
    # foreground warrior (dark charcoal-indigo skin, crimson silk cape) holding blazing golden trishul
    dark_skin = k.mat("charcoal_indigo", (0.04, 0.045, 0.08), rough=0.42, metal=0.15)
    k.hero("krishna", (0.0, 0.6, 0.0), 0, "braced", scale=1.02, tag_name="warrior", silhouette=dark_skin)
    crim_m = k.mat("crimson_silk", (0.48, 0.03, 0.04), rough=0.45)
    cape = a4.drape(k, -0.45, 0.45, 1.48, 1.35, 0.82, crim_m, folds=6, depth=0.06, name="hero_crimson")
    k.tag(cape, "warrior")
    # glowing golden trishul held diagonally across the warrior
    tr_m = k.mat("trishul_gold", (1.0, 0.72, 0.16), rough=0.2, metal=0.9, emit=(1.0, 0.68, 0.12), emit_strength=6.0)
    shaft = k.cyl("tr_shaft", 0.024, 2.35, (-0.35, 0.12, 0.1), tr_m, seg=12, rot=(10, 26, 0))
    head_base = Vector((0.68, 0.52, 2.18))
    cross = k.box("tr_cross", (0.34, 0.04, 0.04), tuple(head_base), tr_m, rot=(10, 26, 0))
    pr_c = k.cyl("tr_prong_c", 0.022, 0.42, tuple(head_base), tr_m, seg=8, r2=0.002, rot=(10, 26, 0))
    pr_l = k.cyl("tr_prong_l", 0.018, 0.34, tuple(head_base + Vector((-0.14, -0.02, 0.06))), tr_m, seg=8, r2=0.002, rot=(10, 12, 0))
    pr_r = k.cyl("tr_prong_r", 0.018, 0.34, tuple(head_base + Vector((0.14, 0.02, -0.04))), tr_m, seg=8, r2=0.002, rot=(10, 40, 0))
    for o in (shaft, cross, pr_c, pr_l, pr_r):
        k.tag(o, "trishul")
    # towering translucent 10-armed electric-cyan spectral avatar behind him (y=4.5)
    cy_m = k.glow_falloff("spectral_cyan", (0.05, 0.88, 1.0), 5.5, 1.7)
    cy_rim = k.emission("spectral_rim", (0.25, 0.95, 1.0), 10.0)
    av = [
        k.cyl("av_lower", 1.15, 2.8, (0, 4.5, 0.0), cy_m, seg=20, r2=1.45),
        k.sphere("av_chest", 1.85, (0, 4.5, 3.8), cy_m, seg=24, scale=(1.25, 0.65, 1.15)),
        k.sphere("av_head", 0.78, (0, 4.2, 6.2), cy_m, seg=20, scale=(0.9, 0.9, 1.15)),
        k.cyl("av_crown", 0.58, 1.65, (0, 4.2, 6.9), cy_m, seg=12, r2=0.12),
    ]
    for side in (-1, 1):
        for i in range(5):
            ang = math.radians(-32 + i * 24)
            sh = Vector((side * 1.7, 4.5, 4.0 + (i - 2) * 0.25))
            el = sh + Vector((side * math.cos(ang) * 2.1, -0.4, math.sin(ang) * 1.9 + 0.4))
            hd = el + Vector((side * math.cos(ang + 0.2) * 2.2, -0.7, math.sin(ang + 0.2) * 2.0 + 0.5))
            av.append(a4.tube(k, [sh, el, hd], 0.28, 0.16, cy_m, name=f"av_arm_{side}_{i}", seg=8))
            av.append(k.sphere(f"av_hand_{side}_{i}", 0.22, hd, cy_rim, seg=10))
    av.append(k.halo((0, 4.8, 5.2), 3.8, color=(0.1, 0.9, 1.0), strength=7.0, face_to=(0, -4.8, 0.85), rings=2, rays=10, name="av_halo"))
    for o in av:
        o.visible_shadow = False
        k.tag(o, "avatar")
    # ground shockwave ring + fiery sunset embers
    for o in k.shock_rings((0, 1.2, 0.04), (2.4, 4.2), color=(0.1, 0.88, 1.0), strength=10.0, thick=0.04, name="av_shock"):
        k.tag(o, "ground")
    k.tag(k.motes((0, 2.5, 1.8), (5.5, 4.0, 2.0), n=160, r=(0.01, 0.025), color=(1.0, 0.45, 0.1), strength=10.0, seed=8), "ground")
    k.light("POINT", (0, 3.2, 4.2), color=(0.1, 0.88, 1.0), energy=1800, size=1.5)
    k.light("POINT", (0.2, 0.3, 1.4), color=(1.0, 0.72, 0.2), energy=220, size=0.4)
    k.camera((0.0, -4.8, 0.85), (0.0, 3.2, 3.2), lens=26)
    k.post(posterize=10, ink=0.65, bloom=0.65, bloom_threshold=1.0, mist=(18, 95, (0.55, 0.22, 0.08), 0.38),
           vignette=0.35, contrast=12, saturation=1.2)
