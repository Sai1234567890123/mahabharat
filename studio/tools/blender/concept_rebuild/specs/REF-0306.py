"""REF-0306 end beat as a Mahabharata frame (9:16): Krishna against Narakasura in deep space. Over-the-shoulder of the
magma-cracked asura silhouette toward the haloed blue Krishna, palm extended, a giant golden mandala halo flaring behind
him and the spinning Sudarshana Chakra slicing across the gap. Cyan-violet nebula rim on Krishna vs orange magma glow
on the asura. Photoreal VFX cinema look, our own figures."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Sudarshana against Narakasura among the Nebulae"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Haloed blue-skinned Krishna, palm extended", src="end_beats / middle_beats", tags=["krishna"], min=0.03),
    dict(item="Over-the-shoulder magma-cracked asura silhouette in the foreground", src="end_beats / camera_angle", tags=["asura"], min=0.1),
    dict(item="Giant concentric golden mandala halo behind Krishna", src="middle_beats / vfx_elements", tags=["mandala"], min=0.04),
    dict(item="Spinning golden Sudarshana Chakra slicing through space", src="end_beats / vfx_elements", tags=["chakra"], min=0.004),
    dict(item="Nebulae, spiral galaxy and planetary spheres", src="atmosphere", tags=["cosmos"], min=0.15),
    dict(item="Embers breaking off the asura", src="end_beats", tags=["embers"], min=0.001),
    dict(item="Over-the-shoulder eye-level two-shot", src="camera_angle", cam=dict(lens_min=28)),
    dict(item="Cool cyan-violet rim on Krishna vs orange magma glow, golden mandala backlight", src="lighting", visual=True),
    dict(item="Indigo, cosmic violet, cyan-blue, magma orange, solar gold, obsidian black", src="palette", visual=True),
]
VISUAL = {7: "partial: golden mandala backlight and orange magma cracks on the asura read; the cyan-violet rim on Krishna is weak, he is lit pale and flat by the halo",
          8: "partial: indigo/violet space, magma orange, solar gold, obsidian present; cyan barely shows. The chakra overlaps Krishna's head and reads as a second halo, not a disc in flight; the asura is a lumpy rock arm and shoulder, not a readable demon silhouette"}


def build(k):
    import bpy
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(306)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.008, 0.035), horizon=(0.025, 0.02, 0.07), strength=1.0, stars=6.0, star_color=(0.8, 0.85, 1.0))
    cam = Vector((-0.8, -1.2, 1.8))
    K = Vector((0.9, 4.5, 0.6))
    # cosmos
    C = [a4.spiral_galaxy(k, (-30, 160, 70), 40, cam, color=(0.45, 0.35, 1.0), strength=2.0, tilt=50)]
    for i, (p, r, c) in enumerate((((25, 140, 40), 45, (0.55, 0.22, 0.9)), ((-20, 150, -10), 40, (0.2, 0.45, 1.0)),
                                   ((5, 160, 90), 50, (0.4, 0.2, 0.75)))):
        C.append(k.disc(f"nebula{i}", r, p, a4.soft_glow(f"neb{i}", c, 3.0, 1.4, noise=0.9), rot=(90, 0, 0)))
    pm = k.mat("planet", (0.06, 0.06, 0.1), rough=0.5)
    for i, (p, r) in enumerate((((14, 70, 30), 5), ((-12, 60, -6), 3))):
        C.append(k.sphere(f"planet{i}", r, p, pm, seg=48))
    for o in C:
        o.visible_shadow = False
        k.tag(o, "cosmos")
    # Krishna, palm out (mudra), mandala halo behind
    kr = k.hero("krishna", tuple(K), face=200, pose_name="mudra", tag_name="krishna")
    bpy.context.view_layer.update()
    hc = a4.head_point(kr, 0.5)
    md = k.halo(tuple(hc + Vector((0, 1.2, -0.2))), 1.6, color=(1.0, 0.72, 0.3), strength=2.5, face_to=cam, rings=3, rays=24, name="mandala")
    k.tag(md, "mandala")
    k.light("POINT", tuple(hc + Vector((0, 2.0, 0))), color=(1.0, 0.75, 0.35), energy=3000, size=1)
    k.light("AREA", tuple(K + Vector((-3, -1, 3))), color=(0.4, 0.7, 1.0), energy=2500, size=2, target=tuple(K + Vector((0, 0, 1))))
    k.light("AREA", tuple(K + Vector((3, 2, 2))), color=(0.6, 0.4, 1.0), energy=1200, size=2, target=tuple(K + Vector((0, 0, 1))))
    k.sphere("palm_glow", 0.12, tuple(K + Vector((0.3, -0.5, 1.3))), k.emission("palm_m", (0.7, 0.9, 1.0), 25))
    # Sudarshana Chakra in flight between them, with a spin smear
    cp = Vector((0.2, 2.6, 2.3))
    ch = a4.chakra(k, tuple(cp), 0.28, cam, strength=20, teeth=16)
    sm = k.smear(tuple(cp), 0.4, 0, 300, width=0.12, color=(1.0, 0.8, 0.4), strength=8, plane_rot=(80, 0, 0), name="chakra_spin")
    k.tag(ch, "chakra"); k.tag(sm, "chakra")
    # Narakasura: magma-cracked rock titan, back to us, filling the left foreground
    lava = a4.magma_mat(k, strength=5.0, scale=2.0, width=0.02)
    eyes = k.emission("asura_eyes", (1.0, 0.55, 0.1), 60)
    ti = a4.titan(k, lava, eyes, name="asura")
    ti.scale = (0.75, 0.75, 0.75)
    ti.location = (-1.85, 0.1, 0.55)
    ti.rotation_euler = (0, math.radians(-8), math.radians(78))
    k.tag(ti, "asura")
    k.light("POINT", (-1.4, 1.2, 0.4), color=(1.0, 0.4, 0.1), energy=300, size=0.5)
    em = k.motes((-1.6, 2.4, 1.0), (1.2, 1.0, 1.2), n=120, r=(0.01, 0.04), color=(1.0, 0.45, 0.1), strength=15, seed=6, name="embers")
    k.tag(em, "embers")
    k.camera(tuple(cam), tuple(K + Vector((0, 0, 1.2))), lens=38)
    k.post(bloom=0.7, bloom_threshold=0.8, vignette=0.35, contrast=8, saturation=1.1)
