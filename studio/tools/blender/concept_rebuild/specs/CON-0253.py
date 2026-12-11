"""CON-0253 war-memorial gallery: patinated bronze warrior statue before a backlit terracotta battle mural, smoky haze."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import _agent4 as a4

TITLE = "Stri Parva Memorial: Bronze Warrior before the Burning Mural"
TARGET_CELL = (0, 4)
CHECKLIST = [
    dict(item="Life-size patinated bronze warrior statue on a plinth", src="description", tags=["karna"], min=0.06),
    dict(item="Backlit blood-orange battle mural behind the statue", src="description", tags=["mural"], min=0.12),
    dict(item="Dark battle silhouettes on the glowing mural", src="palette", tags=["battle_silhouettes"], min=0.01),
    dict(item="Illuminated calligraphy panel (cyan) at the gallery side", src="camera", tags=["script_panel"], min=0.01),
    dict(item="Medium-wide, slightly low gallery framing", src="style", cam=dict(z_max=1.8, lens_min=24, lens_max=50)),
    dict(item="Cool top-rim spot on bronze vs warm terracotta wall wash, smoky haze", src="lighting", visual=True),
    dict(item="Aged bronze/olive patina, vermilion-terracotta, slate-teal, obsidian black", src="palette", visual=True),
]
VISUAL = {
    5: "partial: cool rim spot + warm key on the statue, terracotta mural backlight, light haze; haze is thin and the wall wash reads as a flat lit panel rather than projected light",
    6: "partial: olive-bronze statue, vermilion mural, black gallery, cyan script panel; mural is more saturated orange than the reel's dark crimson. Cyan panel was dimmed after the last preview (it blew out at left and cut vs_target_cell 53 -> 35); 16:9 sheet mis-split, cell is a 3-frame strip",
}


def build(k):
    rnd = random.Random(253)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.0, 0.0, 0.0), strength=0.0)
    floor = k.mat_noise("gallery_floor", (0.01, 0.009, 0.008), (0.03, 0.025, 0.022), scale=2.0, rough=0.35, bump=0.1)
    k.tag(k.plane("floor", 40, 40, (0, 0, 0), floor), "floor")
    wallm = k.mat_noise("wall", (0.02, 0.012, 0.01), (0.06, 0.035, 0.025), scale=1.5, rough=0.9, bump=0.4)
    k.box("back_wall", (30, 0.4, 9), (0, 6.2, 4.5), wallm)
    # backlit mural: glowing terracotta panel with dark battle figures in front of it
    mur = k.mat_noise("mural_glow", (0.6, 0.05, 0.015), (0.95, 0.25, 0.05), scale=1.2, rough=1.0, bump=0.0)
    for n in mur.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            mur.node_tree.links.new(n.inputs["Base Color"].links[0].from_socket, n.inputs["Emission Color"])
            n.inputs["Emission Strength"].default_value = 0.5
    panel = k.plane("mural", 6.5, 3.6, (0.4, 5.95, 2.6), mur, rot=(90, 0, 0))
    k.tag(panel, "mural")
    sil = k.silhouette_mat("battle_sil", (0.03, 0.01, 0.008))
    figs = []
    def flat(root, z):
        root.location.z = z
        root.scale.x = 0.03 * root.scale.y
        k.tag(root, "battle_silhouettes")
    for r in k.soldier_line(-2.6, -0.4, 5.85, 6, "krk_pandava_archer", m=sil, face=90, jitter=0.1, scale=0.5, tag_name="battle_silhouettes"):
        flat(r, 1.05)
    for r in k.soldier_line(0.8, 3.3, 5.85, 5, "krk_kaurava_soldier", m=sil, face=-90, jitter=0.1, scale=0.5, tag_name="battle_silhouettes"):
        flat(r, 1.05)
    flat(k.kit("krk_rank_chariot", (-1.4, 5.85, 0), 90, 0.33, sil), 2.2)
    flat(k.kit("krk_war_elephant", (2.4, 5.85, 0), -90, 0.28, sil), 2.25)
    w = k.torus("mural_wheel", 0.55, 0.06, (0.2, 5.9, 3.4), sil, rot=(90, 0, 0))
    figs.append(w)
    for j in range(8):
        figs.append(k.box(f"spoke{j}", (1.1, 0.02, 0.04), (0.2, 5.9, 3.4), sil, rot=(0, j * 22.5, 0)))
    k.tag(k.join(figs, "battle"), "battle_silhouettes")
    # crimson script band above the mural
    scr = k.emission("crimson_script", (1.0, 0.08, 0.03), 3.0)
    for i in range(14):
        k.box(f"glyph{i}", (rnd.uniform(0.12, 0.3), 0.02, 0.05), (-2.2 + i * 0.34, 5.92, 4.65 + rnd.uniform(-0.04, 0.04)), scr)
    # right: curved brick niche wall (warm)
    brick = k.mat_noise("brick", (0.15, 0.05, 0.02), (0.35, 0.13, 0.05), scale=6.0, rough=0.8, bump=1.0)
    for i in range(7):
        a = math.radians(-20 + i * 14)
        k.box(f"brickcol{i}", (0.6, 0.6, 6), (4.2 + 1.5 * math.sin(a), 2.4 + 1.5 * math.cos(a), 3), brick, rot=(0, 0, -a * 57.3))
    # left: cyan illuminated calligraphy panel
    cy = k.emission("cyan_panel", (0.1, 0.55, 1.0), 0.9)
    p = k.plane("script_panel", 1.4, 2.6, (-2.3, 1.6, 2.0), cy, rot=(90, 0, 60))
    k.tag(p, "script_panel")
    ink = k.mat("panel_ink", (0.01, 0.01, 0.02))
    for i in range(7):
        k.box(f"cyglyph{i}", (0.9, 0.03, 0.06), (-2.28, 1.58, 1.1 + i * 0.3), ink, rot=(0, 0, 60))
    # statue: bronze-patinated Karna on a stone plinth
    k.box("plinth", (1.6, 1.4, 0.9), (0, 1.6, 0.45), k.mat_noise("plinth", (0.05, 0.05, 0.05), (0.12, 0.11, 0.1), scale=3, rough=0.8))
    bronze = k.mat_noise("bronze_patina", (0.05, 0.075, 0.055), (0.2, 0.16, 0.08), scale=5.0, rough=0.5, metal=0.6, bump=0.5)
    k.hero("karna", (0, 1.6, 0.9), 10, "braced", 1.0, silhouette=bronze)
    # lights: cool top rim, warm key, wall wash
    k.light("SPOT", (0.6, 3.2, 5.8), (0.55, 0.8, 1.0), 1400, 0.3, target=(0, 1.6, 2.2), spot=28)
    k.light("SPOT", (-2.5, -2.0, 3.5), (1.0, 0.6, 0.3), 350, 0.4, target=(0, 1.6, 1.8), spot=22)
    k.light("AREA", (0, 4.8, 5.5), (1.0, 0.25, 0.08), 400, 4.0, target=(0, 6, 2))
    k.light("AREA", (-1.0, -1.5, 2.6), (0.75, 0.85, 0.8), 120, 1.5, target=(0, 1.6, 1.9))
    k.light("POINT", (3.4, 1.4, 1.5), (1.0, 0.35, 0.1), 80, 0.3)
    k.volume_box((14, 10, 7), (0, 2, 3.5), density=0.02, color=(0.9, 0.85, 0.8))
    k.camera((-0.45, -2.3, 1.15), (0.1, 2.0, 2.05), lens=30)
    k.post(bloom=0.5, vignette=0.35, contrast=10, saturation=1.1)
