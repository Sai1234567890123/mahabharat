"""CON-0309 Monochrome grief ECU (Krishna mourning / Karna's death): unblinking extreme close-up filling the frame
from U-tilak to chin in desaturated monochrome grayscale, soft overhead studio key catching glistening tear streaks
and crisp white tilak against deep charcoal shadows."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Monochrome Grief ECU: Krishna Face & Tear Streaks"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Extreme close-up of Krishna's face filling the frame from tilak to chin", src="original_shot_description", tags=["krishna"], min=0.30, where="center"),
    dict(item="Crisp white U-tilak and glistening tear streaks on cheeks", src="original_shot_description / lighting_plan", tags=["tilak"], min=0.002),
    dict(item="Dark charcoal studio void behind the portrait", src="lighting_plan", tags=["backdrop"], min=0.10),
    dict(item="Static intimate ECU portrait lens", src="camera_plan", cam=dict(lens_min=70)),
    dict(item="Desaturated monochrome grayscale with soft overhead key catching silver tear streaks against charcoal shadows", src="lighting_plan", visual=True),
]
VISUAL = {
    4: "partial: monochrome grayscale with an overhead key and charcoal edges, but the frame is blown out silver-white on the crown and no tear streaks are visible (the crop shows crown and brows, not the cheeks)",
}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=24, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.02, 0.02, 0.02), horizon=(0.04, 0.04, 0.04), ground=(0.015, 0.015, 0.015), strength=0.6)
    h = k.hero("krishna", (0.0, 0.0, 0.0), 0, "stand", scale=1.0, tag_name="krishna")
    face = a4.head_point(h, 0.45)
    # dark charcoal studio backdrop
    k.tag(k.plane("grief_bg", 4.0, 3.0, (0.0, 1.2, face.z), k.mat("charcoal_bg", (0.02, 0.02, 0.02), rough=0.9), rot=(90, 0, 0)), "backdrop")
    # crisp white U-tilak & glistening silver tear streaks below the eyes
    white_m = k.emission("white_tilak", (0.96, 0.96, 0.96), 2.5)
    tear_m = k.mat("glistening_tear", (0.95, 0.95, 0.95), rough=0.05, spec=1.0, emit=(0.8, 0.8, 0.8), emit_strength=1.5)
    marks = [
        k.box("u_tilak_l", (0.005, 0.01, 0.042), (-0.012, -0.105, face.z + 0.068), white_m),
        k.box("u_tilak_r", (0.005, 0.01, 0.042), (0.012, -0.105, face.z + 0.068), white_m),
        k.box("u_tilak_b", (0.028, 0.01, 0.006), (0.0, -0.105, face.z + 0.048), white_m),
        k.ribbon("tear_l", [(-0.032, -0.106, face.z + 0.004), (-0.034, -0.108, face.z - 0.048)], [0.004, 0.002], tear_m, up=(0, 1, 0)),
        k.ribbon("tear_r", [(0.032, -0.106, face.z + 0.004), (0.034, -0.108, face.z - 0.048)], [0.004, 0.002], tear_m, up=(0, 1, 0)),
    ]
    for o in marks:
        k.tag(o, "tilak")
    # soft overhead + front key light catching eyelashes and tear streaks
    k.light("AREA", (0.0, -0.65, face.z + 0.45), color=(1.0, 1.0, 1.0), energy=65, size=0.65, target=face)
    k.light("AREA", (-0.6, -0.75, face.z + 0.05), color=(0.85, 0.85, 0.85), energy=35, size=0.8, target=face)
    k.camera((0.0, -0.82, face.z + 0.01), (0.0, 0.0, face.z + 0.01), lens=85, dof_target=face, fstop=2.8)
    k.post(saturation=0.0, contrast=12, vignette=0.42, bloom=0.35, bloom_threshold=1.1, grain=0.03)
