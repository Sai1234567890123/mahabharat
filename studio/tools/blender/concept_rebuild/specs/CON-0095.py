"""CON-0095 Karna heroic portrait, Kurukshetra climax (2.5D painterly). Low-angle medium-wide: Karna with his great bow
before his chariot, carved out by a blazing solar backlight and warm rim against charcoal smoke, embers and arrow streaks.
(The style row's B&W edit is the reel's look; the concept's own lighting plan asks for molten gold, which wins.)"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna Solar-Backlit Heroic Portrait"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna medium-wide heroic portrait with his bow", src="description / story", tags=["karna", "bow"], min=0.006),
    dict(item="Blazing solar disc backlight behind him", src="lighting_plan", tags=["sun"], min=0.02),
    dict(item="Charcoal battlefield smoke behind", src="lighting_plan / palette", tags=["smoke"], min=0.12),
    dict(item="His chariot behind him", src="required_assets", tags=["chariot"], min=0.02),
    dict(item="Crimson embers and arrow-streak overlays", src="required_assets / vfx", tags=["embers", "arrows"], min=0.002),
    dict(item="Low-angle heroic tilt", src="camera_plan", cam=dict(z_max=1.3, pitch_min=4)),
    dict(item="Molten gold / burnt orange backlight with warm rim carving the silhouette; charcoal ash", src="lighting_plan / palette",
         visual=True),
    dict(item="Charged, tragic-heroic climax (painterly 2.5D)", src="vfx_requirements", visual=True),
]
VISUAL = {6: "pass: molten gold/burnt orange sky, blazing sun disc off his right shoulder, warm rim on Karna and his bow against the charcoal chariot and ash; crimson embers rake the frame", 7: "partial: full-figure low heroic framing with the great bow and his chariot reads tragic-heroic, but Karna is still modest in frame and his face is in shadow; painterly kuwahara is light"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(4)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.06, 0.04), horizon=(0.9, 0.45, 0.12), ground=(0.05, 0.03, 0.02), strength=1.0)
    k.ground(size=300, c1=(0.08, 0.06, 0.05), c2=(0.16, 0.1, 0.06), scale=0.4, bump=0.3)
    cam = Vector((0.6, -5.0, 0.6))
    # blazing sun disc low behind his head
    sunp = Vector((-9.5, 26, 7.5))
    k.tag(k.halo(tuple(sunp), 4.0, color=(1.0, 0.7, 0.25), strength=25, face_to=tuple(cam), rings=2, rays=16), "sun")
    k.tag(k.sphere("sun_core", 2.0, tuple(sunp), k.emission("sun_core_m", (1.0, 0.92, 0.7), 40), seg=24), "sun")
    k.sun(azimuth=180, elevation=12, color=(1.0, 0.6, 0.25), strength=6.0, angle=3)
    # charcoal smoke banks lit orange from behind
    k.tag(A.solid_clouds((0, 36, 4), (26, 3, 4), n=20, r=(4, 8), c1=(0.09, 0.06, 0.05), c2=(0.3, 0.16, 0.08), seed=2, emit=0.3,
                         name="smoke"), "smoke")
    k.tag(A.solid_clouds((-6, 14, 2), (8, 3, 2), n=8, r=(2, 4), c1=(0.08, 0.05, 0.04), c2=(0.22, 0.12, 0.06), seed=5, emit=0.2,
                         name="smoke_near"), "smoke")
    # his chariot behind him, wrecks and soldiers as silhouettes far back
    ch = k.kit("krk_rank_chariot_red", (1.8, 4.5, 0), 200, 1.0)
    k.tag(ch, "chariot")
    sil = k.silhouette_mat()
    k.soldier_line(-14, 14, 20, 16, kind="krk_kaurava_soldier", m=sil, seed=3)
    # Karna, standing tall, great bow in his left hand
    h = k.hero("karna", (0, 0, 0), face=-12, pose_name="stand", scale=1.0)
    p, _ = A.hand_pos(h, "L")
    bm = k.mat("bow_wood", (0.35, 0.18, 0.06), rough=0.4, metal=0.3)
    b = k.bow((p.x + 0.3, p.y - 0.1, 1.2), h=2.4, m=bm, rot=(0, 0, -10), name="great_bow")   # grip at his left hand, lower tip on the ground, broadside to the lens
    k.tag(b, "bow")
    # warm rim lights carving the silhouette from behind
    k.light("SPOT", (2.5, 4.0, 3.0), color=(1.0, 0.6, 0.2), energy=2500, size=0.3, target=(0, 0, 1.3), spot=35)
    k.light("SPOT", (-2.5, 3.5, 2.6), color=(1.0, 0.45, 0.12), energy=1800, size=0.3, target=(0, 0, 1.3), spot=35)
    k.light("AREA", (0.5, -4, 1.0), color=(1.0, 0.55, 0.3), energy=120, size=2, target=(0, 0, 1.2))
    # embers and arrow streaks raking across the frame
    k.tag(A.embers((0, 1.5, 2.0), (5, 4, 2.5), n=220, color=(1.0, 0.25, 0.06), strength=30, seed=7, streak=0.25, dirn=(0.5, 0, 1),
                   name="embers"), "embers")
    am = k.mat("arrow_shaft", (0.1, 0.07, 0.05), rough=0.6)
    tr = k.glow_falloff("arrow_trail", (1.0, 0.6, 0.2), 8, 1.2)
    AR = []
    for i in range(7):
        y = rnd.uniform(3, 12); z = rnd.uniform(2.5, 6.5); x0 = rnd.uniform(-9, -4)
        p0 = Vector((x0, y, z)); p1 = p0 + Vector((rnd.uniform(3.5, 5.5), rnd.uniform(-1, 1), -rnd.uniform(0.6, 1.4)))
        AR.append(k.arrow(tuple(p0), tuple(p1), r=0.015, m=am))
        AR.append(k.ribbon(f"trail{i}", [p0 - (p1 - p0) * 0.9, p0], [0.0, 0.05], tr, up=(0, 1, 0)))
    ao = k.join(AR, "arrows"); ao.visible_shadow = False
    k.tag(ao, "arrows")
    k.camera(tuple(cam), (0.0, 2, 1.6), lens=32)
    k.post(mist=(12, 60, (0.6, 0.3, 0.12), 0.4), bloom=0.8, kuwahara=6, saturation=1.15, contrast=10, vignette=0.35)
