"""REF-0357 rebuilt as an original Krishna cosmic-majesty title plate (9:16, dark monumental 3D): in a teal abyssal
Yamuna, blue Krishna dances atop the central of the five giant hooded heads of the serpent Kaliya, the coils
rising out of black water, seen from a diagonal low angle. A shaft of golden storm light falls on him from above;
bioluminescent teal mist and drifting particles fill the abyss. Krishna is the krishna rig hue-shifted blue
(baked skin and costume share one texture); Kaliya is built from primitives."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Krishna dancing on Kaliya's five hoods in the teal abyss"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna standing atop the serpent heads, readable against the dark", src="middle_beats", tags=["krishna"], min=0.012),
    dict(item="Five giant hooded Kaliya serpent heads dwarfing him", src="middle_beats / blender_tasks", tags=["kaliya"], min=0.15),
    dict(item="Golden storm god-rays falling on the hero", src="lighting / vfx_elements", tags=["rays"], min=0.02),
    dict(item="Abyssal mist particles", src="vfx_elements", tags=["mist"], min=0.002),
    dict(item="Dark abyssal water the coils rise from", src="middle_beats", tags=["water"], min=0.05),
    dict(item="Diagonal low-angle camera looking up", src="camera_angle", cam=dict(z_max=2.5, pitch_min=8)),
    dict(item="High-contrast chiaroscuro: golden god-ray against bioluminescent abyssal teal", src="lighting", visual=True),
    dict(item="Obsidian black, deep abyssal teal, luminous gold; cosmic brooding awe at monumental scale", src="palette / atmosphere",
         visual=True),
]
VISUAL = {6: "partial: gold storm shafts against obsidian black and bioluminescent teal hood bellies and ripples give strong chiaroscuro; the gold falls behind Krishna so he reads as a crisp dancing silhouette, not gold-lit, and the shafts look like flat bars",
          7: "partial: obsidian, abyssal teal and luminous gold palette; Krishna (1.4x scale) reads on the top hood but crowds the top edge, the hoods read as teal egg shapes more than serpent heads, only three of the five show (side hoods cut by the frame), the mist motes look like large snow dots and the blue hue shift does not show in silhouette"}


def _dance(h):
    """Kaliya-mardana dance: weight on the left foot, right knee lifted, arms flung out and up"""
    from moves import arm
    h.move("foot_ik.R", (0.05, -0.15, 0.35))
    arm(h, "L", (0.85, -0.1, 0.25), (0.8, -0.15, 0.5), (0.7, -0.1, 0.65))
    arm(h, "R", (0.9, -0.2, -0.2), (0.9, -0.3, 0.1), (0.85, -0.3, 0.3))
    h.fingers("L", 20, spread=15); h.fingers("R", 20, spread=15)
    h.turn("head", "X", -8)


def _serpent(k, name, base, head, r, hood, scale_m, belly_m, eye_m, look):
    from mathutils import Vector
    import _agent5 as a5
    b, hd = Vector(base), Vector(head)
    P = []
    pts = []
    for i in range(9):
        t = i / 8
        p = b.lerp(hd, t)
        p.x += math.sin(t * math.pi) * r * 2.0
        p.z = b.z + (hd.z - b.z) * (t ** 0.8)
        pts.append(p)
    for i in range(8):
        rr0 = r * (1.0 - 0.35 * i / 8)
        P.append(a5.beam(k, f"{name}_n{i}", pts[i], pts[i + 1] + (pts[i + 1] - pts[i]) * 0.08, rr0, rr0 * 0.95, scale_m))
    for p in pts[1:]:
        P.append(k.sphere(f"{name}_j{len(P)}", r * (1.0 - 0.35 * pts.index(p) / 8) * 0.98, tuple(p), scale_m, seg=16))
    # hood: a wide flattened disc behind the head, facing `look`
    d = (Vector(look) - hd).normalized()
    hood_o = k.sphere(f"{name}_hood", hood, (0, 0, 0), scale_m, seg=24, scale=(1.0, 0.18, 1.1))
    hood_o.location = hd + Vector((0, 0, hood * 0.35)) - d * hood * 0.3
    hood_o.rotation_euler = d.to_track_quat("-Y", "Z").to_euler()
    P.append(hood_o)
    belly = k.sphere(f"{name}_hoodbelly", hood * 0.55, (0, 0, 0), belly_m, seg=16, scale=(1.0, 0.12, 1.3))
    belly.location = hood_o.location + d * hood * 0.12
    belly.rotation_euler = hood_o.rotation_euler
    P.append(belly)
    snout = k.sphere(f"{name}_head", r * 1.1, tuple(hd + d * r * 0.6), scale_m, seg=16, scale=(1.0, 1.0, 0.7))
    snout.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
    snout.scale = (0.8, 1.6, 0.6)
    P.append(snout)
    for s in (-1, 1):
        side = d.cross(Vector((0, 0, 1))).normalized()
        P.append(k.sphere(f"{name}_eye{s}", r * 0.16, tuple(hd + d * r * 1.2 + side * s * r * 0.45 + Vector((0, 0, r * 0.25))), eye_m,
                          seg=8))
    return P


def build(k):
    import bpy
    import _agent5 as a5
    rnd = random.Random(357)
    k.POSES["dance_357"] = _dance
    k.render_setup(samples=16, style="3d", exposure=0.4)
    cam = (4.2, -13.0, 0.8)
    DZ = -1.6  # hoods lowered so a closer 50 mm framing keeps Krishna and the water in one frame
    k.world_sky(zenith=(0.003, 0.02, 0.025), horizon=(0.01, 0.07, 0.075), ground=(0, 0.01, 0.01), strength=1.0)
    water = k.mat("abyss_water", (0.0, 0.03, 0.035), 0.18, spec=0.6)
    k.tag(k.plane("water", 200, 200, (0, 0, 0), water), "water")
    ripple = k.emission("ripple_m", (0.1, 0.8, 0.75), 1.2)
    for i, R in enumerate((2.5, 4.0, 5.8)):
        t = k.torus(f"ripple{i}", R, 0.025, (0, 1.0, 0.02), ripple, seg=96, minor=4)
        t.visible_shadow = False
        k.tag(t, "water")
    # Kaliya: five necks rising from the water, the centre one highest, all hoods facing the camera side
    scl = k.mat_noise("kaliya_scales", (0.005, 0.03, 0.03), (0.02, 0.09, 0.08), scale=18.0, rough=0.35, bump=0.6)
    belly = k.mat("kaliya_belly", (0.15, 0.2, 0.12), 0.5, emit=(0.1, 0.9, 0.7), emit_strength=0.1)
    eye = k.emission("kaliya_eye", (0.3, 1.0, 0.8), 4.0)
    look = (cam[0] * 0.6, cam[1], 3.0)
    K = []
    for i, (bx, hx, hy, hz0, r, hood) in enumerate(((0, 0, 1.0, 5.6, 0.55, 2.0), (-3.0, -2.6, 2.0, 4.6, 0.48, 1.7),
                                                   (3.0, 2.6, 2.2, 4.4, 0.48, 1.7), (-5.5, -4.8, 3.5, 3.4, 0.42, 1.5),
                                                   (5.5, 4.8, 3.8, 3.2, 0.42, 1.5))):
        hz = hz0 + DZ
        K += _serpent(k, f"kaliya{i}", (bx, hy + 2.5, -0.5), (hx, hy, hz), r, hood, scl, belly, eye, look)
    # coils breaking the surface
    for i in range(6):
        x, y = rnd.uniform(-6, 6), rnd.uniform(2, 7)
        K.append(k.torus(f"coil{i}", rnd.uniform(0.9, 1.6), 0.38, (x, y, 0.0), scl, rot=(90, 0, rnd.uniform(0, 180)), seg=32,
                         minor=10))
    for o in K:
        k.tag(o, "kaliya")
    # Krishna on the central hood, rig hue-shifted blue
    from mathutils import Vector
    hd0 = Vector((0, 1.0, 5.6 + DZ))
    dk = (Vector(look) - hd0).normalized()
    # he dances on top of the central hood (its top edge, z = head + 0.35*hood + 1.1*hood)
    kp = hd0 + Vector((0, 0, 2.0 * 0.35 + 2.0 * 1.1 - 0.12)) - dk * 2.0 * 0.3
    h = k.hero("krishna", tuple(kp), face=-25, pose_name="dance_357", scale=1.4, tag_name="krishna")
    a5.tint_hero(h, (0.1, 0.35, 0.95), fac=0.65)
    # golden storm god-rays falling on him from above-behind
    # flat soft shafts falling from the storm above onto him (ribbons in the XZ plane, behind him: no cone blob)
    rm = k.glow_falloff("rays_m", (1.0, 0.78, 0.35), 0.9, 1.4)
    rays = []
    for i, (x0, x1, w) in enumerate(((-3.0, -0.6, 0.9), (-1.0, -0.2, 0.6), (1.2, 0.3, 0.7), (2.8, 0.7, 0.5))):
        rays.append(k.ribbon(f"ray{i}", [(x0, 3.5, 18), (x1, 2.6, kp.z + 0.5)], [w * 1.6, w * 0.5], rm, up=(0, 1, 0)))
    for o in rays:
        k.tag(o, "rays")
    k.light("SPOT", (-1.5, 6, 18), color=(1.0, 0.8, 0.45), energy=9000, size=0.6, target=tuple(kp + Vector((0, 0, 1.2))), spot=12, blend=0.4)
    # bioluminescent teal from below and behind, mist motes
    k.light("POINT", (0, 9, 2.5), color=(0.1, 0.8, 0.75), energy=4000, size=3)
    k.light("POINT", (2, -2, 1.5), color=(0.15, 0.7, 0.7), energy=400, size=2)
    k.tag(k.motes((0, 2, 4), (8, 5, 4), n=380, r=(0.02, 0.05), color=(0.3, 1.0, 0.85), strength=2.5, seed=8, name="mist"), "mist")
    k.camera(cam, (0, 1.5, 4.3), lens=50, roll=-5)
    k.post(mist=(12, 40, (0.02, 0.12, 0.12), 0.45), bloom=0.6, bloom_threshold=1.0, vignette=0.35, contrast=14, saturation=1.15)
