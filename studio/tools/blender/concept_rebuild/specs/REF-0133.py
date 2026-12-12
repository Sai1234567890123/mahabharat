"""REF-0133 world-shader look-dev frame, as a Mahabharata shot: dawn on the eve of Kurukshetra. A wooded path runs
between dark tree silhouettes to a timber torana gate; beyond it the open field glows in golden-amber mist with a low
backlit sun, slate-blue clouds above. A lone sentry stands at the gate, dark and crisp against the bright mist."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Dawn at the Forest Gate of Kurukshetra"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark tree silhouettes framing both sides of the frame", src="art_style / camera_angle", tags=["trees"], min=0.15),
    dict(item="Gate opening onto the open field at the end of the path", src="camera_angle / art_style", tags=["gate"], min=0.01, where="center"),
    dict(item="Wooded path leading the eye to the gate", src="camera_angle", tags=["path"], min=0.03, where="bottom"),
    dict(item="Silhouetted sentry at the gate (foreground contrast stays crisp)", src="mahabharata_application", tags=["sentry"], min=0.002, where="center"),
    dict(item="Golden horizon mist / sun glow behind the gate", src="vfx_elements / atmosphere", tags=["mist"], min=0.03),
    dict(item="Static eye-level tripod frame down the path", src="camera_angle / camera_movement", cam=dict(z_max=2.0, z_min=1.2)),
    dict(item="Strong golden backlight behind the trees with soft fill in the shadows; silhouettes not washed out", src="lighting", visual=True),
    dict(item="Deep black-green forest shadow, golden-amber mist, soft slate-blue clouds", src="palette", visual=True),
]
VISUAL = {
    6: "pass: low sun sits right behind the gate, trees and sentry stay crisp black against the glow, path picks up soft fill",
    7: "partial: black-green forest and amber glow read, but the mist goes beige-grey rather than golden and the slate-blue clouds are faint",
}


def build(k):
    import bpy
    import _agent2 as A
    rnd = random.Random(133)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.28, 0.4), horizon=(1.0, 0.68, 0.32), ground=(0.12, 0.1, 0.06), strength=1.2,
                sun_dir=(0.0, 1.0, 0.07), sun_color=(1.0, 0.75, 0.4), sun_glow=3.0, glow_size=0.012)
    k.sun(azimuth=180, elevation=6, color=(1.0, 0.7, 0.38), strength=4.0, angle=2.0)
    k.ground(size=600, c1=(0.07, 0.09, 0.04), c2=(0.14, 0.15, 0.07), scale=0.5, bump=0.4)
    # dirt path down the middle
    path = k.mat_noise("path_m", (0.22, 0.15, 0.09), (0.34, 0.24, 0.14), scale=1.0, rough=0.9, bump=0.3)
    k.tag(k.box("path", (3.0, 60, 0.04), (0, 27, 0.03), path), "path")
    # dark trees on both sides, receding
    bark = k.mat("bark_m", (0.03, 0.025, 0.02), 0.9)
    leaf = k.mat_noise("leaf_m", (0.02, 0.04, 0.02), (0.05, 0.08, 0.03), scale=2.0, rough=0.9, bump=0.3)
    for i, (x, y, hh) in enumerate(((-4.5, 3, 16), (4.8, 5, 15), (-6.5, 12, 14), (6.5, 14, 15), (-5.5, 22, 13), (5.8, 24, 12),
                                     (-9, 7, 15), (9.5, 9, 16))):
        o = k.tree((x, y, 0), h=hh, trunk_r=0.45, canopy_r=4.5, bark=bark, leaf=leaf, seed=i, name=f"tree{i}")
        for e in (o if isinstance(o, (list, tuple)) else [o]):
            k.tag(e, "trees")
    # grass tufts along the verges
    k.tag(k.grass((0, 13), (8, 7), n=1800, h=(0.15, 0.45), m=k.mat("grass_m", (0.05, 0.08, 0.03), 0.9), seed=2), "path")
    # timber torana gate at the forest edge
    wood = k.mat("gatewood_m", (0.08, 0.05, 0.03), 0.7)
    gy = 14
    # Sanchi-style torana: two square posts, three stacked architraves with scroll ends, short struts between them
    G = [k.box("gate_l", (0.5, 0.5, 5.6), (-2.2, gy, 2.8), wood), k.box("gate_r", (0.5, 0.5, 5.6), (2.2, gy, 2.8), wood)]
    for j, z in enumerate((4.3, 5.2, 6.1)):
        G.append(k.box(f"gate_arch{j}", (6.0, 0.4, 0.32), (0, gy, z), wood))
        for sx in (-1, 1):
            G.append(k.cyl(f"gate_scroll{j}{sx}", 0.24, 0.42, (sx * 3.0, gy - 0.21, z), wood, seg=12, rot=(-90, 0, 0)))
    for j, z in enumerate((4.75, 5.65)):
        for x in (-1.2, 0, 1.2):
            G.append(k.box(f"gate_strut{j}{x}", (0.18, 0.3, 0.6), (x, gy, z), wood))
    G.append(k.box("gate_finial", (0.35, 0.35, 0.7), (0, gy, 6.6), wood))
    k.tag(k.join(G, "gate"), "gate")
    # sentry with a spear, silhouetted in the gateway
    sil = k.silhouette_mat("sentry_sil", (0.02, 0.018, 0.015))
    k.tag(k.kit("krk_pandava_archer", (0.6, gy - 0.5, 0), 0, 1.0, m=sil), "sentry")
    k.tag(k.cyl("spear", 0.03, 3.0, (1.0, gy - 0.5, 0), sil, seg=6), "sentry")
    # golden mist beyond the gate (see-through glow), slate-blue cloud bank above
    gm = k.glow_falloff("mist_m", (1.0, 0.72, 0.38), 1.3, 1.6)
    M = [k.sphere(f"mist{i}", rnd.uniform(6, 10), (rnd.uniform(-18, 18), rnd.uniform(45, 70), rnd.uniform(0, 3)), gm, seg=16, scale=(2.0, 1.0, 0.45)) for i in range(8)]
    mist = k.join(M, "mist"); mist.visible_shadow = False
    k.tag(mist, "mist")
    cm = k.mat_noise("cloud_m", (0.32, 0.36, 0.46), (0.45, 0.48, 0.56), scale=0.05, rough=1.0, bump=0.2)
    A.cloud_bank((0, 260, 70), (120, 20, 12), n=12, r=(14, 24), m=cm, seed=4, name="clouds", disp=5)
    # soft overcast fill into the shadow areas
    k.light("AREA", (0, -6, 6), color=(0.55, 0.62, 0.75), energy=600, size=8, target=(0, 10, 2))
    k.camera((0, -6.0, 1.6), (0, 30, 3.2), lens=30)
    k.post(mist=(20, 120, (1.0, 0.7, 0.4), 0.35), bloom=0.5, vignette=0.3, saturation=1.05, contrast=12)
