"""CON-0310 Conspiratorial night-council fade (Duryodhana-Shakuni-Karna plotting): ultra-low-key medium two-shot
of two crowned royals sinking into deep obsidian-sapphire shadow inside a dark palace chamber, with only dim
antique-gold specular glints catching their crowns and ornaments."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Night-Council Fade: Crowned Royals in Obsidian-Sapphire Shadow"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two crowned royals in conspiratorial medium two-shot", src="original_shot_description / story_purpose", tags=["royals"], min=0.10),
    dict(item="Antique-gold crowns catching dim warm specular glints in the dark", src="lighting_plan", tags=["crowns"], min=0.012),
    dict(item="Dark obsidian-sapphire palace chamber pillars behind", src="story_purpose", tags=["chamber"], min=0.35),
    dict(item="Eye-level conspiratorial court medium framing", src="camera_plan", cam=dict(lens_min=38)),
    dict(item="Ultra-low-key deep obsidian-sapphire nocturnal shadow broken by dim antique-gold crown speculars", src="lighting_plan", visual=True),
]
VISUAL = {4: "fail: the frame is near-pure black with no sapphire tones; the crowns render as oversized bright yellow buckets, not dim gold glints, and the royals' faces barely read"}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=24, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.015, 0.025, 0.065), horizon=(0.04, 0.065, 0.15), ground=(0.01, 0.015, 0.035), strength=0.9)
    # deep obsidian-sapphire palace chamber walls & pillars
    sap_m = k.mat_noise("obsidian_sapphire", (0.015, 0.022, 0.05), (0.035, 0.05, 0.1), scale=1.5, rough=0.55)
    ch = [
        k.plane("council_floor", 20, 20, (0, 3, 0), sap_m),
        k.box("council_wall", (16.0, 0.6, 8.0), (0, 5.2, 4.0), sap_m),
        k.pillar((-2.2, 3.2, 0), h=6.5, r=0.4, m=sap_m, bands=4, name="cpil_l"),
        k.pillar((2.2, 3.2, 0), h=6.5, r=0.4, m=sap_m, bands=4, name="cpil_r"),
        k.pillar((0.0, 4.4, 0), h=6.5, r=0.42, m=sap_m, bands=4, name="cpil_c"),
    ]
    for o in ch:
        k.tag(o, "chamber")
    # two royals in dark sapphire-charcoal robes leaning toward each other
    dark_royal = k.mat("dark_royal_robe", (0.025, 0.03, 0.065), rough=0.45, metal=0.25)
    h1 = k.hero("karna", (-0.52, 0.4, 0.0), -28, "stand", scale=1.0, tag_name="royals")
    r2 = k.kit("krk_kaurava_soldier", (0.58, 0.65, 0.0), face=32, scale=1.04, m=dark_royal)
    k.tag(r2, "royals")
    # ornate antique-gold crowns catching dim warm specular glints
    gold_m = k.mat("dim_antique_gold", (0.85, 0.62, 0.18), rough=0.18, metal=0.96, emit=(0.8, 0.55, 0.14), emit_strength=0.6)
    c1_pt = a4.head_point(h1, 0.9)
    cr = [
        k.cyl("crown_k", 0.11, 0.24, (c1_pt.x, c1_pt.y, c1_pt.z - 0.06), gold_m, seg=14, r2=0.065),
        k.torus("crown_k_rim", 0.115, 0.018, (c1_pt.x, c1_pt.y, c1_pt.z - 0.05), gold_m, seg=24, minor=6),
        k.cyl("crown_r2", 0.11, 0.28, (0.58, 0.62, 1.72), gold_m, seg=14, r2=0.055),
        k.torus("crown_r2_rim", 0.118, 0.018, (0.58, 0.62, 1.74), gold_m, seg=24, minor=6),
        k.torus("necklace_k", 0.14, 0.018, (-0.52, 0.36, 1.38), gold_m, rot=(65, 0, -28), seg=24, minor=6),
    ]
    for o in cr:
        k.tag(o, "crowns")
    # ultra-low-key warm crown-rim light + cool sapphire chamber fill
    k.light("SPOT", (-0.1, 2.2, 2.7), color=(1.0, 0.74, 0.32), energy=220, size=0.4, target=(0.0, 0.5, 1.75), spot=45)
    k.light("AREA", (0.0, -2.5, 2.2), color=(0.22, 0.36, 0.78), energy=45, size=3.0, target=(0.0, 0.5, 1.5))
    k.camera((0.0, -2.35, 1.58), (0.02, 0.5, 1.56), lens=48, dof_target=(0.0, 0.5, 1.62), fstop=2.8)
    k.post(mist=(3, 16, (0.02, 0.035, 0.08), 0.55), bloom=0.35, bloom_threshold=1.1, vignette=0.48, contrast=12, saturation=1.05)
