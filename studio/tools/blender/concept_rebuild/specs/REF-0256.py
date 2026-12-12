"""REF-0256 (reel, middle beats): Arjuna in a cursed violet forest at Khandava, at full draw with a cyan divine arrow,
a floating golden mandala halo behind him, a sacred yajna fire pit blazing gold at his side, twisted purple root
arches framing the shot and a giant dark horned demon looming out of the woods. Painterly 3D-cel look. Our Arjuna
and kit only (Rama/Lakshmana become Arjuna; the second archer is left out: one rigged hero per scene). 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Khandava: Divine Arrow in the Cursed Wood"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna at full draw, the hero of the frame", src="start_beats / blender_tasks", tags=["arjuna"], min=0.04),
    dict(item="Glowing cyan-blue divine arrow on the string", src="middle_beats / vfx", tags=["arrow"], min=0.002),
    dict(item="Floating golden mandala halo behind the archer", src="vfx / blender_tasks", tags=["halo"], min=0.02),
    dict(item="Sacred yajna fire pit blazing gold", src="blender_tasks / lighting", tags=["fire"], min=0.01),
    dict(item="Giant dark horned demon looming in the woods", src="start_beats", tags=["demon"], min=0.03),
    dict(item="Twisted purple forest and root arches", src="blender_tasks / palette", tags=["forest"], min=0.12),
    dict(item="Violet-indigo ambience sculpted by orange-gold firelight and cyan arrow glow", src="lighting",
         visual=True),
    dict(item="Painterly 3D-cel look: purple woods, bronze skin, saffron cloth, fire gold, electric cyan",
         src="art_style / palette", visual=True),
]
VISUAL = {
    6: "partial: violet-indigo wood, golden fire at left and a cyan arrow glow on Arjuna; k.halo renders a filled gold disc that outshines the fire, and the demon reads only as glowing eyes in the dark canopy",
    7: "partial: purple woods, saffron-gold fire and electric cyan read; painterly filter is light and his skin reads grey-bronze, not warm bronze",
}


def build(k):
    import bpy
    import moves
    from bows import Bow
    from mathutils import Vector
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(256)
    f = bpy.context.scene.frame_current
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.03, 0.12), horizon=(0.22, 0.1, 0.32), ground=(0.04, 0.02, 0.06), strength=0.6)
    k.ground(size=200, c1=(0.06, 0.03, 0.08), c2=(0.13, 0.07, 0.14), scale=0.7, bump=0.4)
    # cursed violet wood: trees behind, root arches framing the shot
    bark = k.mat_noise("bark_v", (0.12, 0.05, 0.16), (0.24, 0.1, 0.3), scale=3.0, rough=0.8, bump=0.3)
    leaf = k.mat("leaf_v", (0.2, 0.06, 0.32), 0.8)
    F = []
    for i, (x, y) in enumerate([(-5.5, 7), (4.5, 9), (-2.0, 14), (7.5, 15), (-8.5, 12), (1.5, 20)]):
        t = k.tree((x, y, 0), h=rnd.uniform(10, 14), trunk_r=rnd.uniform(0.6, 1.0), canopy_r=5, bark=bark, leaf=leaf,
                   seed=i, roots=12, name=f"tree{i}")
        F.append(t[0] if isinstance(t, tuple) else t)
    for i, (x0, x1, y, hgt) in enumerate([(-3.4, -0.8, 1.6, 2.6), (1.4, 3.8, 2.4, 3.0), (-2.6, 2.8, 6.5, 4.5)]):
        pts = [(x0, y, 0), (x0 + 0.15 * (x1 - x0), y - 0.3, hgt * 0.7), (0.5 * (x0 + x1), y + 0.2, hgt),
               (x0 + 0.85 * (x1 - x0), y - 0.2, hgt * 0.75), (x1, y, 0)]
        F.append(A4.tube(k, pts, 0.32, 0.18, bark, name=f"root{i}"))
    for o in F:
        k.tag(o, "forest")
    # giant horned demon looming out of the wood, lunging toward camera
    dm = k.mat("demon", (0.025, 0.012, 0.035), 0.7)
    eye = k.emission("demon_eye", (1.0, 0.15, 0.55), 18)
    d = A4.titan(k, dm, eye, name="demon")
    d.rotation_euler = (0, math.radians(-15), math.radians(-90))
    d.scale = (1.6, 1.6, 1.6)
    d.location = (-1.5, 11.0, 5.2)
    k.light("AREA", (3.0, 17.0, 9.0), color=(0.7, 0.35, 1.0), energy=3000, size=4.0, target=(-1.5, 11.0, 5.5))
    k.tag(d, "demon")
    # yajna fire pit: brick kund with flame tongues
    brick = k.mat("kund", (0.35, 0.16, 0.08), 0.85)
    k.tag(k.cyl("kund", 0.75, 0.35, (-1.9, 0.6, 0), brick, seg=4, rot=(0, 0, 45)), "fire")
    fl1 = k.emission("fire_gold", (1.0, 0.55, 0.08), 8)
    fl2 = k.emission("fire_core", (1.0, 0.85, 0.35), 10)
    for i in range(7):
        x = -2.35 + i * 0.15
        o = A3.flame_shape(k, f"flame{i}", (x, 0.3), 0.9 + 0.5 * math.cos((x + 1.9) * 3), 0.3, fl1, sway=0.3,
                           phase=i * 0.9, y=0.55)
        k.tag(o, "fire")
        o2 = A3.flame_shape(k, f"flamec{i}", (x, 0.3), 0.45, 0.16, fl2, sway=0.3, phase=i * 0.9 + 0.5, y=0.5)
        k.tag(o2, "fire")
    k.light("POINT", (-1.9, 0.3, 1.0), color=(1.0, 0.5, 0.12), energy=900, size=0.5)
    k.tag(k.motes((-1.9, 0.6, 2.0), (1.0, 0.8, 1.6), n=80, r=(0.01, 0.025), color=(1.0, 0.6, 0.15), strength=10,
                  seed=2, name="embers"), "fire")
    # Arjuna at full draw, three-quarter to camera, aiming screen-left past the fire
    h = k.hero("arjuna", (0.5, 0, 0), face=-35, pose_name="bow_full_draw", tag_name="arjuna")
    A3.no_hero_subsurf()
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, "arjuna")
    bpy.context.view_layer.update()
    grip = bow.grip_world()
    sp = moves.bow_string_point(h)
    dv = (grip - sp).normalized()
    cy = k.emission("astra_cyan", (0.2, 0.85, 1.0), 12)
    k.tag(k.arrow(tuple(sp), tuple(grip + dv * 0.45), r=0.022, m=cy, head_m=cy, name="astra"), "arrow")
    glow = k.glow_falloff("astra_glow", (0.2, 0.8, 1.0), 1.0, 2.0)
    k.tag(k.sphere("astra_glow", 0.2, tuple(grip + dv * 0.4), glow, seg=16), "arrow_glow")
    k.light("POINT", tuple(grip + dv * 0.3), color=(0.2, 0.75, 1.0), energy=120, size=0.2)
    # golden mandala halo floating behind him
    cam = (1.3, -4.3, 1.05)
    head = Vector((0.5, 0.0, 1.62))
    k.tag(k.halo((head.x, head.y + 0.6, head.z), 0.95, color=(1.0, 0.72, 0.2), strength=2.0, face_to=cam, rings=3,
                 name="halo", rays=16), "halo")
    # violet fill from the wood, cool rim
    k.light("AREA", (4.0, 3.0, 4.0), color=(0.55, 0.3, 1.0), energy=400, size=3.0, target=(0.5, 0, 1.2))
    k.camera(cam, (0.0, 1.0, 2.0), lens=28)
    k.post(mist=(6.0, 30.0, (0.22, 0.1, 0.32), 0.35), bloom=0.35, kuwahara=5, vignette=0.25, saturation=1.15,
           contrast=10)
