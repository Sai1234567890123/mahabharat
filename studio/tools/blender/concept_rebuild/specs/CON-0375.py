"""CON-0375 Pre-production 2D storyboard & comic animatic studio desk: angled studio desk with tilted pen-display
tablet showing a vibrant flat-shaded 2D comic-book chariot race panel (yellow, hot pink, cyan, red with speed lines),
flanked by storyboard sheets and an artist silhouette."""
import math

TITLE = "Pre-production studio desk: tilted pen-display with 2D comic chariot animatic"
TARGET_CELL = None
# tablet_screen min 0.10 (was 0.14): the comic art drawn on the screen is tagged comic_art, so it no longer counts here
CHECKLIST = [
    dict(item="Tilted digital pen-display monitor centered on the studio desk", src="description / camera", tags=["tablet_screen"], min=0.10, where="center"),
    dict(item="Vibrant flat-shaded 2D comic-book chariot panel rendered on the screen", src="palette / description", tags=["comic_art"], min=0.06),
    dict(item="Storyboard grid cards and character turnaround sheets on the desk", src="description", tags=["storyboards"], min=0.05),
    dict(item="Neutral grey-white studio desk and backdrop wall", src="palette / lighting", tags=["desk_set"], min=0.22),
    dict(item="Studio artist silhouette beside the pen-display", src="description", tags=["artist"], min=0.04, where="left"),
    dict(item="Over-the-shoulder angled studio desk framing", src="camera", cam=dict(z_min=1.0, z_max=2.2, pitch_min=-18, pitch_max=-2)),
    dict(item="Natural overcast studio daylight illuminating neutral greys against vibrant comic yellow, pink, and cyan", src="lighting", visual=True),
]
VISUAL = {6: "partial: flat overcast grey-white studio light reads; the comic panel colours (yellow, pink, cyan, red) come out pastel under the bright grey grade, the chariots are plain blocks, and the artist is the crowned arjuna rig in pale grey"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses2(k)

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.45, 0.48, 0.52), horizon=(0.68, 0.70, 0.72), ground=(0.25, 0.25, 0.26), strength=0.95)

    studio_w = k.mat("studio_wall_w", (0.52, 0.53, 0.55), rough=0.85)
    desk_m = k.mat("desk_surface", (0.42, 0.43, 0.45), rough=0.65)
    bezel = k.mat("tablet_bezel", (0.04, 0.04, 0.045), rough=0.35)

    # Studio desk & backdrop wall
    desk_objs = [
        k.plane("studio_fl", 12.0, 12.0, (0.0, 0.0, 0.0), studio_w),
        k.box("studio_desk", (3.6, 1.6, 0.08), (0.2, 0.9, 0.74), desk_m),
        k.plane("studio_back", 10.0, 6.0, (0.0, 2.4, 1.8), studio_w, rot=(90, 0, 0)),
    ]
    for o in desk_objs:
        k.tag(o, "desk_set")

    # Tilted pen-display monitor frame at center of desk
    tab_bezel = k.box("pen_display", (1.28, 0.06, 0.78), (0.25, 0.88, 1.05), bezel, rot=(-28, 0, -8))
    tab_stand = k.box("pen_stand", (0.45, 0.35, 0.28), (0.25, 1.05, 0.88), bezel)
    k.tag(tab_bezel, "tablet_screen")
    k.tag(tab_stand, "tablet_screen")

    # Vibrant flat-shaded 2D comic chariot race graphic on the display screen (yellow, hot pink, cyan, red)
    cy_bg = k.plane("comic_bg", 1.18, 0.68, (0.24, 0.84, 1.05),
                    A.gradient_emit("comic_grad", (1.0, 0.86, 0.12), (0.14, 0.88, 0.96), 1.8, axis="Y", lo=-0.34, hi=0.34),
                    rot=(62, 0, -8))
    # comic shapes laid on the screen plane in its own local frame (u across, v up the screen, 1.2 cm in front)
    import bpy
    bpy.context.view_layer.update()
    M = cy_bg.matrix_world.copy()

    def on_screen(name, u, v, w, h, m):
        o = k.box(name, (w, h, 0.01), tuple(M @ __import__("mathutils").Vector((u, v, 0.012))), m, rot=(62, 0, -8))
        return o
    comic_parts = [cy_bg,
                   on_screen("c_ratha1", -0.33, -0.08, 0.42, 0.3, k.emission("c_red", (0.95, 0.12, 0.12), 1.8)),
                   on_screen("c_ratha2", 0.33, 0.08, 0.42, 0.3, k.emission("c_cyan", (0.05, 0.75, 1.0), 1.8)),
                   on_screen("vs_pink", 0.0, 0.0, 0.14, 0.66, k.emission("c_pink", (0.98, 0.18, 0.56), 1.8))]
    spd_w = k.emission("c_spd", (1.0, 1.0, 1.0), 2.5)
    for si in range(6):
        comic_parts.append(on_screen(f"c_line{si}", -0.3 + (si % 2) * 0.6, -0.28 + si * 0.11, 0.36, 0.02, spd_w))
    for o in comic_parts:
        o.visible_shadow = False
        k.tag(o, "comic_art")
    k.tag(cy_bg, "tablet_screen")  # the lit screen surface is part of the pen-display; the drawn art stays comic_art

    # Storyboard grid cards & turnaround sheets pinned on wall and desk
    paper = A.paper_mat("sb_paper", (0.92, 0.91, 0.88), strength=1.2)
    ink = k.emission("sb_ink", (0.12, 0.12, 0.15), 0.2)
    for si, (sx, sy, sz, rx) in enumerate(((1.15, 0.72, 0.79, 0), (1.35, 1.05, 0.79, 0),
                                          (-0.65, 2.25, 1.65, 90), (0.25, 2.25, 1.75, 90), (1.10, 2.25, 1.65, 90))):
        sheet = k.plane(f"sb_sheet{si}", 0.42, 0.30, (sx, sy, sz), paper, rot=(rx, 0, 0))
        sheet.visible_shadow = False
        k.tag(sheet, "storyboards")
        for bi in range(3):
            panel = k.box(f"sb_p{si}_{bi}", (0.10, 0.02, 0.08), (sx - 0.12 + bi * 0.12, sy - (0.01 if rx == 90 else 0), sz + (0.01 if rx == 0 else 0)), ink)
            k.tag(panel, "storyboards")

    # Seated studio artist on the left
    art = k.hero("arjuna", (-0.85, 0.1, 0.0), -52, "seated_lean", tag_name="artist",
                 silhouette=k.mat("artist_hoodie", (0.18, 0.20, 0.24), 0.75))
    A.slim(art, 1)

    k.light("AREA", (-1.5, -1.8, 3.2), (0.95, 0.97, 1.0), 650, 3.5, target=(0.2, 0.8, 1.0))
    k.camera((-0.9, -1.7, 1.5), (0.15, 0.85, 1.0), lens=36)
    k.post(bloom=0.25, contrast=6, saturation=1.12)
