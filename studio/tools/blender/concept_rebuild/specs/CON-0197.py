"""CON-0197 STAGING: over-the-shoulder aerial rider POV from Garuda's back. Krishna (rig, kneeling, seen from behind
at frame left) rides the great bird; we look forward-right over Garuda's harnessed bronze neck and spread wings,
down onto a limestone hilltop citadel above a winding misty river valley. Soft golden-hour sun from upper-left,
valley fog layers hugging emerald hills, cool slate mountain distance, a slight handheld bank. 3D lookdev."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Staging: Riding Garuda over the Valley Citadel"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Harnessed neck and spread wings of the flying mount (Garuda) in the foreground", src="description",
         tags=["garuda"], min=0.08),
    dict(item="Rider's shoulder/back in over-the-shoulder framing", src="description / camera", tags=["rider"], min=0.02),
    dict(item="Distant hilltop citadel", src="description", tags=["citadel"], min=0.003),
    dict(item="Winding river valley with emerald hills", src="description / lighting", tags=["river", "hills"], min=0.004),
    dict(item="Valley fog layers hugging the hills", src="story / vfx", tags=["fog"], min=0.02),
    dict(item="Elevated wide aerial POV, looking down, slight handheld bank", src="camera / shot_scale",
         cam=dict(lens_max=35, pitch_max=-5, z_min=50)),
    dict(item="Soft misty golden-hour sun from upper-left: emerald, river-teal, golden-cream, bronze-umber, slate distance",
         src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: emerald hills, sunlit limestone citadel, teal river glints, bronze-umber Garuda neck and wings and a hazy slate distance all read, with warm side light from the left; but the haze washes the mountains near-white, the golden-hour warmth is mild, there are no golden-cream cloud banks, and the Garuda neck/head are crude primitives (orange cone crest)"}
G = (0.0, 0.0, 150.0)


def build(k):
    import bpy
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(11)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.32, 0.5, 0.78), horizon=(0.95, 0.85, 0.65), ground=(0.4, 0.45, 0.4), strength=1.0,
                sun_dir=(-0.55, 0.6, 0.45), sun_color=(1.0, 0.8, 0.5), sun_glow=2.0, glow_size=0.012)
    k.sun(azimuth=222, elevation=16, color=(1.0, 0.72, 0.42), strength=5.0)
    # land: green valley floor, rolling hills, the citadel hill, slate mountains far off
    k.ground(size=3000, c1=(0.08, 0.22, 0.06), c2=(0.18, 0.35, 0.1), scale=0.02)
    green = k.mat_noise("hill_green", (0.06, 0.2, 0.05), (0.2, 0.38, 0.1), scale=0.05, rough=0.9, bump=0.2)
    Hs = []
    for i in range(14):
        x, y = rnd.uniform(-350, 450), rnd.uniform(280, 800)
        if (abs(x - 60) < 110 and abs(y - 300) < 110) or (150 < x < 300 and y < 600):
            continue
        r = rnd.uniform(40, 110)
        Hs.append(k.sphere(f"hill{i}", r, (x, y, -r * 0.45), green, seg=20, scale=(1.2, 1, 0.7)))
    chill = k.sphere("citadel_hill", 85, (60, 300, -30), green, seg=28, scale=(1.0, 1.0, 0.95))
    Hs.append(chill)
    for o in Hs:
        k.displace(o, 6, 40, rnd.randint(0, 99))
        k.tag(o, "hills")
    k.mountains((0, 1500, 0), 3600, 380, m=k.mat("slate", (0.12, 0.15, 0.22), 0.9), seed=2)
    # limestone citadel crowning the hill (top ~ z 50)
    lime = k.mat_noise("limestone", (0.75, 0.68, 0.55), (0.9, 0.84, 0.7), scale=0.5, rough=0.8, bump=0.1)
    cx, cy, cz = 60, 300, 48
    C = [k.box("cit_base", (70, 55, 10), (cx, cy, cz), lime)]
    for i in range(8):
        a = i * math.pi / 4
        C.append(k.cyl(f"tower{i}", 5, 22, (cx + math.cos(a) * 36, cy + math.sin(a) * 29, cz - 4), lime, seg=10))
        C.append(k.cyl(f"tcap{i}", 6, 6, (cx + math.cos(a) * 36, cy + math.sin(a) * 29, cz + 18), lime, seg=10, r2=0.5))
    C.append(k.box("keep", (28, 24, 26), (cx, cy + 5, cz + 15), lime))
    C.append(k.spire((cx, cy + 5, cz + 28), h=34, r=10, m=lime))
    for o in C:
        k.tag(o, "citadel")
    # winding river through the valley
    teal = k.mat("river", (0.08, 0.3, 0.3), 0.25, spec=0.5)
    pts = [(-160, 110, 1.5), (-80, 160, 1.5), (-10, 185, 1.5), (70, 192, 1.5), (150, 175, 1.5), (220, 215, 1.5),
           (260, 300, 1.5), (230, 420, 1.5), (300, 560, 1.5)]
    k.tag(k.ribbon("river", pts, [36, 34, 32, 30, 28, 24, 20, 16, 12], teal, up=(0, 0, 1)), "river")
    # fog layers hugging the valley (soft translucent sheets) and a few golden-cream cloud banks
    fogm = k.mat("fog_m", (0.95, 0.9, 0.8), 1.0, alpha=0.18, emit=(1.0, 0.9, 0.72), emit_strength=0.25)
    for i, (x, y, z, sx, sy) in enumerate([(-80, 260, 14, 260, 140), (180, 430, 22, 320, 160), (-60, 520, 30, 380, 200),
                                            (120, 180, 10, 160, 90)]):
        k.tag(k.plane(f"fog{i}", sx, sy, (x, y, z), fogm), "fog")
    # Garuda: bronze-umber body, neck reaching forward (+Y), hooked beak, wings spread, leather and gold harness
    gx, gy, gz = G
    bronze = k.mat_noise("feathers", (0.3, 0.14, 0.04), (0.6, 0.36, 0.1), scale=12, rough=0.6, bump=0.5)
    gold = k.mat("harness_gold", (0.9, 0.65, 0.25), 0.3, metal=1.0)
    leather = k.mat("leather", (0.12, 0.06, 0.03), 0.6)
    beak = k.mat("beak", (0.85, 0.65, 0.2), 0.4)
    B = [k.sphere("g_body", 1.0, (gx, gy, gz), bronze, seg=24, scale=(1.0, 2.2, 0.8)),
         A4.tube(k, [(gx, gy + 1.6, gz + 0.3), (gx + 0.05, gy + 2.6, gz + 0.9), (gx + 0.35, gy + 3.4, gz + 1.3)],
                 0.55, 0.3, bronze, name="g_neck"),
         k.sphere("g_head", 0.42, (gx + 0.45, gy + 3.7, gz + 1.45), bronze, seg=16, scale=(0.9, 1.3, 0.9)),
         k.cyl("g_beak", 0.18, 0.8, (gx + 0.75, gy + 3.95, gz + 1.4), beak, seg=10, r2=0.01, rot=(-100, 0, -40)),
         k.cyl("g_crest", 0.2, 0.9, (gx + 0.35, gy + 3.55, gz + 1.7), k.mat("crest", (0.75, 0.2, 0.05), 0.5), seg=8, r2=0.02, rot=(35, 0, 20))]
    for i, t in enumerate((0.25, 0.55, 0.8)):
        p = (gx + 0.1 * t, gy + 1.6 + 1.9 * t, gz + 0.3 + 1.0 * t)
        B.append(k.torus(f"g_strap{i}", 0.6 - 0.25 * t, 0.05, p, leather, rot=(60, 0, 0), seg=32, minor=6))
        B.append(k.torus(f"g_ring{i}", 0.62 - 0.25 * t, 0.02, (p[0], p[1] + 0.06, p[2] + 0.03), gold, rot=(60, 0, 0), seg=32,
                         minor=6))
    B.append(k.box("g_saddle", (1.2, 1.4, 0.15), (gx, gy - 0.4, gz + 0.8), leather))
    B.append(A4.tube(k, [(gx - 0.3, gy - 0.1, gz + 0.9), (gx - 0.1, gy + 2.2, gz + 1.0), (gx + 0.05, gy + 3.4, gz + 1.5)],
                     0.03, 0.03, leather, name="rein_l"))
    B.append(A4.tube(k, [(gx + 0.3, gy - 0.1, gz + 0.9), (gx + 0.3, gy + 2.2, gz + 1.0), (gx + 0.2, gy + 3.4, gz + 1.5)],
                     0.03, 0.03, leather, name="rein_r"))
    for side in (-1, 1):
        B.append(A3.feather_wing(k, (gx + side * 0.8, gy + 0.3, gz + 0.3), side, span=6.0, m=bronze, n=10, seed=side + 3,
                                 tatter=0.15, name="g_wing", a0=-22, a1=8))
    for o in B:
        k.tag(o, "garuda")
    # Krishna kneeling on the saddle, seen from behind at frame left
    h = k.hero("krishna", (gx - 0.25, gy - 0.6, gz + 0.85), face=180, pose_name="kneel", tag_name="rider")
    from moves import arm
    arm(h, "L", (0.25, -0.4, -0.85), (0.1, -0.95, 0.1), (0.05, -1, 0.05))
    arm(h, "R", (0.25, -0.4, -0.85), (0.1, -0.95, 0.1), (0.05, -1, 0.05))
    h.fingers("L", 80); h.fingers("R", 80)
    h.turn("head", "Z", 18)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A3.no_hero_subsurf()
    # over his right shoulder, looking forward-right and down toward the citadel, slight handheld bank
    k.camera((gx + 0.55, gy - 2.6, gz + 2.55), (cx - 15, cy, cz + 15), lens=24, roll=-6)
    k.post(mist=(200, 1200, (0.7, 0.75, 0.82), 0.45), bloom=0.4, bloom_threshold=1.2, vignette=0.2,
           tint=(1.0, 0.92, 0.8, 0.08), saturation=1.1, contrast=6)
