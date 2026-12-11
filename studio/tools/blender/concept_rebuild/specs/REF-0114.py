"""REF-0114 Sabha intimidation pencil test (9:16): extreme wide, locked-off eye-level standoff on off-white paper. A
towering warrior (Karna rig in graphite grey, scaled up) stands over a tiny downed fighter in the foreground; flat cool
slate-blue cel shadow planes on the floor, faint pale-sage painted hints of hall pillars behind, a tiny swirling dust
speck in the emptiness. Graphite linework via ink post, almost no colour."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Pencil Standoff: The Towering Warrior"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Giant towering warrior in graphite line art", src="start_beats", tags=["giant"], min=0.03),
    dict(item="Tiny downed fighter facing him", src="start_beats", tags=["downed"], min=0.003),
    dict(item="Off-white paper ground and sky", src="art_style / lighting", tags=["paper"], min=0.5),
    dict(item="Flat cool slate-blue cel shadow planes", src="lighting / palette", tags=["shadow_planes"], min=0.01),
    dict(item="Faint pale-sage background hints (hall pillars)", src="art_style / palette", tags=["bg_hint"], min=0.01),
    dict(item="Tiny distant swirling dust vortex speck", src="vfx_elements / end_beats", tags=["vortex"], min=0.0005),
    dict(item="Extreme wide locked-off eye-level framing", src="camera_angle", cam=dict(pitch_max=5, pitch_min=-8, lens_max=40)),
    dict(item="Graphite grey on off-white paper with cool slate-blue shadows: heavy dread from scale", src="palette / atmosphere", visual=True),
]
VISUAL = {7: "partial: graphite figures, slate-blue shadow pools and faint sage pillars on pale paper read as a pencil-test standoff with a towering warrior over a tiny downed fighter; paper renders a flat light grey rather than warm off-white, the ink is clean CG outline not graphite strokes, and the vortex speck is barely visible"}


def build(k):
    import random
    rnd = random.Random(3)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.85, 0.85, 0.82), horizon=(0.9, 0.9, 0.87), ground=(0.85, 0.85, 0.8), strength=1.0)
    paper = k.emission("paper_m", (0.93, 0.92, 0.87), 1.2)
    k.tag(k.plane("paper_floor", 200, 200, (0, 50, 0), paper), "paper")
    k.tag(k.plane("paper_sky", 200, 80, (0, 60, 30), paper, rot=(90, 0, 0)), "paper")
    # faint sage pillars far back (painted hint)
    sage = k.emission("sage_m", (0.7, 0.82, 0.66), 1.1)
    for i in range(7):
        x = -12 + i * 4
        k.tag(k.box(f"pillar_hint{i}", (0.9, 0.9, 14), (x, 30, 7), sage), "bg_hint")
    k.tag(k.box("lintel_hint", (30, 0.9, 1.2), (0, 30, 14.5), sage), "bg_hint")
    # graphite warrior, scaled up, glaring down at the camera side
    graph = k.mat("graphite_m", (0.42, 0.43, 0.45), rough=0.8)
    k.hero("karna", (0.6, 7.0, 0), face=10, pose_name="braced", scale=2.3, tag_name="giant", silhouette=graph)
    # tiny downed fighter in the foreground, propped on an arm, facing the giant
    D = [k.cyl("d_body", 0.13, 0.6, (-0.9, 1.5, 0.1), graph, seg=10, rot=(-70, 0, 0)),
         k.sphere("d_head", 0.1, (-0.9, 2.05, 0.38), graph, seg=12),
         k.cyl("d_arm", 0.04, 0.35, (-0.75, 1.75, 0.0), graph, seg=8, rot=(-20, 20, 0)),
         k.cyl("d_leg1", 0.05, 0.6, (-1.0, 1.4, 0.04), graph, seg=8, rot=(95, 0, 10)),
         k.cyl("d_leg2", 0.05, 0.6, (-0.8, 1.4, 0.04), graph, seg=8, rot=(95, 0, -15))]
    k.tag(k.join(D, "downed"), "downed")
    # flat slate-blue shadow planes under both figures (cast long toward camera)
    sm = k.emission("slate_m", (0.48, 0.55, 0.68), 1.0)
    k.tag(k.disc("giant_shadow", 1.0, (0.6, 5.2, 0.01), sm, seg=32), "shadow_planes")
    bpy_obj = k.disc("down_shadow", 0.45, (-0.9, 1.6, 0.01), sm, seg=24)
    k.tag(bpy_obj, "shadow_planes")
    import bpy
    bpy.data.objects["giant_shadow"].scale = (1.4, 3.2, 1)
    bpy_obj.scale = (1.4, 1.2, 1)
    # tiny dust vortex speck far off to the left
    vm = k.emission("vortex_m", (0.4, 0.4, 0.42), 1.0)
    V = []
    for i in range(14):
        a = i * 0.9
        V.append(k.torus(f"vx{i}", 0.08 + 0.025 * i, 0.01, (-6 + 0.06 * math.sin(a), 20, 0.1 + i * 0.1), vm, seg=24, minor=4,
                         rot=(rnd.uniform(-10, 10), rnd.uniform(-10, 10), 0)))
    k.tag(k.join(V, "vortex"), "vortex")
    k.light("SUN", (0, 0, 10), color=(1.0, 0.98, 0.95), energy=3.0, target=(0.5, 1, -1))
    k.camera((0, -6, 1.3), (0, 12, 2.4), lens=30)
    k.post(posterize=6, ink=1.0, ink_color=(0.25, 0.25, 0.27), saturation=0.8, contrast=4, grain=0.03)
