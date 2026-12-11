"""CON-0317 Dyut Sabha moral corruption: tight eye-level close-up of crowned Karna, half his face in warm palace key,
his left cheek dropped into deep umber shadow, a crowded gold-lit assembly blurred behind him."""
import math
TITLE = "Karna split-lit close-up in the Dyut Sabha"
CHECKLIST = [
    dict(item="Tight close-up portrait of crowned Karna filling the frame", src="description", tags=["karna"], min=0.18, where="center"),
    dict(item="Crowded royal assembly behind him (courtiers, pillars)", src="description / assets", tags=["crowd"], min=0.04),
    dict(item="Sabha architecture: carved gold pillars in the background", src="description", tags=["sabha"], min=0.02),
    dict(item="Eye-level tense dialogue framing, long lens with shallow focus", src="camera", cam=dict(lens_min=70, pitch_min=-8, pitch_max=8, dof=True)),
    dict(item="Split/side lighting: warm key on one half, left cheek in deep shadow", src="lighting", visual=True),
    dict(item="Palette: burnished crown gold, saffron-ochre, umber-black shadow", src="lighting / palette", visual=True),
    dict(item="Bitter, tense chiaroscuro TV-drama mood", src="vfx / style", visual=True),
]
TARGET_CELL = (2, 4)
VISUAL = {4: "pass: hard warm key from his right lights one half of the face and crown, his left cheek falls into umber-black shadow",
          5: "partial: burnished gold crown, ochre/amber Sabha and black shadow read; background amber is brighter than the face so the key half does not pop, no white header matte (left out on purpose: frame is full-bleed)",
          6: "partial: chiaroscuro and tension read; courtiers behind are only soft blurred shapes, the crowd density of the reel is not there"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.02, 0.01), horizon=(0.08, 0.05, 0.02), strength=0.2)
    ka = k.hero("karna", (0, 0, 0), 8, "side_glare")
    A.slim(ka, 1)
    # Sabha behind: gold pillars, courtier rows (kit soldiers in warm gold), hanging lamps for bokeh
    gold = k.mat_noise("sabha_gold", (0.45, 0.28, 0.08), (0.75, 0.5, 0.18), scale=6, rough=0.35, metal=0.7)
    pil = [k.pillar((x, y, 0), h=7.0, r=0.4, m=gold) for x, y in ((-2.6, 4.0), (2.4, 4.5), (-1.0, 9.0), (3.8, 8.5), (-4.5, 8.0))]
    for p in pil:
        k.tag(p, "sabha")
    k.tag(k.plane("sabha_wall", 30, 10, (0, 12, 5), k.mat_noise("wall", (0.3, 0.2, 0.08), (0.5, 0.36, 0.14), scale=3, rough=0.6, metal=0.3), rot=(90, 0, 0)), "sabha")
    robe = k.mat("courtier", (0.55, 0.32, 0.1), 0.5, metal=0.3)
    k.soldier_line(-3.5, 3.5, 3.0, 7, "krk_kaurava_soldier", m=robe, seed=3, face=180 + 0, jitter=0.5)
    k.soldier_line(-4.5, 4.5, 5.5, 9, "krk_kaurava_soldier_b", m=robe, seed=4, face=180, jitter=0.6)
    k.motes((0, 6.5, 3.2), (5, 1.5, 1.2), 26, (0.04, 0.09), (1.0, 0.6, 0.2), 25.0, seed=1, name="lamps")
    k.light("POINT", (0, 5, 3.5), (1.0, 0.68, 0.32), 1300, 1.0)
    k.light("AREA", (0, 3.6, 5.0), (1.0, 0.7, 0.38), 900, 4.0, target=(0, 6, 1.5))
    k.light("POINT", (-3, 3.5, 2.5), (1.0, 0.65, 0.3), 500, 0.5)
    # hard split key from his right (-X), warm tungsten; nothing on his left cheek but a faint cold edge
    k.light("SPOT", (-2.3, 0.05, 1.85), (1.0, 0.74, 0.45), 650, 0.2, target=(0, 0, 1.68), spot=35, blend=0.25)
    cam = (0.1, -1.85, 1.7)
    k.camera(cam, (0.0, 0, 1.68), lens=85, dof_target=(0, -0.12, 1.68), fstop=2.0)
    k.post(bloom=0.5, bloom_threshold=0.8, vignette=0.45, contrast=12, saturation=1.1, tint=(1.0, 0.86, 0.62, 0.2))
