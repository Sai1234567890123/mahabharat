"""CON-0364 UE5 Sequencer 3D greybox pre-vis workflow: safety-orange hero mannequin surrounded by crimson enemy
mannequins holding yellow proxy weapons inside neutral grey studio architectural blocks, with green gaze/angle
measurement lines and bottom Sequencer timeline UI."""
import math

TITLE = "UE5 Sequencer greybox pre-vis: orange hero vs crimson proxies & timeline UI"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Safety-orange hero mannequin posed in the center of the blocking stage", src="palette / description", tags=["hero_proxy"], min=0.04),
    dict(item="Crimson enemy proxy mannequins aiming yellow proxy weapons", src="description / palette", tags=["enemy_proxies"], min=0.06),
    dict(item="Neutral cool grey architectural studio blockouts and steps", src="art style / palette", tags=["greybox_set"], min=0.25),
    dict(item="Green camera angle and gaze measurement overlay lines", src="vfx", tags=["angle_lines"], min=0.004),
    dict(item="Dark Sequencer timeline and waveform UI bar along the bottom", src="vfx / shot scale", tags=["sequencer_ui"], min=0.08, where="bottom"),
    dict(item="Elevated dynamic pre-vis blocking angle", src="camera", cam=dict(z_min=1.4, z_max=3.2, pitch_min=-15, pitch_max=0)),
    dict(item="Neutral studio clay lighting on safety-orange hero, crimson proxies, and cool grey blocks", src="lighting", visual=True),
]
VISUAL = {6: "pass: soft neutral clay light, safety-orange hero, crimson proxies with yellow bows and cool grey blocks read cleanly; the yellow proxy sword floats across the hero's chest rather than sitting in his hand"}


def build(k):
    import sys, pathlib, bpy
    from mathutils import Vector, Matrix
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.28, 0.30, 0.34), horizon=(0.42, 0.44, 0.48), ground=(0.22, 0.23, 0.25), strength=1.1)

    grey_blk = k.mat("greybox_studio", (0.40, 0.42, 0.45), rough=0.78)
    grey_fl = k.mat("greybox_floor", (0.28, 0.30, 0.33), rough=0.85)
    orange_m = k.mat("safety_orange", (0.98, 0.36, 0.04), rough=0.45)
    crimson_m = k.mat("enemy_crimson", (0.78, 0.08, 0.10), rough=0.45)
    yellow_w = k.mat("proxy_yellow", (0.98, 0.84, 0.12), rough=0.4)

    # Cool grey studio floor & modular architectural blockouts
    set_parts = [
        k.plane("gb_floor", 60.0, 60.0, (0.0, 6.0, 0.0), grey_fl),
        k.box("gb_dais", (5.5, 4.5, 0.45), (0.0, 2.5, 0.225), grey_blk),
        k.box("gb_wall_back", (18.0, 1.2, 6.5), (0.0, 11.0, 3.25), grey_blk),
        k.box("gb_block_l", (2.8, 3.2, 4.2), (-4.8, 6.0, 2.1), grey_blk),
        k.box("gb_block_r", (2.8, 3.2, 4.2), (4.8, 6.0, 2.1), grey_blk),
    ]
    for i in range(4):
        set_parts.append(k.box(f"gb_pil{i}", (0.8, 0.8, 5.5), (-3.8 + i * 2.5, 9.2, 2.75), grey_blk))
    for o in set_parts:
        k.tag(o, "greybox_set")

    # Safety-orange hero mannequin in center
    hero = k.hero("arjuna", (-0.2, 2.2, 0.45), -25, "sword_draw", tag_name="hero_proxy", silhouette=orange_m)
    A.slim(hero, 1)
    k.tag(k.sword((-0.5, 1.9, 1.55), length=1.1, m=yellow_w, rot=(-35, 25, -20), name="proxy_sword"), "hero_proxy")

    # Crimson enemy proxy mannequins aiming yellow proxy weapons
    for idx, (ex, ey, face) in enumerate(((-2.2, 3.8, -55), (2.1, 3.5, 50), (0.8, 5.2, 15), (-1.4, 5.6, -20))):
        foe = k.kit("krk_kaurava_soldier", (ex, ey, 0.0 if abs(ex) > 2.0 else 0.45), face, scale=1.0, m=crimson_m)
        bow = k.bow((ex * 0.85, ey - 0.5, 1.45), h=1.4, m=yellow_w, rot=(0, 0, face), name=f"y_bow{idx}")
        k.tag(foe, "enemy_proxies")
        k.tag(bow, "enemy_proxies")

    # Green angle & gaze measurement lines
    grn = k.emission("angle_green", (0.12, 1.0, 0.25), 4.0)
    for gi, (p0, p1) in enumerate((((-0.2, 2.2, 1.9), (-2.2, 3.8, 1.7)),
                                   ((-0.2, 2.2, 1.9), (2.1, 3.5, 1.7)),
                                   ((-0.2, 2.2, 0.5), (0.8, 5.2, 0.5)))):
        ln = A.beam(k, f"gaze{gi}", p0, p1, 0.018, 0.018, grn, seg=8)
        k.tag(ln, "angle_lines")
    k.tag(k.torus("stage_arc", 2.2, 0.02, (-0.2, 2.2, 0.48), grn, seg=48, minor=6), "angle_lines")

    k.light("AREA", (-4.0, -4.0, 7.0), (1.0, 0.98, 0.95), 1600, 6.0, target=(0.0, 3.0, 1.2))
    k.light("AREA", (5.0, 1.0, 5.0), (0.75, 0.85, 1.0), 800, 5.0, target=(0.0, 3.0, 1.2))

    cam = (-1.5, -2.0, 2.2)
    k.camera(cam, (0.2, 3.6, 1.05), lens=28)

    # Bottom UE5 Sequencer timeline & waveform UI + top-left WASD prompt card
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.5
    hw = d * 18.0 / 28.0
    hh = hw * 9.0 / 16.0
    seq_bg = k.emission("seq_bg", (0.035, 0.038, 0.042), 1.0)
    seq_track = k.emission("seq_track", (0.12, 0.45, 0.82), 1.4)
    seq_or = k.emission("seq_or", (0.95, 0.42, 0.06), 1.6)

    def card(name, w, h, x, y, m):
        o = k.plane(name, w, h, (0, 0, 0), m)
        o.matrix_world = M @ Matrix.Translation(Vector((x, y, -d)))
        o.visible_shadow = False
        return o

    ui_objs = [
        card("seq_bar", 2.0 * hw, hh * 0.24, 0, -hh * 0.88, seq_bg),
        card("seq_tr1", hw * 1.4, hh * 0.04, hw * 0.1, -hh * 0.83, seq_track),
        card("seq_tr2", hw * 1.1, hh * 0.04, -hw * 0.05, -hh * 0.92, seq_or),
        card("wasd_box", hw * 0.26, hh * 0.12, -hw * 0.82, hh * 0.84, seq_bg),
    ]
    for o in ui_objs:
        k.tag(o, "sequencer_ui")

    k.post(contrast=6, saturation=1.1)
