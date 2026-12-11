"""REF-0365 Surya-Kavach reveal: crowned Karna on a cliff edge at golden hour, low angle, drawing his bow before a giant
setting sun, golden sun-emblem chest armour throwing solar beams, fire-orange sky, river valley below (vertical reel)."""
import math
TITLE = "Karna draws his bow on the cliff before the giant sun"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crowned Karna drawing his bow, heroic centre", src="end_beats / mahabharata_application", tags=["karna"], min=0.05, where="center"),
    dict(item="Giant setting sun behind him", src="end_beats / lighting", tags=["sun"], min=0.04),
    dict(item="Rocky cliff edge he stands on", src="end_beats / camera_angle", tags=["cliff"], min=0.08),
    dict(item="Solar energy beams shooting from the Kavach chest armour", src="vfx_elements", tags=["beams"], min=0.01),
    dict(item="River valley / distant land below", src="shot_scale", tags=["valley"], min=0.03),
    dict(item="Low-angle silhouette framing against the sun", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Rich golden-hour sunset flare", src="lighting", visual=True),
    dict(item="Palette: molten gold, fiery orange-yellow, warm skin, dark silhouette", src="palette", visual=True),
]
VISUAL = {6: "pass: rich golden-hour glow, huge low sun haloing the horizon, warm flare",
          7: "partial: molten gold / fiery orange / warm skin read; Karna is lit rather than a dark silhouette, Kavach burst reads as a white starburst; bow now in his left hand but its string is not on his draw hand"}
# Retry (wave 4): the old cliff was subsurf-rounded ~1 m below his feet and fell under the frame; now a flat-topped
# spur at z=0 under a lower camera, plus a bow in his left hand. Result: cliff 23.8 % passes, but the low camera now
# hides the valley (0.7 % < 3 %): GATE FAIL. Next fix: lower the ledge's back edge (box y extent 5 m, top at z=-0.2 beyond
# y=1.5) or raise the camera to z ~0.8 so the river valley shows between the rock edge and the sun.
# Wave 5: applied both (ledge 5 m deep, cliff column pulled forward, back boulders moved in, camera z 0.85).


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="3d", exposure=-1.0)
    cam = (0.6, -3.1, 0.85)
    k.world_sky(zenith=(0.25, 0.08, 0.04), horizon=(1.0, 0.55, 0.15), ground=(0.3, 0.12, 0.05), strength=1.2,
                sun_dir=(0, 1, 0.12), sun_color=(1.0, 0.7, 0.3), sun_glow=4.0, glow_size=0.25)
    k.sun(azimuth=180, elevation=8, color=(1.0, 0.6, 0.25), strength=3.0, angle=2.0)
    # the cliff: a rough rock spur he stands on, the valley floor far below
    rock = k.mat_noise("rock", (0.08, 0.05, 0.035), (0.22, 0.13, 0.07), scale=2.5, rough=0.9, bump=0.8)
    # retry fix: no subsurf-displace (it rounded the rock top ~1 m below his feet, out of frame); flat-topped spur
    # whose top is at z=0 under his feet, running from just under the camera to a broken edge 3.5 m behind him
    cl = k.cyl("cliff", 4.5, 40, (0, -0.8, -40.2), rock, seg=9, r2=3.6, smooth=False)
    k.tag(cl, "cliff")
    led = k.box("ledge", (6.0, 5.0, 4.0), (0.3, 0.3, -2.0), rock, rot=(0, 0, 6))
    k.tag(led, "cliff")
    for i, (x, y, r) in enumerate(((-2.6, 1.6, 0.6), (2.4, 2.2, 0.4), (-1.6, 2.4, 0.3), (2.8, 0.6, 0.6), (-2.9, -0.5, 0.5))):
        b = k.sphere(f"boulder{i}", r, (x, y, 0.0), rock, seg=7, scale=(1.3, 1.0, 0.7), smooth=False)
        k.tag(b, "cliff")
    val = k.plane("valley", 2000, 2000, (0, 600, -60), k.mat_noise("valley_m", (0.18, 0.1, 0.04), (0.35, 0.2, 0.08), scale=0.01))
    k.tag(val, "valley")
    riv = k.plane("river", 30, 900, (20, 500, -59.8), k.mat("river_m", (1.0, 0.7, 0.35), 0.05, metal=0.6), rot=(0, 0, 8))
    k.tag(riv, "valley")
    k.tag(k.mountains((0, 900, -60), 1600, 120, m=k.mat("far_ridge", (0.35, 0.16, 0.06), 0.9), seed=4), "valley")
    # giant sun behind him
    sun = k.sphere("sun_disc", 75, (20, 320, 45), k.emission("sun_m", (1.0, 0.72, 0.3), 4.0), seg=32)
    k.tag(sun, "sun")
    ka = k.hero("karna", (0, 0, 0), 15, "bow_full_draw")
    A.slim(ka, 1)
    hb = A.bone_world(ka, "chest")
    import bpy
    bpy.context.view_layer.update()
    pb = ka.pb["hand_fk.L"]
    hp = (ka.rig.matrix_world @ pb.matrix).translation
    k.tag(k.bow(tuple(hp), h=1.9, m=k.mat("bow_wood", (0.3, 0.15, 0.05), 0.4, metal=0.3), rot=(0, 0, 15), name="vijaya"), "karna")
    # solar beams from the Kavach
    k.tag(k.halo((hb.x, hb.y - 0.2, hb.z + 0.05), 0.2, (1.0, 0.85, 0.4), 6, face_to=cam, rings=2, rays=16, name="kavach"), "beams")
    k.light("AREA", (0, 3, 3), (1.0, 0.65, 0.3), 700, 2.0, target=(0, 0, 1.5))
    k.light("AREA", (2.0, -3.0, 2.0), (1.0, 0.75, 0.5), 90, 2.0, target=(0, 0, 1.5))
    k.motes((0, 2, 2), (4, 4, 2.5), 80, (0.01, 0.025), (1.0, 0.75, 0.3), 8.0, seed=2)
    k.camera(cam, (0.0, 3.0, 2.3), lens=26)
    k.post(mist=(60, 700, (1.0, 0.55, 0.2), 0.35), bloom=0.7, bloom_threshold=0.9, contrast=12, saturation=1.15, vignette=0.3)
