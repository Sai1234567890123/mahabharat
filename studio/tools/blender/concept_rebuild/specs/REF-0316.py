"""REF-0316 Sacred Himalayan river gorge (Ganga / Narmada crossing, 9:16 vertical adaptation of REF-0316): water-level
eye-line looking up at a towering wet mossy vertical limestone cliff with a thin silver waterfall ribbon plunging
straight down into calm dark slate-emerald mirror water reflections below."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Sacred River Gorge: Sheer Mossy Cliff & Plunging Waterfall"
TARGET_CELL = (8, 4)
CHECKLIST = [
    dict(item="Towering vertical wet mossy limestone cliff face filling the upper right", src="end_beats / blender_tasks", tags=["cliff"], min=0.28, where="upper_half"),
    dict(item="Thin silver waterfall plunging down the cliff face into the river", src="end_beats / vfx_elements", tags=["waterfall"], min=0.01),
    dict(item="Calm dark slate-emerald river water reflecting the cliff face", src="end_beats / palette", tags=["water"], min=0.22, where="bottom"),
    dict(item="Misty distant mountain gorge peaks receding on the left", src="start_beats / middle_beats", tags=["mountains"], min=0.08),
    dict(item="Water-level wide gorge lens looking slightly upward", src="camera_angle", cam=dict(z_max=2.0, pitch_min=5)),
    dict(item="Soft diffused overcast daylight over deep emerald-slate water reflections, lush cliff moss, and weathered limestone", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    rnd = random.Random(316)
    k.render_setup(samples=22, style="photoreal", exposure=0.1)
    k.world_sky(zenith=(0.45, 0.52, 0.58), horizon=(0.78, 0.82, 0.84), ground=(0.06, 0.14, 0.12), strength=1.35)
    k.sun(azimuth=45, elevation=55, color=(0.94, 0.97, 0.98), strength=2.6, angle=35)
    # calm dark slate-emerald mirror river water
    water_m = k.mat_noise("gorge_emerald", (0.02, 0.08, 0.065), (0.05, 0.16, 0.13), scale=1.5, rough=0.04, bump=0.12)
    k.tag(k.plane("gorge_river", 320, 320, (0, 60, 0.0), water_m), "water")
    # towering wet mossy vertical limestone cliff face on the right/center
    limestone_m = k.mat_noise("wet_limestone", (0.14, 0.13, 0.11), (0.34, 0.31, 0.26), scale=0.3, rough=0.45, bump=0.85)
    moss_m = k.mat_noise("cliff_moss", (0.04, 0.14, 0.04), (0.12, 0.26, 0.08), scale=0.6, rough=0.8, bump=0.6)
    cl = [
        k.box("main_cliff_wall", (16.0, 22.0, 34.0), (5.5, 28.0, 16.5), limestone_m, rot=(0, 0, -14)),
        k.cyl("cliff_buttress", 6.5, 32.0, (2.2, 22.0, 0.0), limestone_m, seg=14, r2=4.0),
    ]
    for o in cl:
        k.displace(o, strength=1.4, size=2.2, seed=316)
    # lush moss & cliff-clinging foliage patches
    for i in range(18):
        cl.append(k.sphere(f"cmoss{i}", rnd.uniform(1.6, 3.2),
                           (rnd.uniform(-1.5, 7.5), rnd.uniform(14.0, 26.0), rnd.uniform(2.0, 28.0)),
                           moss_m, seg=10, scale=(1.2, 0.6, 1.4)))
    for o in cl:
        k.tag(o, "cliff")
    # thin silver waterfall plunging down the cliff into mist spray
    wf_m = k.mat("silver_waterfall", (0.88, 0.94, 0.96), rough=0.2, emit=(0.8, 0.9, 0.95), emit_strength=0.65)
    spray_m = k.glow_falloff("base_spray", (0.85, 0.92, 0.94), 0.9, 1.6)
    wf = [
        k.ribbon("gorge_fall", [(1.5, 16.8, 24.5), (1.1, 16.2, 12.0), (0.8, 15.8, 0.0)], [0.35, 0.55, 0.95], wf_m, up=(0, 1, 0)),
        k.disc("fall_mist", 2.8, (0.8, 15.6, 0.6), spray_m, rot=(90, 0, 0), seg=24),
    ]
    wf[1].visible_shadow = False
    for o in wf:
        k.tag(o, "waterfall")
    # distant misty gorge mountains on the left
    mtn_m = k.mat_noise("gorge_dist", (0.08, 0.14, 0.1), (0.2, 0.28, 0.22), scale=0.1, rough=0.85)
    mt = k.mountains((-18, 72, 0), width=55, height=34, depth=24, m=mtn_m, seed=316, peaks=6)
    k.tag(mt, "mountains")
    k.camera((-3.2, -4.5, 1.45), (0.5, 22.0, 9.5), lens=26)
    k.post(mist=(20, 110, (0.72, 0.78, 0.8), 0.45), bloom=0.25, bloom_threshold=1.3, vignette=0.22, contrast=8, saturation=1.08)
