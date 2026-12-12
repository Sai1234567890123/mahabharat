"""REF-0312 Subterranean Naga-loka / Patala cavern (9:16 vertical adaptation of REF-0312): vast wet dark rock cavern
with overhanging arches encrusted with dense electric cyan-teal and emerald glow-worm clusters, silky blue cascading
subterranean river/waterfall below, and a tiny warm orange practical lantern on a central stone bridge."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Naga-Loka Glow-Worm Cavern: Cyan Arches & Silky Blue River"
TARGET_CELL = (7, 4)
CHECKLIST = [
    dict(item="Wet dark rock cavern walls, stalactite overhangs, and central stone bridge", src="end_beats / blender_tasks", tags=["cavern"], min=0.25),
    dict(item="Dense electric cyan-teal and emerald bioluminescent glow-worm clusters on ceiling arches", src="middle_beats / palette", tags=["glowworms"], min=0.02, where="upper_half"),
    dict(item="Silky blue long-exposure subterranean river and cascading falls below", src="end_beats / lighting", tags=["river"], min=0.14, where="bottom"),
    dict(item="Tiny warm amber practical lantern on the stone bridge", src="end_beats / mahabharata_application", tags=["lantern"], min=0.002),
    dict(item="Wide low-angle subterranean cavern sweep", src="camera_angle", cam=dict(z_max=2.5, lens_max=28)),
    dict(item="Abyssal black wet rock lit solely by electric cyan-teal pinpoints, silky blue river bounce, and tiny amber lantern", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(312)
    k.render_setup(samples=20, style="photoreal", exposure=0.1)
    k.world_sky(zenith=(0.004, 0.01, 0.02), horizon=(0.01, 0.025, 0.045), ground=(0.003, 0.006, 0.01), strength=0.7)
    # wet dark subterranean rock cavern arches, stalactites & central rock bridge
    wet_rock = k.mat_noise("wet_cavern_rock", (0.012, 0.016, 0.022), (0.04, 0.05, 0.065), scale=0.45, rough=0.18, bump=0.8)
    cav = [
        k.sphere("cav_vault", 22.0, (0, 14.0, 9.0), wet_rock, seg=28, scale=(1.1, 1.3, 1.0)),
        k.arch((-7.5, 11.0, 2.5), (7.5, 11.0, 2.5), 4.5, 1.8, wet_rock, name="nat_bridge", seg=16),
        k.box("bridge_walk", (14.0, 2.2, 0.8), (0, 11.0, 4.2), wet_rock),
    ]
    k.displace(cav[0], strength=2.0, size=2.5, seed=312)
    # wet river boulders & hanging stalactites
    for i in range(14):
        cav.append(k.sphere(f"rboulder{i}", rnd.uniform(0.9, 2.2),
                            (rnd.uniform(-7.5, 7.5), rnd.uniform(2.0, 14.0), rnd.uniform(-0.2, 0.8)),
                            wet_rock, seg=12, scale=(1.4, 1.1, 0.55)))
        cav.append(k.cyl(f"stal{i}", rnd.uniform(0.25, 0.6), rnd.uniform(1.8, 4.5),
                         (rnd.uniform(-7.0, 7.0), rnd.uniform(5.0, 16.0), 12.5), wet_rock, seg=8, r2=0.04, rot=(180, 0, 0)))
    for o in cav:
        k.tag(o, "cavern")
    # silky blue subterranean river & cascading waterfall
    riv_m = k.mat_noise("silky_blue_river", (0.04, 0.26, 0.46), (0.18, 0.58, 0.82), scale=1.2, rough=0.08, bump=0.35)
    wf_m = k.mat("silky_fall", (0.35, 0.78, 0.96), rough=0.15, emit=(0.2, 0.65, 0.92), emit_strength=1.2)
    riv = [
        k.plane("cave_river", 40, 40, (0, 12, 0.0), riv_m),
        k.ribbon("cave_fall_l", [(-3.2, 14.5, 6.5), (-3.0, 13.8, 3.2), (-2.8, 13.5, 0.0)], [1.4, 1.8, 2.4], wf_m, up=(0, 1, 0)),
        k.ribbon("cave_fall_r", [(3.5, 15.0, 6.2), (3.2, 14.2, 3.0), (3.0, 13.8, 0.0)], [1.2, 1.6, 2.2], wf_m, up=(0, 1, 0)),
    ]
    for o in riv:
        k.tag(o, "river")
    # dense electric cyan-teal & emerald bioluminescent glow-worm clusters on ceiling & arches
    pts_c = a4.dome_points((0, 12.0, 8.5), (9.5, 11.0, 8.5), 320, zmin=0.15, ymin=-0.8, inset=0.82, seed=312)
    pts_e = a4.dome_points((0, 12.0, 8.5), (9.0, 10.5, 8.0), 140, zmin=0.25, ymin=-0.8, inset=0.84, seed=213)
    gw = [
        a4.point_glows(k, pts_c, r=(0.04, 0.09), color=(0.05, 0.9, 1.0), strength=18.0, seed=1, name="gw_cyan"),
        a4.point_glows(k, pts_e, r=(0.03, 0.08), color=(0.1, 1.0, 0.58), strength=16.0, seed=2, name="gw_emerald"),
    ]
    for o in gw:
        k.tag(o, "glowworms")
    # tiny warm amber practical lantern + tiny traveler silhouette on the central bridge
    lan_m = k.emission("bridge_lantern", (1.0, 0.56, 0.12), 22.0)
    lan = [
        k.sphere("tiny_lantern", 0.16, (0.25, 9.8, 4.95), lan_m, seg=12),
        k.kit("krk_pandava_archer", (-0.15, 9.8, 4.6), face=0, scale=0.65, m=k.silhouette_mat("bridge_sil", (0.01, 0.01, 0.01))),
    ]
    for o in lan:
        k.tag(o, "lantern")
    k.light("POINT", (0.25, 9.8, 5.15), color=(1.0, 0.56, 0.14), energy=350, size=0.25)
    k.light("AREA", (0.0, 10.0, 11.0), color=(0.08, 0.72, 1.0), energy=1400, size=8.0, target=(0, 8.0, 1.0))
    k.camera((0.0, -3.5, 1.85), (0.0, 11.5, 5.5), lens=22)
    k.post(mist=(8, 42, (0.03, 0.12, 0.18), 0.45), bloom=0.75, bloom_threshold=0.9, vignette=0.35, contrast=10, saturation=1.18)
