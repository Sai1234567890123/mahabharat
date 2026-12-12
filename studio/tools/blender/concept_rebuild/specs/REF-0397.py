"""REF-0397 end beat as a Mahabharata frame (9:16): Drona's gurukul at a crimson sunset. A young warrior (the Arjuna
rig stands in for young Bhima) swings a gada overhead in a meadow drill, a white anime smear arc trailing the head,
while a fellow disciple rests seated in the grass; thatched ashram huts on the horizon under a fiery crimson-magenta
sky. Cel-shaded anime with ink lines. (No other show's characters or designs: our rig, primitive huts.)"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Mace drill at the gurukul sunset"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Disciple drilling with a gada beside a resting friend in the sunset meadow", src="end_beats", tags=["hero"], min=0.04, where="center"),
    dict(item="Drawn white smear arc on the strike", src="vfx_elements", tags=["smear"], min=0.005),
    dict(item="Resting companion seated in the grass", src="end_beats", tags=["friend"], min=0.003),
    dict(item="Traditional houses (thatched ashram huts) on the horizon", src="end_beats", tags=["huts"], min=0.005),
    dict(item="Olive grass meadow in the lower frame", src="palette", tags=["meadow"], min=0.1, where="bottom"),
    dict(item="Locked, slightly low wide-ish training framing", src="camera_angle / shot_scale", cam=dict(z_max=1.6, lens_max=45)),
    dict(item="Dramatic crimson sunset with painted sky gradient", src="lighting / vfx_elements", visual=True),
    dict(item="Cel-shaded anime: crisp ink lines, flat colour bands, red accent, olive grass, crimson-magenta sky", src="art_style / palette", visual=True),
]
VISUAL = {
    6: "pass: banded crimson-magenta to fiery orange sky with a low sun disc behind dark hut and tree silhouettes; the hero is front-filled so the costume still reads against it",
    7: "partial: posterized cel bands and ink edges read, red accent and olive-gold meadow present, but the rig keeps 3D texture detail and the companion is a crude primitive figure (one-rig rule), not a drawn character",
}


def build(k):
    import bpy
    import _agent2 as a2
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.05, 0.22), horizon=(1.0, 0.32, 0.08), ground=(0.08, 0.06, 0.03), strength=1.0,
                sun_dir=(0, 1, 0.06), sun_color=(1.0, 0.55, 0.2), sun_glow=2.0, glow_size=0.012)
    k.sun(azimuth=170, elevation=8, color=(1.0, 0.45, 0.2), strength=3.5)
    k.light("AREA", (2.0, 0.5, 2.2), (1.0, 0.7, 0.55), 350, 2, target=(0.2, 4, 1.3))
    g = k.ground(size=400, c1=(0.18, 0.2, 0.05), c2=(0.3, 0.3, 0.08), scale=0.5, bump=0.3)
    k.tag(g, "meadow")
    gm = k.mat("grass_m", (0.25, 0.27, 0.06), rough=0.9)
    gr = k.grass((0, 14), (12, 6), n=1500, h=(0.1, 0.3), m=gm, seed=2)
    k.tag(gr, "meadow")
    # thatched huts on the horizon
    wall = k.mat("mud", (0.45, 0.25, 0.12), rough=0.95)
    thatch = k.mat("thatch", (0.35, 0.22, 0.08), rough=0.95)
    huts = []
    for i, (x, y, s) in enumerate(((-7, 24, 1.0), (-3.5, 30, 1.2), (4.5, 26, 1.1), (8.5, 32, 0.9), (1.0, 38, 1.0))):
        huts.append(k.cyl(f"hutw{i}", 1.8 * s, 2.0 * s, (x, y, 0), wall, seg=16))
        huts.append(k.cyl(f"hutr{i}", 2.4 * s, 2.0 * s, (x, y, 2.0 * s), thatch, seg=16, r2=0.05))
    hu = k.join(huts, "huts")
    k.tag(hu, "huts")
    trees = k.mat("treedark", (0.05, 0.04, 0.03), rough=0.9)
    for i, x in enumerate((-12, 12, -10)):
        t = k.sphere(f"tree{i}", 3.0, (x, 34 + i * 3, 4.0), trees, seg=12, scale=(1, 1, 1.2))
        k.cyl(f"treet{i}", 0.3, 3.0, (x, 34 + i * 3, 0), trees, seg=8)
    # hero mid-drill, mace raised overhead
    h = k.hero("arjuna", (0.2, 4.0, 0), face=-25, pose_name="mace_lift", tag_name="hero")
    bpy.context.view_layer.update()
    pl, _ = a2.hand_pos(h, "L")
    pr, _ = a2.hand_pos(h, "R")
    grip = (pl + pr) / 2
    gold = k.mat("gada_gold", (0.8, 0.5, 0.12), rough=0.35, metal=1.0)
    md = a2.mace(grip, grip + Vector((0.35, 0.25, 0.95)), m=gold, name="gada")
    k.tag(md, "hero")
    # smear arc trailing the mace head (plane facing the camera)
    sm = k.smear((grip.x, grip.y + 0.1, grip.z - 0.2), 1.2, 40, 150, width=0.14, color=(1.0, 0.97, 0.9),
                 strength=1.2, plane_rot=(90, 0, -20))
    k.tag(sm, "smear")
    # resting companion seated on the grass (primitives, backlit dark)
    skin = k.mat("friend_m", (0.25, 0.1, 0.06), rough=0.8)
    cloth = k.mat("friend_cloth", (0.7, 0.08, 0.05), rough=0.8)
    fx, fy = -1.25, 5.6
    parts = [
        k.sphere("f_head", 0.12, (fx, fy, 0.92), skin, seg=12),
        k.cyl("f_torso", 0.17, 0.5, (fx, fy, 0.35), cloth, seg=12, r2=0.13),
        k.cyl("f_thigh", 0.08, 0.5, (fx, fy, 0.3), cloth, seg=8, rot=(90, 0, 0)),
        k.cyl("f_shin", 0.07, 0.45, (fx, fy - 0.5, 0.05), skin, seg=8),
        k.cyl("f_arm", 0.05, 0.45, (fx + 0.12, fy, 0.75), skin, seg=8, rot=(0, 140, 0)),
    ]
    fr = k.join(parts, "friend")
    k.tag(fr, "friend")
    k.camera((0.6, -0.4, 0.8), (-0.3, 4.0, 1.6), lens=30)
    k.post(posterize=10, ink=0.9, bloom=0.2, saturation=1.15, contrast=8, vignette=0.2,
           tint=(1.0, 0.6, 0.5, 0.08))
