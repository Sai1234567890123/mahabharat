"""REF-0259 Maya voyage (Sanjaya's divine-vision transition): a high three-quarter view looking down at a small boat
gliding over white-flecked dark cobalt water under a starry night. The boat carries a feathered horse-head prow with
glowing round lamps; Krishna (rig) sits in it facing a red-framed crimson mirror whose saturated crimson glow keys his
face, a striped tall headdress on a second, primitive figure at the stern. Painterly impasto look (9:16)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Maya Voyage: the Horse-Prow Boat"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Boat with a feathered horse-head prow gliding on the water", src="start_beats / end_beats", tags=["boat"],
         min=0.05),
    dict(item="Seated figure facing a red-framed crimson portrait / mirror", src="start_beats / middle_beats",
         tags=["krishna", "mirror"], min=0.004),
    dict(item="Glowing circular boat lights", src="vfx_elements", tags=["lamps"], min=0.002),
    dict(item="Dark cobalt water flecked with drifting white stars / foam", src="end_beats / vfx_elements",
         tags=["water"], min=0.4),
    dict(item="High three-quarter view looking down at the boat", src="end_beats / camera_angle", cam=dict(pitch_max=-25)),
    dict(item="Saturated crimson key/rim on face and mirror against cool cobalt night", src="lighting", visual=True),
    dict(item="Deep cobalt, saturated crimson, warm gold, starry white flecks", src="palette", visual=True),
]
VISUAL = {
    5: "partial: the crimson mirror glow and crimson key read strongly against the cobalt night, but Krishna (kneeling, washed red) is a small red shape, not a readable face",
    6: "pass: deep cobalt starry water, saturated crimson hull and mirror, warm gold lamps and rim, white star flecks and wake",
}
# the feathered horse-head prow is cut by the left frame edge; the striped-headdress stern figure is a primitive


def build(k):
    import bpy
    from mathutils import Vector
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(259)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.01, 0.05), horizon=(0.02, 0.05, 0.16), ground=(0.01, 0.02, 0.06), strength=1.0, stars=0.6)
    # cobalt ocean: dense plane with a gentle wave displace, impasto noise colour
    sea_m = k.mat_noise("sea", (0.03, 0.09, 0.4), (0.07, 0.18, 0.6), scale=1.2, rough=0.45, bump=0.6)
    sea = k.plane("sea", 80, 80, (0, 10, 0), sea_m)
    k.tag(sea, "water")
    # white star flecks and wake foam on the water
    fl = k.emission("fleck", (0.9, 0.95, 1.0), 3)
    F = [k.sphere(f"fleck{i}", rnd.uniform(0.015, 0.05), (rnd.uniform(-10, 16), rnd.uniform(-10, 14), 0.03), fl, seg=6,
                  scale=(1, 1, 0.3)) for i in range(400)]
    foam = k.emission("foam", (0.7, 0.8, 0.95), 1.2)
    for i in range(40):
        t = i / 39
        for sx in (-1, 1):
            F.append(k.sphere(f"wake{sx}{i}", 0.08 + 0.12 * t, (sx * (0.7 + 2.5 * t) + rnd.uniform(-0.2, 0.2), 2.6 + 9 * t, 0.03), foam,
                              seg=8, scale=(1.5, 1, 0.25)))
    k.tag(k.join(F, "flecks"), "water")
    # boat along -Y (prow toward the camera's lower left), crimson-lacquer hull, gold rim
    wood = k.mat("hull", (0.35, 0.04, 0.04), 0.5)
    gold = k.mat("gold", (0.9, 0.62, 0.22), 0.3, metal=1.0)
    deck = k.mat("deck", (0.25, 0.12, 0.06), 0.7)
    b = A3.boat(k, (0, 0, 0), length=5.0, beam=1.6, face=-90 + 20, wood=wood, rim=gold, deck=deck, name="boat")
    k.tag(b, "boat")
    for c in b.children:
        k.tag(c, "boat")
    th = math.radians(-70)
    fwd = Vector((math.cos(th), math.sin(th), 0))
    side = Vector((-fwd.y, fwd.x, 0))

    def P(a, s, z):                     # along-boat, sideways, height -> world
        return tuple(fwd * a + side * s + Vector((0, 0, z)))

    # feathered horse-head prow
    H = [A4.tube(k, [P(2.3, 0, 0.6), P(2.7, 0, 1.3), P(2.9, 0, 1.9)], 0.16, 0.11, gold, name="prow_neck"),
         k.sphere("prow_head", 0.2, P(3.15, 0, 1.95), gold, seg=14, scale=(1.6, 0.8, 0.8))]
    pm = k.mat("plume", (0.95, 0.9, 0.85), 0.6, emit=(1.0, 0.85, 0.7), emit_strength=0.4)
    for i in range(9):
        a = math.radians(30 + i * 15)
        root = Vector(P(2.75, 0, 1.95))
        tip = root + fwd * (-0.6 * math.cos(a)) + Vector((0, 0, 0.9 * math.sin(a))) + side * rnd.uniform(-0.15, 0.15)
        H.append(k.ribbon(f"plume{i}", [tuple(root), tuple((root + tip) / 2 + Vector((0, 0, 0.1))), tuple(tip)], [0.05, 0.16, 0.02], pm,
                          up=tuple(side)))
    for o in H:
        k.tag(o, "boat")
    # glowing circular lamps on the gunwale
    lm = k.emission("lamp", (1.0, 0.75, 0.4), 12)
    L = []
    for a in (-1.8, -0.6, 0.6, 1.8):
        for s in (-0.78, 0.78):
            L.append(k.sphere(f"lamp{a}{s}", 0.09, P(a, s, 0.68), lm, seg=10))
    k.tag(k.join(L, "lamps"), "lamps")
    k.light("POINT", P(0, 0, 1.4), color=(1.0, 0.7, 0.4), energy=60, size=0.5)
    # the red-framed crimson mirror at the bow end, Krishna seated facing it
    frame = k.mat("frame_red", (0.6, 0.02, 0.02), 0.4)
    glass = k.emission("mirror_crimson", (1.0, 0.08, 0.06), 3.0)
    mp = Vector(P(1.6, 0, 0.15))
    M = [k.box("mirror_frame", (0.9, 0.08, 1.2), (0, 0, 0), frame), k.box("mirror_glass", (0.72, 0.1, 1.0), (0, 0, 0.1), glass)]
    mo = k.join(M, "mirror")
    mo.location = mp + Vector((0, 0, 0.55))
    mo.rotation_euler = (0, 0, th + math.pi / 2 + math.radians(35))
    k.tag(mo, "mirror")
    k.light("SPOT", tuple(mp + Vector((0, 0, 1.2)) - fwd * 0.2), color=(1.0, 0.1, 0.08), energy=500, size=0.3,
            target=P(0.3, 0, 1.0), spot=60)
    hk = k.hero("krishna", P(0.3, 0, 0.15), face=math.degrees(th) + 90, pose_name="kneel", tag_name="krishna")
    bpy.context.view_layer.update()
    A3.no_hero_subsurf()
    # second figure at the stern with a tall striped headdress (primitive)
    sk = k.mat("skin2", (0.5, 0.3, 0.2), 0.6)
    robe = k.mat("robe2", (0.08, 0.1, 0.3), 0.7)
    stripe = A3.checker_mat("stripe", (0.9, 0.75, 0.3), (0.5, 0.02, 0.03), scale=12)
    sb = Vector(P(-1.6, 0, 0.15))
    S = [k.cyl("stern_body", 0.25, 0.75, tuple(sb), robe, seg=16, r2=0.16),
         k.sphere("stern_head", 0.12, tuple(sb + Vector((0, 0, 0.9))), sk, seg=12),
         k.cyl("stern_headdress", 0.11, 0.55, tuple(sb + Vector((0, 0, 0.95))), stripe, seg=16, r2=0.16)]
    k.join(S, "stern_fig")
    # cool cobalt moonlight + crimson key
    k.sun(azimuth=160, elevation=35, color=(0.45, 0.6, 1.0), strength=1.8)
    k.camera((6.6, -3.4, 7.6), P(0.2, 0, 0.5), lens=42)
    k.post(bloom=0.8, bloom_threshold=0.9, kuwahara=5, vignette=0.3, saturation=1.2, contrast=8)
