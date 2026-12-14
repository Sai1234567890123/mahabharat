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
    k.render_setup(samples=20, style="painterly", exposure=-0.3)
    k.world_sky(zenith=(0.01, 0.012, 0.015), horizon=(0.03, 0.032, 0.038), ground=(0.008, 0.008, 0.01), strength=0.2)

    # Narrow dark palace corridor, wet flagstone floor whose joints run toward the door (leading lines)
    wet_flag = _agent3.checker_mat("wet_flag", (0.055, 0.057, 0.06), (0.02, 0.016, 0.018), scale=36.0, rough=0.16)
    dark_wall = k.mat_noise("noir_wall", (0.02, 0.022, 0.026), (0.06, 0.062, 0.068), scale=1.2, rough=0.9, bump=0.5)
    r_objs = [
        k.plane("noir_floor", 18, 24, (0, 6, -0.01), wet_flag),
        k.box("noir_wall_L", (0.6, 20, 5.5), (-3.0, 5, 2.75), dark_wall),
        k.box("noir_wall_R", (0.6, 20, 5.5), (3.6, 5, 2.75), dark_wall),
        k.box("noir_roof", (8.0, 20, 0.5), (0.3, 5, 5.2), dark_wall),
        k.box("door_frame_L", (3.0, 0.6, 5.2), (-1.3, 8.0, 2.6), dark_wall),
        k.box("door_frame_R", (1.6, 0.6, 5.2), (3.2, 8.0, 2.6), dark_wall),
        k.box("door_lintel", (2.4, 0.6, 1.4), (1.2, 8.0, 4.5), dark_wall),
    ]
    # carved pilasters along both walls catch the door light as thin silver edges
    for i, y in enumerate((1.0, 3.2, 5.4, 7.4)):
        r_objs.append(k.box(f"pil_L{i}", (0.35, 0.45, 5.0), (-2.6, y, 2.5), dark_wall))
        r_objs.append(k.box(f"pil_R{i}", (0.35, 0.45, 5.0), (3.2, y, 2.5), dark_wall))
    for o in r_objs:
        k.tag(o, "room")

    # Blown-out exterior doorway (right of centre)
    door_em = k.emission("white_doorway", (0.95, 0.97, 1.0), 3.0)
    door_pan = k.plane("door_glow", 2.4, 3.8, (1.2, 8.6, 1.9), door_em, rot=(90, 0, 0))
    door_pan.visible_shadow = False
    k.tag(door_pan, "doorway")

    # Distant envoy silhouette standing in the doorway, full body
    noir_sil = k.silhouette_mat("noir_sil", (0.01, 0.01, 0.012))
    dist_fig = k.kit("krk_pandava_archer", (1.2, 6.9, 0.0), face=0, scale=1.18, m=noir_sil)
    k.tag(dist_fig, "distant_figure")

    # Foreground OTS conspirator: real costume darkened, so the door light carves a silver rim
    fg_fig = k.hero("karna", (-0.95, -0.4, 0.0), face=-160, pose_name="stand", tag_name="foreground_figure")
    _agent3.tint_hero(fg_fig, (0.12, 0.12, 0.13), fac=0.85, blend="MULTIPLY")
    fg_fig.turn("head", "Z", -15)
    fg_fig.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Lights: door backlight spilling along the wet floor, hard silver rim on the foreground figure
    k.light("AREA", (1.2, 8.35, 1.7), color=(0.94, 0.96, 1.0), energy=450, size=2.0, target=(0.3, 0.0, 0.0))
    rim = k.light("SPOT", (1.5, 7.2, 2.6), color=(0.9, 0.94, 1.0), energy=2500, size=0.15, target=(-0.95, -0.4, 1.5), spot=12)
    rim.visible_camera = False

    k.camera((-0.25, -2.9, 1.62), (0.25, 6.0, 1.4), lens=35)
    k.post(mist=(5, 16, (0.2, 0.21, 0.22), 0.28), bloom=0.35, bloom_threshold=0.9, kuwahara=3,
           saturation=0.05, contrast=18, vignette=0.35)
