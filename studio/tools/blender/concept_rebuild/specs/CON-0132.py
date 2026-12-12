"""CON-0132 Day 17 bow duel beat: Karna's boast after cutting Gandiva's string. Eye-level anime/comic-panel medium
close-up of Karna, crimson and saffron-gold, white pearl strand, a painted red-orange flame aura and golden solar halo ring
behind him, radial motion-blur streaks and a chest starburst; Arjuna's great bow Gandiva in the foreground, its string
snapped and whipping loose."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna Cuts Gandiva's String"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna medium close-up portrait, centred", src="original_shot_description", tags=["karna"], min=0.08, where="center"),
    dict(item="Fiery red-orange painted flame aura around him", src="original_shot_description / vfx_elements", tags=["aura"], min=0.04),
    dict(item="Golden solar halo ring behind him", src="vfx_elements", tags=["halo"], min=0.01),
    dict(item="Gandiva bow with its string cut", src="required_assets / story_purpose", tags=["gandiva"], min=0.01),
    dict(item="Radial motion-blur streaks and chest starburst", src="vfx_elements", tags=["streaks", "starburst"], min=0.002),
    dict(item="Eye-level close framing", src="camera_plan", cam=dict(pitch_min=-8, pitch_max=8, z_min=1.3, z_max=1.9)),
    dict(item="High-contrast warm key on a fiery red-orange backdrop; crimson, saffron gold, white pearls", src="lighting_plan / palette", visual=True),
    dict(item="Bold comic-panel anime look with thick inks, intense boastful rivalry", src="art_style / story_purpose", visual=True),
]
VISUAL = {
    6: "pass: hot warm key on Karna's bronze armour against a saturated red-orange flame backdrop, crimson costume and saffron-gold halo; the pearl strand is too small to read",
    7: "pass: posterized comic-panel look with ink lines, arms-wide boastful pose, flame aura, halo rays and chest starburst; Gandiva's cut string reads only as a thin arc at right",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(132)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.45, 0.04, 0.02), horizon=(0.95, 0.32, 0.05), ground=(0.3, 0.05, 0.02), strength=1.0)
    cam = Vector((0.0, -2.7, 1.6))
    h = k.hero("karna", (0, 0, 0), face=-12, pose_name="arms_wide", tag_name="karna")
    bpy.context.view_layer.update()
    head = (h.rig.matrix_world @ h.pb["head"].matrix).translation.copy()
    # white pearl strand at the collar
    pm = k.mat("pearl_m", (0.95, 0.93, 0.88), 0.25, emit=(1, 1, 1), emit_strength=0.4)
    P = []
    for i in range(22):
        a = math.radians(200 + 140 * i / 21)
        P.append(k.sphere(f"pearl{i}", 0.014, (head.x + math.cos(a) * 0.13, head.y + math.sin(a) * 0.11 - 0.02,
                                              head.z - 0.24 - 0.05 * math.sin(math.pi * i / 21)), pm, seg=8))
    k.tag(k.join(P, "pearls"), "pearls")
    # golden halo ring behind the head (thin rings, never a filled disc)
    hc = (head.x, head.y + 0.6, head.z + 0.02)
    hm = k.emission("halo_m", (1.0, 0.78, 0.25), 2.6)
    Hh = [k.torus("halo_a", 0.55, 0.025, hc, hm, rot=(90, 0, 0), seg=96, minor=6),
          k.torus("halo_b", 0.68, 0.012, (hc[0], hc[1] + 0.02, hc[2]), hm, rot=(90, 0, 0), seg=96, minor=6)]
    for i in range(16):
        a = 2 * math.pi * i / 16
        Hh.append(k.ribbon(f"hray{i}", [(hc[0] + math.cos(a) * 0.72, hc[1], hc[2] + math.sin(a) * 0.72),
                                       (hc[0] + math.cos(a) * 0.95, hc[1], hc[2] + math.sin(a) * 0.95)], [0.04, 0.004], hm, up=(0, 1, 0)))
    ho = k.join(Hh, "halo"); ho.visible_shadow = False
    k.tag(ho, "halo")
    # painted flame aura: tongues of fire licking up behind his shoulders and head
    AU = []
    for i in range(14):
        x0 = rnd.uniform(-0.75, 0.75); z0 = rnd.uniform(0.9, 1.4)
        pts = [(x0 + 0.08 * math.sin(j * 0.9 + i), 0.45 + 0.02 * j, z0 + j * 0.11 * (1.3 - abs(x0))) for j in range(10)]
        AU += A.flame_ribbon(pts, rnd.uniform(0.18, 0.32), layers=((1.0, 0.85, 0.3, 2.6, 0.35), (1.0, 0.45, 0.06, 2.2, 0.7), (0.85, 0.08, 0.03, 1.8, 1.0)),
                             name=f"aura{i}")
    k.tag(k.join(AU, "aura"), "aura")
    # radial motion-blur streaks out of the frame centre (fan-edit zoom)
    sm = k.emission("streak_m", (1.0, 0.7, 0.35), 2.2)
    S = []
    for i in range(48):
        a = 2 * math.pi * i / 48 + rnd.uniform(-0.04, 0.04)
        r0 = rnd.uniform(1.25, 1.6); r1 = r0 + rnd.uniform(0.8, 1.6)
        S.append(k.ribbon(f"st{i}", [(math.cos(a) * r0 * 1.6, 1.4, 1.6 + math.sin(a) * r0), (math.cos(a) * r1 * 1.6, 1.4, 1.6 + math.sin(a) * r1)],
                          [0.05, 0.002], sm, up=(0, 1, 0)))
    so = k.join(S, "streaks"); so.visible_shadow = False
    k.tag(so, "streaks")
    # chest starburst graphic (Kavach flare)
    cst = Vector((head.x, head.y - 0.16, head.z - 0.42))
    st = [k.ribbon(f"sb{i}", [tuple(cst), tuple(cst + Vector((math.cos(2 * math.pi * i / 8), 0, math.sin(2 * math.pi * i / 8))) * (0.12 if i % 2 else 0.2))],
                   [0.03, 0.0], k.emission("sb_m", (1.0, 0.95, 0.7), 2.8), up=(0, 1, 0)) for i in range(8)]
    k.tag(k.join(st, "starburst"), "starburst")
    # Gandiva in the lower-right foreground, string cut: two loose ends whipping
    wood = k.mat("gandiva_m", (0.55, 0.32, 0.08), 0.35, metal=0.6)
    gx, gy, gz = 0.62, -1.2, 1.15
    hgt = 1.5
    pts = []
    for i in range(21):
        t = i / 20 * 2 - 1
        pts.append((gx - 0.18 * hgt * (1 - t * t), gy, gz + t * hgt / 2))
    G = [k.ribbon("gandiva_limb", pts, [0.03 * (1.2 - abs(i / 10 - 1) * 0.7) for i in range(21)], wood, up=(0, 1, 0))]
    strm = k.emission("string_m", (1.0, 0.95, 0.8), 2.0)
    G.append(k.ribbon("str_top", [pts[-1], (gx + 0.05, gy, gz + 0.45), (gx + 0.15, gy - 0.05, gz + 0.35)], [0.008, 0.008, 0.002], strm, up=(0, 1, 0)))
    G.append(k.ribbon("str_bot", [pts[0], (gx + 0.08, gy, gz - 0.5), (gx + 0.2, gy - 0.04, gz - 0.38)], [0.008, 0.008, 0.002], strm, up=(0, 1, 0)))
    G.append(k.sphere("snap_spark", 0.03, (gx + 0.18, gy - 0.04, gz), k.emission("spark_m", (1, 0.9, 0.6), 3.0), seg=8))
    k.tag(k.join(G, "gandiva"), "gandiva")
    k.tag(A.embers((0, 0.3, 1.6), (1.2, 0.6, 0.8), n=80, color=(1.0, 0.6, 0.2), strength=3, seed=32, name="embers"), "embers")
    # high-contrast warm key from front-left, red rim from behind
    k.light("AREA", (-1.8, -2.4, 2.6), color=(1.0, 0.82, 0.6), energy=260, size=1.5, target=(0, 0, 1.55))
    k.light("SPOT", (0.9, 1.6, 2.4), color=(1.0, 0.3, 0.08), energy=700, size=0.3, target=(0, 0, 1.5), spot=40)
    k.camera(tuple(cam), (0.05, 0, 1.55), lens=40)
    k.post(bloom=0.2, posterize=10, ink=0.9, vignette=0.3, saturation=1.2, contrast=10)
