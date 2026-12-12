"""CON-0280 Rudra stillness beat (Ashwatthama's Rudra-possessed night / Kiratarjuniya): tight symmetrical extreme close-up
on meditating Shiva's face reduced to a pitch-black cross-hatched ink silhouette, his closed eyes and the vertical third
eye cut out in glowing white, three ash tripundra lines on the brow, a burnt-ochre aura behind the head, all against a
hatched blood-crimson wash; ember sparks and black/gold geometric debris fly across, sparse antique-gold title type."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Rudra: the closed eyes before the Tandava"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical extreme close-up of Shiva's face as a black ink silhouette, centre frame", src="description / style",
         tags=["face"], min=0.25, where="center"),
    dict(item="Glowing white closed eyes and vertical third-eye mark", src="description / vfx", tags=["eyes"], min=0.004),
    dict(item="Blood-crimson wash with scratchy cross-hatching", src="lighting / palette", tags=["wash"], min=0.15),
    dict(item="Flying embers and geometric debris particles", src="vfx / lighting", tags=["debris"], min=0.004),
    dict(item="Sparse antique-gold title typography", src="palette", tags=["title"], min=0.002),
    dict(item="Long-lens frontal extreme close-up", src="description / camera", cam=dict(lens_min=85)),
    dict(item="Extreme chiaroscuro: crimson key wash over black ink shadow, burnt sienna aura, gold accents", src="lighting / palette",
         visual=True),
    dict(item="Hand-inked cross-hatched graphic look", src="vfx / style", visual=True),
]
VISUAL = {6: "pass: black ink face mask centred on a saturated crimson wash, white closed eyes and third eye glow, warm ember sparks and gold shards; the burnt-sienna aura barely shows behind the head", 7: "partial: hatching on the wash and face is too fine to read at preview size, so it reads as flat graphic colour rather than hand-inked cross-hatching"}

RX, RY, RZ = 0.102, 0.12, 0.138          # face ellipsoid radii


def surf(x, z, lift=0.002):
    """point on the front of the face ellipsoid"""
    q = max(0.0, 1 - (x / RX) ** 2 - (z / RZ) ** 2)
    return (x, -RY * math.sqrt(q) - lift, z)


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(280)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.0, 0.0), horizon=(0.08, 0.005, 0.0), ground=(0.02, 0.0, 0.0), strength=1.0)
    # crimson hatched wash behind
    wash = a4.ink_hatch_mat("wash", light_dir=(-0.3, -0.9, 0.3), tone=0.32, scale=70, ao=0.0, paper=(0.55, 0.025, 0.02),
                            ink=(0.02, 0.0, 0.0))
    k.tag(k.plane("wash", 3, 2, (0, 0.6, 0), wash, rot=(90, 0, 0)), "wash")
    # burnt-ochre aura behind the head
    aura = k.disc("aura", 0.32, (0, 0.25, 0.02), a4.soft_glow("aura_m", (0.85, 0.32, 0.05), 1.3, 1.4, noise=0.4), rot=(90, 0, 0))
    aura.visible_shadow = False
    k.tag(aura, "wash")
    # the face: black ink with sparse hatching where the (unseen) key catches it
    ink = a4.ink_hatch_mat("face_ink", light_dir=(-0.5, -0.7, 0.5), tone=0.62, scale=90, ao=0.7, paper=(0.42, 0.04, 0.02),
                           ink=(0.008, 0.004, 0.004), ao_dist=0.05)
    P = [k.sphere("head", 1.0, (0, 0, 0), ink, seg=48, scale=(RX, RY, RZ)),
         k.sphere("nose", 1.0, (0, -0.118, -0.045), ink, seg=24, scale=(0.018, 0.03, 0.045)),
         k.sphere("jata", 1.0, (0, 0.02, 0.16), ink, seg=32, scale=(0.13, 0.12, 0.1))]
    for sx in (-1, 1):
        P.append(k.sphere(f"brow{sx}", 1.0, (sx * 0.042, -0.107, 0.028), ink, seg=16, scale=(0.034, 0.012, 0.01)))
        P.append(k.sphere(f"cheek{sx}", 1.0, (sx * 0.05, -0.095, -0.05), ink, seg=16, scale=(0.035, 0.03, 0.035)))
    face = k.join(P, "face")
    k.tag(face, "face")
    # closed eyes: thin downward white arcs; third eye: vertical almond with a soft white glow
    white = k.emission("eye_white", (1.0, 0.97, 0.92), 6.0)
    for sx in (-1, 1):
        pts = [surf(sx * (0.022 + 0.046 * t), 0.006 - 0.012 * math.sin(math.pi * t) + 0.004 * t, 0.004) for t in (0, 0.25, 0.5, 0.75, 1)]
        k.tag(k.ribbon(f"eye{sx}", pts, [0.0015, 0.0045, 0.006, 0.0045, 0.0015], white, up=(0, 1, 0)), "eyes")
    te = k.sphere("third_eye", 1.0, surf(0, 0.062, 0.0), white, seg=16, scale=(0.006, 0.004, 0.019))
    k.tag(te, "eyes")
    g = k.disc("third_glow", 0.03, (0, -0.13, 0.062), a4.soft_glow("tg_m", (1.0, 0.9, 0.8), 1.2, 2.5), rot=(90, 0, 0))
    g.visible_shadow = False
    k.tag(g, "eyes_glow")
    # three ash lines (tripundra) across the brow, broken by the third eye
    ash = k.emission("ash", (0.75, 0.7, 0.66), 1.4)
    for j, z in enumerate((0.05, 0.072, 0.094)):
        for sx in (-1, 1):
            pts = [surf(sx * (0.014 + 0.07 * t), z - 0.006 * t * t, 0.003) for t in (0, 0.33, 0.66, 1)]
            k.tag(k.ribbon(f"ash{j}{sx}", pts, [0.0035, 0.004, 0.0035, 0.001], ash, up=(0, 1, 0)), "ash")
    # crescent moon in the jata, upper left
    moon = k.torus("moon", 0.016, 0.0035, (-0.07, -0.1, 0.105), k.emission("moon_m", (0.95, 0.85, 0.6), 3.0), rot=(90, 0, -30))
    k.tag(moon, "eyes")
    # embers + geometric debris shards flying across
    k.tag(k.motes((0, -0.25, 0.0), (0.2, 0.08, 0.1), n=70, r=(0.0005, 0.0013), color=(1.0, 0.45, 0.1), strength=12, seed=3,
                  name="embers"), "debris")
    black = k.emission("shard_black", (0.005, 0.0, 0.0), 1.0)
    gold = k.mat("shard_gold", (0.8, 0.5, 0.15), rough=0.3, metal=1.0, emit=(0.8, 0.45, 0.12), emit_strength=1.5)
    for i in range(26):
        side = -1 if i % 2 else 1
        x = side * rnd.uniform(0.07, 0.2)
        s = rnd.uniform(0.004, 0.012)
        o = k.box(f"shard{i}", (s, s * 0.3, s * rnd.uniform(0.8, 2.2)), (x, rnd.uniform(-0.35, -0.15), rnd.uniform(-0.1, 0.1)),
                  gold if i % 4 == 0 else black, rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90)))
        k.tag(o, "debris")
    # sparse antique-gold title
    cu = bpy.data.curves.new("title", "FONT")
    cu.body = "R U D R A"
    cu.align_x = "CENTER"
    cu.size = 0.012
    t = bpy.data.objects.new("title", cu)
    bpy.context.scene.collection.objects.link(t)
    t.data.materials.append(k.emission("gold_type", (0.85, 0.6, 0.25), 2.0))
    t.location = (0, -0.4, -0.05)
    t.rotation_euler = (math.radians(90), 0, 0)
    k.tag(t, "title")
    k.camera((0, -1.3, 0.015), (0, 0, 0.015), lens=135)
    k.post(bloom=0.35, bloom_threshold=1.2, vignette=0.35, contrast=14, saturation=1.15)
