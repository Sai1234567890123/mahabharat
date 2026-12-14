"""REF-0406 (reel, start beats 020-033: the gate burst) as a Mahabharata frame: the Rangabhoomi tournament in
Hastinapura. Arjuna strides out of the blinding sunlit gate onto the sand of the arena while the packed
tiered limestone stands curve round him under an azure sky and marigold petals drift down. Low angle from the arena
floor; clean cel-shaded anime look with sharp shadows. No dragons (the reel's creatures are not used); Arjuna is
the one rig, crowd from primitives, 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Rangabhoomi: Arjuna bursts from the sunlit gate"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero striding out of the gate onto the arena floor, centred", src="start_beats / mahabharata_application",
         tags=["arjuna"], min=0.02, where="center"),
    dict(item="Blinding sunlit gate opening behind him", src="start_beats / vfx_elements", tags=["gate"], min=0.02),
    dict(item="Tiered sandy-limestone and terracotta colosseum stands", src="palette / blender_tasks",
         tags=["stands"], min=0.15),
    dict(item="Packed tournament crowd on the tiers", src="start_beats / mahabharata_application", tags=["crowd"],
         min=0.02),
    dict(item="Drifting petals / confetti in the air", src="vfx_elements", tags=["petals"], min=0.001),
    dict(item="Low angle from the arena floor", src="camera_angle", cam=dict(z_max=1.2, pitch_min=5)),
    dict(item="Chiaroscuro gate burst against crisp bright daylight with sharp cel shadows", src="lighting",
         visual=True),
    dict(item="Sandy limestone, terracotta, azure sky, stark white light, vivid accents; clean cel-shaded look",
         src="palette / art_style", visual=True),
]
VISUAL = {
    6: "partial: a blinding white gate opening and sun pool behind the hero against crisp daylight with hard cel "
       "edges read, but the inner wall is evenly lit rather than deep chiaroscuro shadow",
    7: "pass: sandy limestone and terracotta tiers, saturated azure sky, stark white gate light and bright crowd "
       "accents under posterize + ink; crowd is primitive blocks and the stands show only at the frame edges",
}


def build(k):
    import bpy
    from mathutils import Vector
    rnd = random.Random(406)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.3, 0.75), horizon=(0.45, 0.65, 0.9), ground=(0.4, 0.32, 0.2), strength=1.0)
    k.sun(azimuth=200, elevation=42, color=(1.0, 0.93, 0.8), strength=4.0, angle=1)
    sand = k.mat_noise("arena_sand", (0.55, 0.42, 0.26), (0.68, 0.54, 0.34), scale=1.5, rough=1.0, bump=0.1)
    k.box("arena_floor", (80, 80, 0.2), (0, 0, -0.1), sand)
    lime = k.mat("limestone", (0.72, 0.6, 0.42), 0.85)
    terra = k.mat("terracotta", (0.55, 0.22, 0.1), 0.85)
    C = (0.0, -2.0)
    R0 = 12.0
    S = []
    # ring of stands: an inner wall, then tiers stepping back and up, with a gap at +Y for the gate
    for j in range(40):
        a = 2 * math.pi * j / 40
        ang = math.degrees(a)
        if abs(((ang - 90) + 180) % 360 - 180) < 6:
            continue
        for t in range(9):
            r = R0 + 0.6 + t * 1.6
            x, y = C[0] + r * math.cos(a), C[1] + r * math.sin(a)
            z0 = 5.0 + t * 1.3
            m = terra if t % 3 == 0 else lime
            if t == 0:
                S.append(k.box(f"wall{j}", (2 * math.pi * R0 / 40 + 0.1, 1.2, 5.0), (x, y, 2.5), lime,
                               rot=(0, 0, ang - 90)))
            S.append(k.box(f"tier{j}_{t}", (2 * math.pi * r / 40 + 0.1, 1.7, 0.6), (x, y, z0 + 0.3), m,
                           rot=(0, 0, ang - 90)))
            S.append(k.box(f"riser{j}_{t}", (2 * math.pi * r / 40 + 0.1, 0.3, 1.3), (x - 0.85 * math.cos(a),
                           y - 0.85 * math.sin(a), z0 - 0.35), lime if t % 3 else terra, rot=(0, 0, ang - 90)))
    for o in S:
        k.tag(o, "stands")
    # gate block: two towers and a lintel round a glowing opening
    gy = C[1] + R0
    G = [k.box("gate_towerL", (2.4, 2.4, 9.0), (-3.2, gy + 0.4, 4.5), lime),
         k.box("gate_towerR", (2.4, 2.4, 9.0), (3.2, gy + 0.4, 4.5), lime),
         k.box("gate_lintel", (8.8, 2.4, 2.4), (0, gy + 0.4, 7.8), terra)]
    k.arch((-2.0, gy - 0.8, 6.6), (2.0, gy - 0.8, 6.6), 1.0, 0.4, lime, name="gate_arch")
    glow = k.emission("gate_light", (1.0, 0.97, 0.9), 2.6)
    k.tag(k.plane("gate_opening", 4.0, 6.6, (0, gy + 1.4, 3.3), glow, rot=(90, 0, 0)), "gate")
    k.light("AREA", (0, gy + 0.9, 3.0), color=(1.0, 0.95, 0.85), energy=2500, size=3.5, target=(0, gy - 6, 1.0))
    k.tag(k.box("gate_sunpool", (4.0, 9.0, 0.02), (0, gy - 4.5, 0.01), k.emission("sun_pool", (1.0, 0.9, 0.7), 1.2)),
          "gate")
    for o in G:
        k.tag(o, "stands")
    # crowd on the tiers: simple bodies + heads, a few costume colours
    cols = [k.mat(f"crowd{i}", c, 0.8) for i, c in enumerate([(0.8, 0.3, 0.1), (0.9, 0.85, 0.75), (0.2, 0.35, 0.6),
                                                             (0.85, 0.65, 0.1), (0.5, 0.12, 0.12)])]
    skin = k.mat("crowd_skin", (0.45, 0.27, 0.16), 0.8)
    for t in range(9):
        P, H = [], []
        r = R0 + 0.6 + t * 1.6
        z0 = 5.0 + t * 1.3 + 0.6
        for j in range(160):
            a = 2 * math.pi * (j + rnd.uniform(-0.3, 0.3)) / 160
            if abs(((math.degrees(a) - 90) + 180) % 360 - 180) < 7:
                continue
            x, y = C[0] + r * math.cos(a), C[1] + r * math.sin(a)
            P.append(k.box(f"cb{t}_{j}", (0.55, 0.45, 0.8), (x, y, z0 + 0.4), cols[(j + t) % 5]))
            H.append(k.sphere(f"ch{t}_{j}", 0.2, (x, y, z0 + 0.98), skin, seg=6))
        k.tag(k.join(P, f"crowd_body{t}"), "crowd")
        k.tag(k.join(H, f"crowd_head{t}"), "crowd")
    # banners on the gate towers
    for sx in (-1, 1):
        k.plane(f"banner{sx}", 1.0, 3.0, (sx * 3.2, gy - 0.85, 6.0), k.mat(f"banner_m{sx}", (0.85, 0.15, 0.08), 0.7),
                rot=(90, 0, 0)).scale = (0.6, 0.6, 1)
    # Arjuna striding out of the gate toward camera
    h = k.hero("arjuna", (0.0, gy - 8.5, 0.0), face=0, pose_name="stand", tag_name="arjuna")
    bpy.context.view_layer.update()
    # marigold petals drifting through the air
    k.tag(k.motes((0, gy - 7, 4.0), (6, 5, 3.5), n=160, r=(0.015, 0.03), color=(1.0, 0.55, 0.12), strength=1.5,
                  seed=6), "petals")
    k.light("AREA", (1.0, gy - 17, 2.0), color=(1.0, 0.95, 0.88), energy=600, size=3, target=(0, gy - 8.5, 1.2))
    k.camera((0.5, gy - 13.0, 0.6), (0, gy, 5.5), lens=22)
    k.post(posterize=10, ink=0.9, bloom=0.2, vignette=0.2, saturation=1.15, contrast=8)
