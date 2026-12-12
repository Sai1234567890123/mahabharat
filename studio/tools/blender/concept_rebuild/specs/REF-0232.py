"""REF-0232 Astra invocation in a temple courtyard: Arjuna thrusts the awakened jade-gold divine blade skyward and it
erupts in a solar-gold shockwave of radial rays and crackling arcs, while three Kaurava rivals watch from the shadowed
temple rooftops. Matches the reel's heroic low-angle tilt-up, warm gold emissive flare cutting cool slate-blue
architectural shadow, backlit dust haze and embers (9:16). Original Mahabharata staging."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Astra Invocation: The Blade Awakens"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero thrusting the awakened weapon skyward (Arjuna)", src="end_beats / mahabharata_application", tags=["arjuna"],
         min=0.05),
    dict(item="Ornate jade-gold weapon with glowing rune grooves", src="art_style / blender_tasks", tags=["weapon"], min=0.003),
    dict(item="Blinding solar-gold burst: radial rays, orb and arcs", src="vfx_elements / end_beats", tags=["burst"], min=0.03,
         where="upper_half"),
    dict(item="Traditional temple courtyard architecture", src="art_style", tags=["temple"], min=0.15),
    dict(item="Rival silhouettes on shadowed rooftops", src="start_beats", tags=["rivals"], min=0.003),
    dict(item="Suspended dust motes and flying embers", src="atmosphere / vfx_elements", tags=["embers"], min=0.001),
    dict(item="Heroic low-angle tilt-up", src="camera_angle", cam=dict(z_max=1.2, pitch_min=12)),
    dict(item="Warm golden emissive flare cutting cool slate-blue shadows and backlit haze", src="lighting / palette", visual=True),
]
VISUAL = {7: "pass: blinding gold burst, rays and arcs over Arjuna against cool slate-blue sky and stone gopuram, dust motes and embers; the burst is very large and hides the jade blade itself (only the gold hilt reads)"}


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent2 as A
    import _agent5 as F
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.17, 0.27), horizon=(0.3, 0.36, 0.45), ground=(0.08, 0.09, 0.11), strength=0.8)
    k.sun(azimuth=160, elevation=35, color=(0.65, 0.75, 1.0), strength=1.2, angle=4)
    stone = k.mat_noise("temple_stone", (0.16, 0.17, 0.2), (0.28, 0.29, 0.32), scale=3, rough=0.8)
    roof = k.mat("roof_tile", (0.08, 0.1, 0.12), 0.5)
    k.ground(c1=(0.12, 0.13, 0.15), c2=(0.2, 0.21, 0.24), scale=1.5, rough=0.6, bump=0.2)
    T = []
    # courtyard: pillared halls left and right, gate tower behind, sloped roofs where rivals stand
    for side in (-1, 1):
        for j in range(5):
            T.append(k.pillar((side * 6, 2 + j * 4, 0), h=6, r=0.4, m=stone, name=f"pil{side}{j}"))
        T.append(k.box(f"beam{side}", (1.2, 20, 0.8), (side * 6, 10, 6.4), stone))
        rf = k.box(f"roof{side}", (5, 21, 0.4), (side * 7.6, 10, 7.4), roof, rot=(0, side * -22, 0))
        T.append(rf)
    T.append(k.box("rear_hall", (16, 3, 5), (0, 17, 2.5), stone))
    T.append(k.box("rear_roof", (17, 3.6, 0.4), (0, 17, 5.1), roof))
    T.append(k.spire((0, 26, 0), h=22, r=6, m=stone, tiers=9, name="gopuram"))
    for o in T:
        k.tag(o, "temple")
    # Arjuna centre, both arms thrust high holding the blade
    h = k.hero("arjuna", (0, 5, 0), face=0, pose_name="stand")
    h.move("foot_ik.L", (0.25, -0.2, 0)); h.move("foot_ik.R", (-0.25, 0.25, 0)); h.move("torso", (0, 0, -0.1))
    arm(h, "R", (0.15, -0.15, 0.98), (0.05, -0.1, 1.0), (0.0, -0.05, 1.0))
    arm(h, "L", (0.2, -0.2, 0.95), (-0.1, -0.1, 1.0), (-0.15, -0.05, 1.0))
    h.fingers("L", 85); h.fingers("R", 85)
    h.turn("head", "X", -20)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.tag(h.rig, "arjuna")
    jade = k.mat("jade_gold", (0.1, 0.55, 0.35), 0.2, metal=0.4, emit=(1.0, 0.75, 0.25), emit_strength=4)
    sw, grip, tip = A.hold_sword(h, "R", length=1.5, m=jade, dirn=(0, -0.05, 1), name="astra_blade")
    k.tag(sw, "weapon")
    gilt = k.mat("hilt_gold", (0.9, 0.65, 0.2), 0.2, metal=1.0)
    k.tag(k.torus("guard", 0.12, 0.03, tuple(Vector(grip) + Vector((0, 0, 0.05))), gilt, seg=24, minor=6), "weapon")
    # golden burst at the tip: orb, halo rays, arcs, light rays down into the court
    cam = (0.45, 2.0, 0.45)
    tipv = Vector(tip)
    orb = k.sphere("astra_orb", 0.35, tuple(tipv + Vector((0, 0, 0.3))), k.emission("orb_m", (1.0, 0.85, 0.5), 40), seg=16)
    k.tag(orb, "burst")
    hl = k.halo(tuple(tipv + Vector((0, 0, 0.3))), 1.3, color=(1.0, 0.7, 0.25), strength=6, face_to=cam, rings=2, rays=16, name="burst_halo")
    k.tag(hl, "burst")
    arc_m = k.emission("arc_gold", (1.0, 0.9, 0.6), 25)
    rnd = random.Random(2)
    for i in range(8):
        a = 2 * math.pi * i / 8 + rnd.uniform(-0.3, 0.3)
        e = tipv + Vector((math.cos(a) * 1.4, rnd.uniform(-0.3, 0.3), 0.3 + math.sin(a) * 1.4))
        k.tag(F.bolt(k, tuple(tipv + Vector((0, 0, 0.3))), tuple(e), 7, 0.25, arc_m, 20 + i, f"arc{i}", w=0.03), "burst")
    for o in k.light_rays(tuple(tipv + Vector((0, 0.3, 0.3))), (0, 5, 0), n=6, length=10, spread=35, width=(0.08, 0.35),
                          color=(1.0, 0.75, 0.3), strength=0.6, seed=3, name="godray"):
        k.tag(o, "burst")
    k.light("POINT", tuple(tipv + Vector((0, -0.3, 0.3))), color=(1.0, 0.7, 0.3), energy=3000, size=0.4)
    # rivals on the roofs, cool silhouettes
    sil = k.mat("rival_sil", (0.02, 0.025, 0.035), 0.5)
    for i, (x, y, z, f) in enumerate(((-3.4, 16.6, 5.3, -20), (2.6, 16.8, 5.3, 25), (4.8, 16.4, 5.3, 35))):
        k.tag(k.kit("krk_kaurava_soldier", (x, y, z), f, 1.0, sil), "rivals")
    # dust motes and embers
    k.tag(A.embers((0, 6, 4), (5, 4, 4), n=300, seed=4), "embers")
    k.motes((0, 6, 3), (6, 5, 4), n=300, r=(0.005, 0.015), color=(0.7, 0.75, 0.9), strength=2, seed=8, name="dust_motes")
    k.camera(cam, (0, 7, 3.9), lens=24, roll=4)
    k.post(mist=(10, 60, (0.25, 0.3, 0.4), 0.4), bloom=1.0, bloom_threshold=0.9, vignette=0.4, saturation=1.15, contrast=10)
