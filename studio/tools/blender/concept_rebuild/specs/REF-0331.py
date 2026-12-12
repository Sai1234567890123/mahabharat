"""REF-0331 end beat as a Mahabharata frame (9:16): the pull-back from Krishna's eye to his cosmic form before the
Gita. Symmetric frontal axial view of a colossal multi-armed Krishna (rig re-skinned obsidian with an icy cyan
Fresnel rim) in deep space, extra arms fanned out, golden Sudarshana chakra and halo rings, blazing amber eyes and
tilak, shadowed planets held in his hands, cyan-blue nebula and warm distant spiral galaxies behind."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Cosmic form: obsidian Krishna among galaxies"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal obsidian cosmic Krishna, frontal and centred", src="end_beats / camera_angle", tags=["vishvarupa"], min=0.08, where="center"),
    dict(item="Many arms fanned out from the shoulders", src="start_beats / end_beats", tags=["vr_arms"], min=0.01),
    dict(item="Blazing golden-amber eyes and forehead tilak", src="lighting / palette / end_beats", tags=["eyes"], min=0.0003),
    dict(item="Glowing golden Sudarshana chakra and halo rings", src="start_beats / vfx_elements", tags=["halo"], min=0.003),
    dict(item="Dark shadowed planets held in his hands", src="start_beats / vfx_elements", tags=["planets"], min=0.004),
    dict(item="Spiral galaxies and cyan nebula star clouds in the void", src="atmosphere / vfx_elements", tags=["galaxy"], min=0.02),
    dict(item="Symmetric frontal axial camera", src="camera_angle", cam=dict(pitch_min=-4, pitch_max=4)),
    dict(item="Void black and indigo, icy cyan rim on obsidian skin, amber-gold eyes and chakra, warm distant galaxies", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: void black, obsidian skin with an icy cyan rim, blazing amber eyes and tilak and gold halo rings all read; the galaxies are small and the cyan nebula is faint, and the extra arms are plain tubes"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent1 as A
    import _agent4 as A4
    import _agent5 as A5
    rnd = random.Random(331)
    GOLD = (1.0, 0.68, 0.18)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.003, 0.003, 0.01), horizon=(0.01, 0.01, 0.03), ground=(0.002, 0.002, 0.006), strength=1.0)
    S = 10.0
    cam = Vector((0, -21, 11.5))
    vm = A5.rim_emit("obsidian_rim", base=(0.012, 0.015, 0.03), rim=(0.4, 0.8, 1.0), strength=1.0, rim_strength=1.3, blend=0.12)
    ring_m = k.emission("vr_ring_gold", GOLD, 3.0)
    h, parts = A5.vishvarupa(k, (0, 0, 0), S, vm, arms=4, ring_m=ring_m, chakra_m=k.emission("chakra_gold", GOLD, 4.0))
    for o in parts["arms"]:
        k.tag(o, "vr_arms")
    for o in parts["halo"]:
        o.visible_shadow = False
        k.tag(o, "halo")
    head = A5.bone_world(h, "head")
    top = A5.bone_world(h, "head", tail=True)
    print("REF-0331 head", tuple(round(c, 2) for c in head), tuple(round(c, 2) for c in top))
    em = k.emission("eye_gold", (1.0, 0.7, 0.2), 12.0)
    ec = head.lerp(top, 0.42) + Vector((0, -0.105 * S, 0))
    E = [k.sphere(f"eye{sx}", 0.022 * S, tuple(ec + Vector((sx * 0.034 * S, 0, 0))), em, seg=12, scale=(1.4, 0.6, 0.8))
         for sx in (-1, 1)]
    E.append(k.sphere("tilak", 0.012 * S, tuple(head.lerp(top, 0.68) + Vector((0, -0.11 * S, 0))), em, seg=10, scale=(0.6, 0.5, 2.6)))
    for o in E:
        k.tag(o, "eyes")
    k.light("POINT", tuple(ec + Vector((0, -2, 0))), color=GOLD, energy=400, size=0.5)
    # dark planets in the upper hands
    pm = A5.rim_emit("planet_m", base=(0.015, 0.012, 0.02), rim=(0.3, 0.55, 0.9), strength=1.0, rim_strength=1.6, blend=0.25)
    for j, (x, z, r) in enumerate(((-4.6, 17.5, 1.1), (4.8, 16.0, 1.3), (-5.2, 7.5, 1.0), (5.0, 9.0, 0.9))):
        k.tag(k.sphere(f"planet{j}", r, (x, -2.5, z), pm, seg=24), "planets")
    # deep space: nebula, galaxies, stars
    for i, (c, p, s) in enumerate((((0.15, 0.55, 1.0), (-14, 40, 20), (14, 1, 10)), ((0.3, 0.2, 0.9), (12, 42, 6), (16, 1, 9)),
                                   ((0.25, 0.8, 1.0), (8, 40, 25), (10, 1, 7)))):
        g = k.sphere(f"nebula{i}", 1.0, p, A4.soft_glow(f"neb_m{i}", c, 1.6, 1.6, noise=0.7), seg=20, scale=s)
        g.visible_shadow = False
        k.tag(g, "galaxy")
    for i, (p, r, col) in enumerate((((-6, 36, 23), 4.5, (1.0, 0.7, 0.4)), ((7.5, 38, 4), 5.5, (1.0, 0.6, 0.35)),
                                     ((5.5, 36, 24), 3.0, (0.6, 0.7, 1.0)))):
        k.tag(A4.spiral_galaxy(k, p, r, tuple(cam), color=col, core=(1.0, 0.9, 0.7), strength=2.2, name=f"galaxy{i}",
                               tilt=40 + i * 10), "galaxy")
    k.tag(k.motes((0, 30, 12), (25, 4, 20), n=500, r=(0.03, 0.1), color=(0.85, 0.92, 1.0), strength=4.0, seed=3, name="stars"), "stars")
    k.camera(tuple(cam), (0, 0, 11.5), lens=35)
    k.post(bloom=0.6, bloom_threshold=1.0, vignette=0.4, saturation=1.15, contrast=10)
