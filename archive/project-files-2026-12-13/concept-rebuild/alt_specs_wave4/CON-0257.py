"""CON-0257 Divine-wrath action framing: Bhima's gada thrust straight at the lens in a molten Patala cavern."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Patala Wrath: The Gada Thrust at the Lens"
TARGET_CELL = (4, 6)
CHECKLIST = [
    dict(item="Mighty warrior hero lunging toward camera", src="description", tags=["arjuna"], min=0.12),
    dict(item="Golden gada thrusting directly toward the lens", src="camera", tags=["gada"], min=0.06),
    dict(item="Pitch-black Patala cavern walls", src="lighting", tags=["cavern"], min=0.15),
    dict(item="Drifting fire embers", src="lighting / assets", tags=["embers"], min=0.002),
    dict(item="Extreme foreshortened low-angle wide lens", src="camera", cam=dict(lens_max=24, z_max=1.0, pitch_min=10)),
    dict(item="Molten-amber and crimson lava underlighting against black stone", src="lighting", visual=True),
    dict(item="Molten gold, ember orange, blood crimson, bronze, obsidian-umber palette", src="palette", visual=True),
]
VISUAL = {
    5: "partial: crimson/amber underlight and rim on a black cavern; gada head blows out to pink-white, magma crack walls read as a neon net",
    6: "partial: crimson, ember orange and black dominate; molten gold and bronze armour weak; target cell is a warm close-up of a muscular multi-armed figure, ours is a wider single hero (not foreshortened enough, gada not toward lens)",
}


def thrust(h):
    from moves import arm
    h.move("foot_ik.L", (0.1, -0.35, 0)); h.move("foot_ik.R", (-0.1, 0.35, 0))
    h.move("torso", (0, -0.12, -0.15))
    h.turn("chest", "X", 18, keep=True)
    arm(h, "R", (0.15, -0.9, -0.15), (0.05, -1, -0.2), (0, -1, -0.2))
    arm(h, "L", (0.4, -0.2, 0.9), (0.2, 0.2, 1), (0, 0, 1))
    h.fingers("R", 90); h.fingers("L", 90)
    h.turn("head", "X", -10)


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(257)
    k.POSES["thrust"] = thrust
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.01, 0.003, 0.002), strength=0.2)
    mag = a4.magma_mat(k, "cavern_magma", rock=(0.012, 0.008, 0.006), lava=(1.0, 0.25, 0.04), strength=3, scale=3.5, width=0.02)
    obs = k.mat_noise("obsidian_umber", (0.008, 0.005, 0.004), (0.05, 0.03, 0.02), scale=2, rough=0.4, bump=1.2)
    C = []
    for i in range(14):
        a = math.radians(-80 + i * 12.3)
        c = (math.sin(a) * rnd.uniform(5, 8), 3 + math.cos(a) * rnd.uniform(5, 8), rnd.uniform(0, 7))
        C.append(k.sphere(f"cw{i}", rnd.uniform(2.5, 4.0), c, obs if i % 4 else mag, seg=24, scale=(1, 1, 1.4)))
        k.displace(C[-1], strength=0.8, size=1.0, seed=i)
    C.append(k.sphere("ceiling", 12, (0, 4, 14), obs, seg=32, scale=(1, 1, 0.4)))
    floor = k.plane("floor", 40, 40, (0, 0, 0), mag)
    k.displace(floor, strength=0.15, size=0.8)
    for o in C:
        k.tag(o, "cavern")
    k.tag(floor, "cavern")
    h = k.hero("arjuna", (0, 0.4, 0), 0, "thrust", 1.05)
    # gada: from the right fist straight toward the lens
    r = h.rig
    hb = r.pose.bones["hand_fk.R"]
    p = r.matrix_world @ hb.tail
    gold = k.mat("gada_gold", (0.9, 0.55, 0.15), rough=0.25, metal=1.0)
    red = k.mat("gada_red", (0.5, 0.04, 0.02), rough=0.35, metal=0.5)
    cam = Vector((0.4, -1.75, 0.45))
    d = (cam - p).normalized()
    head_c = p + d * 0.6
    G = [a4.tube(k, [p - d * 0.25, head_c], 0.03, 0.035, gold, name="gada_shaft"),
         k.sphere("gada_head", 0.2, head_c, red, seg=32, scale=(1, 1, 1.15))]
    for j in range(8):
        a = 2 * math.pi * j / 8
        G.append(k.torus(f"gada_rib{j}", 0.2, 0.025, head_c, gold, seg=32, minor=6, rot=(90, 0, math.degrees(a))))
    G.append(k.sphere("gada_tip", 0.06, head_c + d * 0.23, gold, seg=12))
    k.tag(k.join(G, "gada"), "gada")
    k.tag(k.motes((0, 0, 2.5), (5, 4, 3), n=300, r=(0.008, 0.02), color=(1.0, 0.45, 0.08), strength=40, seed=4,
                  name="embers"), "embers")
    # lava underlight + crimson rim
    k.light("AREA", (0, -0.5, 0.05), color=(1.0, 0.4, 0.08), energy=900, size=3, target=(0, 0.4, 1.5))
    k.light("SPOT", (-2.5, 3.5, 3.5), color=(1.0, 0.1, 0.05), energy=2500, size=0.5, target=(0, 0.4, 1.4), spot=40)
    k.light("POINT", (1.5, -1, 2.5), color=(1.0, 0.6, 0.25), energy=150, size=0.5)
    k.camera(tuple(cam), (0.0, 0.4, 1.45), lens=20)
    k.post(bloom=0.6, vignette=0.45, contrast=14, saturation=1.2)
