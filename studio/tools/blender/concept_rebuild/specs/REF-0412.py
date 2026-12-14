"""REF-0412 as a Mahabharata frame (9:16): pre-production of our own Kurukshetra episode. Eye-level, over-the-desk view
in a neutral grey studio: a storyboard grid of flat comic panels (yellow, hot pink, cyan, red, pencil-white) pinned on
the wall shows chariot, archer and duel beats with speed lines and a 'VS' card; below it an Arjuna turnaround
(front / side / back maquettes, one baked rig) stands on a grey model-sheet table; a pen display at lower right shows a
rough pencil sketch. Overcast office daylight on greys/whites against vivid flat-lit comic art."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Kurukshetra pre-production: storyboard wall and Arjuna turnaround"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Storyboard grid of comic panels on the studio wall", src="middle_beats / mahabharata_application",
         tags=["storyboard"], min=0.12),
    dict(item="Character turnaround (front / side / back) of the hero", src="end_beats / mahabharata_application",
         tags=["turnaround"], min=0.03),
    dict(item="Pen display with a rough sketch, over-the-desk", src="start_beats / camera_angle", tags=["tablet"],
         min=0.015, where="bottom"),
    dict(item="Countdown / VS / title typography overlays", src="vfx_elements", tags=["type"], min=0.003),
    dict(item="Eye-level static documentary camera", src="camera_angle / camera_movement",
         cam=dict(z_min=1.2, z_max=1.8, lens_max=35)),
    dict(item="Natural overcast office daylight on neutral greys and whites", src="lighting / palette", visual=True),
    dict(item="Vibrant flat-lit comic yellow, hot pink, cyan and red art with speed lines", src="palette / vfx_elements",
         visual=True),
]
VISUAL = {
    5: "pass: soft even overcast-style light, neutral grey-white wall, grey table and floor, no hard shadows; slightly bright overall",
    6: "partial: flat-lit yellow, hot pink, cyan and red panels with ink speed lines, chariot wheels, archers and a VS card read clearly, but the panel art is blocky primitives, not drawn comic art, and some panels wash toward pastel",
}


def build(k):
    import _agent4 as A4
    rnd = random.Random(412)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.62, 0.64, 0.66), horizon=(0.7, 0.7, 0.7), ground=(0.3, 0.3, 0.3), strength=0.8)
    # studio shell: floor and back wall (neutral greys)
    k.tag(k.plane("floor", 20, 20, (0, 2, 0), k.mat("floor_m", (0.12, 0.12, 0.13), 0.8)), "studio")
    wall = k.box("wall", (12, 0.2, 8), (0, 4.1, 4), k.mat("wall_m", (0.62, 0.62, 0.6), 0.9))
    k.tag(wall, "studio")
    # storyboard grid: 4 rows x 3 columns of flat-lit comic panels
    cols = [(1.0, 0.82, 0.08), (1.0, 0.16, 0.5), (0.0, 0.72, 0.9), (0.9, 0.1, 0.07), (0.9, 0.9, 0.86)]
    ink = k.mat("ink", (0.008, 0.008, 0.01), 0.9)
    board = k.box("corkboard", (3.3, 0.04, 2.75), (0, 3.99, 3.1), k.mat("board_m", (0.85, 0.85, 0.83), 0.9))
    k.tag(board, "storyboard")
    y = 3.955
    for r in range(4):
        for c in range(3):
            i = r * 3 + c
            cx, cz = -1.05 + c * 1.05, 4.15 - r * 0.68
            col = cols[(i * 2 + r) % len(cols)]
            k.tag(k.box(f"panel{i}", (0.95, 0.02, 0.58), (cx, y + 0.01, cz), k.emission(f"panel{i}_m", col, 0.9)),
                  "storyboard")
            kind = i % 4
            parts = []
            if kind == 0:      # speed lines + chariot wheel
                for s in range(6):
                    zz = cz - 0.22 + s * 0.085
                    parts.append(k.box(f"p{i}_sl{s}", (rnd.uniform(0.35, 0.7), 0.01, 0.012),
                                       (cx - 0.12, y - 0.005, zz), ink))
                parts.append(k.torus(f"p{i}_wheel", 0.17, 0.025, (cx + 0.22, y - 0.01, cz - 0.05), ink, rot=(90, 0, 0)))
            elif kind == 1:    # archer at full draw
                parts += [k.box(f"p{i}_body", (0.07, 0.01, 0.26), (cx - 0.1, y - 0.005, cz - 0.05), ink),
                          k.sphere(f"p{i}_head", 0.05, (cx - 0.1, y - 0.01, cz + 0.14), ink, seg=12),
                          k.box(f"p{i}_arm", (0.32, 0.01, 0.025), (cx + 0.03, y - 0.005, cz + 0.05), ink),
                          k.torus(f"p{i}_bow", 0.2, 0.012, (cx + 0.16, y - 0.01, cz + 0.05), ink, rot=(90, 0, 0)),
                          k.box(f"p{i}_legs", (0.18, 0.01, 0.025), (cx - 0.1, y - 0.005, cz - 0.19), ink)]
            elif kind == 2:    # two duelists facing off
                for sx in (-1, 1):
                    parts += [k.box(f"p{i}_b{sx}", (0.08, 0.01, 0.3), (cx + sx * 0.25, y - 0.005, cz - 0.04), ink),
                              k.sphere(f"p{i}_h{sx}", 0.055, (cx + sx * 0.25, y - 0.01, cz + 0.17), ink, seg=12),
                              k.box(f"p{i}_w{sx}", (0.22, 0.01, 0.02), (cx + sx * 0.12, y - 0.005, cz + 0.06), ink)]
            else:              # horse-team blocking arrow
                parts += [k.box(f"p{i}_horse", (0.4, 0.01, 0.12), (cx - 0.05, y - 0.005, cz), ink),
                          k.box(f"p{i}_neck", (0.06, 0.01, 0.18), (cx + 0.15, y - 0.005, cz + 0.1), ink),
                          k.box(f"p{i}_arrow", (0.6, 0.01, 0.015), (cx, y - 0.005, cz - 0.18), ink)]
            for p in parts:
                k.tag(p, "storyboard")
    # typography: VS card, countdown digit, episode title strip
    k.tag(A4.text_mesh(k, "VS", (0.0, y - 0.03, 3.47), 0.36, ink, "vs_txt", font=A4.FONT_SANS_BOLD), "type")
    k.tag(A4.text_mesh(k, "3", (1.05, y - 0.03, 2.11), 0.4, ink, "count_txt", font=A4.FONT_SANS_BOLD), "type")
    k.tag(A4.text_mesh(k, "PARVA 1: PRE-VIS", (0, 3.98, 4.85), 0.3, ink, "title_txt", font=A4.FONT_SANS_BOLD), "type")
    # model-sheet table with the Arjuna turnaround (one rig, two baked copies)
    k.tag(k.box("table", (3.2, 0.9, 0.75), (0, 2.6, 0.375), k.mat("table_m", (0.3, 0.3, 0.3), 0.6)), "studio")
    h = k.hero("arjuna", (-0.95, 2.6, 0.75), face=0, pose_name="stand", scale=0.5, tag_name="turnaround")
    A4.no_hero_subsurf()
    meshes = A4.bake_hero(h)
    for x, f in ((0.0, 90), (0.95, 180)):
        k.tag(A4.place_baked(meshes, (x, 2.6, 0.75), face=f, name=f"turn{f}"), "turnaround")
    # foreground desk and pen display with a rough sketch
    desk = k.box("desk", (2.4, 0.9, 0.06), (0.3, -0.1, 0.92), k.mat("desk_m", (0.12, 0.12, 0.125), 0.5))
    k.tag(desk, "tablet")
    bezel = k.box("bezel", (0.62, 0.42, 0.025), (0, 0, 0), k.mat("bezel_m", (0.02, 0.02, 0.022), 0.4))
    screen = k.box("screen", (0.56, 0.36, 0.005), (0, 0, 0.015), k.emission("screen_m", (0.8, 0.8, 0.76), 0.6))
    strokes = []
    for s in range(5):
        a = rnd.uniform(0, math.pi)
        strokes.append(k.box(f"stroke{s}", (rnd.uniform(0.12, 0.3), 0.006, 0.004),
                             (rnd.uniform(-0.15, 0.15), rnd.uniform(-0.1, 0.1), 0.02),
                             ink if s < 3 else k.emission(f"stroke{s}_m", cols[s - 2], 1.0), rot=(0, 0, math.degrees(a))))
    pd = k.join([bezel, screen] + strokes, "pen_display")
    pd.location = (0.55, -0.15, 1.02)
    pd.rotation_euler = (math.radians(25), 0, math.radians(-8))
    k.tag(pd, "tablet")
    pen = k.cyl("stylus", 0.008, 0.16, (0.0, 0, 0), ink, rot=(0, 70, 30))
    pen.location = (0.42, -0.2, 1.05)
    k.tag(pen, "tablet")
    # overcast daylight: soft top light and a window wash from the left (both out of view)
    k.light("AREA", (0, 0.8, 5.5), color=(0.95, 0.97, 1.0), energy=450, size=5, target=(0, 3.5, 1.5))
    k.light("AREA", (-4, 0.5, 2.5), color=(0.92, 0.95, 1.0), energy=250, size=3, target=(0, 2.6, 1.2))
    k.camera((0.3, -1.6, 1.5), (0.0, 4.0, 2.0), lens=30)
    k.post(bloom=0.05, vignette=0.15, saturation=1.05, contrast=6)
