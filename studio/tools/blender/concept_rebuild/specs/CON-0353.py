"""CON-0353 Vishada Yoga colour arc: Arjuna among his shadow doubts (2D anime / cel-shaded, 16:9). The storm beat of the
arc as one frame: Arjuna stands centred, eye-level and straight-on, arms spread wide in surrender, ringed by a crowd of
flat black shadow figures with glowing white eyes (a few horned, crimson-rimmed: the horror shadows of his doubt); behind
them a cold indigo storm sky is split by forked cyan-white lightning, and a white self-glow with a golden head halo
begins to rise around him: dark doubt giving way to luminous clarity. Terracotta/maroon ground, crimson vignette edges."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Vishada Yoga: Arjuna surrendering among shadow doubts"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna standing centred, arms spread wide in surrender", src="description / animation", tags=["arjuna"], min=0.03),
    dict(item="Crowd of black shadow figures with glowing white eyes", src="description / assets", tags=["shadows", "eyes"],
         min=0.0004),
    dict(item="Forked lightning in a cold indigo storm sky", src="vfx / lighting", tags=["lightning", "sky"], min=0.002),
    # head_halo min lowered to 0.0008: the halo ring sits behind his head, which hides most of its disc
    dict(item="White self-glow aura and golden head-halo pulse", src="vfx", tags=["aura", "head_halo"], min=0.0008),
    dict(item="Eye-level, straight-on, locked-off camera", src="camera_plan", cam=dict(z_min=1.2, z_max=2.0, pitch_min=-6, pitch_max=6)),
    dict(item="Harsh red/black vignette and cold indigo storm light turning to radiant white self-glow", src="lighting",
         visual=True),
    dict(item="Terracotta, deep maroon, crimson flashes, stormy indigo, pure black silhouettes, icy cyan-white; dread giving way to release",
         src="palette / atmosphere", visual=True),
]
VISUAL = {5: "pass: cold indigo storm sky with cyan-white forked bolts behind, crimson side light pooling red on the ground and a crimson vignette, and a radiant white self-glow with a golden head halo around Arjuna as the centre of light",
          6: "partial: terracotta/maroon ground, crimson flashes, stormy indigo, pure black shadow figures with white eyes and icy cyan-white bolts are all there; the white aura reads as an oval shell rather than light coming off his body, and his eyes cannot close (rig has no eyelid control)"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(53)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    cam = (0, -7.0, 1.5)
    # stormy indigo painted sky (gradient panel) + dim world
    sky = A.gradient_emit("storm_sky", (0.05, 0.04, 0.12), (0.12, 0.1, 0.32), strength=1.0, axis="Z", lo=-20, hi=25,
                          noise=6.0, noise_scale=0.08)
    A.flat_panel(k, "sky_panel", 140, 60, (0, 45, 12), cam, sky)
    k.tag(bpy.data.objects["sky_panel"], "sky")
    k.world_sky(zenith=(0.03, 0.025, 0.08), horizon=(0.08, 0.05, 0.12), ground=(0.03, 0.01, 0.01), strength=0.5)
    # terracotta / maroon ground
    gm = k.mat_noise("maroon_ground", (0.16, 0.04, 0.03), (0.3, 0.1, 0.06), scale=0.6, rough=0.9, bump=0.0)
    k.plane("ground", 200, 200, (0, 20, 0), gm)
    # forked cyan-white lightning
    bm = k.emission("bolt_m", (0.75, 0.9, 1.0), 8.0)
    k.tag(A.bolt(k, (-14, 40, 30), (-10, 38, 1), 11, 1.6, bm, 3, "bolt_a", w=0.5), "lightning")
    k.tag(A.bolt(k, (-12.5, 39, 16), (-17, 38, 6), 6, 1.0, bm, 4, "bolt_a2", w=0.3), "lightning")
    k.tag(A.bolt(k, (16, 40, 30), (12, 38, 6), 10, 1.4, bm, 7, "bolt_b", w=0.4), "lightning")
    k.light("POINT", (-10, 30, 12), color=(0.55, 0.65, 1.0), energy=60000, size=4)
    # cold indigo key from behind, crimson rim from the sides, soft white front fill on the hero
    k.sun(azimuth=170, elevation=25, color=(0.45, 0.5, 1.0), strength=1.5)
    k.light("POINT", (-5, 2, 2.5), color=(1.0, 0.08, 0.05), energy=700, size=1)
    k.light("POINT", (5, 2, 2.5), color=(1.0, 0.08, 0.05), energy=700, size=1)
    # Arjuna, arms spread in surrender
    A.register_poses4(k)
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="arms_spread", tag_name="arjuna")
    A.no_hero_subsurf()
    bpy.context.view_layer.update()
    head = A.bone_world(h, "head", tail=True)
    k.light("AREA", (0, -4, 2.2), color=(1.0, 0.95, 0.9), energy=250, size=2, target=(0, 0, 1.3))
    # white self-glow aura behind him and a golden head halo
    aura = k.glow_falloff("aura_m", (0.92, 0.95, 1.0), 0.9, 3.5)
    a = k.sphere("aura", 1.2, (0, 0.8, 1.0), aura, seg=24, scale=(1.0, 0.6, 1.3))
    a.visible_shadow = False
    k.tag(a, "aura")
    k.light("POINT", (0, 0.8, 1.3), color=(0.9, 0.95, 1.0), energy=400, size=0.5)
    hh = k.halo((0, 0.3, 1.72), 0.42, color=(1.0, 0.75, 0.25), strength=5, face_to=cam, rings=2, rays=10,
                name="head_halo")
    for o in (hh if isinstance(hh, (list, tuple)) else [hh]):
        k.tag(o, "head_halo")
    # shadow crowd: rings of black figures with white eyes, a few horned with crimson rims
    black = k.emission("shadow_black", (0.004, 0.003, 0.006), 1.0)
    eye_m = k.emission("eye_white", (1.0, 1.0, 1.0), 12.0)
    n = 0
    for ring, (r, cnt) in enumerate(((2.6, 8), (4.2, 12), (6.2, 16))):
        for i in range(cnt):
            ang = math.radians(-70 + 320 * (i + rnd.uniform(-0.3, 0.3)) / cnt) + ring * 0.3
            x, y = r * math.sin(ang), r * math.cos(ang)
            if y < -1.5 and abs(x) < 2.2:    # keep the line to the camera clear
                continue
            hgt = rnd.uniform(1.75, 2.2) + ring * 0.15
            o, eyes = A.shadow_figure(k, f"shade{n}", (x, y, 0), hgt, black, eye_m, horns=rnd.random() < 0.25, face_to=cam[:2])
            k.tag(o, "shadows")
            for e in eyes:
                k.tag(e, "eyes")
            n += 1
    # crimson/black horror shadow behind him: a tall horned silhouette looming against the sky
    big, beyes = A.shadow_figure(k, "horror_shadow", (0, 12, 0), 5.6, black, k.emission("eye_red", (1.0, 0.1, 0.05), 10.0),
                                 horns=True, face_to=cam[:2], eye_r=0.18)
    k.tag(big, "shadows")
    for e in beyes:
        k.tag(e, "eyes")
    k.camera(cam, (0, 0, 1.3), lens=42)
    k.post(mist=(12, 40, (0.1, 0.06, 0.2), 0.35), bloom=0.5, bloom_threshold=1.0, posterize=10, ink=0.8, vignette=0.55,
           tint=(0.5, 0.05, 0.05, 0.1), saturation=1.15, contrast=10)
