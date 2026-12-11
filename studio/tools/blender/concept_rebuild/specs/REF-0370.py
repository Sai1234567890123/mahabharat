"""REF-0370 Karna's quiet-triumph close-up (vertical reel, warm studio portrait): a locked-off eye-level head-and-
shoulders close-up of crowned Karna turned three-quarter toward camera-right, a warm golden-amber key from camera-left
sculpting his face and catching specular glints on the gold mukut and earrings, against a dark espresso-bronze
vignetted backdrop. (Original Karna portrait matching the reel's framing and light, not a copy of the series' actor.)"""
import math
TITLE = "Crowned Karna's poised three-quarter close-up in warm gold light"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crowned Karna head-and-shoulders filling the frame", src="shot_scale / mahabharata_application", tags=["karna"], min=0.2, where="center"),
    dict(item="Dark espresso / bronze studio backdrop", src="lighting / palette", tags=["backdrop"], min=0.2),
    dict(item="Eye-level close-up with a portrait lens", src="camera_angle / shot_scale", cam=dict(lens_min=60, pitch_min=-8, pitch_max=8)),
    dict(item="Warm golden-amber key from camera-left, gold speculars, dark vignette", src="lighting / vfx", visual=True),
    dict(item="Palette: burnished gold, warm bronze skin, deep crimson accents, dark espresso background", src="palette", visual=True),
    dict(item="Composed three-quarter turn toward camera-right, poised gaze", src="middle_beats", visual=True),
]
VISUAL = {3: "pass: warm golden-amber key sculpting his face, bright speculars on the gold mukut and kavach, deep dark vignette",
          4: "partial: burnished gold, warm bronze skin and dark espresso read; crimson accents are missing and the kavach sunburst glows hot white on his chest",
          5: "partial: composed, poised three-quarter head but he looks toward camera-left rather than camera-right, and the crown tip touches the top edge"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="photoreal", exposure=-0.3)
    k.world_sky(zenith=(0.01, 0.007, 0.005), horizon=(0.02, 0.012, 0.008), ground=(0.01, 0.007, 0.005), strength=1.0)
    ka = k.hero("karna", (0, 0, 0), -25, "stand")
    A.slim(ka, 2)
    hd = A.bone_world(ka, "head")
    head = (hd.x, hd.y, hd.z + 0.1)
    bd = k.plane("backdrop", 6, 6, (0, 2.5, 1.5), k.mat_noise("espresso", (0.03, 0.018, 0.01), (0.09, 0.05, 0.025), scale=2, rough=0.9),
                 rot=(90, 0, 0))
    k.tag(bd, "backdrop")
    # warm golden key from camera-left, soft bronze fill, a thin crimson-warm rim from behind right
    k.light("AREA", (head[0] - 1.4, head[1] - 1.2, head[2] + 0.5), (1.0, 0.72, 0.38), 120, 0.8, target=head)
    k.light("AREA", (head[0] + 1.2, head[1] - 1.0, head[2]), (0.8, 0.5, 0.3), 12, 1.0, target=head)
    k.light("SPOT", (head[0] + 0.8, head[1] + 1.2, head[2] + 0.6), (1.0, 0.45, 0.2), 80, 0.2, target=head, spot=30)
    k.light("POINT", (0, 2.2, head[2] - 0.2), (0.6, 0.3, 0.12), 15, 1.5)
    cam = (head[0] + 0.05, head[1] - 1.6, head[2] - 0.05)
    k.camera(cam, (head[0], head[1], head[2] - 0.12), lens=75)
    k.post(bloom=0.5, bloom_threshold=0.85, contrast=10, saturation=1.1, vignette=0.45, tint=(1.0, 0.85, 0.65, 0.1))
