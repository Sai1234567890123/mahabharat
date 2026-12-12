"""REF-0020 (reel 9:16) Hermitage-forest sunbeam: locked medium-wide multiplane shot of a young Arjuna standing atop a
tall triangular mossy rock in a Naimisharanya forest clearing, reaching up as sharp diagonal golden-olive sunbeams cut
from top right to bottom left through dark emerald shade; dark burgundy foreground fern silhouettes frame the lower
corners, small white birds and glowing pollen drift in the beams. Anime cel look. Matches the reel's
framing/light/palette only."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hermitage Forest Sunbeam Rock"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Small hero standing atop the rock peak, reaching up", src="end_beats / start_beats", tags=["arjuna"], min=0.004),
    dict(item="Tall triangular mossy hero rock", src="start_beats / blender_tasks", tags=["rock"], min=0.06),
    dict(item="Dark burgundy foreground fern silhouettes framing the frame", src="art_style / camera_angle / palette", tags=["ferns"], min=0.06, where="bottom"),
    dict(item="Crisp diagonal golden sunbeams top right to bottom left", src="lighting / vfx_elements", tags=["sunbeams"], min=0.02),
    dict(item="Drifting white birds / sprites in the beams", src="middle_beats / vfx_elements", tags=["birds"], min=0.001),
    dict(item="Locked medium-wide layered composition", src="shot_scale / camera_movement", cam=dict(lens_min=24, lens_max=50)),
    dict(item="Diagonal golden-olive beams across dark emerald forest shade", src="lighting", visual=True),
    dict(item="Olive-gold, deep emerald, burgundy/violet shadows, cream bloom; Ghibli-esque gouache cel look", src="palette / art_style", visual=True),
]
VISUAL = {6: "partial: sharp diagonal beams cut top right to bottom left across a dark emerald forest and the sun rims the hero on the peak, but the beams posterize to a dull khaki-grey rather than glowing golden-olive", 7: "partial: deep emerald shade, burgundy/violet foreground ferns, mossy olive rock and cream motes/birds match with a cel posterize + ink look, but the background green is a flat saturated block and the ferns read as spiky cut-outs rather than painted gouache foliage"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    from moves import arm
    rnd = random.Random(20)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.07, 0.035), horizon=(0.07, 0.12, 0.05), ground=(0.02, 0.04, 0.02), strength=1.0)
    k.ground(c1=(0.04, 0.09, 0.03), c2=(0.09, 0.16, 0.05), scale=0.6)
    k.sun(125, 45, color=(1.0, 0.85, 0.5), strength=4.5, angle=1.0)
    k.light("AREA", (2, -8, 6), color=(0.75, 0.85, 0.45), energy=1500, size=8, target=(0, 5, 3))   # olive-green bounce fill

    # background forest: trunks and high canopy (dark emerald), a couple of deep trunks in the haze
    bark = k.mat_noise("bark", (0.06, 0.05, 0.04), (0.12, 0.1, 0.07), scale=4, rough=0.9, bump=0.5)
    leaf = k.mat_noise("canopy", (0.03, 0.09, 0.03), (0.08, 0.18, 0.05), scale=3, rough=0.8)
    for i, (x, y, r) in enumerate(((-7, 16, 1.1), (6, 18, 1.3), (-2.5, 22, 0.9), (10, 13, 1.0), (-11, 12, 1.2))):
        t = k.tree((x, y, 0), h=rnd.uniform(16, 20), trunk_r=r, canopy_r=7, bark=bark, leaf=leaf, seed=i, name=f"tree{i}", canopy_blobs=8)
        k.tag(t[0], "trees")

    # tall triangular mossy rock
    moss = k.mat_noise("moss", (0.16, 0.32, 0.07), (0.42, 0.52, 0.16), scale=3, rough=0.9, bump=0.6)
    rock = A.boulder(k, (0.3, 5.5, 1.6), (2.3, 1.8, 3.4), moss, seed=5, name="rock")
    for v in rock.data.vertices:          # taper the boulder into a tall triangular slab-peak
        f = 1.0 - 0.72 * (v.co.z + 3.4) / 6.8
        v.co.x = v.co.x * f + 0.35 * (v.co.z + 3.4) / 6.8
        v.co.y *= f
    k.tag(rock, "rock")
    k.tag(A.boulder(k, (-2.0, 4.8, 0.4), (1.2, 1.0, 0.8), moss, seed=6, name="rock_b"), "rock")
    bpy.context.view_layer.update()
    ev = rock.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    top = max(me.vertices, key=lambda v: (ev.matrix_world @ v.co).z)
    peak = ev.matrix_world @ top.co
    ev.to_mesh_clear()
    peak = Vector((peak.x, peak.y, peak.z - 0.08))
    print("REF-0020 peak", tuple(round(c, 2) for c in peak))

    h = k.hero("arjuna", tuple(peak), face=10, pose_name="stand")
    h.reset()
    arm(h, "R", (0.3, -0.2, 0.93), (0.25, -0.2, 0.95), (0.2, -0.2, 0.96))       # reaching up to the sprite
    arm(h, "L", (0.5, 0.0, -0.85), (0.4, -0.3, -0.85), (0.3, -0.3, -0.9))
    h.fingers("R", 10, spread=10)
    h.turn("head", "X", -20)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    print("REF-0020 hero rig at", tuple(round(c, 2) for c in h.rig.location))

    # diagonal sunbeams from upper right toward lower left (across frame, not at the camera)
    for r in k.light_rays((10, 13, 18), (-4, 7, 0), n=9, length=26, spread=6, width=(0.12, 0.4), color=(1.0, 0.78, 0.32),
                          strength=0.7, seed=2, name="sunbeam"):
        k.tag(r, "sunbeams")

    # white birds / sprites and pollen drifting in the beams; a small glowing sprite above his hand
    k.tag(A.flock(k, (1.5, 6.5, 7.5), (3.5, 1.5, 2.0), 7, span=(0.35, 0.6), m=k.emission("bird_white", (1.0, 0.98, 0.92), 2.5), seed=3,
                  name="birds"), "birds")
    sp = k.sphere("sprite", 0.12, tuple(peak + Vector((0.6, -0.3, 2.5))), k.emission("sprite_m", (1.0, 0.95, 0.75), 6), seg=12)
    k.tag(sp, "birds")
    k.motes((1.5, 5, 5), (5, 3, 4), n=120, r=(0.015, 0.04), color=(1.0, 0.9, 0.6), strength=4, name="pollen_motes")

    # dark burgundy / violet foreground fern silhouettes framing the lower corners
    fm = [k.mat("fern_burgundy", (0.28, 0.04, 0.08), 0.8), k.mat("fern_violet", (0.16, 0.06, 0.2), 0.8)]
    F = []
    for i in range(9):
        sx = -1 if i % 2 else 1
        x = sx * rnd.uniform(1.6, 3.6)
        F.append(k.fern_card((x, rnd.uniform(-2.8, -1.8), 0), size=rnd.uniform(2.0, 3.2), m=fm[i % 2],
                             rot=(rnd.uniform(-10, 10), 0, rnd.uniform(-30, 30)), seed=i, fronds=7, name=f"fern{i}"))
    for o in F:
        k.tag(o, "ferns")

    k.camera((0, -6.5, 1.5), (0, 6, 3.6), lens=30)
    k.post(mist=(6, 25, (0.3, 0.38, 0.15), 0.25), bloom=0.25, bloom_threshold=1.3, posterize=10, ink=0.8, vignette=0.35,
           saturation=1.0, contrast=8)
