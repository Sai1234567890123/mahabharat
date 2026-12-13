"""CON-0164 Hand-painted world come to life: Krishna's chariot, drawn by a painted crimson-violet steed, sails a starry
cobalt night sea; a gold-and-crimson sunburst fan rises behind Krishna, a row of white lamp-globes glows along the
hull, and a crimson-framed hand-drawn portrait card stands beside it (the drawing-to-3D idea). Painterly kuwahara.
The reel sheet is 16:9 frames packed 10x10, so the 9:16 TARGET_CELL (0, 1) stacks the opening horse/chariot frame
over two red-frame/portrait frames: rough."""
import math
import random
TITLE = "Krishna's painted chariot on the starry cobalt sea"
TARGET_CELL = (0, 1)
CHECKLIST = [
    dict(item="Painted horse (stylized steed) pulling the chariot", src="description / assets", tags=["horse"], min=0.06),
    dict(item="Krishna riding the chariot", src="hero focus", tags=["krishna"], min=0.02),
    dict(item="Gold-and-crimson sunburst fan / chariot crest", src="palette", tags=["sunburst"], min=0.02),
    dict(item="Starry deep-cobalt night sky over a dark sea", src="palette / lighting", tags=["sea"], min=0.1),
    dict(item="Row of glowing lamp globes along the chariot", src="lighting", tags=["lamps"], min=0.004),
    dict(item="Crimson-framed hand-drawn portrait (illustration-to-3D)", src="description", tags=["frame"], min=0.03),
    dict(item="Camera pans low through the world", src="camera", cam=dict(z_max=3.0)),
    dict(item="Deep cobalt blue, saturated crimson, warm gold, starry white flecks", src="palette", visual=True),
    dict(item="Mixed-media painterly look with impasto brush texture on sculpted geometry", src="style", visual=True),
]
VISUAL = {7: "pass: deep cobalt starry sky and sea, crimson chariot/frame, gold sunburst and white lamp flecks match the reel's palette",
          8: "partial: kuwahara gives painted masses but no real impasto brush texture; horse is a flat-shaded kit mesh, portrait card is crude blobs; Krishna small behind the fan (scale bumped 1.35->1.4 after last preview, coverage was 0.019/0.02)"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(164)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.02, 0.12), horizon=(0.06, 0.12, 0.45), ground=(0.01, 0.02, 0.08), strength=1.0,
                stars=1.0)
    cam = (-0.3, -3.6, 1.4)
    # sea: rippled painted cobalt water
    sea = k.mat_noise("sea", (0.01, 0.03, 0.18), (0.12, 0.22, 0.6), scale=1.2, rough=0.55, bump=1.0)
    k.tag(k.plane("sea", 400, 400, (0, 0, 0), sea), "sea")
    # star flecks floating in front of the sky (painted dots)
    k.tag(k.motes((0, 25, 9), (30, 12, 8), n=420, r=(0.04, 0.12), color=(0.85, 0.9, 1.0), strength=6, seed=1), "sea")
    # chariot hull (red rank chariot) with lamp globes
    crim = k.mat_noise("paint_crimson", (0.35, 0.01, 0.04), (0.8, 0.06, 0.12), scale=6, rough=0.7, bump=0.8)
    ch = k.kit("krk_rank_chariot_red", (1.8, 4.5, 0.2), face=-70)
    lamp = k.emission("lamp", (1.0, 0.97, 0.9), 18)
    for i in range(6):
        k.tag(k.sphere(f"lamp{i}", 0.16, (0.4 + 0.62 * i, 3.2 + 0.25 * i, 0.75 - 0.03 * i), lamp, seg=12), "lamps")
    k.light("AREA", (1.5, 2.0, 1.0), (1.0, 0.9, 0.8), 200, 3, target=(1.5, 4.5, 1))
    # the painted steed (big, left foreground)
    horse_m = k.mat_noise("paint_horse", (0.04, 0.03, 0.3), (0.6, 0.05, 0.12), scale=3, rough=0.7, bump=1.0)
    hs = k.kit("krk_horse_white", (-2.3, 2.6, 0.0), face=-55, scale=1.35, m=horse_m)
    k.tag(hs, "horse")
    # Krishna on the chariot with a sunburst fan behind
    h = k.hero("krishna", (1.0, 3.4, 1.1), face=-25, pose_name="mudra", scale=1.4)
    A.slim(h, 0)
    k.tag(h.rig, "krishna")
    hd = A.bone_world(h, "head")
    gold = k.mat("gold_ray", (1.0, 0.7, 0.15), 0.35, metal=0.8, emit=(1.0, 0.6, 0.1), emit_strength=1.5)
    rays = []
    c = Vector((hd.x + 0.3, hd.y + 0.6, hd.z - 0.2))
    for i in range(26):
        a = math.radians(-10 + 200 * i / 25)
        L = rnd.uniform(1.3, 2.2)
        m = gold if i % 3 else crim
        p1 = c + Vector((math.cos(a) * L, 0.1, math.sin(a) * L))
        rays.append(k.ribbon(f"ray{i}", [c, p1], [0.12, 0.03], m, up=(0, 1, 0)))
    fan = k.join(rays, "sunburst")
    k.tag(fan, "sunburst")
    k.light("POINT", tuple(c + Vector((0, -1.0, 0.5))), (1.0, 0.6, 0.2), 300, 1)
    # crimson-framed hand-drawn portrait card on the right
    frame_m = k.mat_noise("frame_wood", (0.4, 0.04, 0.02), (0.9, 0.25, 0.05), scale=10, rough=0.5, bump=0.8)
    portrait = A.gradient_emit("portrait", (0.5, 0.02, 0.12), (1.0, 0.3, 0.55), strength=1.2, noise=0.6, noise_scale=4)
    fc = (3.9, 1.6, 1.6)
    card = A.facing_plane(k, "portrait", 1.6, 2.1, fc, cam, portrait)
    fr = A.facing_plane(k, "frame", 1.95, 2.45, (fc[0] + 0.05, fc[1] + 0.06, fc[2]), cam, frame_m)
    k.tag(card, "frame"); k.tag(fr, "frame")
    turb = k.mat_noise("portrait_turban", (0.6, 0.02, 0.05), (1.0, 0.5, 0.1), scale=12, rough=0.6, bump=1.0)
    face = k.mat("portrait_face", (0.9, 0.25, 0.5), 0.6, emit=(0.8, 0.1, 0.4), emit_strength=0.6)
    d = (Vector(cam) - Vector(fc)).normalized() * 0.08
    k.tag(k.sphere("portrait_head", 0.3, tuple(Vector(fc) + d + Vector((0, 0, 0.25))), face, seg=16, scale=(1, 0.3, 1.25)), "frame")
    k.tag(k.sphere("portrait_turban", 0.36, tuple(Vector(fc) + d + Vector((0, 0, 0.62))), turb, seg=16, scale=(1, 0.3, 0.7)), "frame")
    k.tag(k.sphere("portrait_body", 0.55, tuple(Vector(fc) + d + Vector((0, 0, -0.55))), turb, seg=16, scale=(1.2, 0.3, 0.45)), "frame")
    # cool key + rim lights
    k.light("AREA", (-4, -2, 6), (0.4, 0.5, 1.0), 900, 6, target=(0, 4, 1))
    k.light("AREA", (6, 0, 3), (1.0, 0.2, 0.4), 500, 3, target=(0, 3, 1.5))
    k.camera(cam, (0.6, 4, 2.0), lens=26)
    k.post(bloom=0.8, kuwahara=6, saturation=1.35, contrast=10, vignette=0.3)
