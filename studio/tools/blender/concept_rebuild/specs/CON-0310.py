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
VISUAL = {
    4: "partial: low-key sapphire-black council chamber with a dim moonlit sapphire window between the two crowned royals: Karna lit by faint cool key and warm lamp with gold glints on crown, kavacha and ornaments, Duryodhana a near-black over-the-shoulder silhouette whose crown and shoulders catch only gold glints and a sapphire rim; the second royal is a baked copy of the same Karna rig re-skinned dark, and Karna's red-orange costume is warmer and brighter than 'only crown glints' asks",
}


def build(k):
    import bpy
    import _agent4 as a4
    k.render_setup(samples=24, style="photoreal", exposure=1.8)
    k.world_sky(zenith=(0.004, 0.006, 0.018), horizon=(0.008, 0.012, 0.03), ground=(0.003, 0.004, 0.01), strength=0.5)
    # dark obsidian-sapphire council chamber: back wall with a tall moonlit window, carved pillars
    sap_m = k.mat_noise("obsidian_sapphire", (0.02, 0.03, 0.07), (0.05, 0.07, 0.15), scale=1.5, rough=0.5)
    ch = [k.plane("council_floor", 20, 20, (0, 3, -0.01), sap_m),
          k.box("council_wall_l", (6.0, 0.5, 7.0), (-3.6, 3.6, 3.5), sap_m),
          k.box("council_wall_r", (6.0, 0.5, 7.0), (3.6, 3.6, 3.5), sap_m),
          k.box("council_wall_low", (1.2, 0.5, 0.9), (0.0, 3.6, 0.45), sap_m),
          k.box("council_wall_top", (1.2, 0.5, 3.4), (0.0, 3.6, 5.3), sap_m),
          k.pillar((-1.9, 2.6, 0), h=6.0, r=0.32, m=sap_m, bands=4, name="cpil_l"),
          k.pillar((1.9, 2.6, 0), h=6.0, r=0.32, m=sap_m, bands=4, name="cpil_r")]
    # moonlit sapphire night sky seen through the window (dim)
    win_m = k.emission("night_window", (0.05, 0.09, 0.25), 0.4)
    ch.append(k.plane("window_sky", 1.3, 3.0, (0.0, 3.9, 2.4), win_m, rot=(90, 0, 0)))
    for j in range(5):
        ch.append(k.box(f"win_bar{j}", (0.035, 0.06, 2.7), (-0.48 + 0.24 * j, 3.45, 2.3), sap_m))
    for o in ch:
        k.tag(o, "chamber")
    # Karna (rigged) at right, three-quarter toward the other royal
    h1 = k.hero("karna", (0.42, 0.55, 0.0), -28, "stand", scale=1.0, tag_name="royals")
    bpy.context.view_layer.update()
    # Duryodhana: near-left over-the-shoulder royal, dark robe, turned toward Karna (a baked copy of the posed rig)
    robe = k.mat("dark_royal_robe", (0.012, 0.014, 0.03), rough=0.4, metal=0.2)
    meshes = a4.bake_hero(h1)
    d = a4.place_baked(meshes, (-0.6, -0.35, 0.0), face=150, name="duryodhana")
    for o in d.children:
        for si in range(len(o.data.materials)):
            o.data.materials[si] = robe
        k.tag(o, "royals")
    bpy.context.view_layer.update()
    # antique-gold mukuta crowns: thin band + tapered peak, metal, no glow (lit only by the lamp glints)
    gold_m = k.mat("dim_antique_gold", (0.8, 0.56, 0.18), rough=0.28, metal=1.0)
    c1 = a4.head_point(h1, 0.95)
    hb = h1.rig.matrix_world.translation.copy()
    c2 = d.matrix_world @ (c1 - hb)
    cr = []
    for nm, c in (("k", c1), ("d", c2)):
        cr += [k.torus(f"crown_{nm}_band", 0.098, 0.014, (c.x, c.y, c.z - 0.03), gold_m, seg=32, minor=6),
               k.cyl(f"crown_{nm}_peak", 0.085, 0.15, (c.x, c.y, c.z - 0.03), gold_m, seg=12, r2=0.018),
               k.sphere(f"crown_{nm}_jewel", 0.012, (c.x, c.y - 0.09, c.z + 0.0), k.mat(f"ruby_{nm}", (0.5, 0.02, 0.03), rough=0.1), seg=8)]
    cr.append(k.torus("necklace_k", 0.13, 0.012, (c1.x + 0.03, c1.y - 0.02, c1.z - 0.42), gold_m, rot=(60, 0, -28), seg=24, minor=6))
    for o in cr:
        k.tag(o, "crowns")
    # one dim oil diya on the window ledge: the only warm source, giving the gold its glints
    flame = k.sphere("diya_flame", 0.018, (0.0, 3.25, 0.98), k.emission("diya_flame_m", (1.0, 0.6, 0.2), 10.0), seg=10, scale=(1, 1, 1.8))
    k.cyl("diya_bowl", 0.05, 0.03, (0.0, 3.25, 0.92), gold_m, r2=0.07)
    k.tag(flame, "chamber")
    L1 = k.light("POINT", (0.0, 3.2, 1.05), color=(1.0, 0.6, 0.25), energy=12, size=0.05)
    L2 = k.light("POINT", (-1.6, -0.3, 2.2), color=(1.0, 0.68, 0.3), energy=45, size=0.1)
    # cool sapphire moon rim through the window and a faint sapphire fill
    L3 = k.light("SPOT", (0.4, 3.2, 3.2), color=(0.3, 0.45, 1.0), energy=900, size=0.3, target=(0.0, 0.0, 1.6), spot=60)
    L4 = k.light("AREA", (1.2, -2.8, 1.8), color=(0.2, 0.3, 0.8), energy=260, size=2.0, target=(0.3, 0.5, 1.5))
    L5 = k.light("SPOT", (1.4, -0.9, 2.3), color=(0.35, 0.5, 1.0), energy=120, size=0.4, target=(0.42, 0.55, 1.6), spot=30)
    for L in (L1, L2, L3, L4, L5):
        L.visible_camera = False
        L.visible_glossy = L in (L2, L3)
    k.camera((0.15, -2.75, 1.62), (0.05, 0.6, 1.5), lens=45, dof_target=(0.42, 0.5, 1.6), fstop=2.8)
    k.post(mist=(4, 14, (0.015, 0.025, 0.07), 0.35), bloom=0.3, bloom_threshold=1.0, vignette=0.45, contrast=10, saturation=1.1)
