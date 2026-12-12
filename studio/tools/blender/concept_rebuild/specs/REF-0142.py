"""REF-0142 Karna's night parley on the snow ridge: low-angle wide ridge two-shot under a cold moon; Karna in his
Surya-crest armour stands near camera in pranam, hands joined, facing a white-clad, white-bearded elder (Parashurama /
Bhishma) on the ridge; deep cobalt night, icy cyan moon rim and snow bounce, mist and blowing snow. The elder is built
from primitives (one rig per scene)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _agent2 as a2

TITLE = "Karna's Pranam on the Moonlit Snow Ridge"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna in pranam, hands joined, near camera", src="end_beats", tags=["karna"], min=0.05),
    dict(item="Surya sun-crest emblem on his chest armour", src="blender_tasks / mahabharata_application", tags=["sun_crest"], min=0.002),
    dict(item="White-clad, white-bearded elder facing him on the ridge", src="middle_beats", tags=["elder"], min=0.003),  # lowered: a 1.9 m figure ~10 m back on the ridge
    dict(item="Wide blue snow ridge with a cold moon", src="end_beats / palette", tags=["snow", "moon"], min=0.002),
    dict(item="Blowing snow particles", src="vfx_elements", tags=["snowfall"], min=0.0015),  # lowered: fine streaks
    dict(item="Low-angle two-shot", src="camera_angle", cam=dict(z_max=1.4, pitch_min=0)),
    dict(item="Strong cool cyan-blue moonlight rim and ambient snow bounce", src="lighting", visual=True),
    dict(item="Deep cobalt night blue, icy cyan snow, burnished gold armour, night mist", src="palette / atmosphere", visual=True),
]
VISUAL = {
    6: "partial: cold blue moonlight, snow bounce and a cyan moon rim on the elder; Karna's own cyan rim is weak and his front stays dark",
    7: 'pass: deep cobalt night, icy blue snow, gold sun crest and red/gold Karna armour, blowing snow; the crest sits a little proud of the chest over his joined hands',
}


def _namaste(h):
    """palms pressed together before the chest (anjali), head slightly bowed"""
    from moves import arm
    for s in "LR":
        arm(h, s, (0.3, -0.35, -0.88), (-0.62, -0.55, 0.55), (-0.25, -0.3, 0.92))
    h.fingers("L", 5); h.fingers("R", 5)
    h.turn("head", "X", 10)


def build(k):
    import bpy
    from mathutils import Vector
    k.POSES["pranam_stand"] = _namaste
    rnd = random.Random(142)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.025, 0.09), horizon=(0.06, 0.13, 0.3), ground=(0.03, 0.05, 0.1), strength=1.0, stars=0.6)
    k.sun(azimuth=200, elevation=22, color=(0.55, 0.8, 1.0), strength=1.4, angle=1.0)
    snow = k.mat_noise("snow_m", (0.55, 0.7, 0.9), (0.38, 0.52, 0.75), scale=0.8, rough=0.6, bump=0.25)
    # snow ridge: a long displaced mound rising behind, the elder stands on its crest
    k.ground(size=400, c1=(0.4, 0.55, 0.78), c2=(0.5, 0.64, 0.86), scale=0.3, loc=(0, 0, -0.02))
    r = k.sphere("ridge", 1.0, (-2, 9, -9.2), snow, seg=64, scale=(26, 10, 11))
    k.tag(r, "snow")
    far = k.sphere("far_ridge", 1.0, (14, 60, -30), k.mat("far_snow", (0.2, 0.3, 0.5), 0.7), seg=48, scale=(60, 20, 40))
    k.tag(far, "snow")
    # cold moon
    k.tag(k.sphere("moon", 3.2, (-26, 120, 46), k.emission("moon_m", (0.82, 0.92, 1.0), 4.0), seg=32), "moon")
    # the elder (Parashurama / Bhishma): white robe, white beard and hair, staff, on the ridge crest
    ex, ey, ez = -2.2, 6.5, 1.4
    white = k.mat("robe_white", (0.88, 0.9, 0.95), 0.7, emit=(0.7, 0.8, 0.95), emit_strength=0.25)
    skin = k.mat("elder_skin", (0.5, 0.36, 0.28), 0.6)
    E = [k.cyl("e_robe", 0.42, 1.55, (ex, ey, ez), white, seg=20, r2=0.2),
         k.sphere("e_chest", 0.24, (ex, ey, ez + 1.42), white, seg=16, scale=(1.1, 0.8, 1)),
         k.sphere("e_head", 0.13, (ex, ey, ez + 1.78), skin, seg=16),
         k.cyl("e_beard", 0.11, 0.38, (ex, ey - 0.06, ez + 1.4), white, seg=12, r2=0.02, rot=(180, 0, 0)),
         k.sphere("e_hair", 0.14, (ex, ey + 0.03, ez + 1.84), white, seg=12, scale=(1, 1, 0.8)),
         k.cyl("e_jata", 0.07, 0.18, (ex, ey + 0.02, ez + 1.9), white, seg=10, r2=0.04),
         k.cyl("e_staff", 0.025, 2.1, (ex + 0.35, ey - 0.1, ez), k.mat("staff", (0.2, 0.13, 0.08), 0.7), seg=8),
         k.cyl("e_arm", 0.06, 0.55, (ex + 0.3, ey - 0.05, ez + 1.35), white, seg=8, rot=(0, -150, 0))]
    k.tag(k.join(E, "elder"), "elder")
    # Karna near camera, 3/4 to us, facing the elder, pranam
    h = k.hero("karna", (0.9, 0, 0), face=-35, pose_name="pranam_stand", scale=1.0, tag_name="karna")
    bpy.context.view_layer.update()
    head = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    fwd = Vector((-math.sin(math.radians(35)), -math.cos(math.radians(35)), 0))
    chest = head + Vector((0, 0, -0.42)) + fwd * 0.2
    gold = k.mat("crest_gold", (0.95, 0.65, 0.2), 0.25, metal=1.0, emit=(1.0, 0.6, 0.15), emit_strength=0.6)
    C = [k.disc("crest_disc", 0.095, (0, 0, 0), gold, rot=(90, 0, 0), seg=24),
         k.torus("crest_ring", 0.12, 0.014, (0, 0, 0), gold, rot=(90, 0, 0), seg=32, minor=4)]
    for i in range(12):
        a = 2 * math.pi * i / 12
        C.append(k.ribbon(f"crest_ray{i}", [(math.cos(a) * 0.125, -0.002, math.sin(a) * 0.125),
                                             (math.cos(a) * 0.22, -0.002, math.sin(a) * 0.22)], [0.035, 0.004], gold, up=(0, 1, 0)))
    crest = k.join(C, "sun_crest")
    crest.location = chest
    crest.rotation_euler = (0, 0, math.radians(-35))
    k.tag(crest, "sun_crest")
    # blowing snow and night mist
    k.tag(a2.embers((0, 5, 2.5), (8, 7, 3), n=1100, color=(0.85, 0.93, 1.0), strength=2.5, seed=5, name="snowfall",
                    streak=0.12, dirn=(1, 0.2, -0.3)), "snowfall")
    # cyan moon rim from behind-left, faint warm sun-crest bounce, cool front fill (snow bounce)
    k.light("SPOT", (-4, 6, 4), color=(0.5, 0.85, 1.0), energy=2200, target=(0.9, 0, 1.4), spot=30, blend=0.3)
    k.light("AREA", (2, -4, 0.3), color=(0.45, 0.6, 0.95), energy=200, size=4, target=(1.0, 0, 1.3))
    k.light("POINT", (0.6, -0.8, 1.4), color=(1.0, 0.6, 0.25), energy=8, size=0.2)
    k.camera((0.5, -4.0, 0.9), (0, 6, 1.9), lens=30)
    k.post(mist=(8, 40, (0.12, 0.2, 0.42), 0.4), bloom=0.3, vignette=0.35, saturation=1.1, contrast=10)
