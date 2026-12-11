"""CON-0328 Single-take knockback -> counter-attack beat, anime cel blocking: in a dark smoky stone arena lit by an amber
doorway glow, an armoured Kaurava foe tumbles through a brown dust cloud past the lens while Krishna, crimson cape flying,
charges behind him in a crackle of cyan lightning. Dutch low angle."""
import math
TITLE = "Knockback into counter-attack: Krishna charges through dust and cyan lightning"
CHECKLIST = [
    dict(item="Krishna charging with a crimson cape, cyan lightning around him", src="hero focus / palette", tags=["krishna"], min=0.02),
    dict(item="Armoured foe tumbling past the camera in the foreground", src="description / camera", tags=["foe"], min=0.04),
    dict(item="Rolling brown impact dust cloud", src="vfx", tags=["dust"], min=0.08),
    dict(item="Jagged cyan lightning arcs", src="vfx", tags=["lightning"], min=0.006),
    dict(item="Warm amber-orange doorway glow on the left of the dark arena", src="lighting", tags=["door"], min=0.01, where="left"),
    dict(item="Dark smoky stone arena walls", src="description / palette", tags=["arena"], min=0.2),
    dict(item="Tilted low Dutch angle", src="camera", cam=dict(z_max=1.5, pitch_min=0)),
    dict(item="Charcoal arena, earthy brown dust, crimson cape, electric cyan + amber accents, inked cel look", src="lighting / palette / style", visual=True),
]
TARGET_CELL = (0, 8)
VISUAL = {7: "partial: dark charcoal arena, amber barred doorway at left, brown dust cloud, crimson cape and cyan arcs read with ink lines and a Dutch tilt; dust blobs posterize into hot orange rings (too warm/bright), the tumbling foe is a dark shape in the upper frame, Krishna small; target cell has letterbox bars (shape 0)"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(328)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.012, 0.015), horizon=(0.03, 0.03, 0.03), strength=0.5)
    stone = k.mat_noise("arena_stone", (0.04, 0.04, 0.045), (0.09, 0.085, 0.08), scale=1.5, rough=0.9, bump=0.5)
    k.tag(k.plane("arena_floor", 60, 60, (0, 10, 0), stone), "arena")
    W = [k.box("wall_back", (40, 2, 14), (0, 16, 7), stone), k.box("wall_left", (2, 30, 14), (-6, 8, 7), stone)]
    for i in range(6):
        W.append(k.pillar((-4.6, 2 + i * 3.5, 0), h=12, r=0.6, m=stone, name=f"apillar{i}"))
    for o in W:
        k.tag(o, "arena")
    # amber doorway on the left wall (emissive slot + spill light)
    amb = k.emission("amber_door", (1.0, 0.5, 0.12), 6)
    d = k.box("door", (0.2, 2.6, 4.5), (-4.95, 7.6, 2.25), amb, rot=(0, 0, 0))
    k.tag(d, "door")
    for j in range(4):
        k.tag(k.box(f"door_bar{j}", (0.25, 0.12, 4.5), (-4.9, 6.7 + j * 0.6, 2.25), k.mat("bar", (0.02, 0.015, 0.01), 0.8)), "door")
    k.light("AREA", (-4.2, 7.6, 2.5), (1.0, 0.5, 0.15), 1500, 3.0, target=(0, 6, 1))
    # brown dust cloud (cel blobs) rolling across the mid-ground
    dm = k.mat("dust", (0.3, 0.18, 0.09), 0.95, emit=(0.32, 0.17, 0.07), emit_strength=0.3)
    D = [k.sphere(f"dust{i}", rnd.uniform(0.6, 1.8), (rnd.uniform(-4, 6), rnd.uniform(9, 13), rnd.uniform(2.5, 7.5)), dm, seg=12,
                  scale=(1.4, 1, 0.8)) for i in range(26)]
    k.tag(k.join(D, "dust_cloud"), "dust")
    # Krishna charging behind, crimson cape
    h = k.hero("krishna", (0.6, 4.2, 0), face=-20, pose_name="sword_draw", scale=1.0)
    A.slim(h, 0)
    k.tag(h.rig, "krishna")
    hd = A.bone_world(h, "head")
    crim = k.mat("cape", (0.6, 0.02, 0.03), 0.8)
    pts = [Vector((hd.x + 0.25 + 0.25 * t, hd.y + 0.2 + 0.2 * t, hd.z - 0.25 - 0.12 * t + 0.08 * math.sin(t * 1.4))) for t in range(8)]
    k.tag(k.ribbon("cape", pts, [0.5 + 0.06 * t for t in range(8)], crim, up=(0, 0.3, 1)), "krishna")
    # cyan lightning arcs bursting from his strike
    cy = k.emission("cyan", (0.3, 0.95, 1.0), 15)
    for i in range(5):
        p0 = Vector((hd.x - 0.4, hd.y - 0.3, hd.z - 0.3))
        p1 = p0 + Vector((rnd.uniform(-3.5, 2.5), rnd.uniform(-1, 1), rnd.uniform(-1.6, 2.0)))
        pts = [p0.lerp(p1, j / 8) + (Vector((rnd.uniform(-.3, .3), rnd.uniform(-.1, .1), rnd.uniform(-.3, .3))) if 0 < j < 8 else Vector()) for j in range(9)]
        b = k.ribbon(f"bolt{i}", pts, [0.03] * 9, cy, up=(0, 1, 0))
        b.visible_shadow = False
        k.tag(b, "lightning")
    k.light("POINT", (hd.x - 0.5, hd.y - 0.8, hd.z), (0.3, 0.85, 1.0), 120, 0.5)
    # foe tumbling past the lens, foreground right, upside-down-ish
    foe = k.kit("krk_kaurava_soldier", (-0.6, 2.2, 1.4), face=30)
    foe.rotation_euler = (math.radians(70), math.radians(-35), math.radians(30))
    k.tag(foe, "foe")
    k.camera((-0.4, -0.6, 0.7), (0.3, 5.0, 1.9), lens=26, roll=-18)
    k.post(mist=(8, 20, (0.2, 0.13, 0.07), 0.3), bloom=0.6, bloom_threshold=1.0, posterize=9, ink=0.9, contrast=8, saturation=1.1)
