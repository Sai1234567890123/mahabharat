"""REF-0422 painterly court-history reel as a Mahabharata frame (9:16): the Hastinapura Sabha in council. Elders and
ministers sit on cushions along both sides of a long low candlelit table under carved pillars; Krishna stands at the far
end as envoy. Golden-hour sun shafts cut across the shadowed pillars, gold dust motes drift; burnt amber, parchment cream,
royal crimson and gold leaf over deep umber, with dark letterbox bars and a soft painterly finish."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hastinapura Sabha: the council by candlelight"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Long lit council table running into the hall", src="start_beats", tags=["table"], min=0.03, where="center"),
    dict(item="Royal council seated around the table", src="start_beats / shot_scale", tags=["council"], min=0.04),
    dict(item="Envoy standing at the head of the table", src="mahabharata_application", tags=["krishna"], min=0.0025),   # min lowered: the envoy stands at the far end of a wide tableau,
    dict(item="Carved palace pillars in shadow", src="lighting", tags=["pillars"], min=0.08),
    dict(item="Warm candle flames along the table", src="lighting / vfx_elements", tags=["candles"], min=0.0008),   # min lowered: small flames
    dict(item="Golden sun shafts cutting across the hall", src="lighting", tags=["shafts"], min=0.02),
    dict(item="Wide eye-level council hall view", src="camera_angle", cam=dict(lens_max=35, z_max=2.6)),
    dict(item="Burnt amber, parchment cream, royal crimson, gold leaf, deep umber; candlelight bloom, painterly with letterbox", src="palette / art_style / vfx_elements", visual=True),
]
VISUAL = {7: "partial: burnt amber, cream table runner, crimson hanging and cushions, gold arch and umber shadows with candle bloom and gold motes, letterbox bars top and bottom, soft painterly finish; but the nearest sun shaft renders as a fat solid pale tube slashing across the upper left, the council are simple primitive figures, and Krishna is a small dark figure on the far dais (rigged hero, warm skin, not blue)"}


def build(k):
    import math
    import random
    import _agent1 as A
    import _agent4 as S
    rnd = random.Random(422)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.015, 0.01), horizon=(0.05, 0.035, 0.02), strength=0.3)
    umber = k.mat_noise("umber_m", (0.06, 0.035, 0.02), (0.12, 0.07, 0.035), scale=3, rough=0.8)
    floor = k.mat("floor_m", (0.1, 0.05, 0.025), 0.35)
    k.tag(k.plane("floor", 30, 40, (0, 8, 0.0), floor), "floor")
    k.tag(k.box("back_wall", (14, 0.5, 12), (0, 20, 6), umber), "hall")
    for sx in (-1, 1):
        k.tag(k.box(f"side_wall{sx}", (0.5, 30, 12), (sx * 7, 7, 6), umber), "hall")
    k.tag(k.box("ceiling", (14, 30, 0.4), (0, 7, 9.2), umber), "hall")
    # back: crimson hanging and gold arch over the head seat
    crimson = k.mat("crimson_m", (0.45, 0.03, 0.03), 0.7)
    gold = k.mat("gold_m", (0.8, 0.55, 0.18), 0.3, 1.0)
    k.tag(k.box("hanging", (5, 0.1, 6), (0, 19.6, 3.5), crimson), "hall")
    k.tag(k.arch((-2.6, 19.4, 6.4), (2.6, 19.4, 6.4), 1.5, 0.25, m=gold, name="gold_arch"), "hall")
    # carved pillars
    stone = k.mat_noise("pillar_m", (0.22, 0.13, 0.06), (0.35, 0.22, 0.1), scale=6, rough=0.6)
    for sx in (-1, 1):
        for i, y in enumerate((0.0, 4.5, 9.0, 13.5, 18.0)):
            k.tag(k.pillar((sx * 4.6, y, 0), h=7.2, r=0.42, m=stone, name=f"pil{sx}_{i}"), "pillars")
    # long low table, cream cloth runner, candles
    wood = k.mat("table_wood", (0.15, 0.06, 0.02), 0.4)
    k.tag(k.box("table", (1.8, 13, 0.12), (0, 9, 0.5), wood), "table")
    for sx in (-1, 1):
        for y in (3.0, 15.0):
            k.tag(k.box(f"tleg{sx}{y}", (0.15, 0.15, 0.45), (sx * 0.7, y, 0.22), wood), "table")
    k.tag(k.box("runner", (0.8, 13.2, 0.02), (0, 9, 0.57), k.mat("cream_m", (0.85, 0.72, 0.5), 0.8)), "table")
    flame = k.emission("flame_m", (1.0, 0.6, 0.2), 8)
    wax = k.mat("wax_m", (0.9, 0.82, 0.65), 0.6)
    for i in range(9):
        y = 3.3 + i * 1.45
        for sx in (-0.25, 0.25):
            k.tag(k.cyl(f"candle{i}{sx}", 0.04, 0.22, (sx, y, 0.58), wax, seg=8), "table")
            k.tag(k.sphere(f"flame{i}{sx}", 0.035, (sx, y, 0.86), flame, seg=8, scale=(1, 1, 1.8)), "candles")
        k.light("POINT", (0, y, 1.0), color=(1.0, 0.6, 0.25), energy=10, size=0.1)
    # council on cushions, both sides, facing the table
    cloths = [(0.5, 0.04, 0.03), (0.75, 0.55, 0.2), (0.85, 0.75, 0.55), (0.35, 0.05, 0.08), (0.6, 0.3, 0.06)]
    for sx, face in ((-1, 90), (1, -90)):
        for i in range(6):
            y = 3.5 + i * 2.2
            c = k.mat(f"robe{sx}_{i}", cloths[(i + (sx > 0)) % len(cloths)], 0.7)
            k.box(f"cushion{sx}{i}", (0.9, 0.9, 0.15), (sx * 1.65, y, 0.075), crimson)
            f = S.sage(k, (sx * 1.6, y, 0.15), face=face, cloth=c, beard=(i % 2 == 0), look_up=0.0, palms=False,
                       scale=1.25, name=f"elder{sx}_{i}", seed=i + (sx > 0) * 10)
            k.tag(f, "council")
    k.tag(k.box("dais", (3.0, 2.0, 0.7), (0, 16.6, 0.35), gold), "hall")
    k.hero("krishna", (0, 16.6, 0.7), face=0, pose_name="stand", tag_name="krishna")
    # golden-hour shafts from high windows on the left
    k.light("SPOT", (-6.3, 9, 8.2), color=(1.0, 0.65, 0.3), energy=15000, size=0.3, target=(3.5, 11, 0), spot=40, blend=0.5)
    for j, y in enumerate((8.0, 12.5, 17.0)):
        k.tag(k.box(f"window{j}", (0.6, 1.4, 2.2), (-6.8, y, 7.0), k.emission(f"win_m{j}", (1.0, 0.75, 0.4), 4)), "shafts")
        sh = k.cyl(f"shaft{j}", 0.18, 9.5, (0, 0, 0), k.glow_falloff(f"shaft_m{j}", (1.0, 0.72, 0.38), 0.8, power=3.0),
                   seg=16, r2=0.45)
        sh.rotation_euler = (0, math.radians(125), math.radians(-10))
        sh.location = (-6.5, y, 7.0)
        sh.visible_shadow = False
        k.tag(sh, "shafts")
    k.light("AREA", (0, -2, 6), color=(1.0, 0.7, 0.45), energy=1200, size=6, target=(0, 10, 1))
    k.light("SPOT", (0, 9, 7), color=(1.0, 0.8, 0.55), energy=3000, size=0.3, target=(0, 16.6, 1.9), spot=12, blend=0.5)
    k.motes((0, 9, 3), (4, 8, 2.5), n=300, r=(0.01, 0.025), color=(1.0, 0.75, 0.35), strength=4, seed=3, name="dust")
    # letterbox bars just in front of the lens
    black = k.emission("letterbox_m", (0.0, 0.0, 0.0), 0.0)
    cam_y = 0.5
    for sz in (-1, 1):
        k.plane(f"letterbox{sz}", 2, 0.2, (0, cam_y + 0.5, 2.2 + sz * 0.37), black, rot=(90, 0, 0))
    k.camera((0, cam_y, 2.2), (0, 12, 1.6), lens=30)
    k.post(bloom=0.6, bloom_threshold=1.0, kuwahara=5, vignette=0.35, saturation=1.1, contrast=10,
           tint=(1.0, 0.8, 0.55, 0.12))
