"""CON-0281 Musical interlude in a Hastinapur palace chamber: a court musician sits full-figure on a low stool in a dark
walnut-timber hall, cradling a pear-bodied wooden lute (kachchapi vina) diagonally across his lap, peach-saffron silk over
his knees and a muted crimson sash. Warm paper-lantern and brass-diya pools light him; a round lattice window behind
glows cool midnight blue. Eye-level camera low over the weathered floorboards (slow push-in)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Palace chamber: the lute interlude"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Seated musician, full figure, centre frame", src="description", tags=["hero"], min=0.03, where="center"),
    dict(item="Wooden pear-bodied lute cradled across the lap", src="description", tags=["lute"], min=0.006),
    dict(item="Weathered dark walnut floorboards leading in", src="camera / palette", tags=["floor"], min=0.1),
    dict(item="Dark wooden hall: timber posts, panels and a round lattice window", src="description / style", tags=["hall"], min=0.15),
    dict(item="Warm paper lanterns and lamp flames", src="lighting", tags=["lamps"], min=0.004),
    dict(item="Gentle eye-level camera", src="camera", cam=dict(z_min=0.8, z_max=1.4)),
    dict(item="Warm lantern-amber chiaroscuro on peach-saffron silk against cool midnight-blue timber shadow",
         src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: warm lantern and diya pools, warm walnut walls and floorboards against a cool midnight-blue lattice window read well; the peach-saffron silk over the knees reads as a flat peach disc rather than draped cloth, the crimson sash is hidden by the lute, and the costume is the Arjuna rig (bare torso), not a robed court musician"}


def build(k):
    import bpy
    import moves
    import _agent4 as a4
    rnd = random.Random(281)
    k.render_setup(samples=20, style="3d", exposure=0.9)
    k.world_sky(zenith=(0.004, 0.006, 0.02), horizon=(0.006, 0.01, 0.03), ground=(0.003, 0.003, 0.006), strength=0.6)
    walnut = k.mat_noise("walnut", (0.035, 0.018, 0.009), (0.09, 0.05, 0.025), scale=6, rough=0.45, bump=0.4)
    walnut2 = k.mat_noise("walnut_dark", (0.02, 0.011, 0.006), (0.05, 0.028, 0.014), scale=5, rough=0.6, bump=0.3)
    # floorboards along the push-in
    for i in range(22):
        x = -5.25 + i * 0.5
        b = k.box(f"board{i}", (0.48, 14, 0.05), (x, 2.0, -0.025 + rnd.uniform(-0.004, 0.004)), walnut if i % 3 else walnut2)
        k.tag(b, "floor")
    # back wall of timber panels, posts and a beam; round lattice window glowing cool blue
    k.tag(k.box("wall", (11, 0.2, 5), (0, 3.2, 2.5), walnut2), "hall")
    for i, x in enumerate((-4.2, -2.1, 2.1, 4.2)):
        k.tag(k.box(f"post{i}", (0.28, 0.3, 4.6), (x, 3.0, 2.3), walnut), "hall")
    k.tag(k.box("beam", (11, 0.35, 0.35), (0, 3.0, 3.6), walnut), "hall")
    for i in range(6):
        k.tag(k.box(f"rail{i}", (1.6, 0.05, 0.05), (-3.15 if i < 3 else 3.15, 3.07, 0.7 + i % 3 * 0.9), walnut), "hall")
    jali = a4.jali_mat("lattice", color=(0.05, 0.03, 0.015), scale=5.0, hole=0.42)
    k.tag(k.disc("window_lattice", 0.95, (0, 3.08, 2.2), jali, rot=(90, 0, 0)), "hall")
    k.tag(k.torus("window_ring", 0.97, 0.07, (0, 3.06, 2.2), walnut, rot=(90, 0, 0)), "hall")
    k.disc("window_glow", 0.95, (0, 3.095, 2.2), k.emission("moon_blue", (0.12, 0.22, 0.6), 2.5), rot=(90, 0, 0))
    k.light("POINT", (0, 2.5, 2.4), color=(0.35, 0.5, 1.0), energy=150, size=0.8)
    # warm grazing pools on the back wall so the timber panels read
    for x in (-3.1, 3.1):
        k.light("POINT", (x, 2.4, 1.2), color=(1.0, 0.55, 0.22), energy=120, size=0.3)
    # side walls (cool shadow)
    for sx in (-1, 1):
        k.tag(k.box(f"side{sx}", (0.2, 8, 5), (sx * 5.5, 0, 2.5), walnut2), "hall")

    # musician: one rigged hero seated on a low stool, lute neck rising to his left
    k.tag(k.box("stool", (0.6, 0.45, 0.4), (0, 0.05, 0.2), walnut), "hall")
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="stand", tag_name="hero")
    h.reset()
    h.move("torso", (0, 0.05, -0.5))
    h.move("foot_ik.L", (0.12, -0.42, 0)); h.move("foot_ik.R", (-0.12, -0.42, 0))
    moves.arm(h, "L", (0.35, -0.45, -0.8), (0.35, -0.55, 0.6), (0.15, -0.35, 0.9))
    moves.arm(h, "R", (0.2, -0.45, -0.85), (-0.75, -0.6, 0.05), (-0.8, -0.5, -0.1))
    h.fingers("L", 45); h.fingers("R", 30)
    h.turn("head", "X", 10); h.turn("head", "Z", 8, keep=True)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    # peach-saffron silk over the knees, muted crimson sash
    silk = k.mat("peach_silk", (0.85, 0.42, 0.18), rough=0.35, spec=0.7)
    k.tag(k.sphere("silk_lap", 1.0, (0, -0.25, 0.5), silk, seg=32, scale=(0.3, 0.3, 0.09)), "hero")
    k.tag(k.torus("sash", 0.17, 0.03, (0, 0.0, 0.62), k.mat("crimson_obi", (0.35, 0.03, 0.03), rough=0.6), scale=(1.0, 0.8, 1.0)), "hero")
    # lute: pear body, soundboard, neck, bent-back pegbox, strings
    wood = k.mat("lute_wood", (0.32, 0.15, 0.06), rough=0.3, spec=0.6)
    face = k.mat("lute_face", (0.5, 0.3, 0.14), rough=0.5)
    P = [k.sphere("lute_body", 1.0, (0, 0, 0), wood, seg=32, scale=(0.17, 0.07, 0.25)),
         k.sphere("lute_top", 1.0, (0, -0.035, 0.0), face, seg=32, scale=(0.155, 0.04, 0.23)),
         k.box("lute_neck", (0.06, 0.04, 0.42), (0, -0.01, 0.42), wood),
         k.box("lute_peg", (0.07, 0.05, 0.16), (0, 0.04, 0.66), wood, rot=(-35, 0, 0)),
         k.box("lute_bridge", (0.12, 0.02, 0.02), (0, -0.08, -0.12), wood)]
    for i in range(4):
        P.append(k.box(f"lute_str{i}", (0.002, 0.002, 0.75), (-0.024 + i * 0.016, -0.08, 0.24), k.mat("str", (0.8, 0.7, 0.5), 0.3)))
    lute = k.join(P, "lute")
    lute.location = (0.0, -0.36, 0.78)
    lute.rotation_euler = (math.radians(-8), math.radians(32), 0)
    k.tag(lute, "lute")

    # paper lanterns hanging from the beam, brass diyas on the floor
    paper = k.emission("lantern_paper", (1.0, 0.55, 0.2), 3.5)
    flame = k.emission("flame", (1.0, 0.6, 0.18), 30)
    brass = k.mat("brass", (0.6, 0.38, 0.12), rough=0.3, metal=1.0)
    for i, (x, y, z) in enumerate(((-1.8, 1.0, 2.4), (1.9, 1.2, 2.2), (-3.6, 2.2, 2.6))):
        k.tag(k.cyl(f"lantern{i}", 0.2, 0.5, (x, y, z), paper, r2=0.2), "lamps")
        k.cyl(f"lantern_cord{i}", 0.006, 3.6 - z - 0.5, (x, y, z + 0.5), walnut2)
        k.light("POINT", (x, y, z + 0.25), color=(1.0, 0.55, 0.22), energy=60, size=0.3)
    for i, (x, y) in enumerate(((-0.9, -0.6), (0.95, -0.5), (-1.4, 0.6), (1.5, 0.8))):
        k.cyl(f"diya_stand{i}", 0.04, 0.55, (x, y, 0), brass, r2=0.025)
        k.cyl(f"diya{i}", 0.09, 0.04, (x, y, 0.55), brass, r2=0.06)
        k.tag(k.sphere(f"flame{i}", 0.02, (x, y, 0.64), flame, scale=(1, 1, 2.2)), "lamps")
        k.light("POINT", (x, y, 0.7), color=(1.0, 0.58, 0.22), energy=35, size=0.05)
    # warm key from a lantern pool camera-left, weak cool fill
    k.light("SPOT", (-1.6, -1.6, 2.4), color=(1.0, 0.62, 0.3), energy=260, size=0.4, target=(0, -0.2, 0.9), spot=40)
    k.light("AREA", (2.5, -2.5, 1.6), color=(0.4, 0.5, 0.9), energy=25, size=2.0, target=(0, 0, 0.9))
    k.tag(k.motes((0, 0.5, 1.6), (2.5, 1.5, 1.2), n=50, r=(0.004, 0.009), color=(1.0, 0.7, 0.4), strength=2, seed=2,
                  name="lantern_haze"), "lamps_haze")
    k.camera((0.25, -4.2, 1.05), (0, 0.4, 1.05), lens=40, dof_target=(0, -0.3, 0.9), fstop=4)
    k.post(mist=(5, 12, (0.02, 0.03, 0.07), 0.25), bloom=0.4, bloom_threshold=1.2, vignette=0.4, contrast=10, saturation=1.05)
