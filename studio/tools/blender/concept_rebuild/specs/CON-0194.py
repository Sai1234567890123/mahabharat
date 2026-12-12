"""CON-0194 Hybrid 3D-to-2D combat FX: powered-up red fighter hit by metallic-blue warrior uppercut with 2D TVPaint lightning & aura."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Hybrid 3D Brawl Uppercut & 2D TVPaint Impact FX"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Metallic-blue attacker launching uppercut strike from left", src="description / style", tags=["attacker"], min=0.03),
    dict(item="Powered-up copper-red defender blasted upward right", src="description / lighting", tags=["defender"], min=0.025),
    dict(item="2D TVPaint radial clash starburst, uppercut smear, and gold-cyan lightning", src="vfx / style", tags=["impact"], min=0.02),
    dict(item="Dark charcoal studio floor and billowing ground dust plumes", src="style (palette/vfx)", tags=["studio"], min=0.20),
    dict(item="Dynamic low-angle medium combat framing", src="camera", cam=dict(lens_max=36, z_max=1.3)),
    dict(item="Glossy 3-point mannequin speculars overridden by bright emissive 2D aura & impact flashes", src="lighting", visual=True),
    dict(item="3D mannequin blocking overlaid with raw 2D TVPaint energy and speed lines", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def _copper_fighter(k, loc, body_m, aura_m):
    parts = [
        k.cyl("df_legL", 0.11, 0.85, (-0.18, 0, 0), body_m, seg=10, rot=(25, -18, 0)),
        k.cyl("df_legR", 0.11, 0.85, (0.18, 0, 0), body_m, seg=10, rot=(-15, -25, 0)),
        k.cyl("df_waist", 0.18, 0.45, (0, 0, 0.78), body_m, seg=12, r2=0.22),
        k.sphere("df_chest", 0.28, (0, 0, 1.32), body_m, seg=14, scale=(1.2, 0.75, 1.1)),
        k.sphere("df_head", 0.15, (0.08, 0.05, 1.72), body_m, seg=12),
        k.cyl("df_armL", 0.08, 0.65, (-0.35, -0.05, 1.38), body_m, seg=8, rot=(-35, 45, 0)),
        k.cyl("df_armR", 0.08, 0.65, (0.35, 0.05, 1.32), body_m, seg=8, rot=(25, -55, 0)),
        k.smear((0, -0.05, 1.3), 0.55, -20, 210, width=0.18, color=(1.0, 0.12, 0.10), strength=7.0,
                plane_rot=(85, 0, 15), name="red_aura"),
    ]
    d = k.join(parts, "defender")
    d.location = loc
    d.rotation_euler = (math.radians(-32), math.radians(-28), math.radians(15))
    return d


def build(k):
    import bpy
    import moves
    import _agent3
    rnd = random.Random(194)
    k.render_setup(samples=20, style="anime", exposure=-0.1)
    k.world_sky(zenith=(0.04, 0.045, 0.06), horizon=(0.09, 0.09, 0.12), ground=(0.03, 0.03, 0.035), strength=0.45)

    # Minimalist dark charcoal studio floor & billowing ground dust
    studio_m = k.mat_noise("studio_charcoal", (0.045, 0.045, 0.055), (0.085, 0.085, 0.10), scale=1.5, rough=0.55, bump=0.1)
    k.tag(k.plane("studio_floor", 60, 60, (0, 10, 0), studio_m), "studio")
    k.tag(k.plane("studio_back", 50, 20, (0, 18, 9), k.mat("studio_wall", (0.04, 0.04, 0.05), rough=0.85), rot=(90, 0, 0)), "studio")
    dust_m = k.mat("tvpaint_dust", (0.38, 0.38, 0.42), rough=0.9)
    for i in range(10):
        dp = (-1.1 + rnd.uniform(-0.8, 2.2), 0.5 + rnd.uniform(-0.4, 0.8), 0.25 + rnd.uniform(0, 0.55))
        k.tag(k.sphere(f"dust_{i}", rnd.uniform(0.25, 0.55), dp, dust_m, seg=10, scale=(1.2, 0.8, 0.75)), "studio")

    # Attacker: metallic blue mannequin warrior launching upward uppercut
    blue_m = k.mat("metallic_blue", (0.14, 0.30, 0.58), rough=0.22, metal=0.85, spec=0.8)
    atk = k.hero("arjuna", (-0.65, 0.2, 0.0), face=-68, pose_name="sword_draw", tag_name="attacker", silhouette=blue_m)
    moves.arm(atk, "R", (-0.1, -0.45, -0.1), (0.25, -0.65, 0.65), (0.42, -0.75, 1.05))
    moves.arm(atk, "L", (0.35, 0.1, -0.45), (0.45, 0.2, -0.65), (0.5, 0.25, -0.8))
    atk.turn("chest", "X", -16, keep=True)
    atk.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Defender: glossy copper-red fighter blasted upward right
    copper_m = k.mat("gloss_copper_red", (0.72, 0.14, 0.08), rough=0.20, metal=0.78, spec=0.85)
    k.tag(_copper_fighter(k, (0.95, 0.45, 1.05), copper_m, copper_m), "defender")

    # 2D TVPaint impact FX: starburst halo, uppercut smear, jagged gold & cyan lightning
    cam_pos = (0.0, -4.6, 0.95)
    star = k.halo((0.12, 0.1, 1.52), 0.85, (0.95, 0.98, 1.0), strength=18.0, face_to=cam_pos, rings=1, rays=14, name="clash_star")
    up_smear = k.smear((-0.15, 0.05, 1.25), 0.95, -45, 95, width=0.22, color=(0.35, 0.90, 1.0), strength=12.0,
                       plane_rot=(85, 0, -10), name="uppercut_smear")
    b1 = _agent3.lightning_bolt(k, (0.12, 0.05, 1.52), (1.75, 0.35, 2.55), width=0.05, jitter=0.18, segs=12,
                                color=(1.0, 0.86, 0.25), strength=16.0, up=(0, -1, 0), seed=1, name="gold_bolt")
    b2 = _agent3.lightning_bolt(k, (0.12, 0.05, 1.52), (-1.45, 0.3, 2.35), width=0.045, jitter=0.18, segs=12,
                                color=(0.25, 0.88, 1.0), strength=15.0, up=(0, -1, 0), seed=2, name="cyan_bolt")
    sp = k.motes((0.15, 0.1, 1.55), (1.6, 0.6, 1.1), n=110, r=(0.008, 0.022), color=(1.0, 0.85, 0.35), strength=12.0, seed=5, name="hit_sparks")
    for o in (star, up_smear, b1, b2, sp):
        o.visible_shadow = False
        k.tag(o, "impact")

    # 3-point glossy studio lights + impact flash
    k.light("POINT", (0.12, -0.1, 1.52), color=(0.75, 0.92, 1.0), energy=420, size=0.25)
    k.light("AREA", (-2.5, -2.5, 3.2), color=(0.75, 0.85, 1.0), energy=360, size=2.5, target=(0.0, 0.3, 1.3))
    k.light("AREA", (2.8, 1.8, 2.8), color=(1.0, 0.55, 0.25), energy=520, size=2.0, target=(0.4, 0.4, 1.4))

    k.camera(cam_pos, (0.1, 0.3, 1.35), lens=30)
    k.post(mist=(8, 40, (0.05, 0.05, 0.07), 0.35), bloom=0.75, bloom_threshold=0.8, posterize=12, ink=0.85,
           ink_color=(0.02, 0.02, 0.03), contrast=10, vignette=0.35)
