"""CON-0188 Low-angle medium hero portrait: crowned warrior-king before towering Hastinapura palace arches and gilded shrine."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Crowned Warrior-King Before Palace Arches"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crowned warrior-king in dark-gold royal armor in medium portrait", src="description / camera", tags=["king"], min=0.08, where="center"),
    dict(item="Towering carved Hastinapura palace columns and arches behind", src="description / assets", tags=["palace"], min=0.22),
    dict(item="Gilded shrine/throne monument behind the king", src="description / lighting", tags=["throne"], min=0.02),
    dict(item="Golden-hour volumetric shafts and floating palace dust", src="lighting / vfx", tags=["beams"], min=0.005),
    dict(item="Low-angle 3/4 medium portrait framing", src="camera", cam=dict(lens_min=32, pitch_min=3)),
    dict(item="Warm golden shafts vs cool slate-blue chiaroscuro shadow recesses", src="lighting", visual=True),
    dict(item="Stylized Arcane-meets-Itihasa painterly 3D cinema aesthetic", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="painterly", exposure=-0.15)
    k.world_sky(zenith=(0.05, 0.08, 0.15), horizon=(0.35, 0.22, 0.11), ground=(0.03, 0.03, 0.04), strength=0.45)

    # Towering palace hall with arches + sandstone floor + smoky slate-blue recesses
    sand = k.mat_noise("palace_sand", (0.28, 0.18, 0.09), (0.45, 0.30, 0.16), scale=2.2, rough=0.72, bump=0.25)
    slate = k.mat_noise("palace_slate", (0.06, 0.08, 0.12), (0.11, 0.14, 0.20), scale=1.5, rough=0.85, bump=0.2)
    hall = k.hall(length=36, width=14, h=9, spacing=5, m=sand, wall_m=slate, arches=True, back_wall=True, roof=True, name="palace")
    for o in hall:
        k.tag(o, "palace")
    floor = k.plane("palace_floor", 40, 50, (0, 14, 0), k.mat_noise("marble", (0.12, 0.10, 0.09), (0.22, 0.18, 0.15), scale=3.0, rough=0.35))
    k.tag(floor, "palace")

    # Gilded shrine / royal throne monument in the background center-left
    gold = k.mat("royal_gold", (0.78, 0.54, 0.16), rough=0.25, metal=0.92)
    plinth = k.box("throne_plinth", (5.5, 4.0, 1.2), (-0.8, 11.5, 0.6), sand)
    shrine = k.spire((-0.8, 12.0, 1.2), h=7.5, r=1.5, m=gold, tiers=6, name="gilded_shrine")
    seat = k.box("throne_seat", (1.6, 1.2, 2.2), (-0.8, 10.6, 1.7), gold)
    for o in (plinth, shrine, seat):
        k.tag(o, "throne")

    # Crowned warrior-king portrait foreground
    king = k.hero("karna", (-0.15, 0.5, 0.0), face=-18, pose_name="stand", tag_name="king")
    king.turn("head", "Z", 10)
    king.turn("head", "X", -4)
    king.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Piercing golden-hour shafts & palace dust motes
    for r in k.light_rays((-6.5, 8.0, 9.0), (2.5, 3.0, 0.0), n=9, length=15, spread=9, width=(0.35, 1.1),
                          color=(1.0, 0.72, 0.30), strength=1.2, seed=8, name="palace_beams"):
        k.tag(r, "beams")
    k.tag(k.motes((0.0, 2.5, 2.0), (3.5, 3.5, 1.5), n=160, r=(0.006, 0.015), color=(1.0, 0.78, 0.38), strength=7.0, seed=5), "beams")

    # Chiaroscuro golden rim vs cool slate-blue fill
    k.sun(azimuth=135, elevation=24, color=(1.0, 0.68, 0.28), strength=3.8, angle=4)
    k.light("SPOT", (-3.5, 4.5, 3.8), color=(1.0, 0.70, 0.26), energy=1600, size=0.6, target=(-0.15, 0.5, 1.55), spot=38)
    k.light("AREA", (3.2, -2.0, 2.2), color=(0.38, 0.55, 0.85), energy=260, size=3.0, target=(-0.15, 0.5, 1.5))

    k.camera((0.85, -2.35, 1.22), (-0.1, 0.8, 1.52), lens=42)
    k.post(mist=(6, 32, (0.26, 0.20, 0.16), 0.42), bloom=0.5, bloom_threshold=0.85, kuwahara=4, contrast=10, vignette=0.35)
