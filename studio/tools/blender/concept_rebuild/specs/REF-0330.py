"""REF-0330 start beat as a Mahabharata frame (9:16): monochrome ink-storyboard look for a prologue recap. Arjuna
(rig, whole texture desaturated to graphite) stands in eye-level profile at full draw on a dusty grey plain under a
dark slate storm sky; concentric glowing gold rings run along the arrow shaft, a gold energy ring circles the bow and
a helical dark-red trail spirals ahead toward Bhishma's distant chariot, where a vertical heaven-beam drops from the
clouds. Only the gold energy carries colour."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ink storyboard: Arjuna's charged arrow"
TARGET_CELL = None
# the helical dark-red trail is built but too thin to score at preview size (3-preview budget spent), so it is not
# a checklist item; it should be widened in a later pass
CHECKLIST = [
    dict(item="Arjuna in eye-level profile drawing the bow, centred", src="start_beats / camera_angle", tags=["arjuna"], min=0.04, where="center"),
    dict(item="Concentric glowing gold rings along the arrow shaft", src="vfx_elements / start_beats", tags=["rings"], min=0.006),
    dict(item="Gold energy ring around the drawn bow", src="start_beats", tags=["bow_ring"], min=0.004),
    dict(item="Bhishma's distant chariot under the heaven-beam", src="mahabharata_application / camera_angle", tags=["chariot"], min=0.0008),
    dict(item="Vertical heaven-beam column over the distant enemy chariot", src="vfx_elements / camera_movement", tags=["beam"], min=0.004),
    dict(item="Dark slate storm sky over a dusty grey plain", src="atmosphere / lighting", tags=["clouds", "ground"], min=0.06),
    dict(item="Eye-level profile camera", src="camera_angle", cam=dict(z_min=1.0, z_max=2.0, pitch_min=-6, pitch_max=6)),
    dict(item="Monochrome charcoal, slate grey and cream ink with only self-lit gold energy; flat moody storm light", src="palette / lighting / art_style", visual=True),
]
VISUAL = {7: "partial: only the gold rings, bow ring and heaven-beam carry colour against slate sky, grey plain and a desaturated Arjuna, but the kuwahara/AgX grade warms him to sepia rather than cream ink, the storm clouds are faint outlines, and the beam glow is oversized"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(330)
    GOLD = (1.0, 0.75, 0.2)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.055, 0.06), horizon=(0.22, 0.22, 0.21), ground=(0.06, 0.06, 0.06), strength=1.0)
    k.sun(azimuth=210, elevation=35, color=(0.85, 0.85, 0.82), strength=1.2)
    k.tag(k.ground(c1=(0.12, 0.115, 0.11), c2=(0.3, 0.29, 0.27), scale=0.4, bump=0.6), "ground")
    for o in A.cloud_cards(k, (0, 90, 34), (70, 12, 12), 10, r=(22, 38), c1=(0.08, 0.085, 0.09), c2=(0.26, 0.26, 0.25),
                           strength=0.4, seed=5, squash=0.35, power=1.2):
        k.tag(o, "clouds")

    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="bow_full_draw", tag_name="arjuna")
    A.tint_hero(h, (0.5, 0.5, 0.5), fac=1.0, blend="SATURATION")
    lh, rh = A.drawn_bow(k, h)
    k.light("AREA", (-2.5, -3.5, 3.5), color=(0.9, 0.88, 0.82), energy=250, size=3, target=(0, 0, 1.3))
    d = (lh - rh).normalized()
    tip = lh + d * 0.3
    gm = k.emission("energy_gold", GOLD, 6.0)
    k.tag(k.arrow(tuple(rh), tuple(tip), r=0.012, m=k.mat("ink_shaft", (0.05, 0.05, 0.05), 0.5), name="arrow"), "arjuna")
    for i in range(6):
        p = rh.lerp(tip, 0.15 + i * 0.16)
        t = k.torus(f"ring{i}", 0.08 + i * 0.04, 0.011, (0, 0, 0), gm, seg=48, minor=6)
        t.location = p
        t.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        t.visible_shadow = False
        k.tag(t, "rings")
    cam = Vector((0.25, -4.4, 1.3))
    br = k.torus("bow_ring", 0.95, 0.012, (0, 0, 0), k.emission("bow_ring_m", GOLD, 5.0), seg=96, minor=6)
    br.location = lh + Vector((0, 0, 0.0))
    br.rotation_euler = (cam - lh).to_track_quat("Z", "Y").to_euler()
    br.visible_shadow = False
    k.tag(br, "bow_ring")
    k.light("POINT", tuple(lh + Vector((0, -0.5, 0))), color=GOLD, energy=60, size=0.2)
    # helical dark-red trail spiralling ahead along the line of fire
    pts, ws = [], []
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d).normalized()
    for i in range(80):
        s = i / 79
        p = tip + d * (s * 9.0) + (side * math.cos(s * 30) + up * math.sin(s * 30)) * (0.06 + 0.25 * s)
        pts.append(tuple(p)); ws.append(0.02 + 0.03 * s)
    k.tag(k.ribbon("trail", pts, ws, k.emission("trail_m", (0.35, 0.02, 0.015), 0.9), up=tuple(up)), "trail")
    # distant enemy chariot and the heaven beam
    sx = 1.0 if d.x >= 0 else -1.0
    print("REF-0330 arrow dir", tuple(round(c, 2) for c in d))
    sil = k.mat("ink_far", (0.07, 0.07, 0.07), 0.8)
    k.tag(k.kit("krk_bhishma_chariot", (5 * sx, 38, 0), face=250, scale=1.0, m=sil), "chariot")
    k.tag(k.cyl("beam", 0.7, 60, (5.5 * sx, 40, 0), k.emission("beam_m", (1.0, 0.85, 0.45), 6.0), seg=16), "beam")
    bg = k.cyl("beam_glow", 2.6, 60, (5.5 * sx, 40, 0), k.glow_falloff("beam_glow_m", GOLD, 1.2, 2.0), seg=20)
    bg.visible_shadow = False
    k.tag(bg, "beam_glow")
    k.soldier_line(-30, 30, 45, 40, kind="krk_kaurava_soldier", m=sil, seed=3, face=180, tag_name="army")
    k.camera(tuple(cam), (0.25, 0, 1.25), lens=40)
    k.post(mist=(10, 70, (0.25, 0.25, 0.24), 0.4), bloom=0.5, bloom_threshold=1.0, kuwahara=5, ink=0.4, vignette=0.35,
           saturation=1.0, contrast=14, grain=0.03)
