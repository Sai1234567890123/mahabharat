"""CON-0230 Neo-noir OTS doorway staging: left foreground silhouette balanced against distant figure in glowing doorway."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Neo-Noir OTS & Glowing Doorway Silhouette"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Medium-close OTS foreground figure silhouette on left third", src="description / lighting_plan", tags=["foreground_figure"], min=0.08, where="left"),
    dict(item="Full-body distant figure framed inside doorway right-of-center", src="description", tags=["distant_figure"], min=0.015, where="right"),
    dict(item="Blinding white glowing doorway flooding floor reflections", src="description / lighting_plan", tags=["doorway"], min=0.08),
    dict(item="Dark nocturnal room walls and wet cobblestone floor leading lines", src="camera_plan / lighting_plan", tags=["room"], min=0.35),
    dict(item="Eye-level neo-noir staging across deep Z-space", src="camera_plan", cam=dict(lens_max=42)),
    dict(item="Stark noir chiaroscuro: blown-out doorway flooding floor vs silver rim on foreground", src="lighting_plan", visual=True),
    dict(item="Desaturated noir monochrome charcoal, mist-silver, and white doorway highlight", src="lighting_plan / style", visual=True),
]
VISUAL = {5: "partial: blown-out white doorway with the distant archer in silhouette, glow spilling onto the wet floor and fading into dark walls reads as noir chiaroscuro, but the left OTS figure is a flat black mass with no visible silver rim, and the floor reflection is a soft wash rather than crisp cobble leading lines", 6: "pass: fully desaturated charcoal blacks, misty silver greys and a pure white doorway highlight"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="painterly", exposure=-0.15)
    k.world_sky(zenith=(0.01, 0.012, 0.015), horizon=(0.03, 0.032, 0.038), ground=(0.008, 0.008, 0.01), strength=0.3)

    # Dark nocturnal chamber + wet cobblestone floor
    wet_cobble = k.mat_noise("wet_cobble", (0.02, 0.022, 0.025), (0.05, 0.055, 0.06), scale=4.5, rough=0.14, bump=0.35)
    dark_wall = k.mat_noise("noir_wall", (0.018, 0.02, 0.024), (0.04, 0.042, 0.048), scale=1.5, rough=0.85, bump=0.2)
    r_objs = [
        k.plane("noir_floor", 30, 40, (0, 8, 0), wet_cobble),
        k.box("noir_wall_L", (0.6, 26, 5.5), (-3.8, 6, 2.75), dark_wall),
        k.box("noir_wall_R", (0.6, 26, 5.5), (3.8, 6, 2.75), dark_wall),
        k.box("noir_roof", (9.0, 26, 0.5), (0, 6, 5.2), dark_wall),
        k.box("door_frame_L", (2.6, 0.6, 5.2), (-1.35, 8.6, 2.6), dark_wall),
        k.box("door_frame_R", (1.6, 0.6, 5.2), (3.25, 8.6, 2.6), dark_wall),
        k.box("door_lintel", (2.9, 0.6, 1.8), (1.2, 8.6, 4.3), dark_wall),
    ]
    for o in r_objs:
        k.tag(o, "room")

    # Blinding white glowing doorway right-of-center
    door_em = k.emission("white_doorway", (0.95, 0.97, 1.0), 5.0)
    door_pan = k.plane("door_glow", 2.55, 3.45, (1.2, 9.1, 1.7), door_em, rot=(90, 0, 0))
    door_pan.visible_shadow = False
    k.tag(door_pan, "doorway")

    # Distant figure framed in doorway + foreground OTS silhouette left third
    noir_sil = k.silhouette_mat("noir_sil", (0.015, 0.015, 0.018))
    fg_fig = k.hero("karna", (-0.95, -0.75, 0.0), face=-140, pose_name="stand", tag_name="foreground_figure", silhouette=noir_sil)
    fg_fig.turn("head", "Z", -22)
    fg_fig.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    dist_fig = k.kit("krk_pandava_archer", (1.2, 6.6, 0.0), face=0, scale=1.08, m=noir_sil)
    k.tag(dist_fig, "distant_figure")

    # Stark doorway backlight + silver rim on foreground silhouette
    k.light("AREA", (1.15, 8.8, 1.6), color=(0.94, 0.96, 1.0), energy=300, size=2.2, target=(0.0, 0.0, 0.6))
    k.light("SPOT", (1.15, 8.4, 2.4), color=(0.88, 0.92, 1.0), energy=2200, size=0.2, target=(-0.95, -0.75, 1.55), spot=20)

    k.camera((-0.4, -2.3, 1.45), (0.5, 5.0, 1.45), lens=35)
    k.post(mist=(4, 26, (0.14, 0.15, 0.16), 0.2), bloom=0.75, bloom_threshold=0.8, kuwahara=3,
           saturation=0.05, contrast=16, vignette=0.4)
