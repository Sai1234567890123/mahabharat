"""CON-0124 Title-card / Surya-halo iconography motif for Karna's character intro. Artisanal nail-and-thread string-art
+ ink illustration hybrid on pale warm birch wood board: frontal Karna silhouette framed inside a giant radiating
golden-thread Surya sun halo with brass nail pins and crimson/vermilion thread sash accents."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna Surya-Halo String-Art Character Title Card"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Frontal Karna ink-illustration silhouette with crimson/vermilion thread sash", src="original_shot_description / palette", tags=["karna"], min=0.05, where="center"),
    dict(item="Giant radiating golden-thread Surya sun halo and brass nails behind Karna", src="original_shot_description / style", tags=["sun_halo"], min=0.05),
    dict(item="Warm pale birch wood-grain board backdrop", src="lighting_plan / style", tags=["wood_board"], min=0.25),
    dict(item="Eye-level straight-on frontal gallery framing", src="camera_plan / style", cam=dict(lens_min=36, z_min=1.0, z_max=1.7, pitch_min=-5, pitch_max=5)),
    dict(item="Soft natural studio daylight on birch wood grain with metallic brass-gold thread sheen", src="lighting_plan / palette", visual=True),
    dict(item="Artisanal tactile craft aesthetic: charcoal ink, crimson/vermilion thread, gold halo on cream birch", src="art_style / atmosphere", visual=True),
]
VISUAL = {
    4: "pending: ready for L4 render",
    5: "pending: ready for L4 render",
}


def build(k):
    k.render_setup(samples=20, style="painterly", exposure=0.1)
    k.world_sky(zenith=(0.78, 0.72, 0.62), horizon=(0.88, 0.82, 0.72), ground=(0.55, 0.45, 0.34), strength=1.0)
    k.sun(azimuth=35, elevation=55, color=(1.0, 0.94, 0.84), strength=2.6, angle=12.0)

    k.ground(size=100, c1=(0.45, 0.36, 0.26), c2=(0.55, 0.44, 0.32), scale=0.6, rough=0.8, bump=0.15)

    # Warm pale birch wood board panel directly behind Karna
    birch_m = k.mat_noise("birch_wood", (0.74, 0.6, 0.43), (0.88, 0.76, 0.58), scale=1.8, rough=0.68, bump=0.22)
    board = k.box("wood_board", (7.5, 0.15, 4.4), (0.0, 0.65, 1.45), birch_m)
    k.tag(board, "wood_board")

    # Frontal Karna in charcoal ink aesthetic + crimson & vermilion thread sash
    ink_m = k.mat("charcoal_ink", (0.05, 0.045, 0.04), rough=0.72, spec=0.2)
    k.hero("karna", (0.0, 0.0, 0.0), face=0, pose_name="calm_stance", scale=1.0, silhouette=ink_m, tag_name="karna")
    crim = k.mat("crimson_thread", (0.78, 0.08, 0.08), rough=0.55)
    verm = k.mat("vermilion_thread", (0.94, 0.28, 0.06), rough=0.55)
    s1 = k.ribbon("thread_sash1", [(-0.22, -0.14, 1.42), (0.02, -0.18, 1.15), (0.24, -0.14, 0.78)], [0.11, 0.14, 0.09], crim, up=(0, 1, 0))
    s2 = k.ribbon("thread_sash2", [(0.22, -0.13, 1.4), (0.0, -0.17, 1.12), (-0.25, -0.13, 0.72)], [0.08, 0.1, 0.06], verm, up=(0, 1, 0))
    for o in (s1, s2):
        k.tag(o, "karna")

    # Giant radiating golden-thread Surya sun halo + string-art chords + brass nails
    gold_th = k.mat("gold_thread", (0.95, 0.72, 0.18), rough=0.25, metal=0.92, emit=(1.0, 0.75, 0.2), emit_strength=1.4)
    nail_m = k.mat("brass_nail", (0.85, 0.65, 0.22), rough=0.2, metal=0.95)
    SH = [
        k.torus("halo_outer", 1.38, 0.022, (0.0, 0.48, 1.42), gold_th, rot=(90, 0, 0), seg=72, minor=6),
        k.torus("halo_mid", 1.08, 0.016, (0.0, 0.48, 1.42), gold_th, rot=(90, 0, 0), seg=72, minor=6),
        k.torus("halo_in", 0.76, 0.014, (0.0, 0.48, 1.42), gold_th, rot=(90, 0, 0), seg=64, minor=6),
    ]
    n_pins = 36
    for i in range(n_pins):
        a = 2 * math.pi * i / n_pins
        p_out = (math.cos(a) * 1.38, 0.49, 1.42 + math.sin(a) * 1.38)
        p_in = (math.cos(a) * 0.48, 0.49, 1.42 + math.sin(a) * 0.48)
        SH.append(k.sphere(f"nail_{i}", 0.018, p_out, nail_m, seg=8))
        SH.append(k.ribbon(f"ray_{i}", [p_in, p_out], [0.012, 0.01], gold_th, up=(0, 1, 0)))
        a2 = 2 * math.pi * ((i + 7) % n_pins) / n_pins
        p_ch = (math.cos(a2) * 1.38, 0.50, 1.42 + math.sin(a2) * 1.38)
        SH.append(k.ribbon(f"chord_{i}", [p_out, p_ch], [0.008, 0.008], gold_th, up=(0, 1, 0)))
    shj = k.join(SH, "sun_halo")
    k.tag(shj, "sun_halo")

    k.light("AREA", (-1.8, -3.5, 2.4), color=(1.0, 0.95, 0.88), energy=220, size=3.0, target=(0, 0.3, 1.3))
    k.light("AREA", (2.2, -3.0, 1.5), color=(1.0, 0.88, 0.72), energy=120, size=2.5, target=(0, 0.3, 1.3))

    k.camera((0.0, -3.9, 1.32), (0.0, 0.4, 1.36), lens=42)
    k.post(bloom=0.4, kuwahara=3, contrast=8, saturation=1.08, vignette=0.15)
