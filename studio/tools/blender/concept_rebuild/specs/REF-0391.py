"""REF-0391 as a Mahabharata frame (9:16, photoreal): the sacred kalyani of a Hastinapura stone temple at midday. A
high-angle look down into a sunken, multi-tiered square stepwell tank of weathered grey-ochre sandstone with jade water
reflecting the sky; a pillared mandapa colonnade with square-base pillars rings the top deck, a row of stone Nandis on
the near edge, and a tiered vimana tower with a white kalasha rises behind under a bright cerulean sky. Harsh sun casts
crisp step shadows. Kit: k.stepwell stacks solid boxes (a pyramid seen from above), so the tank is built here as
open square rings."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Hastinapura temple kalyani: stepped tank at midday"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sunken multi-tiered square stepwell (kalyani) seen from above", src="end_beats / blender_tasks", tags=["kalyani"],
         min=0.25),
    dict(item="Water at the bottom with sky reflections", src="vfx_elements", tags=["water"], min=0.01),
    dict(item="Square-base mandapa pillars around the tank", src="blender_tasks / middle_beats", tags=["pillars"], min=0.03),
    dict(item="Temple vimana tower with white shrine accent against the sky", src="start_beats / palette", tags=["temple", "sky"],
         min=0.01),
    dict(item="Row of stone Nandis on the edge", src="end_beats", tags=["nandi"], min=0.003),
    dict(item="High-angle look down into the stepwell", src="camera_angle", cam=dict(pitch_max=-20, z_min=5)),
    dict(item="Harsh midday sun with crisp shadows on the steps", src="lighting", visual=True),
    dict(item="Weathered sandstone grey-ochre, bright cerulean sky, white shrine accents, mossy stone green", src="palette",
         visual=True),
]
VISUAL = {6: "pass: high harsh sun throws crisp step and pillar shadows across the tiers; slightly flat because the deck is lit evenly",
          7: "partial: grey-ochre sandstone, bright cerulean sky, white kalasha and mossy green lower tiers read; no carved friezes or lotus coffers, Nandis are simple primitive forms, sky is a flat card behind the vimana"}


def build(k):
    import math
    import random
    import _agent5 as A
    rnd = random.Random(391)
    k.render_setup(samples=20, style="photoreal", exposure=-0.2)
    k.world_sky(zenith=(0.08, 0.3, 0.85), horizon=(0.55, 0.75, 0.95), ground=(0.3, 0.25, 0.2), strength=1.0)
    k.sun(azimuth=125, elevation=58, color=(1.0, 0.93, 0.8), strength=3.2)
    stone = k.mat_noise("sandstone", (0.3, 0.22, 0.13), (0.48, 0.38, 0.24), scale=3, rough=0.9, bump=0.4)
    moss = k.mat_noise("mossy_stone", (0.16, 0.18, 0.1), (0.3, 0.3, 0.2), scale=4, rough=0.9, bump=0.4)
    # deck around the tank: four slabs leaving a 22 m square opening
    S, D, N = 22.0, 7.0, 9                      # opening, depth, number of tiers
    deck = []
    for sx, sy, w, d in ((0, 1, 80, 30), (0, -1, 80, 30), (1, 0, 29, S), (-1, 0, 29, S)):
        deck.append(k.box(f"deck{sx}{sy}", (w, d, 0.6), (sx * (S / 2 + w / 2), sy * (S / 2 + d / 2), -0.3), stone))
    for o in deck:
        k.tag(o, "ground")
    # tiers: open square rings stepping down and in, each with a riser and a tread
    K = []
    for i in range(N):
        so, si = S - i * (S * 0.72 / N), S - (i + 1) * (S * 0.72 / N)
        z = -(i + 1) * D / N
        t = (so - si) / 2
        m = moss if i >= N - 3 else stone
        for a in range(4):
            if a < 2:
                K.append(k.box(f"tier{i}_{a}", (so, t, D / N), (0, (1 if a else -1) * (so - t) / 2, z + D / N / 2), m))
            else:
                K.append(k.box(f"tier{i}_{a}", (t, si, D / N), ((1 if a == 3 else -1) * (so - t) / 2, 0, z + D / N / 2), m))
        # small flight of stairs in the middle of each side, every other tier (Kakatiya kalyani pattern)
        if i % 2 == 0:
            for a in range(4):
                ang = math.radians(90 * a)
                cx, cy = math.sin(ang) * (si / 2 + 0.2), -math.cos(ang) * (si / 2 + 0.2)
                K.append(k.box(f"stair{i}_{a}", (1.6 if a % 2 == 0 else 0.6, 0.6 if a % 2 == 0 else 1.6, D / N * 0.5),
                               (cx, cy, z + D / N * 0.25), stone))
    K.append(k.box("tank_floor", (S, S, 0.2), (0, 0, -D - 0.1), moss))
    for o in K:
        k.tag(o, "kalyani")
    water = k.mat("tank_water", (0.03, 0.12, 0.1), 0.03, spec=0.9)
    k.tag(k.plane("water", S * 0.4, S * 0.4, (0, 0, -D + 0.6), water), "water")
    # mandapa colonnade round the deck: square-base pillars carrying a flat stone roof (front side left open)
    P = []
    ring = S / 2 + 2.5
    for i in range(9):
        t = -ring + i * (2 * ring / 8)
        for x, y in ((t, ring), (ring, t), (-ring, t)):
            P.append(k.pillar((x, y, 0), h=4.2, r=0.32, m=stone, name=f"pil{len(P)}"))
    for o in P:
        k.tag(o, "pillars")
    R = [k.box("roof_back", (2 * ring + 4, 4, 0.5), (0, ring + 0.6, 4.45), stone),
         k.box("roof_r", (4, 2 * ring, 0.5), (ring + 0.6, 0, 4.45), stone),
         k.box("roof_l", (4, 2 * ring, 0.5), (-ring - 0.6, 0, 4.45), stone)]
    for o in R:
        k.tag(o, "pillars")
    # vimana tower behind the back colonnade, white kalasha on top
    V = []
    for j in range(7):
        s = 12 - j * 1.45
        V.append(k.box(f"vimana{j}", (s, s, 2.4), (0, ring + 14, 0.6 + j * 2.4 + 1.2), stone))
        V.append(k.box(f"vimana_cornice{j}", (s + 0.6, s + 0.6, 0.35), (0, ring + 14, 0.6 + j * 2.4 + 2.4), stone))
    white = k.mat("white_lime", (0.9, 0.9, 0.86), 0.6)
    V.append(k.sphere("kalasha_dome", 1.8, (0, ring + 14, 18.3), white, seg=24, scale=(1, 1, 0.8)))
    V.append(k.cyl("kalasha", 0.35, 2.0, (0, ring + 14, 19.6), white, seg=12, r2=0.08))
    for o in V:
        k.tag(o, "temple")
    k.tag(k.plane("sky_far", 400, 200, (0, 300, 60), k.emission("sky_card", (0.12, 0.38, 0.9), 1.0), rot=(90, 0, 0)), "sky")
    # row of stone Nandis on the near edge (primitive recumbent bulls on plinths)
    for i, x in enumerate((-6, -2, 2, 6)):
        y = -S / 2 - 1.6
        body = k.sphere(f"nandi_body{i}", 0.6, (x, y, 0.7), stone, seg=16, scale=(0.7, 1.3, 0.6))
        hump = k.sphere(f"nandi_hump{i}", 0.3, (x, y + 0.45, 1.05), stone, seg=12)
        head = k.sphere(f"nandi_head{i}", 0.25, (x, y + 0.95, 1.05), stone, seg=12, scale=(0.8, 1.2, 0.9))
        pl = k.box(f"nandi_plinth{i}", (1.3, 2.4, 0.4), (x, y + 0.2, 0.2), stone)
        k.tag(k.join([body, hump, head, pl], f"nandi{i}"), "nandi")
    # pilgrim on the steps for scale (primitive)
    A.prim_figure(k, "pilgrim", (3.0, -S / 2 + 2.2, -2 * D / N), k.mat("saffron_cloth", (0.9, 0.35, 0.05), 0.8), kneel=False,
                  face_deg=180)
    k.camera((0, -S / 2 - 6.5, 9.5), (0, 3.0, -3.5), lens=18)
    k.post(bloom=0.2, vignette=0.25, saturation=1.1, contrast=12)
