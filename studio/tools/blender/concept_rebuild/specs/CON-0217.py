"""CON-0217 Tight dynamic action layout (LO): lunging warrior hemmed in by jagged crisscrossing foreground/midground arrow spikes."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Crisscrossing Arrow Volley Action Layout"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lunging crowned warrior framed cleanly at center", src="description / story_purpose", tags=["warrior"], min=0.05, where="center"),
    dict(item="Dense crisscrossing diagonal foreground and midground arrow spikes", src="description / camera_plan", tags=["arrows"], min=0.04),
    dict(item="Coral-pink and tangerine cel-FX impact timing arcs", src="lighting_plan / style", tags=["fx"], min=0.01),
    dict(item="Clean grey production layout grid floor and backdrop", src="lighting_plan / style", tags=["grid"], min=0.35),
    dict(item="Steep foreshortened low-angle action layout framing", src="camera_plan", cam=dict(lens_max=30, z_max=1.2)),
    dict(item="Production color-coded lighting (pastel cyan spikes vs coral-pink & orange FX)", src="lighting_plan", visual=True),
    dict(item="Crisp 2D anime layout (LO) aesthetic with red/blue separation lines", src="style / palette", visual=True),
]
VISUAL = {5: "partial: grey layout stage with blue spikes and two FX arcs around an orange-costumed warrior; spikes read navy rather than pastel cyan and the arcs clip to pale pink-white instead of coral/tangerine", 6: "partial: cel-shaded with dark ink outlines on a clean grey grid; no red/blue separation lines are drawn and the warrior stands in a sword-draw pose rather than a lunge"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(217)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.64, 0.68, 0.72), horizon=(0.74, 0.76, 0.78), ground=(0.40, 0.42, 0.44), strength=0.85)

    # Clean grey production layout grid floor & backdrop
    grid_m = _agent3.checker_mat("lo_grid", (0.54, 0.56, 0.58), (0.62, 0.64, 0.66), scale=8.0, rough=0.9)
    k.tag(k.plane("lo_floor", 40, 40, (0, 8, 0), grid_m), "grid")
    k.tag(k.plane("lo_wall", 36, 18, (0, 12, 6), grid_m, rot=(90, 0, 0)), "grid")

    # Lunging warrior framed at center
    war = k.hero("karna", (0.0, 0.4, 0.0), face=-24, pose_name="sword_draw", tag_name="warrior")
    war.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Dense crisscrossing diagonal foreground & midground arrow/lance spikes
    cyan_m = k.mat("lo_cyan", (0.24, 0.68, 0.92), rough=0.45, emit=(0.18, 0.58, 0.85), emit_strength=0.6)
    blue_m = k.mat("lo_blue", (0.14, 0.36, 0.72), rough=0.45)
    arrow_vecs = [
        ((-1.8, -1.6, 0.35), (1.4, 3.8, 2.55)),
        ((1.8, -1.5, 0.45), (-1.5, 3.6, 2.65)),
        ((-2.0, -0.8, 2.15), (1.6, 3.4, 0.35)),
        ((2.1, -0.9, 2.25), (-1.7, 3.5, 0.45)),
        ((-1.3, 0.4, 0.2), (-0.4, 3.6, 2.75)),
        ((1.4, 0.4, 0.2), (0.5, 3.6, 2.8)),
        ((-2.4, 0.2, 1.4), (0.8, 4.2, 1.95)),
        ((2.4, 0.2, 1.3), (-0.9, 4.2, 1.9)),
        ((-1.1, -1.8, 1.65), (1.9, 2.8, 1.4)),
        ((1.1, -1.8, 1.7), (-1.9, 2.8, 1.45)),
        ((-0.9, 1.2, 0.1), (1.8, 3.8, 2.1)),
        ((0.9, 1.2, 0.1), (-1.8, 3.8, 2.0)),
        ((-2.6, 1.5, 2.6), (1.2, 4.5, 0.8)),
        ((2.6, 1.5, 2.6), (-1.2, 4.5, 0.8)),
    ]
    for i, (p0, p1) in enumerate(arrow_vecs):
        a = k.arrow(p0, p1, r=0.024 if i < 4 else 0.018, m=cyan_m if i % 2 == 0 else blue_m, head_m=cyan_m, name=f"lo_arr_{i}")
        k.tag(a, "arrows")

    # Coral-pink & tangerine cel-FX timing impact smears
    fx1 = k.smear((-0.3, 0.0, 1.45), 1.05, 115, 245, width=0.22, color=(1.0, 0.36, 0.48), strength=7.0,
                  plane_rot=(80, 12, -10), name="fx_coral")
    fx2 = k.smear((0.35, 0.2, 1.55), 0.95, -55, 75, width=0.18, color=(1.0, 0.56, 0.18), strength=7.5,
                  plane_rot=(82, -14, 12), name="fx_tang")
    for o in (fx1, fx2):
        o.visible_shadow = False
        k.tag(o, "fx")

    k.sun(azimuth=-30, elevation=48, color=(1.0, 0.98, 0.95), strength=3.0, angle=6.0)
    k.light("AREA", (0.0, -3.5, 3.0), color=(0.88, 0.94, 1.0), energy=360, size=4.0, target=(0.0, 0.4, 1.3))

    k.camera((0.3, -3.0, 0.85), (0.0, 0.4, 1.25), lens=28, roll=-8)
    k.post(bloom=0.35, bloom_threshold=0.9, posterize=14, ink=1.0, ink_color=(0.08, 0.10, 0.18), contrast=6, vignette=0.15)
