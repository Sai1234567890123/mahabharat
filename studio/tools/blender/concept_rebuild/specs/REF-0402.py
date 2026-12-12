"""REF-0402 (reel, single locked-off MCU) as a Mahabharata frame: Sanjaya at his writing desk in a plain grey chamber
of the Hastinapura palace, sitting left of centre and gesturing toward a wide dark 'vision panel' behind the desk that
shows the dim rocky forest ruins he is describing. Palm-leaf manuscripts, an oil lamp and a stylus lie on the desk.
Flat ambient room light, charcoal wall, the panel faintly backlit green. Eye-level desk-side angle, static.
Sanjaya is the Arjuna rig (no Sanjaya rig), 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Sanjaya describes the forest ruins at his desk"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Speaker in MCU, left of centre, gesturing with his hands", src="start_beats / shot_scale",
         tags=["sanjaya"], min=0.08),
    dict(item="Wide dark panel behind him showing dim rocky forest ruins", src="art_style / start_beats",
         tags=["screen"], min=0.03),
    dict(item="Desk in the foreground beside him", src="camera_angle", tags=["desk"], min=0.03),
    dict(item="Muted charcoal-grey wall", src="lighting / palette", tags=["wall"], min=0.15),
    dict(item="Eye-level, desk-side, locked-off framing", src="camera_angle / camera_movement",
         cam=dict(z_min=1.2, z_max=1.7, pitch_min=-10, pitch_max=10)),
    dict(item="Flat indoor ambient light against a grey wall and a backlit screen", src="lighting", visual=True),
    dict(item="Charcoal grey, navy, warm skin, small patches of forest green on the screen", src="palette",
         visual=True),
]
VISUAL = {
    5: "pass: flat soft room light, even charcoal wall falling off to dark corners, the panel a dim backlit glow",
    6: "partial: charcoal wall, navy dhoti, warm skin and small forest-green/slate-blue patches on the panel read, "
       "but the Arjuna rig's silver armour and crown add a bright metal note (no Sanjaya rig) and he stands, not sits",
}


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent3 as A3
    rnd = random.Random(402)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.32, 0.32, 0.33), horizon=(0.34, 0.34, 0.35), ground=(0.2, 0.2, 0.2), strength=0.8)
    k.light("AREA", (0.2, -2.6, 3.2), color=(1.0, 0.97, 0.92), energy=150, size=3.0, target=(-0.3, -0.5, 1.4))
    k.light("AREA", (-2.0, 0.0, 2.8), color=(0.92, 0.95, 1.0), energy=60, size=2.0, target=(-0.4, -0.5, 1.4))
    wall_m = k.mat_noise("wall", (0.06, 0.06, 0.065), (0.09, 0.09, 0.095), scale=3, rough=0.95, bump=0.1)
    k.tag(k.box("back_wall", (12, 0.2, 6), (0, 1.2, 3.0), wall_m), "wall")
    k.tag(k.box("side_wall", (0.2, 8, 6), (-2.6, -1, 3.0), wall_m), "wall")
    k.box("floor", (12, 12, 0.1), (0, 0, -0.05), k.mat("floor_m", (0.1, 0.09, 0.08), 0.9))
    # desk (teak) with manuscripts, a lamp and a stylus
    teak = k.mat_noise("teak", (0.16, 0.08, 0.04), (0.26, 0.14, 0.07), scale=12, rough=0.55)
    D = [k.box("desk_top", (2.0, 1.1, 0.06), (0.8, -0.25, 0.95), teak)]
    for i, (x, y) in enumerate([(-0.15, -0.72), (1.75, -0.72), (-0.15, 0.22), (1.75, 0.22)]):
        D.append(k.box(f"desk_leg{i}", (0.07, 0.07, 0.92), (x, y, 0.46), teak))
    palm = k.mat("palm_leaf", (0.62, 0.5, 0.3), 0.7)
    for i in range(3):
        D.append(k.box(f"manuscript{i}", (0.45, 0.06, 0.012), (0.3 + i * 0.05, -0.55 + i * 0.09, 0.99 + i * 0.013),
                       palm, rot=(0, 0, rnd.uniform(-12, 12))))
    D.append(k.cyl("lamp_bowl", 0.06, 0.04, (0.95, -0.55, 0.98), k.mat("brass", (0.6, 0.42, 0.15), 0.3, metal=1.0), r2=0.035))
    D.append(k.sphere("lamp_flame", 0.014, (0.95, -0.55, 1.04), k.emission("flame", (1.0, 0.6, 0.2), 6.0), seg=8,
                      scale=(1, 1, 2)))
    for o in D:
        k.tag(o, "desk")
    # wide vision panel (ultrawide screen): dark bezel, dim rocky-forest picture, a few tree silhouettes
    bez = k.mat("bezel", (0.02, 0.02, 0.022), 0.4)
    S = [k.box("panel_bezel", (2.0, 0.04, 0.62), (0.75, 0.45, 1.52), bez),
         k.box("panel_stand", (0.08, 0.06, 0.5), (0.75, 0.5, 1.2), bez)]
    pic = A3.noise_emission_mat("panel_pic", (0.02, 0.025, 0.022), (0.08, 0.11, 0.07), strength=0.7, scale=6.0)
    S.append(k.plane("panel_screen", 1.9, 0.54, (0.75, 0.424, 1.52), pic, rot=(90, 0, 0)))
    sky = k.emission("panel_sky", (0.1, 0.16, 0.22), 0.5)
    S.append(k.plane("panel_skyband", 1.9, 0.12, (0.75, 0.421, 1.72), sky, rot=(90, 0, 0)))
    rock = k.emission("panel_rock", (0.05, 0.05, 0.05), 1.0)
    tree = k.emission("panel_tree", (0.01, 0.05, 0.02), 1.0)
    for i in range(9):   # ruin pillars and tree spikes on the picture
        x = -0.1 + i * 0.2 + rnd.uniform(-0.05, 0.05)
        h = rnd.uniform(0.18, 0.42)
        m = rock if i % 2 == 0 else tree
        w = 0.07 if i % 2 == 0 else 0.11
        S.append(k.ribbon(f"panel_shape{i}", [(x, 0.418, 1.25), (x, 0.418, 1.25 + h)], [w, 0.01 if m is tree else w],
                          m, up=(0, 1, 0)))
    for o in S:
        k.tag(o, "screen")
    k.light("AREA", (0.75, 0.38, 1.52), color=(0.5, 0.8, 0.6), energy=8, size=1.0, target=(0.0, -1.0, 1.5))
    # Sanjaya (Arjuna rig), standing at the high desk, turned toward the camera, gesturing at the panel
    h = k.hero("arjuna", (-0.35, -0.8, 0.0), face=-28, pose_name="stand", tag_name="sanjaya")
    arm(h, "L", (0.55, -0.35, -0.6), (0.6, -0.65, 0.35), (0.7, -0.5, 0.2))
    arm(h, "R", (0.25, -0.45, -0.8), (0.05, -0.9, 0.35), (0.0, -0.8, 0.4))
    h.fingers("L", 10, spread=12); h.fingers("R", 15, spread=10)
    h.turn("head", "Z", -8)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A3.tint_hero(h, (0.06, 0.1, 0.3), fac=0.25)
    k.camera((-0.1, -2.6, 1.45), (0.15, 0.3, 1.42), lens=28)
    k.post(bloom=0.1, vignette=0.2, contrast=5, saturation=0.95)
