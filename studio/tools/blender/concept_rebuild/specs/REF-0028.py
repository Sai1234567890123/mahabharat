"""REF-0028 rebuild (9:16): Agneyastra colour/value study as one tilted full-body splash. Karna (rig) swings a huge
flaming greatsword on a lower-left to upper-right diagonal in front of a colossal fractured iron halo ring; the blade
carries a three-tier flame ramp (white-yellow core, vermilion, dark ash) and throws warm orange under-light on his dark
armour, against a cool desaturated slate smoke sky full of rising embers. Static illustration, no animation."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Agneyastra flaming greatsword before a fractured halo"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Full-body warrior swinging the greatsword, centred", src="start_beats / shot_scale", tags=["karna"], min=0.03),
    dict(item="Huge blazing greatsword on a rising diagonal", src="start_beats / blender_tasks (molten blade)", tags=["blade"], min=0.01),
    dict(item="Fractured iron halo ring behind the hero", src="start_beats / blender_tasks (segmented halo ring)", tags=["halo_ring"], min=0.05),
    dict(item="Painterly fire ribbons trailing the blade", src="vfx_elements", tags=["fire"], min=0.01),
    dict(item="Incandescent sparks and embers swirling up", src="vfx_elements / atmosphere", tags=["embers"], min=0.002),
    dict(item="Tilted diagonal wide composition", src="camera_angle", cam=dict(lens_max=50)),
    dict(item="Intense warm orange under-light from the blade against a cool dark slate sky", src="lighting", visual=True),
    dict(item="Molten orange-yellow, crimson, charcoal black, cool slate grey", src="palette", visual=True),
]
VISUAL = {6: "pass: the blade and flame ribbons throw warm orange under-light on Karna and the ground against a cool dark slate smoke sky",
          7: "partial: molten orange-yellow blade, crimson flames, charcoal iron halo and slate smoke match; Karna is bare-chested with saffron dhoti (rig costume), not dark armour, and the embers read a little like rain"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(28)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.1, 0.105, 0.115), horizon=(0.24, 0.25, 0.27), ground=(0.05, 0.05, 0.05), strength=1.0)
    k.sun(azimuth=200, elevation=35, color=(0.55, 0.62, 0.75), strength=0.8)
    k.tag(k.ground(c1=(0.05, 0.045, 0.04), c2=(0.12, 0.1, 0.09), scale=0.4, bump=0.8), "ground")
    k.tag(A.cloud_cards(k, (0, 30, 12), (30, 8, 14), 18, r=(5, 10), c1=(0.1, 0.11, 0.13), c2=(0.26, 0.28, 0.31),
                        strength=0.5, seed=8, squash=0.6)[0], "smoke")

    # colossal fractured iron halo: broken ring segments with gaps and a few floating shards
    iron = k.mat_noise("halo_iron", (0.06, 0.055, 0.05), (0.2, 0.17, 0.14), scale=6, rough=0.45, bump=0.8)
    C = Vector((0.0, 5.5, 2.3))
    R = 2.7
    segs = [(5, 70), (82, 150), (158, 205), (222, 300), (312, 352)]
    H = []
    for i, (a0, a1) in enumerate(segs):
        pts = [C + Vector((math.cos(math.radians(a)) * R, 0, math.sin(math.radians(a)) * R)) for a in range(a0, a1 + 1, 4)]
        rb = k.ribbon(f"halo_seg{i}", pts, [0.5] * len(pts), iron, up=(0, 1, 0))
        rb.modifiers.new("sol", "SOLIDIFY").thickness = 0.4
        H.append(rb)
        for a in range(a0 + 6, a1, 18):
            p = C + Vector((math.cos(math.radians(a)) * (R + 0.38), -0.05, math.sin(math.radians(a)) * (R + 0.38)))
            H.append(k.box(f"halo_tooth{i}_{a}", (0.18, 0.22, 0.3), tuple(p), iron, rot=(0, -a + 90, 0)))
    for j in range(6):
        a = math.radians(rnd.choice((76, 154, 213, 306)) + rnd.uniform(-6, 6))
        p = C + Vector((math.cos(a) * (R + rnd.uniform(0.4, 1.4)), 0.1, math.sin(a) * (R + rnd.uniform(0.4, 1.4))))
        H.append(k.box(f"shard{j}", (rnd.uniform(0.3, 0.6), 0.3, rnd.uniform(0.2, 0.4)), tuple(p), iron,
                       rot=(0, rnd.uniform(0, 90), 0)))
    for o in H:
        k.tag(o, "halo_ring")
    k.light("POINT", tuple(C + Vector((0, -1.5, 2))), color=(1.0, 0.45, 0.12), energy=1500, size=1.0)

    # Karna in the swing: right hand high across the body
    h = k.hero("karna", (0.0, 3.0, 0.0), face=12, pose_name="sword_draw", tag_name="karna")
    bpy.context.view_layer.update()
    hand = A.bone_pt(h, ["hand_fk.R"], "tail") or Vector((-0.4, 2.7, 1.8))
    d = Vector((1.0, -0.15, 0.62)).normalized()
    L = 2.5
    core = k.emission("blade_core", (1.0, 0.86, 0.5), 2.4)
    verm = k.emission("blade_vermilion", (1.0, 0.32, 0.05), 2.4)
    P = [hand + d * (0.25 + L * t) for t in (0, 0.33, 0.66, 1.0)]
    k.tag(k.ribbon("blade", P, [0.42, 0.4, 0.34, 0.03], core, up=(0, 1, 0)), "blade")
    k.tag(k.ribbon("blade_edge", [p + Vector((0, 0.01, 0.17)) for p in P], [0.12, 0.12, 0.1, 0.02], verm, up=(0, 1, 0)), "blade")
    guard = k.mat("crossguard_iron", (0.08, 0.07, 0.06), 0.4, metal=0.9)
    k.tag(k.box("crossguard", (0.12, 0.12, 0.8), tuple(hand + d * 0.2), guard,
                rot=(0, -math.degrees(math.atan2(d.z, d.x)), 0)), "blade")
    # fire ribbons trailing the blade (vermilion -> crimson -> ash)
    F = []
    cols = [(1.0, 0.55, 0.1), (1.0, 0.25, 0.04), (0.6, 0.05, 0.03)]
    for j in range(6):
        t0 = rnd.uniform(0.15, 1.0)
        base = hand + d * (0.25 + L * t0)
        pts = [base]
        for s in range(1, 5):
            pts.append(base + Vector((-0.3 * s + rnd.uniform(-0.1, 0.1), -0.12, -0.3 * s + 0.15 * s * s * rnd.uniform(0.2, 0.6))))
        F.append(k.ribbon(f"flame{j}", pts, [0.26, 0.28, 0.22, 0.12, 0.02],
                          k.emission(f"flame_m{j}", cols[j % 3], 2.2), up=(0, 1, 0)))
    for o in F:
        o.visible_shadow = False
        k.tag(o, "fire")
    for t in (0.2, 0.55, 0.9):
        k.light("POINT", tuple(hand + d * (L * t) + Vector((0, -0.6, -0.4))), color=(1.0, 0.5, 0.15), energy=500, size=0.4)
    k.tag(A.embers(k, (0.3, 3.0, 1.8), (2.0, 1.2, 1.8), n=60, strength=2.6, seed=5, length=(0.08, 0.3)), "embers")

    k.camera((0.5, -1.6, 1.3), (0.2, 4.0, 1.9), lens=35, roll=-12)
    k.post(mist=(12, 40, (0.18, 0.19, 0.22), 0.35), bloom=0.4, bloom_threshold=1.2, posterize=11, ink=0.8, vignette=0.35,
           saturation=1.05, contrast=10)
