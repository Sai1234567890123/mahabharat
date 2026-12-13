"""CON-0177 Boss-entrance charge: Karna as a horned, vermilion-armoured colossus strides through shattered stone ruins
and chariot wreckage with twin molten-edged blades, under a cold slate-blue overcast; distant siege fires, drifting
smoke, orange embers, a cyan parry spark and a far sky-lightning strike. Low heroic angle looking up.
TARGET_CELL (8, 5) is a phone frame of a monitor on a purple desk; only the middle strip is the game shot, so the
score is rough (the concept text wins: no desk/monitor)."""
import math
import random
TITLE = "Karna's boss charge through the shattered ruins"
TARGET_CELL = (8, 5)
CHECKLIST = [
    dict(item="Heavily armoured horned colossus (Karna) advancing", src="description", tags=["karna"], min=0.08),
    dict(item="Twin molten-edged glowing blades", src="description / palette", tags=["blades"], min=0.006),
    dict(item="Shattered stone ruins and broken monumental pillars", src="description / vfx", tags=["ruins"], min=0.06),
    dict(item="Chariot wreckage underfoot", src="story / assets", tags=["wreck"], min=0.01),
    dict(item="Distant burning siege fires", src="lighting", tags=["fires"], min=0.003),
    dict(item="Drifting battle smoke / fog", src="vfx", tags=["smoke"], min=0.05),
    dict(item="Low angle looking slightly up at the warrior", src="camera", cam=dict(z_max=1.4, pitch_min=2)),
    dict(item="Ashen slate-blue overcast vs hot magma-orange blades, vermilion armour, amber embers, cyan spark", src="lighting / palette", visual=True),
    dict(item="High-contrast gritty dark-fantasy 3D game look", src="style", visual=True),
]
VISUAL = {7: "partial: slate overcast + molten blades, embers and cyan spark read, but the blade glow washes the armour orange instead of deep vermilion",
          8: "partial: ruins/wreck/embers give the dark-fantasy set, but the sky is too bright and flat for a high-contrast Soulslike frame"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(177)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.3, 0.38), horizon=(0.55, 0.62, 0.68), ground=(0.12, 0.13, 0.14), strength=1.0)
    k.sun(200, 35, (0.75, 0.82, 0.95), 1.6)
    k.ground(size=300, c1=(0.1, 0.11, 0.12), c2=(0.25, 0.26, 0.27), scale=0.4, bump=0.8)
    stone = k.mat_noise("ruin_stone", (0.16, 0.17, 0.19), (0.32, 0.33, 0.35), scale=2.5, rough=0.9, bump=0.6)
    # broken pillars + rubble
    for i, (x, y, hh) in enumerate([(-6, 14, 11), (-3, 22, 7), (5, 16, 13), (8.5, 24, 6), (-10, 30, 14), (12, 34, 10),
                                    (2, 40, 16), (-16, 45, 12)]):
        p = k.pillar((x, y, 0), h=hh, r=0.9, m=stone, name=f"ruin_p{i}")
        p.rotation_euler = (math.radians(rnd.uniform(-5, 5)), math.radians(rnd.uniform(-6, 6)), 0)
        k.tag(p, "ruins")
    R = [k.box(f"rubble{i}", (rnd.uniform(0.5, 2.2), rnd.uniform(0.5, 2.0), rnd.uniform(0.3, 1.2)),
               (rnd.choice((-1, 1)) * rnd.uniform(3.5, 10), rnd.uniform(6, 22), 0.2), stone, rot=(rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(0, 90)))
         for i in range(30)]
    k.tag(k.join(R, "rubble"), "ruins")
    k.tag(k.box("fallen_drum", (1.8, 5.5, 1.8), (-4.5, 9, 0.8), stone, rot=(0, 0, 30)), "ruins")
    wr = k.kit("krk_chariot_wreck", (3.6, 6.5, 0), face=-30, m=k.mat("iron", (0.08, 0.07, 0.065), 0.6, metal=0.7))
    k.tag(wr, "wreck")
    # the colossus: Karna scaled up, vermilion plate armour, horns, twin molten blades
    red = k.mat_noise("vermilion_armour", (0.3, 0.03, 0.015), (0.6, 0.08, 0.02), scale=8, rough=0.5, metal=0.6, bump=0.5)
    h = k.hero("karna", (0.0, 4.0, 0), face=-15, pose_name="sword_draw", scale=1.35, silhouette=red)
    A.slim(h, 0)
    k.tag(h.rig, "karna")
    hd = A.bone_world(h, "head")
    horn = k.mat("horn", (0.05, 0.04, 0.035), 0.5)
    for sx in (-1, 1):
        k.tag(k.cyl(f"horn{sx}", 0.07, 0.55, (hd.x + sx * 0.14, hd.y, hd.z + 0.12), horn, seg=10, r2=0.01,
                    rot=(0, sx * 38, 0)), "karna")
    molten = k.emission("molten", (1.0, 0.32, 0.04), 14)
    for i, bn in enumerate(("hand_fk.R", "hand_fk.L")):
        p = A.bone_world(h, bn)
        b = k.sword(tuple(p), length=1.7, m=molten, rot=(rnd.uniform(-60, -30), (40 if i == 0 else -40), 0), name=f"blade{i}")
        b.scale = (3.0, 3.0, 1.0)
        k.tag(b, "blades")
        k.light("POINT", tuple(p + Vector((0, -0.4, 0.5))), (1.0, 0.4, 0.1), 40, 0.4)
    # distant siege fires + smoke
    fire = k.emission("fire", (1.0, 0.42, 0.08), 12)
    for i, (x, y) in enumerate([(-9, 30), (8, 28), (14, 42), (-4, 45)]):
        k.tag(k.sphere(f"fire{i}", 1.6, (x, y, 2.0), fire, seg=10, scale=(1.4, 1, 2.0)), "fires")
        k.light("POINT", (x, y - 2, 2), (1.0, 0.45, 0.12), 2500, 2)
    for i, c in enumerate(k.cloud_blobs((0, 30, 4), (20, 12, 4), 14, r=(3, 6), color=(0.5, 0.55, 0.6), density=0.12, seed=2) or []):
        k.tag(c, "smoke")
    k.motes((0, 6, 2.5), (6, 5, 3), n=180, color=(1.0, 0.45, 0.1), strength=10, seed=3)
    cyan = k.emission("parry", (0.4, 0.95, 1.0), 25)
    pts = [Vector((-30 + rnd.uniform(-0.8, 0.8), 70, 34 - 3.6 * j)) for j in range(10)]
    k.ribbon("sky_bolt", pts, [0.25] * 10, cyan, up=(0, 1, 0))
    k.halo((-0.9, 3.0, 2.2), 0.12, (0.4, 0.95, 1.0), 20, face_to=(0.7, 0.9, 0.6), rings=1, rays=10, name="spark")
    k.camera((0.7, 0.9, 0.6), (0.0, 4, 2.1), lens=24)
    k.post(mist=(8, 50, (0.5, 0.57, 0.64), 0.55), bloom=0.6, contrast=12, saturation=0.95, vignette=0.35)
