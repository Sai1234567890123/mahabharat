"""CON-0192 STAGING: medium-close dynamic action in a dark hall. A scuffed young warrior (Arjuna rig) lunges forward
through a dim pillared sabha hall at night, sword thrust ahead, while a crimson energy ring and its projectile streak
whip overhead. Low-key crimson grade: burgundy-charcoal shadows, a warm salmon-orange rim on his back and hair, dark
out-of-focus lantern lights behind. Tight eye-level, slightly Dutch camera. 2D anime cel look (anime + posterize + ink)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Staging: The Lunge Through the Crimson Hall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Scuffed young fighter lunging forward, medium-close", src="description / animation", tags=["hero"], min=0.06),
    dict(item="Energy ring / projectile streak passing above him", src="description / vfx", tags=["ring"], min=0.008,
         where="upper_half"),
    dict(item="Dim claustrophobic indoor hall (pillars, beams)", src="description / story", tags=["hall"], min=0.15),
    dict(item="Dark blurred background lights", src="lighting", tags=["lanterns"], min=0.002),
    dict(item="Tight eye-level tracking camera", src="camera", cam=dict(lens_min=35, z_max=2.0, z_min=1.0)),
    dict(item="Low-key crimson darkness, salmon-orange rim glow, burgundy-charcoal shadows, crimson FX accents",
         src="lighting / palette", visual=True),
    dict(item="2D anime cel look over 3D layout (crisp shading bands, ink edges)", src="style", visual=True),
]
VISUAL = {5: "pass: low-key crimson hall with burgundy-charcoal shadows, warm salmon-orange lanterns and rim, a hot crimson energy ring overhead",
          6: "partial: posterized cel bands and ink edges read as anime over the 3D layout, but the fighter reads more as a squared-up stance than a forward lunge, no visible scuffs, and the projectile streak is faint behind the ring"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(3)
    k.render_setup(samples=20, style="anime", exposure=0.4)
    k.world_sky(zenith=(0.03, 0.01, 0.015), horizon=(0.07, 0.02, 0.03), ground=(0.02, 0.01, 0.01), strength=0.8)
    # hall: dark timber floor, two rows of pillars receding along +Y, heavy beams, back wall
    floor = k.mat_noise("floor", (0.06, 0.025, 0.025), (0.12, 0.05, 0.04), scale=2.0, rough=0.5, bump=0.3)
    k.plane("floor", 40, 80, (0, 20, 0), floor)
    stone = k.mat_noise("hall_stone", (0.28, 0.1, 0.1), (0.45, 0.18, 0.15), scale=1.2, rough=0.8, bump=0.3)
    P = [k.box("back_wall", (14, 0.6, 7), (0, 30, 3.5), stone), k.box("ceiling", (14, 40, 0.5), (0, 12, 6.2), stone)]
    for sx in (-1, 1):
        P.append(k.box(f"side_wall{sx}", (0.6, 40, 7), (sx * 6.5, 12, 3.5), stone))
        for i in range(7):
            P.append(k.cyl(f"pil{sx}_{i}", 0.38, 5.9, (sx * 3.2, i * 4.5 - 1.0, 0), stone, seg=12))
            P.append(k.box(f"cap{sx}_{i}", (1.1, 1.1, 0.35), (sx * 3.2, i * 4.5 - 1.0, 5.75), stone))
    for i in range(7):
        P.append(k.box(f"beam{i}", (7.5, 0.5, 0.5), (0, i * 4.5 - 1.0, 5.75), stone))
    hall = k.join(P, "hall")
    k.tag(hall, "hall")
    # hanging lanterns down the hall (the dark blurred background lights)
    lamp = k.emission("lantern", (1.0, 0.5, 0.22), 20)
    L = []
    for i in range(6):
        for sx in (-1, 1):
            p = (sx * 2.4, 4 + i * 4.5, 4.6 - rnd.uniform(0, 0.6))
            L.append(k.sphere(f"lan{i}{sx}", 0.16, p, lamp, seg=10, scale=(1, 1, 1.3)))
            if i % 2 == 0:
                k.light("POINT", p, color=(1.0, 0.35, 0.15), energy=250, size=0.3)
    k.tag(k.join(L, "lanterns"), "lanterns")
    # the fighter lunging forward toward camera-left, sword thrust ahead
    h = k.hero("arjuna", (0.4, 1.2, 0), face=-30, pose_name="palm_thrust")
    h.move("torso", (0, -0.1, -0.15))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.tag(h.rig, "hero")
    k.tag(A.hold_sword(h, "R", length=1.0, m=k.mat("steel", (0.6, 0.55, 0.55), 0.25, metal=0.9))[0], "hero")
    # crimson energy ring and its projectile streak overhead
    cam = Vector((-1.6, -3.2, 1.55))
    ring_c = Vector((0.9, 2.6, 2.55))
    ring = k.torus("ring", 0.75, 0.07, tuple(ring_c), k.emission("ring_m", (1.0, 0.12, 0.1), 8), rot=(70, 0, 20), seg=48, minor=8)
    k.tag(ring, "ring")
    sm = k.glow_falloff("streak_m", (1.0, 0.25, 0.18), 1.5, 1.2)
    st = k.ribbon("streak", [(5.0, 6.0, 3.6), (2.6, 3.6, 3.3), (ring_c.x, ring_c.y, ring_c.z)], [0.02, 0.22, 0.45], sm,
                  up=tuple(cam - ring_c))
    st.visible_shadow = False
    k.tag(st, "ring_glow")
    k.light("POINT", tuple(ring_c), color=(1.0, 0.15, 0.1), energy=250, size=0.5)
    # salmon-orange rim from behind, deep crimson key from the side
    k.light("SPOT", (1.8, 5.0, 3.0), color=(1.0, 0.5, 0.32), energy=5000, size=0.6, target=(0.4, 1.2, 1.3), spot=35)
    k.light("POINT", (-1.0, -2.0, 2.5), color=(0.9, 0.3, 0.3), energy=300, size=1.5)
    k.light("SPOT", (-4.0, 0.0, 3.5), color=(0.9, 0.08, 0.1), energy=6000, size=1.0, target=(0.4, 1.2, 1.2), spot=45)
    # dust motes in the lantern light
    k.motes((0, 4, 2.5), (3, 6, 2), n=120, r=(0.01, 0.025), color=(1.0, 0.5, 0.3), strength=4, seed=2)
    k.camera(tuple(cam), (0.6, 2.0, 1.5), lens=40, roll=-8, dof_target=(0.4, 1.2, 1.3), fstop=2.8)
    k.post(mist=(6, 25, (0.25, 0.06, 0.07), 0.35), bloom=0.4, bloom_threshold=1.0, posterize=9, ink=0.8, vignette=0.4,
           tint=(1.0, 0.35, 0.35, 0.15), saturation=1.1, contrast=12)
