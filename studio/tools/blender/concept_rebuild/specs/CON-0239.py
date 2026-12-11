"""CON-0239 Cosmic asura titan lunging through deep space at Krishna (astra clash in the upper heavens, Dwaraka)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Magma Titan Lunging through Deep Space toward Cosmic Krishna"
CHECKLIST = [
    dict(item="Colossal dark titan with molten-lava cracks and glowing eyes lunging through space", src="camera / lighting", tags=["titan"], min=0.12),
    dict(item="Blue-skinned Krishna floating in the cosmos ahead of the titan", src="style art / shot scale", tags=["krishna"], min=0.003),
    dict(item="Golden Sudarshana chakra and concentric mandala halo behind Krishna", src="style vfx", tags=["chakra"], min=0.004),
    dict(item="Spiral galaxy, nebula and planetary spheres", src="lighting / style atmosphere", tags=["galaxy"], min=0.08),
    dict(item="Heavy directional motion streaks behind the lunging titan", src="camera", tags=["streaks"], min=0.003),
    dict(item="Low-angle tracking camera looking up at the titan", src="camera", cam=dict(z_max=2.0, pitch_min=5, lens_max=35)),
    dict(item="Magma-orange titan vs cold cyan-violet galaxy light, gold chakra backlight", src="lighting / style lighting", visual=True),
    dict(item="Indigo, cosmic violet, cyan, magma orange, solar gold, obsidian palette", src="palette", visual=True),
]
TARGET_CELL = (1, 3)   # broken 9:16 grid on this 16:9 sheet (see kit bug note in report)
# nebula strength 1.2 -> 3.5 after preview 3 (violet nebula too faint); not re-previewed
VISUAL = {6: "partial: titan reads dark obsidian with magma rim, molten cracks and eyes too small at this scale; gold chakra halo backlights Krishna; cold galaxy light weak",
          7: "partial: indigo/black space, magma orange, solar gold present; cosmic violet nebula and cyan too faint vs the reel's saturated purple"}


def build(k):
    import bpy
    import _agent4 as a4
    from mathutils import Vector
    sc = k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.008, 0.04), horizon=(0.03, 0.02, 0.08), strength=1.0, stars=6.0, star_color=(0.8, 0.85, 1.0))
    cam = Vector((0, -12, 1.0))
    # galaxy, nebula glow and planets far behind
    gal = [a4.spiral_galaxy(k, (8, 160, 45), 55, cam, color=(0.45, 0.35, 1.0), strength=2.5, tilt=55),
           a4.spiral_galaxy(k, (-70, 200, 70), 20, cam, color=(0.35, 0.6, 1.0), strength=2.0, tilt=40, name="galaxy2")]
    for i, (p, r, c) in enumerate([((-40, 120, 40), 40, (0.5, 0.25, 0.9)), ((50, 130, 15), 35, (0.25, 0.4, 1.0)), ((0, 140, 80), 45, (0.4, 0.2, 0.7))]):
        gal.append(k.disc(f"nebula{i}", r, p, a4.soft_glow(f"neb{i}", c, 3.5, 1.5, noise=0.9), rot=(90, 0, 0)))
    pm = k.mat("planet", (0.06, 0.06, 0.09), rough=0.5)
    for i, (p, r) in enumerate([((-30, 70, 12), 6), ((34, 90, 30), 4), ((20, 55, -4), 2.5)]):
        gal.append(k.sphere(f"planet{i}", r, p, pm, seg=48))
    for o in gal:
        o.visible_shadow = False
        k.tag(o, "galaxy")
    k.light("SUN", (0, 0, 0), color=(0.55, 0.6, 1.0), energy=1.5).rotation_euler = (Vector((0, -1, -0.3))).to_track_quat("-Z", "Y").to_euler()
    # Krishna, giant and levitating, with chakra and mandala halo
    kr = k.hero("krishna", (6, 60, 6), 180 + 160, "levitate", scale=6.0)
    kc = Vector((6, 60, 6 + 1.5 * 6))
    halo = k.halo(kc + Vector((0, 3, 0)), 9.0, color=(1.0, 0.72, 0.3), strength=3, face_to=cam, rings=3, rays=16)
    ch = a4.chakra(k, kc + Vector((5, -2, 2.5)), 1.6, cam, strength=20)
    k.tag(halo, "chakra"); k.tag(ch, "chakra")
    k.light("POINT", kc + Vector((0, 4, 0)), color=(1.0, 0.75, 0.35), energy=60000, size=3)
    k.light("AREA", kc + Vector((-10, -12, 4)), color=(0.4, 0.6, 1.0), energy=40000, size=10, target=kc)
    # titan, lunging toward Krishna (+Y) past the low camera
    lava = a4.magma_mat(k, strength=3.0, scale=2.2, width=0.012)
    eyes = k.emission("titan_eyes", (1.0, 0.55, 0.1), 60)
    ti = a4.titan(k, lava, eyes)
    ti.scale = (1.6, 1.6, 1.6)
    ti.rotation_euler = (math.radians(-18), math.radians(-12), math.radians(80))
    f = sc.frame_current
    ti.location = (-2.6, -1.0, 4.4)
    ti.keyframe_insert("location", frame=f)
    ti.location = (-2.4, 0.2, 4.7)
    ti.keyframe_insert("location", frame=f + 1)
    ti.location = (-2.8, -2.2, 4.1)
    ti.keyframe_insert("location", frame=f - 1)
    sc.frame_set(f)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    k.tag(ti, "titan")
    k.light("POINT", (-0.5, -3.0, 2.0), color=(1.0, 0.4, 0.1), energy=1500, size=1)          # magma under-glow
    k.light("AREA", (-8, 14, 10), color=(0.5, 0.45, 1.0), energy=6000, size=6, target=(-2.6, -1.0, 4.4))  # cold galaxy rim
    # speed streaks trailing the titan
    import random
    rnd = random.Random(3)
    st = []
    sm = k.glow_falloff("streak_m", (1.0, 0.45, 0.15), 3.0, 1.0)
    cm = k.glow_falloff("streak_c", (0.6, 0.7, 1.0), 2.0, 1.0)
    for i in range(22):
        p0 = Vector((rnd.uniform(-6, 1), rnd.uniform(-5, 0), rnd.uniform(1.5, 7)))
        p1 = p0 + Vector((rnd.uniform(-0.6, 0.2), -rnd.uniform(2, 4), -rnd.uniform(0.4, 0.9)))
        st.append(k.ribbon(f"streak{i}", [p0, p1], [rnd.uniform(0.03, 0.09), 0.0], sm if i % 3 else cm, up=(1, 0, 0)))
    st.append(k.motes((-2.5, -1, 4), (4, 3, 3), n=140, r=(0.02, 0.06), color=(1.0, 0.5, 0.15), strength=10, seed=5, name="sparks"))
    for o in st:
        o.visible_shadow = False
        k.tag(o, "streaks")
    k.camera(cam, (1.5, 40, 11), lens=24)
    k.post(bloom=0.7, bloom_threshold=0.8, vignette=0.35, contrast=8, saturation=1.1)
