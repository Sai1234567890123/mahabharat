"""REF-0315 Badarikashrama / Gandhamadana Himalayan hermitage approach (9:16 vertical adaptation of REF-0315): high
aerial three-quarter approach toward a sheer jagged craggy ridge peak crowned by a tiny whitewashed summit shrine
and rock-cut steps catching warm horizontal golden-hour sunbeams above layered slate-blue valley mist."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Himalayan Hermitage Peak: White Summit Shrine Over Blue Valley Mist"
TARGET_CELL = (8, 5)
CHECKLIST = [
    dict(item="Sheer jagged charcoal mountain cliff ridge rising from the valley", src="start_beats / blender_tasks", tags=["cliff"], min=0.22),
    dict(item="Tiny whitewashed hilltop hermitage shrine and stone steps at the summit", src="end_beats / blender_tasks", tags=["shrine"], min=0.015, where="upper_half"),
    dict(item="Layered slate-blue valley mist and distant mountain ranges below", src="start_beats / palette", tags=["mist_valley"], min=0.20, where="bottom"),
    dict(item="Horizontal golden-hour crepuscular sunbeams across the peak", src="lighting / vfx_elements", tags=["rays"], min=0.02),
    dict(item="High-altitude elevated aerial three-quarter camera", src="camera_angle", cam=dict(z_min=10.0, pitch_max=-8)),
    dict(item="Warm amber-gold horizon sunbeams rim-lighting dark cliff rock and white shrine over cool slate-blue valley mist", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    rnd = random.Random(315)
    k.render_setup(samples=20, style="painterly", exposure=0.1)
    k.world_sky(zenith=(0.16, 0.24, 0.36), horizon=(0.86, 0.64, 0.34), ground=(0.12, 0.18, 0.28), strength=1.35,
                sun_dir=(0.7, 0.65, 0.2), sun_color=(1.0, 0.78, 0.38), sun_glow=1.8, glow_size=0.45)
    k.sun(azimuth=110, elevation=12, color=(1.0, 0.76, 0.34), strength=4.5, angle=4)
    # layered slate-blue valley mist & distant mountain ranges below
    valley_m = k.mat_noise("blue_valley", (0.08, 0.14, 0.22), (0.2, 0.28, 0.38), scale=0.06, rough=0.9)
    mist_m = k.glow_falloff("valley_mist_layer", (0.38, 0.5, 0.65), 1.1, 1.5)
    mv = [
        k.plane("valley_base", 360, 360, (0, 60, -14.0), valley_m),
        k.mountains((0, 95, -14.0), width=220, height=32, depth=35, m=valley_m, seed=315, peaks=8),
    ]
    for i, z in enumerate((-4.0, 0.5, 4.5)):
        d = k.disc(f"v_mist{i}", 35.0, (0, 26 + i * 8, z), mist_m, rot=(90, 0, 0), seg=24)
        d.visible_shadow = False
        mv.append(d)
    for o in mv:
        k.tag(o, "mist_valley")
    # sheer jagged charcoal cliff ridge peak
    cliff_m = k.mat_noise("himalayan_rock", (0.04, 0.045, 0.055), (0.16, 0.15, 0.14), scale=0.18, rough=0.88, bump=0.85)
    cl = [
        k.cyl("peak_massif", 14.0, 26.0, (0.0, 26.0, -14.0), cliff_m, seg=12, r2=4.2),
        k.mountains((0, 29, -12.0), width=28, height=23, depth=8, m=cliff_m, seed=513, peaks=5),
    ]
    k.displace(cl[0], strength=1.8, size=2.4, seed=9)
    for o in cl:
        k.tag(o, "cliff")
    # tiny whitewashed summit shrine & rock-cut stone steps clinging to peak (z=11.5..15)
    white_m = k.mat("shrine_whitewash", (0.94, 0.92, 0.88), rough=0.65)
    gold_m = k.mat("shrine_kalasha", (0.95, 0.72, 0.22), rough=0.25, metal=0.9)
    shr = [
        k.box("shrine_wall", (2.4, 2.2, 1.6), (0.0, 25.8, 12.4), white_m),
        k.spire((0.0, 25.8, 13.0), h=2.6, r=1.1, m=white_m, tiers=5, name="hermit_shikhara"),
        k.cyl("kalasha_tip", 0.08, 0.45, (0.0, 25.8, 15.5), gold_m, seg=8, r2=0.01),
        k.box("cliff_steps", (1.1, 4.5, 0.4), (-0.8, 23.0, 10.6), white_m, rot=(-32, 0, 18)),
    ]
    for o in shr:
        k.tag(o, "shrine")
    # horizontal crepuscular golden-hour sunbeams & soaring bird silhouette
    rays = k.light_rays((24.0, 28.0, 15.0), (-16.0, 18.0, 7.0), n=9, length=38, spread=16, width=(1.2, 3.6),
                        color=(1.0, 0.78, 0.36), strength=1.6, seed=315)
    bird = k.ribbon("soaring_bird", [(-2.5, 12.0, 9.2), (-2.2, 12.0, 9.35), (-1.9, 12.0, 9.2)], [0.04, 0.09, 0.04],
                    k.silhouette_mat("bird_sil", (0.02, 0.02, 0.02)), up=(0, 1, 0))
    for o in rays + [bird]:
        k.tag(o, "rays")
    k.camera((-10.5, -6.5, 16.5), (0.0, 25.5, 8.5), lens=34)
    k.post(kuwahara=4, mist=(18, 110, (0.28, 0.36, 0.48), 0.48), bloom=0.55, bloom_threshold=1.1,
           vignette=0.28, contrast=10, saturation=1.1)
