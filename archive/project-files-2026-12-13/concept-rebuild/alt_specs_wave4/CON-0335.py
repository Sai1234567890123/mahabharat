"""CON-0335 Forest-ruin lighting test: a symmetrical eye-level glide down a nave of tall two-tier ruined limestone
arches, overgrown with vines and moss, open to a crisp blue sky; sun blooms through the far arch, dust motes drift,
bare-chested Arjuna walks small in the centre. UE5-style real-time lookdev."""
import math
TITLE = "Sunlit overgrown stone arches (forest ruins nave)"
CHECKLIST = [
    dict(item="Receding nave of tall two-tier stone arches, symmetrical", src="description / camera", tags=["arches"], min=0.3),
    dict(item="Overgrown vines, moss and ferns on the ruins", src="description", tags=["foliage"], min=0.04),
    dict(item="Open crisp blue sky above / beyond", src="palette", tags=["sky"], min=0.03),
    dict(item="Arjuna small in the centre of the nave", src="hero focus", tags=["arjuna"], min=0.002, where="center"),
    dict(item="Sun bloom and drifting dust motes", src="vfx", tags=["motes"], min=0.001),
    dict(item="Symmetrical low-to-eye-level corridor view", src="camera", cam=dict(z_max=2.2, pitch_min=-3)),
    dict(item="Crisp sun on limestone beige vs deep shaded base, sky blue, bloom", src="lighting / palette", visual=True),
]
TARGET_CELL = (0, 4)
VISUAL = {6: "partial: symmetrical receding arch nave with blue sky in the gaps and sun bloom at the far arch; stone reads grey-beige not warm limestone, ruins barely overgrown (vines/moss sparse), Arjuna tiny; old frame scores much higher on the reel"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(335)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.32, 0.75), horizon=(0.6, 0.75, 0.95), ground=(0.2, 0.18, 0.15), strength=1.2,
                sun_dir=(0, 1, 1.0), sun_color=(1, 0.95, 0.85), sun_glow=2.0, glow_size=0.1)
    k.sun(azimuth=25, elevation=62, color=(1.0, 0.93, 0.8), strength=6.0)
    k.light("AREA", (0, -4, 14), (0.75, 0.85, 1.0), 3000, 12.0, target=(0, 20, 6))
    floor = k.mat_noise("ruin_floor", (0.12, 0.11, 0.09), (0.25, 0.23, 0.18), scale=1.0, bump=0.6)
    k.ground(c1=(0.1, 0.1, 0.07), c2=(0.2, 0.19, 0.14), scale=0.5)
    lime = k.mat_noise("limestone", (0.25, 0.23, 0.19), (0.5, 0.46, 0.38), scale=2.0, rough=0.85, bump=0.6)
    parts = []
    sky = k.plane("sky_card", 400, 220, (0, 140, 60), A.gradient_emit("sky_m", (0.85, 0.9, 1.0), (0.12, 0.35, 0.85), 1.5, axis="Y", lo=-80, hi=60, noise=12.0, noise_scale=0.02), rot=(90, 0, 0))
    k.tag(sky, "sky")
    # cross gates every 6 m: big lower arch + smaller upper arch pair; side arcades in two tiers
    W = 4.5
    for i in range(9):
        y = 4 + i * 6.0
        for sx in (-1, 1):
            parts.append(k.box(f"gp{i}{sx}", (1.8, 1.8, 7.0), (sx * W, y, 3.5), lime))
            parts.append(k.box(f"gpier{i}{sx}", (1.5, 1.5, 5.0), (sx * W, y, 9.5), lime))
            parts.append(k.pillar((sx * W, y, 12.0), h=4.0, r=0.45, m=lime, bands=2, name=f"gpu{i}{sx}"))
        parts.append(k.arch((-W, y, 7.0), (W, y, 7.0), 3.0, 0.9, m=lime, name=f"garch{i}"))
        pass

        # side arcades between gates (outer walls of arches)
        for sx in (-1, 1):
            x = sx * (W + 3.5)
            parts.append(k.pillar((x, y, 0), h=9.0, r=0.5, m=lime, bands=3, name=f"sp{i}{sx}"))
            parts.append(k.arch((x, y, 9.0), (x, y + 6, 9.0), 2.5, 0.8, m=lime, name=f"sa{i}{sx}"))
            parts.append(k.box(f"sb{i}{sx}", (4.0, 0.8, 0.7), (sx * (W + 1.75), y, 9.6), lime))
    for sx in (-1, 1):
        parts.append(k.box(f"sidewall{sx}", (1.5, 60, 20), (sx * (W + 5.0), 28, 10), lime))
    for o in parts:
        k.tag(o, "arches")
    # rubble
    for i in range(30):
        x = rnd.choice((-1, 1)) * rnd.uniform(2.5, 6); y = rnd.uniform(0, 50)
        k.tag(k.box(f"rubble{i}", (rnd.uniform(0.3, 1.2),) * 3, (x, y, 0.2), lime, rot=(rnd.uniform(0, 40), 0, rnd.uniform(0, 90))), "arches")
    # foliage: moss clumps on arch tops / spandrels, hanging vines, ferns at the bases
    moss = k.mat_noise("moss", (0.03, 0.07, 0.02), (0.1, 0.18, 0.05), scale=6, rough=0.8, bump=0.8)
    fol = []
    for i in range(9):
        y = 4 + i * 6.0
        for j in range(10):
            a = rnd.uniform(0.15, math.pi - 0.15)
            x = -math.cos(a) * W; z = 7.0 + math.sin(a) * 3.0 + 0.85
            fol.append(k.sphere(f"moss{i}_{j}", rnd.uniform(0.3, 0.6), (x, y + rnd.uniform(-0.3, 0.3), z), moss, seg=10, scale=(1.3, 1.0, 0.5)))
        for j in range(6):
            x = rnd.uniform(-W * 0.8, W * 0.8); top = 7.0 + 3.0 * math.sqrt(max(0.0, 1 - (x / W) ** 2)) + 0.3
            ln = rnd.uniform(1.5, 4)
            pts = [Vector((x + 0.1 * math.sin(t), y - 0.5, top - ln * t / 6)) for t in range(7)]
            fol.append(k.ribbon(f"vine{i}_{j}", pts, [0.06] * 7, moss, up=(0, 1, 0)))
        for sx in (-1, 1):
            fol.append(k.fern_card((sx * (W - 0.6), y - 0.8, 0), size=2.4, m=moss, rot=(90, 0, sx * 30), seed=i * 2 + (sx > 0)))
    k.tag(k.join(fol, "foliage"), "foliage")
    h = k.hero("arjuna", (0.0, 13.0, 0), face=180, pose_name="stand")
    A.slim(h, 1)
    k.tag(h.rig, "arjuna")
    k.tag(k.motes((0, 20, 4), (4, 18, 4), n=180, r=(0.008, 0.02), color=(1, 0.95, 0.8), strength=5, seed=5), "motes")
    k.tag(k.sphere("far_glow", 3.0, (0, 62, 6), k.glow_falloff("farglow_m", (1, 0.95, 0.85), 6.0, 1.5)), "motes")
    k.camera((0.0, -6.0, 1.6), (0.0, 30.0, 9.0), lens=20)
    k.post(mist=(25, 70, (0.7, 0.75, 0.8), 0.35), bloom=0.8, bloom_threshold=0.9, vignette=0.3, contrast=10, saturation=1.1)
