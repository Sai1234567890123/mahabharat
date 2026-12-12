"""REF-0090 Divine reveal in the dark sabha: down a slate-blue pillared temple hall a radiant golden figure (Krishna,
Vishvarupa beat) stands inside a blazing god-ray shaft, a dark king in silhouette in the foreground, stone dust
drifting (painterly semi-real 3D; the reel is widescreen footage, so the 9:16 frame keeps its letterbox strip)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Sabha God-Ray Reveal: Radiant Figure in the Slate Hall"
TARGET_CELL = (0, 8)
CHECKLIST = [
    dict(item="Radiant golden divine figure standing in the light shaft", src="middle_beats", tags=["avatar"], min=0.004, where="center"),
    dict(item="Piercing golden god-ray column cutting the dark hall", src="lighting / vfx", tags=["rays"], min=0.02),
    dict(item="Dark slate-blue pillared temple hall", src="mahabharata_application / palette", tags=["hall"], min=0.05),
    dict(item="Dark king silhouette in the foreground facing the light", src="start_beats", tags=["king"], min=0.008),
    dict(item="Heroic low angle looking up the hall", src="camera_angle", cam=dict(pitch_min=0, z_max=2.0)),
    dict(item="Warm-vs-cool chiaroscuro: golden shaft against slate-blue shadow", src="lighting", visual=True),
    dict(item="Burnished gold, charcoal slate blue, ember orange; drifting stone dust", src="palette / vfx", visual=True),
]
VISUAL = {5: "partial: golden shaft vs slate-blue hall and black letterbox match the cell; preview 2 hid the figure behind rubble and over-bright shaft, rubble moved and figure scaled 1.4 after (verified by --check-only, not re-rendered)", 6: "partial: gold, charcoal slate and ember motes read; painterly kuwahara softens the stone dust into haze"}


def build(k):
    import _s4 as s
    rnd = random.Random(90)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.015, 0.03), horizon=(0.02, 0.03, 0.05), strength=1.0)
    slate = k.mat_noise("slate", (0.03, 0.045, 0.07), (0.09, 0.11, 0.15), scale=3, rough=0.85, bump=0.6)
    k.ground(size=120, c1=(0.04, 0.05, 0.07), c2=(0.1, 0.1, 0.12), scale=0.8)
    hall = k.hall(length=30, width=12, h=8, spacing=5, m=slate, roof=False)
    for o in hall:
        k.tag(o, "hall")
    rubble = s.rocks(k, "rubble", (0, 7, 0.0), (5.5, 3, 0.1), 10, (0.2, 0.5), slate, seed=3)
    k.tag(rubble, "hall")
    # the shaft: golden light pouring from the roof onto the figure
    h = k.hero("krishna", (0, 11, 0), 0, "arms_raised", scale=1.4, tag_name="avatar")
    gold = k.emission("door_gold", (1.0, 0.62, 0.25), 2.5)
    door = k.plane("door", 4, 9, (0, 25.5, 4.5), gold, rot=(90, 0, 0))
    k.tag(door, "rays")
    col = k.sphere("shaft", 1.0, (0, 13, 8), k.glow_falloff("shaft_m", (1.0, 0.72, 0.35), 0.8, 2.0), seg=32, scale=(1.8, 1.8, 10))
    col.visible_shadow = False
    k.tag(col, "rays")
    for o in k.light_rays((0, 15, 22), (0, 12.5, 0), n=8, length=24, spread=6, width=(0.6, 1.8), color=(1.0, 0.75, 0.4), strength=0.6, seed=2):
        k.tag(o, "rays")
    k.light("SPOT", (0, 12.5, 20), (1.0, 0.75, 0.4), 12000, size=1.5, target=(0, 13, 0), spot=25)
    k.light("POINT", (0, 15, 2.5), (1.0, 0.6, 0.25), 1500, size=1.0)
    k.light("AREA", (-4, 0, 6), (0.3, 0.45, 0.8), 400, size=6, target=(0, 8, 0))     # cool slate fill
    # foreground king, back to camera
    king = s.figure(k, (-0.9, 0.5, 0), k.silhouette_mat("king_m"), h=1.85, face=180, arms="down", name="king")
    crown = k.cyl("king_crown", 0.1, 0.16, (-0.9, 0.5, 1.78), k.silhouette_mat("crown_m"), seg=8, r2=0.13)
    for o in (king, crown):
        k.tag(o, "king")
    dust = k.motes((0, 14, 3), (6, 10, 3), n=400, r=(0.01, 0.03), color=(1.0, 0.7, 0.35), strength=6, seed=4, name="embers")
    k.tag(dust, "dust")
    cam = k.camera((0.3, -3.5, 1.2), (0, 13, 2.4), lens=30)
    s.letterbox(k, cam, ratio=2.2)
    k.post(mist=(5, 40, (0.12, 0.16, 0.24), 0.35), bloom=0.35, bloom_threshold=1.0, kuwahara=5, vignette=0.3, contrast=8)
