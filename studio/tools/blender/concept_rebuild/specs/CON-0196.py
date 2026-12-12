"""CON-0196 Night-jungle martial arts sakuga: warrior smashing dark tree trunk with glowing orange campfire uplight."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Night-Jungle Tree-Smash Sakuga Impact"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior executing dynamic upward strike against foreground tree trunk", src="description / style", tags=["warrior"], min=0.05),
    dict(item="Dark burnt-umber jungle tree trunks and night foliage", src="style (palette)", tags=["jungle"], min=0.25),
    dict(item="Crisp white-orange strike smear and flying tree-bark splinters", src="style (vfx)", tags=["smear"], min=0.008),
    dict(item="Glowing orange campfire embers drifting through night air", src="style (vfx/lighting)", tags=["embers"], min=0.002),
    dict(item="Dynamic low-angle upward action framing", src="camera", cam=dict(lens_max=38, z_max=1.0, pitch_min=5)),
    dict(item="Dramatic warm orange campfire uplight vs deep night-black and cobalt shadows", src="lighting", visual=True),
    dict(item="Theatrical 2D cel-shaded sakuga impact feel with kinetic motion energy", src="style", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import moves
    import _agent3
    rnd = random.Random(196)
    k.render_setup(samples=20, style="anime", exposure=-0.15)
    k.world_sky(zenith=(0.008, 0.012, 0.025), horizon=(0.025, 0.032, 0.055), ground=(0.006, 0.005, 0.004), strength=0.35)

    # Dark jungle floor & gnarled burnt-umber tree trunks + ferns
    k.ground(size=120, c1=(0.025, 0.018, 0.012), c2=(0.055, 0.038, 0.024), scale=2.0, rough=0.95, bump=0.4)
    bark = k.mat_noise("jungle_bark", (0.045, 0.025, 0.015), (0.11, 0.06, 0.03), scale=3.5, rough=0.9, bump=0.6)
    leaf = k.mat("jungle_leaf", (0.02, 0.05, 0.025), rough=0.8)

    main_trunk = k.cyl("impact_trunk", 0.42, 6.5, (0.92, 0.25, 0.0), bark, seg=14, r2=0.35, rot=(0, -4, 0))
    k.displace(main_trunk, 0.08, 0.8, 12)
    k.tag(main_trunk, "jungle")
    for tx, ty, tr, sd in ((-2.4, 2.8, 0.35, 1), (2.6, 3.4, 0.45, 2), (-0.5, 5.2, 0.5, 3), (1.8, 6.2, 0.38, 4)):
        tr_o, lf_o = k.tree((tx, ty, 0), h=8.0, trunk_r=tr, canopy_r=3.2, bark=bark, leaf=leaf, seed=sd, name=f"jtree_{sd}")
        k.tag(tr_o, "jungle"); k.tag(lf_o, "jungle")
    for fx, fy, rot in ((-1.8, 1.2, (75, 0, -25)), (1.6, 1.8, (75, 0, 30)), (-2.2, 3.8, (80, 0, 10))):
        k.tag(k.fern_card((fx, fy, 0.1), size=1.4, m=leaf, rot=rot, seed=int(abs(fx * 10)), name=f"jfern_{fx}"), "jungle")

    # Warrior delivering fierce upward strike against the tree trunk
    arj = k.hero("arjuna", (-0.58, 0.15, 0.0), face=-72, pose_name="sword_draw", tag_name="warrior")
    moves.arm(arj, "R", (-0.1, -0.45, -0.1), (0.35, -0.65, 0.55), (0.55, -0.7, 0.95))
    arj.turn("chest", "X", -12, keep=True)
    arj.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Motion smear + flying tree-bark splinters
    sm = k.smear((0.15, 0.12, 1.35), 0.85, -35, 75, width=0.20, color=(1.0, 0.65, 0.25), strength=10.0,
                 plane_rot=(82, 0, -8), name="strike_smear")
    k.tag(sm, "smear")
    for i in range(14):
        sp = k.box(f"splinter_{i}", (rnd.uniform(0.03, 0.08), 0.02, rnd.uniform(0.12, 0.32)),
                   (0.65 + rnd.uniform(-0.45, 0.35), 0.1 + rnd.uniform(-0.35, 0.25), 1.35 + rnd.uniform(-0.4, 0.55)),
                   bark, rot=(rnd.uniform(-60, 60), rnd.uniform(-70, 70), rnd.uniform(0, 180)))
        k.tag(sp, "smear")

    # Campfire embers & warm orange uplight vs cool cobalt night rim
    em = k.motes((-0.2, 0.4, 1.1), (2.2, 1.6, 1.2), n=140, r=(0.006, 0.018), color=(1.0, 0.48, 0.10), strength=14.0, seed=9, name="fire_embers")
    k.tag(em, "embers")
    k.light("POINT", (-0.95, -0.75, 0.32), color=(1.0, 0.46, 0.08), energy=360, size=0.25)
    k.light("SPOT", (2.8, 3.2, 3.8), color=(0.18, 0.38, 0.88), energy=950, size=0.8, target=(-0.3, 0.2, 1.3), spot=48)

    k.camera((-0.2, -3.1, 0.72), (0.2, 0.2, 1.35), lens=32, roll=-8)
    k.post(mist=(6, 30, (0.02, 0.03, 0.06), 0.45), bloom=0.65, bloom_threshold=0.85, posterize=10, ink=0.95,
           ink_color=(0.015, 0.015, 0.025), contrast=12, vignette=0.4)
