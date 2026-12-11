"""REF-0019 (reel 9:16) Midnight torana silhouette: low-angle symmetrical frame looking up through a colossal ruined
stone gateway; Arjuna as a pure black silhouette raising a sword atop a pile of boulders in the opening, a blinding
cyan core light behind him throwing razor rim light along the inner jambs, cyan shafts and low ground mist, deep
midnight cobalt night. Matches the reel's framing/light/palette only (Mahabharata exile-shrine reading)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Midnight Torana Silhouette"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal ruined stone archway framing the shot", src="start_beats / composition", tags=["arch"], min=0.12),
    dict(item="Black hero silhouette raising a sword atop the boulders, centred", src="start_beats / end_beats", tags=["arjuna"], min=0.003, where="center"),
    dict(item="Foreground boulders the hero stands on", src="start_beats / blender_tasks", tags=["boulders"], min=0.02),
    dict(item="Blinding cyan light core and shafts behind the hero", src="lighting / vfx_elements", tags=["cyan_core"], min=0.01),
    dict(item="Low-angle symmetrical framing up through the arch", src="camera_angle", cam=dict(pitch_min=5, lens_max=35)),
    dict(item="Cyan backlight rim-lighting the stone edges over a pure black figure", src="lighting", visual=True),
    dict(item="Midnight cobalt, slate black and electric cyan-white; cold misty nocturnal mood", src="palette / atmosphere", visual=True),
]
VISUAL = {5: "pass: blinding cyan core behind a pure black sword-raising silhouette, razor cyan rim light along both inner jambs and the arch soffit, dark outer stone", 6: "partial: midnight cobalt sky, slate-black stone and electric cyan-white core match, low teal ground mist, but the god-rays are short separate fake shafts rather than thick volumetric beams and the stone blocks read clean rather than weathered"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    from moves import arm
    rnd = random.Random(19)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.01, 0.035), horizon=(0.02, 0.05, 0.12), ground=(0.005, 0.008, 0.02), strength=1.0, stars=0.3)
    k.ground(c1=(0.03, 0.035, 0.05), c2=(0.06, 0.07, 0.09), scale=0.5)

    # ruined gateway: two stacked-block jambs and a broken arch, weathered slate stone
    stone = k.mat_noise("slate", (0.05, 0.06, 0.08), (0.12, 0.13, 0.16), scale=3.0, rough=0.9, bump=0.6)
    G = []
    for sx in (-1, 1):
        z = 0.0
        for i in range(9):
            hgt = rnd.uniform(0.8, 1.2)
            w = 2.0 - 0.04 * i + rnd.uniform(-0.1, 0.1)
            G.append(k.box(f"jamb{sx}_{i}", (w, 2.2, hgt), (sx * 4.0 + rnd.uniform(-0.08, 0.08), 6, z + hgt / 2), stone,
                           rot=(0, 0, rnd.uniform(-2, 2))))
            z += hgt
        G.append(k.box(f"capital{sx}", (2.6, 2.6, 0.5), (sx * 4.0, 6, z + 0.25), stone))
    top = z + 0.5
    G.append(k.arch((-4.0, 6, top), (4.0, 6, top), 3.2, 1.6, stone, name="arch_ring", seg=20))
    # broken voussoir chunks along the arch's outer face
    for i in range(10):
        a = math.pi * (0.08 + 0.84 * i / 9)
        p = Vector((-math.cos(a) * 4.6, 6, top + math.sin(a) * 3.9))
        G.append(k.box(f"voussoir{i}", (1.0, 2.0, 0.9), tuple(p), stone, rot=(0, math.degrees(a) - 90 + rnd.uniform(-8, 8), 0)))
    for o in G:
        k.tag(o, "arch")
    # fallen blocks at the jamb feet
    for i in range(6):
        sx = -1 if i % 2 else 1
        k.tag(k.box(f"fallen{i}", (rnd.uniform(0.8, 1.6), rnd.uniform(0.8, 1.4), rnd.uniform(0.5, 0.9)),
                    (sx * rnd.uniform(2.5, 6.5), rnd.uniform(2.5, 5.0), 0.3), stone, rot=(rnd.uniform(-10, 10), 0, rnd.uniform(0, 60))), "arch")

    # boulder pile in the opening + the hero on top
    rock = k.mat_noise("rock", (0.04, 0.05, 0.07), (0.1, 0.11, 0.14), scale=2.5, rough=0.9, bump=0.7)
    B = [A.boulder(k, (0, 8.5, 0.5), (2.2, 1.8, 1.4), rock, seed=1, name="boulder0"),
         A.boulder(k, (-1.6, 7.6, 0.3), (1.3, 1.1, 0.9), rock, seed=2, name="boulder1"),
         A.boulder(k, (1.5, 7.4, 0.25), (1.2, 1.0, 0.8), rock, seed=3, name="boulder2"),
         A.boulder(k, (0.6, 5.5, 0.1), (0.9, 0.8, 0.5), rock, seed=4, name="boulder3")]
    for o in B:
        k.tag(o, "boulders")
    blk = k.emission("silhouette_black", (0, 0, 0), 0.0)
    h = k.hero("arjuna", (0, 8.5, 1.75), face=0, pose_name="stand")
    h.reset()
    h.move("foot_ik.L", (0.15, 0.05, 0)); h.move("foot_ik.R", (-0.12, -0.05, 0))
    arm(h, "R", (0.3, 0.0, 0.95), (0.1, 0.0, 1.0), (0.0, 0.0, 1.0))           # sword arm straight up
    arm(h, "L", (0.7, 0.1, -0.5), (0.8, 0.0, -0.4), (0.8, 0.0, -0.3))         # off arm out for balance
    h.fingers("R", 85)
    h.turn("head", "X", -10)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.set_mat(h.rig, blk)
    hand = A.bone_pt(h, ["hand_fk.R"], "tail") or Vector((0.35, 8.5, 4.2))
    sw = k.sword((0, 0, 0), length=1.2, m=blk)
    sw.location = hand - Vector((0, 0, 0.05))
    k.tag(sw, "arjuna")

    # cyan core behind him, shafts fanning toward the ground in front (not at the camera), rim lights on the jambs
    core = [k.sphere("cyan_core_hot", 0.9, (0, 13, 3.6), k.emission("core_m", (0.75, 1.0, 1.0), 12.0), seg=24),
            k.sphere("cyan_core_glow", 4.0, (0, 13, 3.6), k.glow_falloff("core_glow_m", (0.2, 0.85, 1.0), 1.5, 1.6), seg=32)]
    for o in core:
        o.visible_shadow = False
        k.tag(o, "cyan_core")
    for r in k.light_rays((0, 13, 3.6), (0, 9, 11), n=9, length=9, spread=20, width=(0.12, 0.45), color=(0.25, 0.8, 1.0),
                          strength=0.6, seed=3, name="cyan_rays"):
        k.tag(r, "cyan_rays")
    k.light("POINT", (0, 11.5, 3.5), color=(0.3, 0.9, 1.0), energy=9000, size=0.6)
    for sx in (-1, 1):
        k.light("SPOT", (sx * 1.5, 11, 4.5), color=(0.4, 0.95, 1.0), energy=6000, size=0.2, target=(sx * 3.1, 6, 5.0), spot=40)
    k.light("AREA", (0, -10, 12), color=(0.15, 0.25, 0.7), energy=800, size=10, target=(0, 6, 4))   # cobalt night fill

    # low ground mist cards
    mist = k.glow_falloff("ground_mist_m", (0.2, 0.55, 0.9), 0.35, 1.2)
    for i in range(5):
        m = k.sphere(f"ground_mist{i}", 1.0, (rnd.uniform(-5, 5), rnd.uniform(3, 11), 0.2), mist, seg=16, scale=(4.5, 2.0, 0.45))
        m.visible_shadow = False
        k.tag(m, "ground_mist")

    k.camera((0, -5.0, 0.9), (0, 6, 5.4), lens=24)
    k.post(mist=(8, 30, (0.05, 0.18, 0.35), 0.35), bloom=0.7, bloom_threshold=1.0, vignette=0.35, saturation=1.1, contrast=10)
