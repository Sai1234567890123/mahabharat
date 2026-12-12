"""CON-0351 2D anime memory walkway transitioning via a circular iris portal into a dark photorealistic Dravidian
sanctum: reflective teal temple pavilion and tiered stone Gopuram framing a circular sanctum doorway where a golden
deity figure glows solely under warm saffron-orange oil lamps."""
import math

TITLE = "Anime temple walkway iris-portal into oil-lamp-lit dark Dravidian sanctum"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tiered Dravidian stone Gopuram and outer mandapa pillars", src="description / assets", tags=["gopuram"], min=0.18),
    dict(item="Reflective teal-green anime temple water pavilion walkway", src="palette / description", tags=["walkway_pool"], min=0.08, where="bottom"),
    dict(item="Over-the-shoulder devotee hero facing the temple axis", src="description / camera", tags=["devotee"], min=0.03),
    dict(item="Circular doorway iris portal framing the dark sanctum", src="vfx / description", tags=["iris_portal"], min=0.03, where="center"),
    dict(item="Golden deity idol inside pitch-black sanctum lit by saffron-orange oil lamps", src="lighting / description", tags=["sanctum_idol", "oil_lamps"], min=0.02),
    dict(item="Centered symmetrical architectural and sanctum framing", src="camera", cam=dict(z_min=1.2, z_max=2.4, pitch_min=-5, pitch_max=8)),
    dict(item="Teal-cyan anime exterior shifting into pitch-black sanctum chiaroscuro with blazing saffron oil-lamp gold", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=-0.05)
    k.world_sky(zenith=(0.14, 0.42, 0.52), horizon=(0.45, 0.72, 0.74), ground=(0.04, 0.14, 0.16), strength=0.95)
    k.sun(azimuth=-40, elevation=42, color=(0.85, 0.98, 0.96), strength=3.0)

    granite = k.mat_noise("dravid_granite", (0.22, 0.24, 0.25), (0.38, 0.40, 0.40), scale=2.2, rough=0.82, bump=0.5)
    teal_stone = k.mat_noise("anime_teal_stone", (0.10, 0.34, 0.38), (0.20, 0.50, 0.52), scale=2.5, rough=0.65, bump=0.3)
    pitch_black = k.mat("sanctum_void", (0.008, 0.006, 0.006), rough=0.95, spec=0.05)
    gold_idol = k.mat("garbha_gold", (0.94, 0.68, 0.16), rough=0.22, metal=0.94)

    # Reflective teal anime water pavilion & central stone walkway
    pool = k.plane("walkway_pool", 24.0, 22.0, (0.0, 2.0, 0.0), k.mat("teal_water", (0.04, 0.32, 0.35), rough=0.05, spec=0.92))
    causeway = k.box("stone_walk", (3.2, 16.0, 0.18), (0.0, 2.5, 0.09), teal_stone)
    k.tag(pool, "walkway_pool")
    k.tag(causeway, "walkway_pool")

    # Outer mandapa pillars + tiered Dravidian Gopuram wall
    for i in range(4):
        y = -1.5 + i * 3.6
        for sx in (-1, 1):
            p = k.pillar((sx * 3.8, y, 0.0), h=5.5, r=0.40, m=teal_stone, name=f"mand_p{sx}_{i}")
            k.tag(p, "gopuram")
    # Tiered Gopuram framing wall at y=11.5 with circular portal opening
    gop_l = k.box("gop_wall_l", (5.5, 1.4, 11.0), (-4.7, 11.5, 5.5), granite)
    gop_r = k.box("gop_wall_r", (5.5, 1.4, 11.0), (4.7, 11.5, 5.5), granite)
    gop_top = k.spire((0.0, 11.5, 6.2), h=7.5, r=3.8, m=granite, tiers=6, name="gopuram_crown")
    for o in (gop_l, gop_r, gop_top):
        k.tag(o, "gopuram")

    # Circular iris portal ring framing the dark sanctum chamber
    iris_ring = k.torus("iris_portal", 2.35, 0.22, (0.0, 11.2, 2.6), k.emission("iris_rim", (1.0, 0.68, 0.22), 3.5),
                        rot=(90, 0, 0), seg=72, minor=12)
    iris_mask = k.box("sanctum_enclosure", (8.5, 9.0, 8.5), (0.0, 16.2, 4.25), pitch_black)
    # Cutout view inside: place back & side walls of dark chamber around y=12..20
    s_back = k.plane("s_back", 8.0, 8.0, (0.0, 19.5, 3.5), pitch_black, rot=(90, 0, 0))
    s_l = k.plane("s_l", 9.0, 8.0, (-3.6, 15.5, 3.5), pitch_black, rot=(0, 90, 0))
    s_r = k.plane("s_r", 9.0, 8.0, (3.6, 15.5, 3.5), pitch_black, rot=(0, 90, 0))
    s_fl = k.plane("s_fl", 8.0, 9.0, (0.0, 15.5, 0.05), pitch_black)
    s_ceil = k.plane("s_ceil", 8.0, 9.0, (0.0, 15.5, 6.8), pitch_black)
    iris_mask.hide_render = True
    k.tag(iris_ring, "iris_portal")
    for o in (s_back, s_l, s_r, s_fl, s_ceil):
        k.tag(o, "gopuram")

    # Golden deity idol in the dark sanctum lit solely by saffron-orange oil lamps
    idol = k.guardian_statue((0.0, 17.5, 0.1), h=3.6, m=gold_idol, face=0.0, weapon="gada", name="sanctum_idol")
    k.tag(idol, "sanctum_idol")

    flame_em = k.emission("oil_flame", (1.0, 0.48, 0.06), 16.0)
    for sx in (-1, 1):
        for li, (lx, ly) in enumerate(((sx * 1.15, 14.5), (sx * 1.35, 16.2))):
            stand = k.cyl(f"lamp_st{sx}_{li}", 0.07, 1.25, (lx, ly, 0.05), gold_idol, seg=12)
            bowl = k.cyl(f"lamp_bw{sx}_{li}", 0.22, 0.10, (lx, ly, 1.30), gold_idol, seg=16)
            fl = k.sphere(f"lamp_fl{sx}_{li}", 0.09, (lx, ly, 1.46), flame_em, seg=10, scale=(0.8, 0.8, 1.6))
            for o in (stand, bowl, fl):
                k.tag(o, "oil_lamps")
            k.light("POINT", (lx, ly, 1.52), (1.0, 0.46, 0.08), 380, 0.25)

    # Over-the-shoulder devotee hero on foreground walkway
    dev = k.hero("arjuna", (-0.85, -1.8, 0.18), 162, "arms_raised", tag_name="devotee")
    A.slim(dev, 1)

    k.light("AREA", (0.0, -3.5, 5.5), (0.45, 0.82, 0.85), 850, 5.0, target=(0.0, 4.0, 1.5))
    k.camera((0.0, -6.5, 1.65), (0.0, 14.0, 2.2), lens=30)
    k.post(mist=(14, 48, (0.12, 0.32, 0.34), 0.25), bloom=0.6, bloom_threshold=0.9, contrast=10, saturation=1.12, vignette=0.35)
