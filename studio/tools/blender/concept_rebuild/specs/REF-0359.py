"""REF-0359 symbolic insert as a Mahabharata frame (9:16): the game of dice in the Hastinapura sabha, seen top-down.
A cross-shaped crimson Chaupar board with gold-thread squares lies on a dark carved table strewn with rose petals;
three carved ivory pasa dice tumble across it, flung by Shakuni's ringed hand from the upper edge. Ivory and brass
pieces stand in the arms. Hard golden backlight from an oil lamp blooms over the board edge; deep espresso shadows
fill the rest. Sepia-gold chiaroscuro grade."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "The dice of Shakuni, overhead"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crimson cross-shaped Chaupar board centred in frame", src="middle_beats / palette", tags=["board"], min=0.15, where="center"),
    dict(item="Carved ivory dice rolling across the board", src="blender_tasks / middle_beats", tags=["dice"], min=0.006),
    dict(item="Ringed hand flinging the dice", src="shot_scale (macro hand)", tags=["hand"], min=0.01),
    dict(item="Game pieces on the board arms", src="blender_tasks", tags=["pieces"], min=0.003),
    dict(item="Crimson petals strewn round the board", src="palette (crimson petals)", tags=["petals"], min=0.003),
    dict(item="Top-down overhead dice framing", src="camera_angle", cam=dict(pitch_max=-70)),
    dict(item="Sepia bronze, antique gold, espresso blacks and muted crimson", src="palette", visual=True),
    dict(item="High-contrast backlit chiaroscuro with golden-white bloom halation", src="lighting / vfx_elements", visual=True),
]
VISUAL = {6: "pass: espresso-black surround, muted crimson board with antique-gold grid, ivory dice and bronze pieces, sepia warm cast",
          7: "partial: low oil-lamp key rakes the board with long hard shadows and the diya blooms into a warm halation at lower left, but the halation is small and the rest is dim rather than blown-out cream; the hand is a primitive build with a stick forearm (no hand rig)"}


def build(k):
    import math
    import random
    from mathutils import Vector
    rnd = random.Random(359)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.003, 0.002, 0.001), horizon=(0.006, 0.004, 0.002), strength=0.3)
    table = k.mat_noise("table_wood", (0.03, 0.015, 0.007), (0.08, 0.04, 0.018), scale=3, rough=0.45, bump=0.4)
    k.box("table", (3.0, 4.6, 0.2), (0, 0, -0.1), table)
    crimson = k.mat_noise("board_cloth", (0.2, 0.008, 0.008), (0.32, 0.02, 0.015), scale=40, rough=0.85, bump=0.2)
    goldm = k.mat("gold_thread", (0.85, 0.6, 0.22), 0.3, metal=1.0)
    arm_w, arm_l = 0.34, 0.62
    k.tag(k.box("board_c", (arm_w, arm_w, 0.012), (0, 0, 0.006), crimson), "board")
    for ang in range(4):
        d = Vector((math.cos(ang * math.pi / 2), math.sin(ang * math.pi / 2), 0))
        sz = (arm_l, arm_w, 0.012) if ang % 2 == 0 else (arm_w, arm_l, 0.012)
        c = d * (arm_w / 2 + arm_l / 2)
        k.tag(k.box(f"board_arm{ang}", sz, (c.x, c.y, 0.006), crimson), "board")
        # gold grid: 3 columns x 8 rows per arm
        for i in range(9):
            t = arm_w / 2 + arm_l * i / 8
            p = d * t
            s = (0.006, arm_w, 0.004) if ang % 2 == 0 else (arm_w, 0.006, 0.004)
            k.tag(k.box(f"gr{ang}_{i}", s, (p.x, p.y, 0.014), goldm), "board")
        for j in (-1, 1):
            off = Vector((-d.y, d.x, 0)) * (arm_w / 6 * j)
            p = c + off
            s = (arm_l, 0.006, 0.004) if ang % 2 == 0 else (0.006, arm_l, 0.004)
            k.tag(k.box(f"gl{ang}_{j}", s, (p.x, p.y, 0.014), goldm), "board")
    k.tag(k.torus("board_rim", arm_w * 0.32, 0.008, (0, 0, 0.016), goldm, seg=32, minor=6), "board")

    ivory = k.mat_noise("ivory", (0.75, 0.65, 0.48), (0.9, 0.82, 0.65), scale=30, rough=0.35, bump=0.15)
    pip = k.mat("pip", (0.03, 0.015, 0.01), 0.6)
    for i, (p, rz, tilt, z) in enumerate([((0.12, 0.16), 25, 0, 0.042), ((-0.08, 0.34), -40, 25, 0.08),
                                          ((0.22, 0.44), 70, 40, 0.13)]):
        L = 0.21
        d = k.box(f"pasa{i}", (L, 0.055, 0.055), (p[0], p[1], z), ivory, rot=(tilt, 0, rz))
        k.tag(d, "dice")
        for q in range(4):   # pips on the top face
            x = -L / 2 + L * (q + 0.5) / 4
            v = Vector((x, 0, 0.029))
            v.rotate(d.rotation_euler)
            k.tag(k.sphere(f"pip{i}_{q}", 0.006, (p[0] + v.x, p[1] + v.y, z + v.z), pip, seg=8), "dice")
    # pieces: cone gotis in four colours
    cols = [(0.85, 0.75, 0.55), (0.7, 0.45, 0.15), (0.12, 0.05, 0.03), (0.4, 0.05, 0.03)]
    for ang in range(4):
        d = Vector((math.cos(ang * math.pi / 2), math.sin(ang * math.pi / 2), 0))
        for q in range(2):
            p = d * (arm_w / 2 + arm_l * (0.3 + 0.35 * q)) + Vector((-d.y, d.x, 0)) * rnd.uniform(-0.1, 0.1)
            m = k.mat(f"goti{ang}{q}", cols[ang], 0.3, metal=0.6 if ang == 1 else 0.0)
            k.tag(k.cyl(f"goti{ang}_{q}", 0.045, 0.08, (p.x, p.y, 0.012), m, seg=12, r2=0.004), "pieces")
            k.tag(k.sphere(f"gotih{ang}_{q}", 0.024, (p.x, p.y, 0.1), m, seg=10), "pieces")
    # Shakuni's hand from upper right, palm down, fingers spread after the throw
    skin = k.mat_noise("skin", (0.32, 0.17, 0.09), (0.42, 0.24, 0.13), scale=20, rough=0.5, bump=0.1)
    hx, hy, hz = 0.34, 0.78, 0.16
    hand = [k.sphere("palm", 0.06, (hx, hy, hz), skin, seg=16, scale=(1.0, 1.25, 0.45)),
            k.cyl("forearm", 0.05, 0.7, (hx + 0.05, hy + 0.08, hz), skin, seg=12, rot=(-80, 0, -15), r2=0.06)]
    for f in range(4):
        a = math.radians(-120 - f * 18)
        base = Vector((hx, hy, hz)) + Vector((math.cos(a), math.sin(a), 0)) * 0.05
        fin = k.cyl(f"finger{f}", 0.012, 0.075, tuple(base), skin, seg=8, r2=0.009)
        dvec = Vector((math.cos(a), math.sin(a), -0.25)).normalized()
        fin.rotation_euler = dvec.to_track_quat("Z", "Y").to_euler()
        hand.append(fin)
        if f in (1, 3):
            hand.append(k.torus(f"ring{f}", 0.014, 0.004, tuple(base + dvec * 0.03), goldm, seg=16, minor=6,
                                rot=tuple(math.degrees(x) for x in fin.rotation_euler)))
    hand.append(k.cyl("thumb", 0.013, 0.06, (hx - 0.05, hy - 0.01, hz), skin, seg=8, rot=(0, -80, 10), r2=0.01))
    hand.append(k.torus("bangle", 0.06, 0.01, (hx + 0.02, hy + 0.12, hz + 0.01), goldm, rot=(80, 0, -15), seg=24, minor=8))
    for o in hand:
        k.tag(o, "hand")
    # rose petals
    petal = k.mat("petal", (0.35, 0.02, 0.03), 0.6)
    for i in range(70):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.55, 1.2)
        x, y = math.cos(a) * r * 0.9, math.sin(a) * r * 1.3
        p = k.sphere(f"petal{i}", 0.02, (x, y, 0.003), petal, seg=8, scale=(1.0, 0.7, 0.12))
        p.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        k.tag(p, "petals")
    # oil lamp at the lower-left edge: hard golden backlight + bloom
    brass = k.mat("brass", (0.6, 0.38, 0.12), 0.35, metal=1.0)
    k.cyl("diya", 0.06, 0.04, (-0.75, -1.1, 0.0), brass, seg=16, r2=0.08)
    k.sphere("flame", 0.02, (-0.75, -1.1, 0.07), k.emission("flame_m", (1.0, 0.7, 0.3), 30), scale=(1.4, 1.4, 2.4))
    k.light("POINT", (-0.75, -1.1, 0.12), color=(1.0, 0.62, 0.25), energy=25, size=0.03)
    k.light("SPOT", (-0.4, -2.2, 0.55), color=(1.0, 0.75, 0.4), energy=600, size=0.1, target=(0.1, 0.2, 0), spot=45,
            blend=0.6)
    k.light("POINT", (0.5, 1.2, 0.6), color=(1.0, 0.85, 0.6), energy=12, size=0.2)
    k.light("AREA", (0.3, 0.5, 2.6), color=(1.0, 0.8, 0.55), energy=16, size=1.2, target=(0, 0, 0))
    k.motes((0, 0, 0.35), (0.9, 1.3, 0.3), n=50, r=(0.002, 0.005), color=(1.0, 0.8, 0.45), strength=3.0, seed=2,
            name="dust")
    k.camera((0, 0.0, 3.2), (0, 0.01, 0), lens=40)
    k.post(bloom=0.9, bloom_threshold=0.8, vignette=0.45, saturation=0.9, contrast=14, tint=(1.0, 0.8, 0.55, 0.2),
           grain=0.02)
